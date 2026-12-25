"""Trouver, parmi les polices installées, celles qui ressemblent le plus aux lettres d'une image.

Sans téléchargement : l'utilisateur tape les lettres de l'image (ex. « DISCO ») ; Pixane les écrit avec chaque police
(normal, gras, italique, gras italique) et compare avec la forme des lettres (masque : la sélection du texte).

Comparaison, sur des images ramenées à la même hauteur :
- la forme générale du bloc de texte (largeur / hauteur : polices étroites ou larges) ;
- le recouvrement des lettres (adouci, pour pardonner les petits décalages) ;
- l'épaisseur des traits (part d'encre).
Quand les lettres de l'image sont bien séparées (le cas courant), la comparaison se fait **lettre par lettre** : chaque
lettre de l'image avec la même lettre de la police, à la même hauteur de ligne. L'espacement entre les lettres
(souvent agrandi sur les pochettes : « C O L D P L A Y ») ne compte donc pas. Sinon (lettres collées, nombre de
lettres différent du texte tapé), le bloc entier est comparé.
Trois passes : un tri rapide de toutes les polices (style normal, petite taille), puis les 4 styles des meilleures,
puis une comparaison plus fine des toutes meilleures.

Le tri rapide n'ouvre pas les polices : il assemble les lettres d'une « mémoire des polices » (alphabet et chiffres de
chaque police, écrits une fois ; fichier polices.memoire dans le dossier de Pixane, environ 15 Mo). Les polices
ajoutées ensuite sont mises en mémoire à la recherche suivante.
"""
from __future__ import annotations

import os
import pickle
import string
import time
import unicodedata
import zlib
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QFont, QFontDatabase, QFontMetrics, QImage, QPainter

HAUT_RAPIDE, HAUT_FIN = 32, 72          # hauteur des images comparées (passe rapide, passe fine)
GARDER = 40                             # polices gardées pour la passe fine
PREMIERS = 70                           # polices installées gardées après le tri rapide (style normal seul)
PREMIERS_GOOGLE = 45                    # polices Google gardées après le tri rapide (puis essayées dans leurs styles)
GOOGLE_MINI = 4                         # polices Google toujours proposées (si l'option est cochée)
TAILLE_TRI, HAUT_TRI = 40, 24           # tri rapide : taille d'écriture, hauteur comparée
STYLES = ((QFont.Normal, False), (QFont.Bold, False), (QFont.Normal, True), (QFont.Bold, True))


@dataclass
class Resultat:
    famille: str
    gras: bool
    italique: bool
    score: float                        # 0 à 100 (100 : identique)
    google: str = ""                    # police gratuite de Google Fonts pas installée : son identifiant
    licence: str = ""
    fichier: str = ""                   # fichier de ce style (police Google) : sert à l'écrire sans l'installer
    poids: int = 400                    # épaisseur du style (police Google) : 100 (très fin) à 900 (très gras)

    def police(self, taille: int = 40) -> QFont:
        f = QFont(self.famille)
        f.setPixelSize(taille)
        f.setBold(self.gras)
        f.setItalic(self.italique)
        return f


def _recadrer(m: np.ndarray) -> np.ndarray | None:
    ys, xs = np.nonzero(m > 0.5)
    if not len(ys):
        return None
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _vers_hauteur(m: np.ndarray, h: int, w: int | None = None) -> np.ndarray:
    """Masque (0..1) redimensionné à la hauteur h (largeur w, ou proportionnelle)."""
    from PIL import Image
    hh, ww = m.shape
    if w is None:
        w = max(1, round(ww * h / hh))
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255


def _adoucir(m: np.ndarray, r: int) -> np.ndarray:
    """Flou en boîte (rayon r) : deux formes presque superposées se recouvrent bien."""
    if r <= 0:
        return m
    k = 2 * r + 1
    p = np.pad(m, r, mode="constant")
    c = np.cumsum(np.cumsum(p, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def masque_texte(texte: str, police: QFont) -> np.ndarray | None:
    """Les lettres écrites avec cette police : masque 0..1 recadré sur l'encre."""
    fm = QFontMetrics(police)
    lignes = texte.split("\n")
    larg = max(fm.horizontalAdvance(l) for l in lignes) + fm.height()
    haut = fm.lineSpacing() * len(lignes) + fm.height()
    if larg <= 0 or haut <= 0 or larg * haut > 40_000_000:
        return None
    img = QImage(larg, haut, QImage.Format_Grayscale8)
    img.fill(0)
    p = QPainter(img)
    p.setRenderHint(QPainter.TextAntialiasing)
    p.setFont(police)
    p.setPen(Qt.white)
    p.drawText(QRect(0, 0, larg, haut), Qt.AlignCenter, texte)
    p.end()
    a = np.frombuffer(img.constBits(), np.uint8).reshape(haut, img.bytesPerLine())[:, :larg]
    return _recadrer(a.astype(np.float32) / 255)


def _comparer(cible: np.ndarray, essai: np.ndarray, h: int, epaisseur: bool = True) -> float:
    """Ressemblance 0..1 entre deux masques recadrés. epaisseur=False : seule la forme compte (tri rapide, fait
    avec le style normal : une lettre grasse de l'image doit quand même retrouver sa police) ; les traits de l'essai
    sont alors épaissis ou amincis jusqu'à avoir autant d'encre que la cible."""
    rc = cible.shape[1] / cible.shape[0]
    re = essai.shape[1] / essai.shape[0]
    forme = min(rc, re) / max(rc, re)                       # même allure générale (étroite, large)
    w = max(1, round(h * rc))
    a = _vers_hauteur(cible, h, w)
    b = _vers_hauteur(essai, h, w)
    ea, eb = float(a.mean()), float(b.mean())
    if not epaisseur and 0.01 < ea < 0.95 and eb > 0.005:
        bs = _adoucir(b, max(1, h // 16))
        b = (bs > np.quantile(bs, 1 - ea)).astype(np.float32)
    r = max(1, h // 24)
    fa, fb = _adoucir(a, r), _adoucir(b, r)
    recouvrement = float((fa * fb).sum() / max(1e-6, np.sqrt((fa * fa).sum() * (fb * fb).sum())))
    if not epaisseur:
        return recouvrement ** 2 * forme ** 0.5
    ressemblance_traits = min(ea, eb) / max(ea, eb, 1e-6)    # épaisseur des traits
    return recouvrement ** 2 * forme ** 0.5 * ressemblance_traits ** 0.5


# ------------------------------------------------------------------ lettre par lettre
SEUIL_ENCRE = 0.35


def _plages(profil: np.ndarray) -> list[tuple[int, int]]:
    """Plages [début, fin) où le profil est non nul."""
    v = np.concatenate(([0], (profil > 0).astype(np.int8), [0]))
    d = np.diff(v)
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def _lignes(m: np.ndarray) -> list[tuple[int, int]]:
    """Lignes de texte du masque (plages de rangées) ; les petits morceaux (points, accents) vont à la ligne la plus
    proche."""
    pl = _plages((m > SEUIL_ENCRE).sum(axis=1))
    if not pl:
        return []
    grande = max(b - a for a, b in pl)
    lignes = [list(x) for x in pl if x[1] - x[0] >= 0.35 * grande]
    for a, b in pl:
        if b - a < 0.35 * grande:
            j = min(range(len(lignes)), key=lambda i: min(abs(a - lignes[i][1]), abs(lignes[i][0] - b)))
            lignes[j] = [min(lignes[j][0], a), max(lignes[j][1], b)]
    return [tuple(x) for x in lignes]


def _lettres_ligne(bloc: np.ndarray, attendu: int | None = None, avec_x: bool = False):
    """Lettres d'une ligne : morceaux d'un seul tenant, regroupés (point du i, lettre en deux morceaux) ; les taches
    à l'écart (restes du fond) sont oubliées. attendu : nombre de lettres du texte tapé ; deux lettres collées (ex.
    empattements de « ll ») sont alors séparées, une lettre coupée en deux est recollée. Chaque lettre : sa partie
    du masque, sur toute la hauteur des lettres de la ligne."""
    from .selection_auto import etiquettes
    lab, tailles = etiquettes(bloc > SEUIL_ENCRE)
    n = len(tailles)
    if not n:
        return ([], []) if avec_x else []
    ys, xs = np.nonzero(lab >= 0)
    l = lab[ys, xs]
    x0 = np.full(n, 1 << 30)
    np.minimum.at(x0, l, xs)
    x1 = np.zeros(n, int)
    np.maximum.at(x1, l, xs + 1)
    y0 = np.full(n, 1 << 30)
    np.minimum.at(y0, l, ys)
    y1 = np.zeros(n, int)
    np.maximum.at(y1, l, ys + 1)
    t = np.asarray(tailles, float)
    ref = float(np.median(t[t >= 0.05 * t.max()]))
    grands = [i for i in np.argsort(x0) if t[i] >= 0.12 * ref]
    bas, haut = (float(np.median(y0[grands])), float(np.median(y1[grands]))) if grands else (0.0, bloc.shape[0])
    if len(grands) >= 3:                         # à l'écart de la bande des lettres (au-dessus, en dessous) : du fond
        dans = [i for i in grands if min(y1[i], haut) - max(y0[i], bas) > 0.3 * min(y1[i] - y0[i], haut - bas)]
        ecartes = set(grands) - set(dans)
        grands = dans
        t = np.where(np.isin(np.arange(n), list(ecartes)), 0, t)    # ni lettre, ni petit morceau rattaché
    groupes: list[list] = []                     # [x0, x1, [morceaux], y0, y1]
    for i in grands:
        if groupes:
            # regroupés seulement s'ils sont l'un au-dessus de l'autre (lettre en deux morceaux, accent) ; côte à
            # côte (une lettre et une tache, ou deux lettres crénées comme « To »), ils restent séparés
            g = groupes[-1]
            recouvre = min(g[1], x1[i]) - max(g[0], x0[i])
            vertical = min(g[4], y1[i]) - max(g[3], y0[i])
            if recouvre > 0.6 * min(g[1] - g[0], x1[i] - x0[i]) and vertical < 0.3 * min(g[4] - g[3], y1[i] - y0[i]):
                g[0], g[1] = min(g[0], x0[i]), max(g[1], x1[i])
                g[3], g[4] = min(g[3], y0[i]), max(g[4], y1[i])
                g[2].append(i)
                continue
        groupes.append([int(x0[i]), int(x1[i]), [i], int(y0[i]), int(y1[i])])
    for i in range(n):                           # petits morceaux : au groupe qu'ils touchent en largeur, sinon oubliés
        if t[i] >= 0.12 * ref or t[i] == 0:
            continue
        rec = [min(g[1], x1[i]) - max(g[0], x0[i]) for g in groupes]
        j = int(np.argmax(rec))
        marge = 0.4 * (haut - bas)
        if rec[j] >= 0.5 * (x1[i] - x0[i]) and y0[i] >= bas - marge and y1[i] <= haut + marge:
            groupes[j][2].append(i)              # juste au-dessus ou au-dessous de la lettre (point, accent)
    if attendu:
        for _ in range(max(2, attendu // 5)):
            if len(groupes) == attendu:
                break
            larg = [g[1] - g[0] for g in groupes]
            med = float(np.median(larg))
            if len(groupes) < attendu:           # la plus large, coupée là où il y a le moins d'encre
                j = int(np.argmax(larg))
                if larg[j] < 1.35 * med:
                    break
                g = groupes[j]
                dedans = np.isin(lab, g[2])
                encre = (np.where(dedans, bloc, 0)).sum(axis=0)[g[0]:g[1]]
                a_, b_ = int(len(encre) * 0.25), int(len(encre) * 0.75)
                c = g[0] + a_ + int(np.argmin(encre[a_:b_]))
                groupes[j:j + 1] = [[g[0], c, g[2], g[3], g[4]], [c, g[1], g[2], g[3], g[4]]]
            else:
                encres = [float(t[g[2]].sum()) for g in groupes]
                hauts = [g[4] - g[3] for g in groupes]
                k = int(np.argmin(hauts))
                if hauts[k] < 0.5 * float(np.median(hauts)):     # bien trop bas pour une lettre : tache, tiret
                    del groupes[k]
                    continue
                k = int(np.argmin(encres))
                if encres[k] < 0.3 * float(np.median(encres)):    # bien trop petit pour une lettre : du fond
                    del groupes[k]
                    continue
                # sinon une lettre coupée en deux : les deux voisines les plus proches, recollées
                ecarts = [groupes[k + 1][0] - groupes[k][1] for k in range(len(groupes) - 1)]
                k = int(np.argmin(ecarts))
                g, h = groupes[k], groupes[k + 1]
                groupes[k:k + 2] = [[g[0], h[1], g[2] + h[2], min(g[3], h[3]), max(g[4], h[4])]]
    res = []
    rangs = np.zeros(bloc.shape[0], bool)
    for g in groupes:
        dedans = np.isin(lab, g[2])
        dedans = _adoucir(dedans.astype(np.float32), 1) > 0           # avec le bord adouci des lettres
        part = np.where(dedans, bloc, 0)[:, g[0]:g[1]]
        rangs |= (part > SEUIL_ENCRE).any(axis=1)
        res.append(part)
    if not rangs.any():
        return ([], []) if avec_x else []
    yy = np.nonzero(rangs)[0]
    res = [r[yy[0]:yy[-1] + 1] for r in res]
    return (res, [(g[0], g[1]) for g in groupes]) if avec_x else res


def lettres_image(m: np.ndarray, attendu: list[int] | None = None) -> list[list[np.ndarray]]:
    """Les lettres du masque (0..1), ligne par ligne (attendu : nombre de lettres tapées par ligne)."""
    lignes = _lignes(m)
    if attendu is not None and len(attendu) != len(lignes):
        attendu = None
    return [_lettres_ligne(m[y0:y1], attendu[k] if attendu else None) for k, (y0, y1) in enumerate(lignes)]


def compter_lettres(masque: np.ndarray) -> list[int]:
    """Nombre de lettres vues dans chaque ligne du masque (0..1 ou 0..255)."""
    m = masque.astype(np.float32)
    if m.max() > 1:
        m /= 255
    c = _recadrer(m)
    return [] if c is None else [len(l) for l in lettres_image(c)]


def sans_espaces(texte: str) -> list[str]:
    """Les lignes du texte, en lettres et chiffres seulement (ce qui se compare lettre par lettre)."""
    return ["".join(c for c in l if _lettre(c) in CARACTERES) for l in texte.split("\n")]


def _recadrer_ligne(glyphes: list[np.ndarray]) -> list[np.ndarray] | None:
    """Lettres d'une ligne écrites séparément (même hauteur, même ligne de base) : coupées à la hauteur de l'encre
    de toute la ligne, et à la largeur de l'encre de chacune."""
    rangs = np.zeros(glyphes[0].shape[0], bool)
    for g in glyphes:
        rangs |= (g > SEUIL_ENCRE).any(axis=1)
    if not rangs.any():
        return None
    ys = np.nonzero(rangs)[0]
    res = []
    for g in glyphes:
        g = g[ys[0]:ys[-1] + 1]
        xs = np.nonzero((g > SEUIL_ENCRE).any(axis=0))[0]
        if not len(xs):
            return None                          # lettre absente de la police
        res.append(g[:, xs[0]:xs[-1] + 1])
    return res


def glyphes_memoire(texte: str, fam: str, mem: dict | None = None) -> list[list[np.ndarray]] | None:
    """Les lettres du texte (sans les espaces), d'après la mémoire des polices (ou celle donnée)."""
    lettres = (memoire() if mem is None else mem)[fam][2]
    res = []
    for l in sans_espaces(texte):
        gs = []
        for c in l:
            c = _lettre(c)
            if c not in lettres:
                return None
            gs.append(lettres[c][2].astype(np.float32) / 255)
        r = _recadrer_ligne(gs) if gs else None
        if r is None:
            return None
        res.append(r)
    return res


def glyphes_police(texte: str, police: QFont) -> list[list[np.ndarray]] | None:
    """Les lettres du texte (sans les espaces), écrites une à une avec cette police."""
    fm = QFontMetrics(police)
    haut = fm.ascent() + fm.descent() + 2
    res = []
    for l in sans_espaces(texte):
        gs = []
        for c in l:
            larg = fm.horizontalAdvance(c) + 2 * fm.height()
            if larg <= 0 or haut <= 0 or larg * haut > 4_000_000:
                return None
            img = QImage(larg, haut, QImage.Format_Grayscale8)
            img.fill(0)
            p = QPainter(img)
            p.setRenderHint(QPainter.TextAntialiasing)
            p.setFont(police)
            p.setPen(Qt.white)
            p.drawText(fm.height(), fm.ascent() + 1, c)
            p.end()
            a = np.frombuffer(img.constBits(), np.uint8).reshape(haut, img.bytesPerLine())[:, :larg]
            gs.append(a.astype(np.float32) / 255)
        r = _recadrer_ligne(gs) if gs else None
        if r is None:
            return None
        res.append(r)
    return res


def _comparer_lettres(cible: list[list[np.ndarray]], essai: list[list[np.ndarray]], h: int,
                      epaisseur: bool = True) -> float:
    """Ressemblance 0..1, moyenne des lettres comparées une à une."""
    notes = [_comparer(a, b, h, epaisseur) for la, lb in zip(cible, essai) for a, b in zip(la, lb)]
    return float(np.mean(notes)) if notes else 0.0


def familles() -> list[str]:
    """Polices installées utilisables pour du texte (sans les polices de symboles ni les variantes cachées)."""
    db = QFontDatabase
    res = []
    for f in db.families():
        if f.startswith("@") or db.isPrivateFamily(f):
            continue
        if QFontDatabase.WritingSystem.Latin not in db.writingSystems(f):
            continue
        if db.isSmoothlyScalable(f) is False:
            continue
        res.append(f)
    return res


# ------------------------------------------------------------------ mémoire des polices
CARACTERES = string.ascii_letters + string.digits
VERSION_MEMOIRE = 4             # 4 : lettres écrites une par une (mémoire refaite)
LENTE = 1.0                     # s : police très décorée (ex. St. Andrew, 30 s) : jamais réécrite pendant une recherche
_memoire: dict | None = None
_date_memoire = None


def fichier_memoire() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Pixane"
    nom = "polices.memoire"
    if os.environ.get("PIXANE_REGLAGES"):                 # essais : à part
        nom = f"polices-{os.environ['PIXANE_REGLAGES']}.memoire"
    return base / nom


def memoire() -> dict:
    """{famille: (hauteur de ligne, ligne de base, {caractère: (avance, décalage, lettre uint8)}, espace, durée)}.
    Relue si le fichier a changé (complété par le processus d'arrière-plan)."""
    global _memoire, _date_memoire
    try:
        date = fichier_memoire().stat().st_mtime
    except OSError:
        date = None
    if _memoire is None or (date is not None and date != _date_memoire):
        ancienne = _memoire or {}
        _memoire = {}
        try:
            d = pickle.loads(zlib.decompress(fichier_memoire().read_bytes()))
            if d.get("version") == VERSION_MEMOIRE and d.get("taille") == TAILLE_TRI:
                _memoire = d["familles"]
        except Exception:                                  # absente ou abîmée : refaite
            _memoire = {}
        for k, v in ancienne.items():                      # ce qui a été fait ici entre-temps reste
            _memoire.setdefault(k, v)
        _date_memoire = date
    return _memoire


def lente(fam: str) -> bool:
    v = memoire().get(fam)
    return v is not None and v[4] > LENTE


def enregistrer_memoire() -> None:
    global _date_memoire
    f = fichier_memoire()
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f"{f.name}.{os.getpid()}.part")
    tmp.write_bytes(zlib.compress(pickle.dumps({"version": VERSION_MEMOIRE, "taille": TAILLE_TRI,
                                                "familles": memoire()}, protocol=4), 6))
    os.replace(tmp, f)
    _date_memoire = f.stat().st_mtime


def mettre_en_memoire(fam: str) -> None:
    memoire()[fam] = lettres_police(fam)


def lettres_police(fam: str) -> tuple:
    """Écrit chaque lettre de l'alphabet à sa place (une par une : écrit d'un seul trait, l'alphabet se décalait
    peu à peu dans certaines polices, et des lettres voisines étaient rangées à la place des bonnes), avec de la
    marge : les lettres penchées ou qui débordent restent entières."""
    debut = time.time()
    f = QFont(fam)
    f.setPixelSize(TAILLE_TRI)
    fm = QFontMetrics(f)
    marge = max(4, fm.horizontalAdvance("   ") // 2, fm.height() // 2)
    avances = [fm.horizontalAdvance(c) for c in CARACTERES]
    larg, haut = sum(avances) + 2 * marge * len(CARACTERES), fm.ascent() + fm.descent() + 2
    lettres = {}
    if 0 < larg < 60000 and haut > 0:
        img = QImage(larg, haut, QImage.Format_Grayscale8)
        img.fill(0)
        p = QPainter(img)
        p.setFont(f)
        p.setPen(Qt.white)
        x = 0
        for c, av in zip(CARACTERES, avances):
            p.drawText(x + marge, fm.ascent() + 1, c)
            x += av + 2 * marge
        p.end()
        a = np.frombuffer(img.constBits(), np.uint8).reshape(haut, img.bytesPerLine())[:, :larg]
        x = 0
        for c, av in zip(CARACTERES, avances):
            lettres[c] = (av, -marge, a[:, x:x + av + 2 * marge].copy())
            x += av + 2 * marge
    return fm.lineSpacing(), fm.ascent() + 1, lettres, fm.horizontalAdvance(" "), time.time() - debut


def lettres_fichier(fichier: str) -> tuple | None:
    """Comme lettres_police, d'après un fichier de police."""
    from PIL import Image, ImageDraw, ImageFont
    debut, lettres = time.time(), {}
    try:
        f = ImageFont.truetype(fichier, TAILLE_TRI)
        haut, bas = f.getmetrics()
        marge = TAILLE_TRI // 2
        for c in CARACTERES:
            av = int(round(f.getlength(c)))
            im = Image.new("L", (max(1, av) + 2 * marge, haut + bas + 2), 0)
            ImageDraw.Draw(im).text((marge, haut + 1), c, font=f, fill=255, anchor="ls")
            lettres[c] = (av, -marge, np.asarray(im, np.uint8).copy())
        return haut + bas, haut + 1, lettres, int(f.getlength(" ")), time.time() - debut
    except (OSError, ValueError):
        return None


def _lettre(c: str) -> str:
    """É -> E, ç -> c… (le tri rapide n'a que les lettres sans accent)."""
    return unicodedata.normalize("NFD", c)[0] if c not in CARACTERES else c


def assembler(texte: str, fam: str, mem: dict | None = None) -> np.ndarray | None:
    """Le texte écrit avec les lettres en mémoire (sans crénage : assez pour un premier tri)."""
    # (les polices Google ont 2 champs de plus : identifiant, licence)
    ligne_h, _base, lettres, espace = (memoire() if mem is None else mem)[fam][:4]
    if not lettres:
        return None
    lignes = texte.split("\n")
    haut = next(iter(lettres.values()))[2].shape[0]
    larg = [sum(lettres[_lettre(c)][0] if _lettre(c) in lettres else espace for c in l) for l in lignes]
    bord = max(g.shape[1] for _a, _d, g in lettres.values()) + 4
    W = max(larg) + 2 * bord
    toile = np.zeros((ligne_h * (len(lignes) - 1) + haut, W), np.uint8)
    for n, l in enumerate(lignes):
        x, y = bord + (max(larg) - larg[n]) // 2, n * ligne_h
        for c in l:
            c = _lettre(c)
            if c in lettres:
                av, dec, g = lettres[c]
                x0 = max(0, x + dec)
                x1 = min(W, x0 + g.shape[1])
                if x1 > x0:
                    zone = toile[y:y + haut, x0:x1]
                    np.maximum(zone, g[:, :x1 - x0], out=zone)
                x += av
            else:
                x += espace
    return _recadrer(toile.astype(np.float32) / 255)


# ------------------------------------------------------------------ tri rapide (toutes les polices à la fois)
def _cadre(fam: str, v: tuple, c: str):
    """(lettre, y0, y1, x0, x1) : la lettre en mémoire et les bords de son encre ; None si elle manque."""
    cle = (id(v), c)
    if cle not in _cadres:
        g = v[2].get(c)
        r = None
        if g is not None:
            e = g[2] > SEUIL_ENCRE * 255
            ys, xs = np.flatnonzero(e.any(axis=1)), np.flatnonzero(e.any(axis=0))
            if len(ys):
                r = (g[2], int(ys[0]), int(ys[-1]) + 1, int(xs[0]), int(xs[-1]) + 1)
        _cadres[cle] = (v, r)           # (v gardé : son numéro ne peut pas servir à une autre police)
    return _cadres[cle][1]


_cadres: dict = {}                      # bords des lettres déjà mesurées (recherches suivantes plus rapides)


def _adoucir_tous(t: np.ndarray, r: int) -> np.ndarray:
    """Comme _adoucir, pour une pile d'images (N, h, w)."""
    k = 2 * r + 1
    c = np.cumsum(np.cumsum(np.pad(t, ((0, 0), (r, r), (r, r))), 1), 2)
    c = np.pad(c, ((0, 0), (1, 0), (1, 0)))
    return (c[:, k:, k:] - c[:, :-k, k:] - c[:, k:, :-k] + c[:, :-k, :-k]) / (k * k)


def _moyenne_sure(notes: np.ndarray) -> np.ndarray:
    """Moyenne par police (N, lettres) sans les plus mauvaises lettres (une sur cinq) : une lettre mal tapée, mal
    lue ou abîmée ne doit pas écarter la bonne police."""
    n = notes.shape[1]
    oublis = n // 5
    return (np.sort(notes, axis=1)[:, oublis:] if oublis else notes).mean(axis=1)


def _distances(b: np.ndarray) -> np.ndarray:
    """(N, h, l) 0..1 -> distance de chaque point au bord du trait (positive dedans, négative dehors)."""
    res = np.empty_like(b)
    for i, x in enumerate(b):
        u = cv2.copyMakeBorder((x > 0.5).astype(np.uint8), 2, 2, 2, 2, cv2.BORDER_REPLICATE)
        d = cv2.distanceTransform(u, cv2.DIST_L2, 3) - cv2.distanceTransform(1 - u, cv2.DIST_L2, 3)
        res[i] = d[2:-2, 2:-2] + (x - 0.5)
    return res


def paires_epaisseurs(toutes: list) -> list[tuple[int, int, float, float]]:
    """Styles voisins d'une même police Google gardés en mémoire (normal, gras, très gras), pour calculer les
    épaisseurs qui manquent : (indice, indice, t mini, t maxi) ; t = 0 : le premier, 1 : le second."""
    par_famille: dict[str, list[tuple[int, int]]] = {}
    for i, ((g, fam, poids), _v) in enumerate(toutes):
        if g:
            par_famille.setdefault(fam, []).append((poids or 400, i))
    res = []
    for l in par_famille.values():
        l.sort()
        for k, (a, b) in enumerate(zip(l, l[1:])):
            res.append((a[1], b[1], -0.7 if k == 0 else 0.0, 1.5 if k == len(l) - 2 else 1.0))
    return res


def _tri_epaisseurs(cibles, piles, tailles, rapports, bon, paires, h: int) -> tuple[np.ndarray, np.ndarray]:
    """Notes des polices Google à l'épaisseur du texte, calculée entre (ou au-delà de) deux styles connus : un ExtraBold
    entre le gras et le très gras, un Light plus fin que le normal. Épaissir le style normal seul ne donne pas la bonne
    largeur : Exo 2 ExtraBold et Josefin Sans Light étaient écartées dès le tri (25/12/2026). -> (notes, t)."""
    ia, ib = np.array([p[0] for p in paires]), np.array([p[1] for p in paires])
    mini, maxi = np.array([p[2] for p in paires]), np.array([p[3] for p in paires])
    meilleures, places = np.full(len(paires), -1.0), np.zeros(len(paires))
    for c, p_, t in zip(cibles, piles, tailles):
        lettres = []
        for (n, k), b in p_.items():
            a, g = _vers_hauteur(c[n][k], h, t[n][k]), c[n][k]
            lettres.append((a, float(a.mean()), g.shape[1] / g.shape[0], b, rapports[(n, k)]))
        if not lettres:
            continue
        # place du texte entre les deux styles, d'après l'encre (à hauteur égale) de toutes ses lettres
        encre = np.stack([b.mean(axis=(1, 2)) * re for _a, _e, _r, b, re in lettres], 1)
        voulue = np.array([ea * rc for _a, ea, rc, _b, _re in lettres])
        ecart = encre[ib] - encre[ia]
        ecart = np.where(np.abs(ecart) < 1e-3, 1e-3, ecart)
        x = np.clip(np.median((voulue[None] - encre[ia]) / ecart, axis=1), mini, maxi).astype(np.float32)
        notes = []
        for a, ea, rc, b, re in lettres:
            utiles, retour = np.unique(np.concatenate([ia, ib]), return_inverse=True)
            d = _distances(b[utiles])
            da, db = d[retour[:len(ia)]], d[retour[len(ia):]]
            m = da + x[:, None, None] * (db - da)
            largeur = np.maximum(re[ia] + x * (re[ib] - re[ia]), 0.02)
            if 0.01 < ea < 0.95:
                plat = m.reshape(len(m), -1)
                rang = min(plat.shape[1] - 1, int((1 - ea) * plat.shape[1]))
                m = m > np.partition(plat, rang, axis=1)[:, rang][:, None, None]
            else:
                m = m > 0
            q = max(1, h // 24)
            fa, fb = _adoucir(a, q), _adoucir_tous(m.astype(np.float32), q)
            rec = (fb * fa).sum(axis=(1, 2)) / np.maximum(1e-6, np.sqrt((fa * fa).sum() * (fb * fb).sum(axis=(1, 2))))
            notes.append(rec ** 2 * (np.minimum(rc, largeur) / np.maximum(rc, largeur)) ** 0.5)
        n = _moyenne_sure(np.stack(notes, 1))
        mieux = n > meilleures
        meilleures[mieux], places[mieux] = n[mieux], x[mieux]
    meilleures[~(bon[ia] & bon[ib])] = -1
    return meilleures, places


def _tri_lettres(cibles: list[list[list[np.ndarray]]], texte: str, entrees: list[tuple[str, tuple]], h: int, avance=None,
                 paires: list | None = None):
    """Notes de toutes les polices (texte comparé lettre par lettre, épaisseur des traits à part). cibles : les
    lettres de l'image, et les mêmes redressées si elles penchent (la meilleure des deux compte).
    Renvoie (notes, rapport d'encre image / police, _tri_epaisseurs des paires ou None), -1 pour une police sans ces
    lettres ; None si arrêté."""
    from PIL import Image
    lignes = sans_espaces(texte)
    N = len(entrees)
    tailles = [[[max(1, round(h * g.shape[1] / max(1, g.shape[0]))) for g in l] for l in c] for c in cibles]
    places = [(n, k) for n, l in enumerate(lignes) for k in range(len(l))]
    piles = [{pl: np.zeros((N, h, t[pl[0]][pl[1]]), np.float32) for pl in places} for t in tailles]
    rapports = {pl: np.ones(N, np.float32) for pl in places}
    bon = np.ones(N, bool)
    for i, (fam, v) in enumerate(entrees):
        if avance is not None and i % 40 == 0 and avance(i) is False:
            return None
        for n, l in enumerate(lignes):
            cs = [_cadre(fam, v, _lettre(c)) for c in l]
            if any(c is None for c in cs):
                bon[i] = False
                break
            if not cs:
                continue
            y0, y1 = min(c[1] for c in cs), max(c[2] for c in cs)
            for k, (g, _a, _b, x0, x1) in enumerate(cs):
                im = Image.fromarray(g[y0:y1, x0:x1])
                rapports[(n, k)][i] = (x1 - x0) / (y1 - y0)
                for p_, t in zip(piles, tailles):
                    p_[(n, k)][i] = np.asarray(im.resize((t[n][k], h), Image.BILINEAR), np.float32) / 255
    meilleures, encres = np.full(N, -1.0), np.ones(N)
    for c, p_, t in zip(cibles, piles, tailles):
        notes, enc = [], []
        for (n, k), b in p_.items():
            a = _vers_hauteur(c[n][k], h, t[n][k])
            rc = c[n][k].shape[1] / c[n][k].shape[0]
            re = rapports[(n, k)]
            forme = np.minimum(rc, re) / np.maximum(rc, re)
            ea, eb = float(a.mean()), b.mean(axis=(1, 2))
            enc.append(ea / np.maximum(eb * re / rc, 1e-3))      # (à hauteur égale : la largeur compte aussi)
            if 0.01 < ea < 0.95:
                # traits épaissis ou amincis jusqu'à avoir autant d'encre que la lettre de l'image
                bs = _adoucir_tous(b, max(1, h // 16))
                plat = np.sort(bs.reshape(N, -1), axis=1)
                seuil = plat[:, min(plat.shape[1] - 1, int((1 - ea) * plat.shape[1]))]
                b = (bs > seuil[:, None, None]).astype(np.float32)
            r = max(1, h // 24)
            fa, fb = _adoucir(a, r), _adoucir_tous(b, r)
            rec = (fb * fa).sum(axis=(1, 2)) / np.maximum(1e-6, np.sqrt((fa * fa).sum() * (fb * fb).sum(axis=(1, 2))))
            notes.append(rec ** 2 * forme ** 0.5)
        x = _moyenne_sure(np.stack(notes, 1))
        mieux = x > meilleures
        meilleures[mieux] = x[mieux]
        encres[mieux] = np.median(np.stack(enc, 1), axis=1)[mieux]
    meilleures[~bon] = -1
    return meilleures, encres, _tri_epaisseurs(cibles, piles, tailles, rapports, bon, paires, h) if paires else None


# ------------------------------------------------------------------ lettres penchées, texte tourné
def _pencher(m: np.ndarray, pente: float) -> np.ndarray:
    """Le masque redressé d'une pente (largeur par hauteur) : le haut recule vers la gauche."""
    from PIL import Image
    h, w = m.shape
    d = int(np.ceil(abs(pente) * h)) + 1
    im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
    # x de l'image d'origine = x - d + pente * (h - y)
    r = im.transform((w + 2 * d, h), Image.AFFINE, (1, -pente, pente * h - d, 0, 1, 0), Image.BILINEAR)
    return np.asarray(r, np.float32) / 255


def pente_lettres(lettres: list[list[np.ndarray]]) -> float:
    """Pente des lettres (0 : droites) : celle qui, redressée, donne les traits verticaux les plus nets."""
    gs = [g for l in lettres for g in l if g.shape[0] >= 8]
    if not gs:
        return 0.0

    def nettete(pente):
        t = 0.0
        for g in gs:
            c = (_pencher(g, pente) if pente else g).sum(axis=0) / g.shape[0]
            t += float((c ** 2).sum() / max(1e-6, c.sum()))
        return t
    droit = nettete(0.0)
    pentes = np.arange(0.08, 0.46, 0.04)
    notes = [nettete(float(x)) for x in pentes]
    k = int(np.argmax(notes))
    return float(pentes[k]) if notes[k] > 1.06 * droit else 0.0


def _redresser_lettres(lettres: list[list[np.ndarray]], pente: float) -> list[list[np.ndarray]] | None:
    res = []
    for l in lettres:
        r = _recadrer_ligne([_pencher(g, pente) for g in l])
        if r is None:
            return None
        res.append(r)
    return res


def redresser(m: np.ndarray) -> np.ndarray:
    """Texte tourné (affiche, pochette) : remis à l'horizontale (jusqu'à 20 degrés), sinon inchangé."""
    from PIL import Image
    c = _recadrer(m)
    if c is None or c.shape[1] < 1.8 * c.shape[0]:
        return m
    k = min(1.0, 400 / c.shape[1])
    petit = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize(
        (max(1, round(c.shape[1] * k)), max(1, round(c.shape[0] * k))), Image.BOX)

    def nettete(angle):
        a = np.asarray(petit.rotate(angle, Image.BILINEAR, expand=True) if angle else petit, np.float32)
        p = a.sum(axis=1)
        return float((np.diff(p, prepend=0, append=0) ** 2).sum())
    droit = nettete(0)
    angles = [float(a) for a in np.arange(-20, 20.5, 1) if a]
    notes = [nettete(a) for a in angles]
    a = angles[int(np.argmax(notes))]
    if max(notes) < 1.5 * droit:
        return m
    fins = [a + d for d in (-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75)]
    a = fins[int(np.argmax([nettete(x) for x in fins]))]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).rotate(a, Image.BICUBIC, expand=True)
    return np.asarray(im, np.float32) / 255


# ------------------------------------------------------------------ polices Google : écrites d'après leur fichier
def glyphes_fichier(texte: str, fichier: str, taille: int) -> list[list[np.ndarray]] | None:
    """Comme glyphes_police, d'après un fichier de police (pas besoin de la charger)."""
    from PIL import Image, ImageDraw, ImageFont
    res = []
    try:
        f = ImageFont.truetype(fichier, taille)
        haut, bas = f.getmetrics()
        haut, bas = haut + taille // 2, bas + taille // 2      # (des lettres dépassent les mesures annoncées)
        for l in sans_espaces(texte):
            gs = []
            for c in l:
                im = Image.new("L", (max(1, int(f.getlength(c))) + 2 * taille, haut + bas), 0)
                ImageDraw.Draw(im).text((taille, haut), c, font=f, fill=255, anchor="ls")
                gs.append(np.asarray(im, np.float32) / 255)
            r = _recadrer_ligne(gs) if gs else None
            if r is None:
                return None
            res.append(r)
    except (OSError, ValueError):                              # police que FreeType ne sait pas écrire
        return None
    return res


def masque_fichier(texte: str, fichier: str, taille: int) -> np.ndarray | None:
    """Comme masque_texte, d'après un fichier de police."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        f = ImageFont.truetype(fichier, taille)
        x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).multiline_textbbox((0, 0), texte, font=f, align="center")
        larg, haut = int(x1 - x0) + 2 * taille, int(y1 - y0) + 2 * taille
        if larg * haut > 40_000_000:
            return None
        im = Image.new("L", (larg, haut), 0)
        ImageDraw.Draw(im).multiline_text((taille - x0, taille - y0), texte, font=f, fill=255, align="center")
    except (OSError, ValueError):
        return None
    return _recadrer(np.asarray(im, np.float32) / 255)


def _poids_probable(encre: float) -> int:
    """Épaisseur probable du texte, d'après son encre comparée à celle du style normal de la police."""
    return int(np.clip(400 + (encre - 1) * 850, 100, 900))


def _poids_entre(a: int, b: int, t: float) -> int:
    """Épaisseur (100 à 900) à la place t entre deux styles (0 : le style normal)."""
    a, b = a or 400, b or 400
    return int(np.clip(round(a + t * (b - a)), 100, 900))


def _noter_google(noms: list[str], google: dict, encres: dict, departs: dict, penche: bool, note, avance) -> list[tuple[float, Resultat]] | None:
    """Les polices Google les plus proches, dans leurs vrais styles : on commence par l'épaisseur probable, puis on
    essaie les épaisseurs voisines tant que ça s'améliore. Les fichiers manquants sont téléchargés (environ 50 Ko
    chacun, gardés) ; sans connexion, le style normal sert."""
    from . import polices_google
    styles = {x["id"]: x for x in polices_google.liste()}
    etat = {}                               # famille -> {(poids, italique): note}
    for f in noms:
        x = styles.get(google[f][5])
        if x is None:
            continue
        etat[f] = {}
        poids = sorted(x["weights"])
        normal, style_normal = polices_google._normal(x)
        # départ : le style gras reconnu par le tri, sinon l'épaisseur devinée d'après l'encre
        cherche = departs.get(f) or _poids_probable(encres.get(f, 1.0))
        vise = min(poids, key=lambda p: abs(p - cherche))
        voulus = {(normal, style_normal), (vise, style_normal)}
        if penche and "italic" in x["styles"]:
            voulus.add((vise, "italic"))
        etat[f]["a_faire"] = voulus
    meilleurs: dict[str, tuple[float, Resultat]] = {}
    for tour in range(5):
        demandes = [(f, p, st) for f, e in etat.items() for p, st in e.pop("a_faire", ())]
        if not demandes:
            break
        fichiers = polices_google.fichiers_styles([(google[f][5], p, st) for f, p, st in demandes])
        for k, (f, p, st) in enumerate(demandes):
            if avance is not None and k % 5 == 0 and avance() is False:
                return None
            etat[f][(p, st)] = -1.0
            chemin = fichiers.get((google[f][5], p, st))
            if not chemin:
                continue
            n = note(chemin)
            if n is None:
                continue
            etat[f][(p, st)] = n
            if f not in meilleurs or n > meilleurs[f][0]:
                meilleurs[f] = (n, Resultat(styles[google[f][5]]["family"], False, st == "italic", 0, google[f][5],
                                            google[f][6], chemin, p))
        # les mieux placées : épaisseurs voisines de la meilleure, pas encore essayées
        # (et, au premier tour, les premières du tri rapide : leur graisse de départ peut être loin de la vraie ;
        # Raleway 800 essayée seulement en 700 restait hors de la liste, 22/12/2026)
        choisies = sorted(meilleurs, key=lambda x: -meilleurs[x][0])[:14 if tour == 0 else 8]
        if tour == 0:
            choisies += [f for f in noms[:8] if f in meilleurs and f not in choisies]
        for f in choisies:
            r = meilleurs[f][1]
            poids = sorted(styles[r.google]["weights"])
            i = poids.index(r.poids)
            st = "italic" if r.italique else polices_google._normal(styles[r.google])[1]
            voisins = {(poids[k], st) for k in (i - 1, i + 1) if 0 <= k < len(poids)}
            etat[f]["a_faire"] = {v for v in voisins if v not in etat[f]}
    return list(meilleurs.values())


def chercher(masque: np.ndarray, texte: str, nombre: int = 10, progres=None, liste: list | None = None,
             infos: dict | None = None, google: dict | None = None) -> list[Resultat]:
    """Les `nombre` polices les plus proches des lettres du masque (0..1 ou 0..255). progres(fait, total) peut
    renvoyer False pour arrêter. google : mémoire des polices Google (par défaut celle de l'option, vide si
    l'option est désactivée) ; les meilleures d'entre elles ont toujours leur place dans la liste (à télécharger).
    infos (dict) reçoit : "texte" (le texte vraiment comparé : en majuscules si l'image semble l'être),
    "lettre_par_lettre" (bool)."""
    texte = texte.strip()
    m = masque.astype(np.float32)
    if m.max() > 1:
        m /= 255
    cible = _recadrer(m)
    if cible is None or not texte:
        return []
    infos = {} if infos is None else infos
    tapees = [len(l) for l in sans_espaces(texte)]
    lettres_cible = lettres_image(cible, tapees)

    def complet(l):
        return [len(x) for x in l] == tapees and sum(tapees) > 0
    droit = _recadrer(redresser(cible))                    # texte tourné : remis à l'horizontale
    if droit is not None and droit.shape != cible.shape:
        essai = lettres_image(droit, tapees)
        if complet(essai) or not complet(lettres_cible):
            cible, lettres_cible = droit, essai
    par_lettre = complet(lettres_cible)
    infos["lettre_par_lettre"] = par_lettre
    variantes = [texte] + ([texte.upper()] if texte.upper() != texte else [])
    cibles = [lettres_cible]
    penche = False
    if par_lettre:
        pente = pente_lettres(lettres_cible)
        redressees = _redresser_lettres(lettres_cible, pente) if pente else None
        if redressees is not None:
            penche = True
            cibles.append(redressees)

    def note_lettres(e, h: int) -> float:
        notes = [_comparer(a, b, h) for la, lb in zip(lettres_cible, e) for a, b in zip(la, lb)]
        return float(_moyenne_sure(np.array([notes]))[0]) if notes else 0.0

    def note_police(t: str, f: QFont, h: int):
        """(note, empreinte du rendu) : deux styles au même rendu (style absent de la police) ont la même."""
        if par_lettre:
            e = glyphes_police(t, f)
            if e is None:
                return None
            return note_lettres(e, h), tuple((g.shape, round(float(g.sum()), 1)) for l in e for g in l)
        e = masque_texte(t, f)
        return None if e is None else (_comparer(cible, e, h), (e.shape, float(e.sum())))

    def note_fichier(t: str, fichier: str, h: int) -> float | None:
        if par_lettre:
            e = glyphes_fichier(t, fichier, h * 2)
            return None if e is None else note_lettres(e, h)
        e = masque_fichier(t, fichier, h * 2)
        return None if e is None else _comparer(cible, e, h)

    liste = familles() if liste is None else liste
    # polices gratuites de Google Fonts (option) : celles qui ne sont pas déjà installées
    from . import polices_google
    google = polices_google.memoire() if google is None else google
    installees = set(liste) | set(familles())
    gras = {k: v for k, v in polices_google.memoire_gras().items() if k[0] in google} if google else {}
    mem = memoire()
    manquent = [f for f in liste if f not in mem]
    entrees = len(liste) + len(google) + len(gras)
    total = len(manquent) + entrees * len(variantes) + (PREMIERS + GARDER + 120) * 12
    fait = [0]

    def avance(n: int = 0):
        return progres(min(total, fait[0] + n), total) if progres is not None else None
    for k, fam in enumerate(manquent):                  # première fois : la police est mise en mémoire
        mettre_en_memoire(fam)
        if k % 10 == 0 and avance(k) is False:
            enregistrer_memoire()
            return []
    if manquent:
        enregistrer_memoire()
        mem = memoire()
    fait[0] += len(manquent)
    # passe 1 : toutes les polices, style normal, petite taille (le texte tapé, et aussi en majuscules)
    # (les polices Google : aussi leurs styles gras) ; police installée et police Google de même nom : à part
    toutes = [(("", f, 0), mem[f]) for f in liste] + [(("g", f, 0), v) for f, v in google.items()] \
        + [(("g", f, p), v) for (f, p), v in gras.items()]
    if len(_cadres) > 400_000:
        _cadres.clear()
    tris, encres, calcules = {}, {}, {}
    paires = paires_epaisseurs(toutes)
    for t in variantes:
        if par_lettre:
            r = _tri_lettres(cibles, t, toutes, HAUT_TRI, avance, paires)
            if r is None:
                return []
            notes = r[0]
            encres[t] = {f: float(e) for (f, _v), e in zip(toutes, r[1])}
            if r[2] is not None:                        # épaisseurs calculées entre deux styles connus
                calcules[t] = [(float(n), ("g", toutes[a][0][1], _poids_entre(toutes[a][0][2], toutes[b][0][2], float(x))))
                               for n, x, (a, b, _m, _M) in zip(*r[2], paires) if n >= 0]
        else:
            notes, encres[t] = [], {}
            for k, (f, v) in enumerate(toutes):
                if k % 20 == 0 and avance(k) is False:
                    return []
                e = assembler(t, f, {f: v[:4]})
                notes.append(-1.0 if e is None else _comparer(cible, e, HAUT_TRI, epaisseur=False))
                if e is not None:
                    a = cible.mean() * cible.shape[1] / cible.shape[0]
                    encres[t][f] = float(a / max(1e-3, e.mean() * e.shape[1] / e.shape[0]))
        tris[t] = sorted(((float(n), f) for n, (f, _v) in zip(notes, toutes) if n >= 0), key=lambda x: -x[0])
        fait[0] += entrees

    def niveau(t: str) -> float:                        # note moyenne des 20 meilleures polices
        return float(np.mean([n for n, _f in tris[t][:20]])) if tris[t] else 0.0
    # en majuscules seulement si les lettres de l'image le sont nettement plus que le texte tapé
    texte = max(variantes, key=lambda t: niveau(t) * (1.0 if t == variantes[0] else 0.95))
    infos["texte"] = texte
    tri = sorted(tris[texte] + calcules.get(texte, []), key=lambda x: -x[0])
    infos["tri"] = list(dict.fromkeys(f[1] for _n, f in tri))
    # passe 2 : les meilleures installées, avec gras, italique, gras italique
    notes, lentes = [], []
    for n_tri, fam in [(n, f[1]) for n, f in tri if not f[0]][:PREMIERS]:
        if lente(fam):
            # très lente à écrire : on garde sa note du tri (un peu baissée : elle ignore l'épaisseur des traits)
            lentes.append((n_tri * 0.97, Resultat(fam, False, False, 0)))
            continue
        vus = set()
        for poids, ital in STYLES:
            f = QFont(fam)
            f.setPixelSize(HAUT_RAPIDE * 2)
            f.setWeight(poids)
            f.setItalic(ital)
            r = note_police(texte, f, HAUT_RAPIDE)
            if r is None or r[1] in vus:
                continue
            vus.add(r[1])
            notes.append((r[0], fam, poids == QFont.Bold, ital))
        fait[0] += 12
        if avance() is False:
            return []
    notes.sort(reverse=True)
    fins = []
    for _n, fam, gras, ital in notes[:GARDER]:
        r = Resultat(fam, gras, ital, 0)
        x = note_police(texte, r.police(HAUT_FIN * 2), HAUT_FIN)
        if x is not None:
            fins.append((x[0], r))
        fait[0] += 12
        if avance() is False:
            return []
    fins += lentes
    # passe 2 des polices Google : leurs vrais styles (du plus fin au plus gras, italiques)
    departs = {}                                        # famille -> son style gras, quand c'est lui le plus proche
    noms = []
    for _n, (g, fam, poids) in tri:
        if g and fam not in noms:
            noms.append(fam)
            if poids:
                departs[fam] = poids
            if len(noms) >= PREMIERS_GOOGLE:
                break
    if noms:
        def pas():
            fait[0] += 12
            return avance()
        g = _noter_google(noms, google, {f[1]: e for f, e in encres[texte].items() if f[0] and not f[2]}, departs, penche, lambda c: note_fichier(texte, c, HAUT_RAPIDE), pas)
        if g is None:
            return []
        g.sort(key=lambda t: -t[0])
        for _n, r in g[:20]:
            x = note_fichier(texte, r.fichier, HAUT_FIN)
            if x is not None:
                # à ressemblance presque égale, une police déjà installée passe avant une police à installer
                fins.append((x * 0.99, r))
    fins.sort(key=lambda t: -t[0])
    # déjà installée : la version à télécharger n'est proposée que si elle est nettement plus proche (style qui manque)
    ici = {}
    for n, r in fins:
        if not r.google:
            ici[r.famille] = max(n, ici.get(r.famille, 0))
    fins = [(n, r) for n, r in fins if not r.google or r.famille not in installees
            or n > 0.02 + max([v for f, v in ici.items() if f == r.famille or f.startswith(r.famille + " ")], default=0)]
    res, familles_vues = [], set()
    for n, r in fins:                    # une famille une fois (sa meilleure variante)
        if r.famille in familles_vues:
            continue
        familles_vues.add(r.famille)
        r.score = round(n * 100, 1)
        res.append(r)
    # les meilleures à télécharger ont toujours leur place, même après beaucoup de polices installées
    reserve = [r for r in res if r.google][:min(GOOGLE_MINI, nombre // 3)]
    retenues = res[:nombre]
    absentes = [r for r in reserve if r not in retenues]
    if absentes:
        gardees = [r for r in retenues if r in reserve or not r.google]
        retenues = gardees[:nombre - len(absentes)] + absentes
    return retenues


def completer_memoire() -> int:
    """Met en mémoire les polices qui n'y sont pas encore (enregistré toutes les 100). Renvoie leur nombre."""
    faites = 0
    for fam in familles():
        if fam in memoire():
            continue
        mettre_en_memoire(fam)
        faites += 1
        if faites % 100 == 0:
            enregistrer_memoire()
    if faites:
        enregistrer_memoire()
    return faites


def lancer_en_fond() -> None:
    """Complète la mémoire dans un processus à part, en priorité basse et sans fenêtre (le calcul garde Python
    occupé : dans Pixane même, la fenêtre se figerait). Rien ne se passe si c'est déjà fait."""
    import subprocess
    import sys
    racine = Path(__file__).resolve().parents[1]
    exe = Path(sys.executable)
    if exe.name.lower() == "python.exe" and (exe.parent / "pythonw.exe").is_file():
        exe = exe.parent / "pythonw.exe"
    drapeaux = 0
    if os.name == "nt":
        drapeaux = subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW
    try:
        subprocess.Popen([str(exe), "-m", "pixane.polices_semblables", "--memoire"], cwd=str(racine),
                         creationflags=drapeaux, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=True)
    except OSError:
        pass


if __name__ == "__main__":                       # mesure rapide : python -m pixane.polices_semblables
    import sys
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication(sys.argv)
    if "--memoire" in sys.argv:                  # processus d'arrière-plan lancé par Pixane
        verrou = fichier_memoire().with_suffix(".verrou")
        try:
            verrou.parent.mkdir(parents=True, exist_ok=True)
            if verrou.exists() and time.time() - verrou.stat().st_mtime < 1800:
                sys.exit(0)                      # un autre est déjà en route
            verrou.write_text(str(os.getpid()))
            completer_memoire()
        finally:
            verrou.unlink(missing_ok=True)
        sys.exit(0)
    for fam, gras in (("Impact", False), ("Times New Roman", True), ("Comic Sans MS", False), ("Consolas", False)):
        f = QFont(fam)
        f.setPixelSize(90)
        f.setBold(gras)
        cible = masque_texte("DISCO Night", f)
        t = time.time()
        r = chercher(cible, "DISCO Night", 5)
        print(f"{fam}{' gras' if gras else ''} : {time.time() - t:.1f} s ->",
              ", ".join(f"{x.famille}{' G' if x.gras else ''}{' I' if x.italique else ''} {x.score}" for x in r))
