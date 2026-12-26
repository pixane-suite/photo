"""Texte posé sur une image : repérage des mots (PP-OCRv4), lettres exactes (Sélection de texte), finition après
Effacer (Qwen-Image-Edit repeint les traces, couleur du fond). Calculs sans moteur.
- Récupérer le fond sans sélection (fond_choix.py) : chaque mot trouvé est un élément à cocher ;
- Effacer sur du texte (fenetre._traces_texte) : finir_texte ; mot par mot, si Qwen a redessiné les lettres,
  l'Effacer seul est gardé.
L'ancien « tout ce qui gêne » décidé par l'IA (Qwen sur toute l'image, zones confirmées par SAM) a été remplacé le
08/12/2026 par le choix de l'utilisateur : dans un paysage, le programme ne peut pas savoir quoi enlever."""
from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from . import fond

# Repérage du texte : PP-OCRv4 (détection seule, Apache-2.0, 4,7 Mo), le même fichier que Pixane Video
MODELE_TEXTE = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Pixane" / "modeles" / "pp-ocrv4-det.onnx"
URL_TEXTE = "https://huggingface.co/SWHL/RapidOCR/resolve/main/PP-OCRv4/ch_PP-OCRv4_det_infer.onnx"
SHA_TEXTE = "d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9"
TAILLE_TEXTE = 4745517

_reseau: dict = {}


# ---------------------------------------------------------------------------------------------- texte
def modele_texte_present() -> bool:
    return MODELE_TEXTE.is_file() and MODELE_TEXTE.stat().st_size == TAILLE_TEXTE


def telecharger_modele_texte() -> None:
    """Télécharge PP-OCRv4 (4,7 Mo) dans %LOCALAPPDATA%\\Pixane\\modeles, empreinte vérifiée. OSError si échec."""
    MODELE_TEXTE.parent.mkdir(parents=True, exist_ok=True)
    part = MODELE_TEXTE.with_suffix(".part")
    req = urllib.request.Request(URL_TEXTE, headers={"User-Agent": "Pixane"})
    with urllib.request.urlopen(req, timeout=60) as r:
        donnees = r.read()
    if hashlib.sha256(donnees).hexdigest() != SHA_TEXTE:
        raise OSError("empreinte du modèle de repérage du texte incorrecte")
    part.write_bytes(donnees)
    os.replace(part, MODELE_TEXTE)


def _carte(rgb: np.ndarray, cote: int) -> np.ndarray:
    """Probabilité « texte » de chaque pixel (PP-OCRv4 par OpenCV, sans carte graphique)."""
    if "net" not in _reseau:
        _reseau["net"] = cv2.dnn.readNetFromONNX(str(MODELE_TEXTE))
    h, w = rgb.shape[:2]
    f = cote / max(h, w)
    tw, th = max(32, int(round(w * f / 32)) * 32), max(32, int(round(h * f / 32)) * 32)
    x = cv2.resize(rgb, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    _reseau["net"].setInput(np.ascontiguousarray(x.transpose(2, 0, 1)[None]))
    return cv2.resize(_reseau["net"].forward()[0, 0], (w, h))


def mots(rgb: np.ndarray) -> list[np.ndarray]:
    """Lignes / mots de texte (masques bool), cherchés à deux tailles (petits et très grands textes)."""
    m = np.zeros(rgb.shape[:2], np.uint8)
    for cote in (640, 1024, 1536):          # 1024 : lettres très espacées (« g o n n a » de C+C, 11/12/2026)
        m |= (_carte(rgb, cote) > 0.3).astype(np.uint8)
    out = []
    nb, lab, st, _ = cv2.connectedComponentsWithStats(m)
    for i in range(1, nb):
        aire = st[i, cv2.CC_STAT_AREA]
        if aire < 30:
            continue
        c = (lab == i).astype(np.uint8)
        per = cv2.arcLength(cv2.findContours(c, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0], True)
        r = int(max(2, aire * 1.5 / max(per, 1)) * 1.2)            # noyau élargi comme le fait PP-OCR (« unclip »)
        out.append(cv2.dilate(c, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0)
    return out


def lettres(rgb: np.ndarray, liste: list[np.ndarray], proteger: np.ndarray | None = None) -> np.ndarray:
    """Les lettres exactes (bool, avec leur halo) : la Sélection de texte dans le cadre de chaque mot, gardée dans le
    mot seulement (pas un vêtement de même couleur à côté) ; les trous fermés sont remplis (lettres sombres dont seul
    le halo clair a été pris) ; bord proportionnel à la taille du texte (halo des grands titres). proteger : le sujet
    (grande personne), jamais pris."""
    from .selection_texte import Analyse
    H, W = rgb.shape[:2]
    out = np.zeros((H, W), bool)
    for m in liste:
        x, y, w, h = cv2.boundingRect(m.astype(np.uint8))
        trouve = None
        for fx, fy in ((0.08, 0.15), (0.03, 0.08)):     # deux marges : la Sélection de texte peut se tromper de fond
            mx, my = int(w * fx) + 6, int(h * fy) + 4
            x0, y0, x1, y1 = max(0, x - mx), max(0, y - my), min(W, x + w + mx), min(H, y + h + my)
            a = Analyse(np.ascontiguousarray(rgb[y0:y1, x0:x1])).calculer().astype(np.float32)
            a /= 255.0 if a.max() > 1 else 1.0
            if (a > 0.15).mean() >= 0.04:
                trouve = a
                break
        if trouve is None:
            if _fond_uni(rgb[y0:y1, x0:x1], m[y0:y1, x0:x1]):
                out |= m                                 # lettres pas séparées d'un bandeau uni : tout le cadre
                continue
            # sur un objet (clés et logo d'une guitare sous un titre, 11/12/2026) : seulement ce qui a été trouvé,
            # jamais tout le cadre
            trouve = a
        b = (trouve > 0.15).astype(np.uint8)
        b |= _couleurs_voisines(rgb[y0:y1, x0:x1], b, w * h)
        # le contour clair d'une grande lettre sombre a souvent de petites coupures : refermées avant de chercher
        # les trous (sinon l'intérieur « fuit » vers le fond et reste : « BEAT » de Culture Beat, 07/12/2026 ; 2 % de la
        # hauteur, et des trous jusqu'à 30 % du mot : deux lettres qui se touchent forment un seul trou)
        c = max(1, int(0.02 * h))
        ferme = cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * c + 1,) * 2))
        b = ferme if c > 1 else b
        nb, lab, st, _ = cv2.connectedComponentsWithStats(1 - b, connectivity=4)
        for i in range(1, nb):                           # trou fermé, pas trop grand : l'intérieur d'une lettre
            l, t, ww, hh, aire = st[i]
            if l > 0 and t > 0 and l + ww < b.shape[1] and t + hh < b.shape[0] and aire < 0.3 * w * h:
                b[lab == i] = 1
        # gardé près du mot seulement (les arabesques d'une écriture débordent un peu ; un vêtement de la même
        # couleur, plus loin, n'est pas pris)
        e = max(8, int(0.12 * h))
        pres = cv2.dilate(m[y0:y1, x0:x1].astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1,) * 2))
        b &= pres
        r = max(4, int(0.03 * min(h, 400)))
        b = cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2))
        out[y0:y1, x0:x1] |= b > 0
    if proteger is not None and proteger.shape == out.shape:
        out &= ~proteger
    return out


def lettres_unies(rgb: np.ndarray, liste: list[np.ndarray], cadre: np.ndarray | None = None):
    """Lettres d'un titre tout blanc ou tout noir, même sur un tissu presque de la même teinte (« Abracadabra » : blanc pur
    sur une dentelle blanche, 26/12/2026 : la recherche ordinaire oubliait la moitié des lettres). Les morceaux du blanc
    (ou du noir) le plus pur qui ont tous la hauteur d'une lettre ; les lettres oubliées par le lecteur de texte sont prises
    si elles ont cette hauteur et touchent presque le titre. -> (masque bool, mots remplacés) ou None si ce n'est pas net."""
    H, W = rgb.shape[:2]
    tout = np.zeros((H, W), bool)
    for m in liste:
        tout |= m
    if not tout.any():
        return None
    meilleur = None
    for clair in (True, False):
        plan = rgb.min(axis=2) if clair else 255 - rgb.max(axis=2)
        for seuil in (225, 235, 243):
            nb, lab, st, _ = cv2.connectedComponentsWithStats((plan >= seuil).astype(np.uint8))
            if nb < 4:
                continue
            dedans = np.bincount(lab[tout], minlength=nb)
            hauts, larges, aires = st[:, 3], st[:, 2], st[:, 4]
            forme = (hauts >= 8) & (aires >= 0.12 * hauts * larges) & (larges <= 4 * hauts)
            # une lettre reste là quand on exige une teinte plus pure ; une broderie bien éclairée disparaît
            forme &= np.bincount(lab[plan >= min(253, seuil + 8)], minlength=nb) > 0.5 * aires
            forme[0] = False
            du_mot = forme & (dedans > 0.6 * aires)
            if du_mot.sum() < 3:
                continue
            haut = float(np.median(hauts[du_mot]))
            lettre = forme & (np.abs(hauts - haut) <= 0.25 * haut)
            prises = lettre & du_mot
            if prises.sum() < 3:
                continue
            for _ in range(4):                               # de proche en proche : la suite d'un titre en croix
                m = np.isin(lab, np.nonzero(prises)[0])
                e = int(haut)
                pres = cv2.dilate(m.astype(np.uint8), np.ones((2 * e + 1,) * 2, np.uint8)) > 0
                touche = np.bincount(lab[pres], minlength=nb) > 0.3 * aires
                plus = prises | (lettre & touche)
                if (plus == prises).all():
                    break
                prises = plus
            # autour du titre, presque rien d'autre de cette teinte : sinon c'est le décor qui est blanc
            autres = touche & ~prises & (aires >= 0.02 * haut * haut)
            autres[0] = False
            parasites = aires[autres].sum() / max(1, aires[prises].sum())
            if prises.sum() < 5:                             # trois chiffres d'un cadran de radio ne font pas un titre
                continue
            m = np.isin(lab, np.nonzero(prises)[0])
            if cadre is not None:
                m &= cadre
            note = int(prises.sum()) - 12 * parasites
            if parasites <= 0.25 and (meilleur is None or note > meilleur[0]):
                meilleur = (note, m, haut)
    if meilleur is None:
        return None
    _note, m, haut = meilleur
    remplaces = []
    for k, mot in enumerate(liste):                          # un mot bien couvert n'a plus besoin de la recherche ordinaire
        x, _y, w, _h = cv2.boundingRect(mot.astype(np.uint8))
        colonnes = (m & cv2.dilate(mot.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).any(axis=0)
        if colonnes[x:x + w].mean() > 0.2:
            remplaces.append(k)
    if not remplaces:
        return None
    r = max(1, round(0.03 * haut))                           # bord adouci des lettres
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0, remplaces


def lettres_fines(rgb: np.ndarray, large: np.ndarray, mot: np.ndarray) -> np.ndarray | None:
    """Les traits d'un mot d'une seule couleur, sans le fond entre les lettres (lettres() le prend sur un tissu ou une
    pierre : la moitié du fond était refaite, 26/12/2026). large : lettres() ; mot : son cadre. La couleur de l'encre est
    celle qui est fréquente dans les lettres et presque absente autour ; le bord s'élargit tant que la teinte n'est pas
    celle du fond (contour, ombre). None si ce n'est pas net : le masque large sert alors."""
    H, W = mot.shape
    x, y, w, h = cv2.boundingRect(mot.astype(np.uint8))
    e = max(12, int(0.6 * min(w, h)))
    c = (slice(max(0, y - e), min(H, y + h + e)), slice(max(0, x - e), min(W, x + w + e)))
    lab = cv2.cvtColor(np.ascontiguousarray(rgb[c]), cv2.COLOR_RGB2LAB).astype(np.float32)
    dans, cadre = large[c] & (cv2.dilate(mot[c].astype(np.uint8), np.ones((9, 9), np.uint8)) > 0), mot[c]
    autour = ~large[c]
    if dans.sum() < 60 or autour.sum() < 200:
        return None
    # couleurs du mot presque absentes autour
    cases = (lab / 12).astype(np.int32)
    n = cases[..., 0] * 1024 + cases[..., 1] * 32 + cases[..., 2]
    hd = np.bincount(n[dans], minlength=32768) / dans.sum()
    ha = np.bincount(n[autour], minlength=32768) / autour.sum()
    rares = dans & (hd[n] > 6 * ha[n])
    if rares.sum() < 40:
        return None
    pts = lab[rares]
    pts = pts[:: max(1, len(pts) // 4000)]
    _t, etiq, centres = cv2.kmeans(pts, min(3, len(pts)), None, (3, 20, 0.5), 2, cv2.KMEANS_PP_CENTERS)
    encre = centres[np.bincount(etiq.ravel(), minlength=len(centres)).argmax()]
    ecart = np.sqrt(((lab - encre) ** 2).sum(axis=2))
    fond = np.percentile(ecart[autour], 2)                # la couleur du fond la plus proche de l'encre
    if fond < 24:
        return None
    trait = dans & (ecart < 0.5 * fond)
    # une grande lettre dépasse souvent du cadre du mot (haut du N, du h) : la suite du même trait, à la même encre
    # (et les morceaux isolés tout près : point d'un i, dernière lettre)
    nb, lb, st, _ce = cv2.connectedComponentsWithStats((ecart < 0.4 * fond).astype(np.uint8), connectivity=8)
    touche = np.bincount(lb[trait], minlength=nb) > 0
    touche[0] = False
    pres = cv2.dilate(cadre.astype(np.uint8), np.ones((2 * max(4, int(0.45 * min(w, h))) + 1,) * 2, np.uint8)) > 0
    haut = min(w, h)
    k = np.ones((2 * int(0.45 * haut) + 1, 2 * int(1.2 * haut) + 1), np.uint8)
    voisin = cv2.dilate(cadre.astype(np.uint8), k if w >= h else k.T) > 0
    seuls = (np.bincount(lb[voisin], minlength=nb) > 0.95 * st[:, 4]) & (st[:, 4] >= 0.008 * haut * haut) & ~touche
    seuls &= np.maximum(st[:, 2], st[:, 3]) <= 1.6 * haut
    seuls[0] = False
    base = trait.sum()
    for plus in (np.isin(lb, np.nonzero(touche)[0]) & pres & ~trait, np.isin(lb, np.nonzero(seuls)[0])):
        if plus.sum() < 0.35 * base:                      # plus : un objet de la même couleur à côté du mot
            trait |= plus
    part = trait.sum() / max(1, cadre.sum())
    colonnes = trait.any(axis=0) if w >= h else trait.any(axis=1)
    if not 0.04 < part < 0.75 or colonnes.sum() < 0.6 * max(w, h):
        return None
    # le bord adouci, puis un contour ou une ombre éventuels : jusqu'à retrouver la teinte du fond
    moyen, bruit = lab[autour].mean(axis=0), lab[autour].std(axis=0).mean()
    dist = cv2.distanceTransform((~trait).astype(np.uint8), cv2.DIST_L2, 5)
    maxi = max(4, int(0.2 * min(w, h)))
    etranger = (hd[n] > 6 * ha[n]) & (ha[n] < 0.004)       # teintes du mot jamais vues autour : contour, bord adouci
    r = 2
    while r < maxi:
        bande = (dist > r) & (dist <= r + 1.5)
        if bande.sum() < 20 or (etranger[bande].mean() < 0.25 and
                                np.sqrt(((lab[bande].mean(axis=0) - moyen) ** 2).sum()) < max(5.0, 0.35 * bruit)):
            break
        r += 1
    if r >= maxi:                                        # la teinte du fond n'est jamais retrouvée : lueur, fond inégal
        return None
    fines = dist <= r + 0.5
    if (dans & etranger & ~fines).sum() > 0.08 * fines.sum():     # une autre couleur du titre serait oubliée
        return None
    out = np.zeros((H, W), bool)
    out[c] = fines
    return out


def _contour_oublie(rgb: np.ndarray, m: np.ndarray, mot: np.ndarray) -> bool:
    """Juste autour des lettres blanches (ou noires) prises, un contour d'un autre ton que le fond ?"""
    x, y, w, h = cv2.boundingRect(mot.astype(np.uint8))
    e = max(10, int(0.4 * min(w, h)))
    c = (slice(max(0, y - e), y + h + e), slice(max(0, x - e), x + w + e))
    gris = cv2.cvtColor(np.ascontiguousarray(rgb[c]), cv2.COLOR_RGB2GRAY).astype(np.float32)
    d = cv2.distanceTransform((~m[c]).astype(np.uint8), cv2.DIST_L2, 5)
    pres, loin = (d > 0) & (d <= 2), d > e / 2
    return pres.sum() > 30 and loin.sum() > 30 and abs(float(gris[pres].mean() - gris[loin].mean())) > 40


def lettres_choisies(rgb: np.ndarray, cadre: np.ndarray) -> np.ndarray | None:
    """Les lettres des mots dont le cadre (bool) contient l'essentiel ; elles ne sortent pas du cadre. None : pas de texte."""
    liste = [b for b in mots(rgb) if (b & cadre).sum() > 0.5 * b.sum()]
    if not liste:
        return None
    unies = lettres_unies(rgb, liste, cadre)
    reste = liste if unies is None else [b for k, b in enumerate(liste) if k not in unies[1]]
    m = np.zeros(cadre.shape, bool)
    for b in liste:
        large = lettres(rgb, [b])
        fines = lettres_fines(rgb, large, b)
        if fines is not None:                            # titre blanc : lettres_unies ne prend pas son contour noir
            m |= fines
        elif any(b is k for k in reste) or _contour_oublie(rgb, unies[0], b):
            m |= large
    return (m if unies is None else m | unies[0]) & cadre


def _fond_uni(boite: np.ndarray, m: np.ndarray) -> bool:
    """Tout le cadre du mot peut-il être pris ? Oui sur un bandeau uni, ou sur un fond doux (texte noyé dans la fumée :
    « Fumette ») ; non sur un objet net (clés et logo d'une guitare sous un titre : contours marqués, 11/12/2026)."""
    m = m.astype(bool)
    tour = ~m
    if tour.sum() < 20 or not m.any():
        return True
    boite = np.ascontiguousarray(boite)
    lab = cv2.cvtColor(boite, cv2.COLOR_RGB2LAB).reshape(-1, 3)[tour.ravel()].astype(np.float32)
    if float(lab.std(axis=0).mean()) < UNI:
        return True
    gris = cv2.cvtColor(boite, cv2.COLOR_RGB2GRAY).astype(np.float32)
    return float(np.abs(cv2.Laplacian(gris, cv2.CV_32F))[m].mean()) < NET


UNI = 12.0            # écart de couleur (Lab) en dessous duquel le tour d'un mot est un aplat
NET = 35.0            # contours moyens au-dessus desquels le cadre couvre un objet net (pas un fond doux)



def _couleurs_voisines(boite: np.ndarray, b: np.ndarray, aire_mot: int, k: int = 5) -> np.ndarray:
    """Le reste des lettres, d'une autre couleur que ce que la Sélection de texte a pris : lettres noires à ombre
    blanche sur fond rouge (« CULTURE CLUB ») dont seule l'ombre est prise ; un « C » est ouvert, son noir n'est pas
    un trou à remplir. Couleurs de la boîte regroupées (k-moyennes en Lab) ; un morceau d'une couleur peu présente au
    bord de la boîte (pas le fond), qui touche les lettres trouvées sans toucher le bord (pas un bout du décor
    au-dessus ou au-dessous du mot) est ajouté. Une couleur du fond (le
    noir d'un mur, sous des lettres noires) n'est jamais prise : le remplissage des trous s'en charge."""
    h, w = b.shape
    if h < 8 or w < 8 or not b.any():
        return np.zeros_like(b)
    f = min(1.0, (60000 / (h * w)) ** 0.5)
    petit = cv2.resize(boite, (max(4, int(w * f)), max(4, int(h * f))), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(petit, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    _, etiq, _ = cv2.kmeans(lab, k, None, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 2,
                            cv2.KMEANS_PP_CENTERS)
    etiq = cv2.resize(etiq.reshape(petit.shape[:2]).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
    bord = np.concatenate([etiq[:3].ravel(), etiq[-3:].ravel(), etiq[:, :3].ravel(), etiq[:, -3:].ravel()])
    touche = cv2.dilate(b, np.ones((7, 7), np.uint8)) > 0
    out = np.zeros_like(b)
    for c in range(k):
        if (bord == c).mean() > 0.3:                     # couleur du fond
            continue
        nb, lab_c, st, _ = cv2.connectedComponentsWithStats((etiq == c).astype(np.uint8), connectivity=8)
        for i in range(1, nb):
            l, t, ww, hh, aire = st[i]
            if aire < 0.3 * aire_mot and l > 0 and t > 0 and l + ww < w and t + hh < h:   # pas un bout du décor
                zone = lab_c == i
                if (zone & touche).any():
                    out[zone] = 1
    return out


def _contours(rgb: np.ndarray) -> np.ndarray:
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
    return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))


def finir_texte(rgb: np.ndarray, eff: np.ndarray, res: np.ndarray, m: np.ndarray,
                liste: list[np.ndarray]) -> np.ndarray:
    """Traces repeintes par Qwen (res) recollées sur les lettres ; mot par mot, si Qwen a redessiné les lettres
    (ses contours ressemblent à ceux d'origine), l'Effacer seul (eff) est gardé pour ce mot."""
    H, W = rgb.shape[:2]
    if res.shape[:2] != (H, W):
        res = cv2.resize(res, (W, H), interpolation=cv2.INTER_LANCZOS4)
    zone = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    out = fond.recoller(rgb, res, zone, (0, 0, W, H), fondu=6, avec_ombres=False)
    co, cr, ce = _contours(rgb), _contours(out), _contours(eff)
    a = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2)

    def ressemble(c: np.ndarray, lm: np.ndarray) -> float:
        """Combien il reste des lettres : contours placés comme les leurs (corrélation), et aussi nets."""
        r = np.corrcoef(co[lm], c[lm])[0, 1]
        return 0.0 if not np.isfinite(r) or r <= 0 else float(r * c[lm].mean() / (co[lm].mean() + 1e-3))

    for b in liste:
        b = cv2.dilate(b.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
        lm = b & m
        if lm.sum() < 50:
            continue
        # Qwen a redessiné les lettres : l'Effacer seul est gardé pour ce mot ; mais un simple fantôme pâle (que
        # l'Effacer seul a aussi, souvent plus marqué) ne compte pas : la version où il reste le moins de lettres
        rq = ressemble(cr, lm)
        if rq > 0.1 and rq > ressemble(ce, lm):
            w = (a * b)[..., None]
            out = (out * (1 - w) + eff * w).astype(np.uint8)
    return couleur_du_fond(rgb, out, m)


def couleur_du_fond(org: np.ndarray, img: np.ndarray, m: np.ndarray, r: int = 10, s: float = 12.0) -> np.ndarray:
    """Fantôme coloré des lettres (Flux et Qwen gardent une légère teinte du texte : rose pâle d'un titre rouge sur
    un fond blanc) : la couleur (a*, b*, pas la lumière) des lettres refaites (m) est ramenée à celle du fond
    d'origine voisin, pris à r pixels des lettres (hors de leur bord adouci). Seulement dans m (au-delà, c'est le
    fond d'origine : corrigé, il prenait un liseré bleuté) et seulement les petits écarts (une vraie couleur voisine,
    un cadre jaune, n'est pas étalée)."""
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
    z = cv2.erode(m.astype(np.uint8), k(2)).astype(np.float32)
    hors = 1 - cv2.dilate(m.astype(np.uint8), k(r)).astype(np.float32)
    if not z.any() or not hors.any():
        return img
    lo = cv2.cvtColor(org, cv2.COLOR_RGB2LAB).astype(np.float32)
    li = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
    poids = cv2.GaussianBlur(z, (0, 0), 1.5) * (m > 0)       # nul au bord de m : pas de marche de couleur
    for c in (1, 2):
        cible = cv2.GaussianBlur(lo[..., c] * hors, (0, 0), s) / (cv2.GaussianBlur(hors, (0, 0), s) + 1e-4)
        d = cible - cv2.GaussianBlur(li[..., c], (0, 0), 2)
        li[..., c] += d * poids * np.clip(1.5 - np.abs(d) / 10, 0, 1)
    out = img.copy()
    ici = poids > 0.01                        # ailleurs, rien ne bouge (pas même l'arrondi de la conversion Lab)
    out[ici] = cv2.cvtColor(np.clip(li + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)[ici]
    return out
