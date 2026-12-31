"""IA pour la photo : sélectionner / remplacer le ciel (SAM 3.1 + Flux Fill), coloriser et changer la lumière
(Flux Kontext), flou selon la profondeur (Depth Anything 3 : carte de profondeur, puis flou calculé par Pixane).

Mélangé à la fenêtre (Fenetre) : utilise moteur, doc, historique, _tache, _lancer, Attente…
"""
from __future__ import annotations

import threading

import numpy as np
from PIL import Image, ImageFilter
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QLabel, QMessageBox, QVBoxLayout

from . import choix_exemple, recettes
from .document import FORMAT_IMAGE, tableau
from .langue import tr
from .moteur import ErreurMoteur

TEXTE_RESTE = 0.02      # texte presque partout : part de l'image encore en texte lisible au-delà de laquelle un autre tirage est fait
GRAND_FAUX_MOT = 0.0015  # texte presque partout : faux mot plus grand (part de l'image) laissé tel quel, pas refait par LaMa
GRAND_RESTE = 0.015   # part du morceau refait au-delà de laquelle LaMa laisse une tache floue
RESTE = 30.0      # écart (0..255) sous lequel un petit objet coché est resté tel quel après Qwen (11/12/2026)


def cv2_resize(a: np.ndarray, taille: tuple[int, int], proche: bool = False) -> np.ndarray:
    """Redimensionne (largeur, hauteur) : réduction douce, agrandissement net, ou au plus proche (masques)."""
    import cv2
    if (a.shape[1], a.shape[0]) == tuple(taille):
        return a
    inter = cv2.INTER_NEAREST if proche else (cv2.INTER_AREA if taille[0] < a.shape[1] else cv2.INTER_LANCZOS4)
    return cv2.resize(a, tuple(taille), interpolation=inter)


def noms_ciels() -> dict:
    return {"bleu": tr("Ciel bleu avec quelques nuages"), "nuages": tr("Grands nuages"),
            "coucher": tr("Coucher de soleil"), "orage": tr("Ciel d'orage"), "nuit": tr("Nuit étoilée"),
            "aube": tr("Aube (couleurs pastel)")}


def noms_lumieres() -> dict:
    return {"doree": tr("Lumière dorée de fin de journée"), "studio": tr("Lumière douce de studio"),
            "gauche": tr("Lumière venant de la gauche"),
            "droite": tr("Lumière venant de la droite"), "contre_jour": tr("Contre-jour"),
            "nuit": tr("Nuit, éclairée par des lampadaires"), "neon": tr("Néons colorés"),
            "nuageux": tr("Temps couvert, sans ombres")}


# ------------------------------------------------------------------ bord du ciel (calcul)
def _flou_boite(a: np.ndarray, r: int, passes: int = 3) -> np.ndarray:
    """Flou rapide (moyenne glissante, répétée : proche d'un flou gaussien) d'un tableau (h, w) ou (h, w, c)."""
    r = max(1, int(r))
    for _ in range(passes):
        for axe in (0, 1):
            n = a.shape[axe]
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == axe else (0, 0) for i in range(a.ndim)], mode="edge"),
                          axis=axe, dtype=np.float64)
            a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=axe)
                  - np.take(c, range(0, n), axis=axe)) / (2 * r + 1)).astype(np.float32)
    return a


def _petit(a: np.ndarray, pw: int, ph: int) -> np.ndarray:
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((pw, ph), Image.BILINEAR), np.float32)


def _grand(a: np.ndarray, w: int, h: int) -> np.ndarray:
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.BILINEAR), np.float32)


def couleur_ciel(rgb: np.ndarray, ciel: np.ndarray) -> np.ndarray:
    """Couleur du ciel autour de chaque point (moyenne du ciel sûr, prolongée sous les objets), (h, w, 3)."""
    h, w = ciel.shape
    k = min(1.0, 512 / max(h, w))
    pw, ph = max(1, round(w * k)), max(1, round(h * k))
    sur = (_flou_boite(_petit(ciel.astype(np.float32), pw, ph), 2, 1) > 0.99).astype(np.float32)
    if sur.sum() < 20:
        sur = _petit(ciel.astype(np.float32), pw, ph)
    f = np.dstack([_petit(rgb[..., i], pw, ph) for i in range(3)])
    r = max(3, round(max(pw, ph) * 0.06))
    den = np.maximum(_flou_boite(sur, r), 1e-4)[..., None]
    moy = _flou_boite(f * sur[..., None], r) / den
    return np.dstack([_grand(moy[..., i], w, h) for i in range(3)])


def ciel_sans_fantome(n: np.ndarray, ciel: np.ndarray) -> np.ndarray:
    """L'IA a redessiné le sujet un peu à côté : ses bords dépassent dans le nouveau ciel (fin double contour des
    cheveux, d'une épaule, 27/12/2026). Dans la bande de ciel qui touche le sujet, ce qui ne ressemble pas au ciel pris
    juste à côté est remplacé par lui. n : (h, w, 3) float32 ; ciel : booléens."""
    import cv2
    from . import lisse
    r = max(6, round(0.02 * max(ciel.shape)))
    # le bord de l'image n'est pas le bord du sujet : pas de bande le long de lui
    loin = cv2.distanceTransform(cv2.copyMakeBorder(ciel.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_REPLICATE),
                                 cv2.DIST_L2, 5)[1:-1, 1:-1]
    sur, bande = loin > r, loin <= r             # le bord adouci du masque aussi (sinon des dents)
    if not sur.any() or not bande.any():
        return n
    proche, poids = lisse._moyenne(n, sur, r)
    # tête près du haut de l'image : pas de ciel sûr tout près, il est pris plus loin
    large, poids2 = lisse._moyenne(n, sur, 4 * r)
    k = np.clip(poids / 0.02, 0, 1)[..., None]
    proche, poids = proche * k + large * (1 - k), np.maximum(poids, poids2)
    ecart = np.abs(cv2.GaussianBlur(n, (0, 0), 0.7) - proche).max(axis=2)
    a = (np.clip((ecart - 14) / 14, 0, 1) * bande * (poids > 0.002)).astype(np.float32)
    a = cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5), np.uint8)), (0, 0), 1.2)[..., None]
    return n * (1 - a) + proche * a


def composer_ciel(original: np.ndarray, nouveau: np.ndarray, sam: np.ndarray, fin: np.ndarray) -> np.ndarray:
    """Nouveau ciel recollé : là où l'IA a trouvé le ciel (sam, 0..1), les pixels du nouveau ciel ; dans le bord
    affiné (fin, 0..1 : entre les branches…), seulement un décalage des couleurs de l'ancien ciel vers le nouveau
    (comme « Décontaminer les couleurs ») : les branches gardent leur couleur. Tableaux (h, w, 3 ou 4)."""
    ciel = sam > 0.5
    o = original[..., :3].astype(np.float32)
    n = ciel_sans_fantome(nouveau[..., :3].astype(np.float32), ciel)
    decale = o + (couleur_ciel(n, ciel) - couleur_ciel(o, ciel)) * fin[..., None]
    res = n * sam[..., None] + decale * (1 - sam[..., None])
    out = original.copy()
    out[..., :3] = np.clip(np.round(res), 0, 255).astype(np.uint8)
    return out


def affiner_ciel(ciel: np.ndarray, rgb: np.ndarray) -> np.ndarray:
    """Bord du ciel affiné d'après les couleurs (comme « Améliorer le contour ») : près du ciel trouvé par l'IA, la
    part de ciel de chaque pixel (le ciel entre les branches d'un arbre nu, que SAM laisse avec l'arbre ; les pixels
    mi-branche mi-ciel comptent pour moitié). ciel : booléens (h, w) ; rgb : (h, w, 3). Renvoie 0..1."""
    h, w = ciel.shape
    if ciel.all() or not ciel.any():
        return ciel.astype(np.float32)
    k = min(1.0, 512 / max(h, w))                                   # couleurs du ciel calculées en petit
    pw, ph = max(1, round(w * k)), max(1, round(h * k))
    sur = (_flou_boite(_petit(ciel.astype(np.float32), pw, ph), 2, 1) > 0.99).astype(np.float32)
    if sur.sum() < 20:
        return ciel.astype(np.float32)
    f = np.dstack([_petit(rgb[..., i], pw, ph) for i in range(3)])
    r = max(3, round(max(pw, ph) * 0.06))
    den = _flou_boite(sur, r)
    moy = _flou_boite(f * sur[..., None], r) / np.maximum(den, 1e-4)[..., None]
    var = _flou_boite(f * f * sur[..., None], r) / np.maximum(den, 1e-4)[..., None] - moy * moy
    ecart = np.sqrt(np.maximum(var, 0).mean(axis=2))
    proche = _flou_boite(_petit(ciel.astype(np.float32), pw, ph), max(2, round(max(pw, ph) * 0.05)), 2)
    moy = np.dstack([_grand(moy[..., i], w, h) for i in range(3)])
    seuil = 22 + 2 * _grand(ecart, w, h)
    d = np.sqrt(((rgb.astype(np.float32) - moy) ** 2).sum(axis=2))   # écart à la couleur du ciel
    # démélange : distance de la couleur « objet » (branche, mur…) autour, mesurée sur ce qui n'est sûrement pas
    # du ciel ; un pixel à mi-chemin est à moitié ciel
    k2 = min(1.0, 1024 / max(h, w))
    qw, qh = max(1, round(w * k2)), max(1, round(h * k2))
    d2 = _petit(d, qw, qh)
    s2 = _petit(seuil, qw, qh)
    objet = (d2 > 2 * s2).astype(np.float32)
    r2 = max(2, round(max(qw, qh) * 0.02))
    loin = _flou_boite(d2 * objet, r2) / np.maximum(_flou_boite(objet, r2), 1e-4)
    loin = _grand(np.maximum(loin, 2 * s2), w, h)
    part = np.clip(1 - (d - 0.5 * seuil) / np.maximum(loin - 0.5 * seuil, 1), 0, 1)
    # seulement là où il y a des trous de ciel tout près (un arbre nu, pas un mur clair)
    trous = _flou_boite((d2 < s2).astype(np.float32), max(2, round(max(qw, qh) * 0.008)))
    part = part * np.clip(_grand(trous, w, h) * 3, 0, 1)
    zone = (_grand(proche, w, h) > 0.01) & (_grand(den, w, h) > 0.02)
    return np.where(ciel, 1.0, np.where(zone, part, 0.0)).astype(np.float32)


# ------------------------------------------------------------------ flou selon la profondeur (calcul)
def _a_la_taille(carte: np.ndarray, w: int, h: int) -> np.ndarray:
    if carte.shape == (h, w):
        return carte
    return np.asarray(Image.fromarray((carte * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR),
                      np.float32) / 255


def _appliquer_traits(quantite: np.ndarray, traits: list) -> np.ndarray:
    """Coups de pinceau de la fenêtre : ("net" | "flou", x, y, rayon) en pixels de l'image. « net » : pas de flou
    là ; « flou » : flou maximal là. Bord adouci."""
    from PIL import ImageDraw
    h, w = quantite.shape
    masques = {"net": Image.new("L", (w, h), 0), "flou": Image.new("L", (w, h), 0)}
    dessins = {k: ImageDraw.Draw(m) for k, m in masques.items()}
    rmin = None
    for genre, x, y, r in traits:
        if genre in dessins:
            dessins[genre].ellipse((x - r, y - r, x + r, y + r), fill=255)
            rmin = r if rmin is None else min(rmin, r)
    doux = max(1.0, (rmin or 4) / 4)
    # bord adouci, mais franc au milieu du coup de pinceau (exactement net ou exactement flou)
    net, flou = (np.clip(np.asarray(masques[k].filter(ImageFilter.GaussianBlur(doux)), np.float32) / 255 * 1.25, 0, 1)
                 for k in ("net", "flou"))
    return np.maximum(quantite * (1 - net), flou)


def lettres_nettes(rgb: np.ndarray, cadres_aplats: bool = True) -> np.ndarray | None:
    """Les lettres des textes posés sur l'image (0..1, bord compris), à garder telles quelles, ou None.
    cadres_aplats : un mot sur des aplats dont les lettres ne sont pas trouvées compte en entier (son cadre)."""
    try:
        import cv2
        from . import fond_auto
        if not fond_auto.modele_texte_present():
            return None
        rgb = np.ascontiguousarray(rgb[..., :3])
        liste = fond_auto.mots(rgb)
        if not liste:
            return None
        lt = fond_auto.lettres(rgb, liste)
        H, W = lt.shape
        gris = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
        lisse = np.abs(cv2.Laplacian(cv2.GaussianBlur(gris, (0, 0), 1.0), cv2.CV_32F)) < 6
        cadres = np.zeros((H, W), np.float32)
        for b in liste:
            # mot posé sur des aplats (bandeaux de couleur) dont les lettres n'ont pas été trouvées (texte bleu sur un
            # bandeau jaune) : tout son cadre reste net. Flouter un aplat ne change rien, sauf au bord des lettres
            x, y, l, h = cv2.boundingRect(b.astype(np.uint8))
            m = max(2, h // 5)
            x0, y0, x1, y1 = max(0, x - m), max(0, y - m), min(W, x + l + m), min(H, y + h + m)
            tour = np.ones((y1 - y0, x1 - x0), bool)
            tour[m:-m, m:-m] = False
            if cadres_aplats and (lt & b).sum() < 0.45 * b.sum() and lisse[y0:y1, x0:x1][tour].mean() > 0.4:   # lettres non trouvées
                cadres[y0:y1, x0:x1] = 1.0
        if (not lt.any() and not cadres.any()) or lt.mean() > 0.35 or cadres.mean() > 0.5:
            return None
        e = max(2, round(0.002 * max(lt.shape)))
        m = cv2.dilate(lt.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1,) * 2))
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(1.0, e / 2))
        if cadres.any():                                 # bord du cadre fondu : pas de rectangle visible
            m = np.maximum(m, cv2.GaussianBlur(cadres, (0, 0), max(2.0, 4 * e)))
        return m
    except Exception:                                   # le repérage ne doit jamais empêcher l'outil
        return None


def flou_profondeur(rgba: np.ndarray, prof: np.ndarray, p: dict, sujet: np.ndarray | None = None,
                    garder: np.ndarray | None = None) -> np.ndarray:
    """rgba (h, w, 4) ; prof (h, w) 0..1 (proche = 1). p : x, y (point net), flou (rayon max, px), zone (0..100 :
    profondeur gardée nette autour du point), arriere (seulement ce qui est plus loin que le point), sujet (garder
    net tout le sujet : masque `sujet` 0..1, 1 = sujet, donné par le détourage), traits (pinceau « garder net » /
    « rendre flou », voir _appliquer_traits). garder : 0..1, toujours net (les titres posés sur l'image)."""
    h, w = rgba.shape[:2]
    prof = _a_la_taille(prof, w, h)
    x = int(min(w - 1, max(0, p.get("x", w // 2))))
    y = int(min(h - 1, max(0, p.get("y", h // 2))))
    net = float(np.median(prof[max(0, y - 2):y + 3, max(0, x - 2):x + 3]))
    zone = p.get("zone", 15) / 100 * 0.5
    ecart = net - prof if p.get("arriere", False) else np.abs(prof - net)
    quantite = np.clip((ecart - zone) / max(1e-3, 1 - zone) * 2.0, 0, 1)        # 0 = net, 1 = flou maximal
    traits = p.get("traits") or []
    if traits:
        quantite = _appliquer_traits(quantite, traits)
    if sujet is not None and p.get("sujet", True):
        # la carte de profondeur se trompe parfois sur une partie du sujet (veste grise devant un mur gris) :
        # le détourage la rattrape
        quantite = quantite * (1 - _a_la_taille(sujet, w, h))
    if garder is not None:
        quantite = quantite * (1 - _a_la_taille(garder, w, h))
    rmax = float(p.get("flou", 20))
    if rmax <= 0.3 or not quantite.any():
        return rgba.copy()
    f = rgba.astype(np.float32)
    f[..., :3] *= f[..., 3:4] / 255                                            # prémultiplié : pas de halo
    niveaux = [0.0, 0.15, 0.35, 0.6, 1.0]
    # le flou ne prend que ce qui est lui-même flou : les parties nettes (le sujet) ne bavent pas en halo clair
    # autour d'elles
    poids = np.clip(quantite / niveaux[1], 0, 1)[..., None]
    fp = Image.fromarray(np.clip(np.round(f * poids), 0, 255).astype(np.uint8), "RGBA")
    pp = Image.fromarray(np.round(poids[..., 0] * 255).astype(np.uint8), "L")
    flous = []
    for k in niveaux:
        r = rmax * k
        if r < 0.3:
            flous.append(f)
            continue
        bf = np.asarray(fp.filter(ImageFilter.GaussianBlur(r)), np.float32)       # canaux flous un à un
        bp = np.asarray(pp.filter(ImageFilter.GaussianBlur(r)), np.float32)[..., None] / 255
        flous.append(np.where(bp > 0.01, bf / np.maximum(bp, 0.01), f))
    # entre deux niveaux : mélange selon la quantité de flou du point
    pos = quantite * (len(niveaux) - 1)
    i0 = np.clip(pos.astype(np.int32), 0, len(niveaux) - 2)
    t = (pos - i0)[..., None]
    res = np.zeros_like(f)
    for i in range(len(niveaux) - 1):
        m = (i0 == i)[..., None]
        if m.any():
            res = np.where(m, flous[i] * (1 - t) + flous[i + 1] * t, res)
    a = res[..., 3:4]
    res[..., :3] = np.where(a > 0.5, res[..., :3] * 255 / np.maximum(a, 1e-3), 0)
    return np.clip(np.round(res), 0, 255).astype(np.uint8)


def panneau_profondeur(rgba: np.ndarray, prof: np.ndarray, avec_sujet: bool = False):
    """Panneau de la fenêtre de réglage : clic = point qui reste net ; flou ; zone nette ; arrière seulement."""
    from PySide6.QtCore import Signal
    from PySide6.QtWidgets import QButtonGroup, QCheckBox, QHBoxLayout, QPushButton, QRadioButton
    from .dialogues_reglage import Curseur, _Panneau
    from .plage_couleurs import ApercuCliquable

    class ApercuPinceau(ApercuCliquable):
        """Aperçu cliquable qui suit aussi le glisser (pinceau)."""
        glisse = Signal(int, int)
        lache = Signal()

        def _point(self, e):
            h, w = self.rgba.shape[:2]
            return (int(min(w - 1, max(0, e.position().x() / self.k))),
                    int(min(h - 1, max(0, e.position().y() / self.k))))

        def mouseMoveEvent(self, e):
            if e.buttons() & Qt.LeftButton:
                self.glisse.emit(*self._point(e))

        def mouseReleaseEvent(self, e):
            self.lache.emit()

    class PanneauProfondeur(_Panneau):
        def __init__(self, params, histo):
            super().__init__(params, histo)
            lay = QVBoxLayout(self)
            info = QLabel(tr("Cliquez sur ce qui doit rester net. Clair = proche, foncé = loin."))
            info.setWordWrap(True)
            lay.addWidget(info)
            # l'IA se trompe parfois : pinceau pour garder net ou rendre flou à la main
            modes = QHBoxLayout()
            self.modes = QButtonGroup(self)
            for i, texte in enumerate((tr("Point net"), tr("Pinceau : garder net"), tr("Pinceau : rendre flou"))):
                b = QRadioButton(texte)
                b.setChecked(i == 0)
                self.modes.addButton(b, i)
                modes.addWidget(b)
            modes.addStretch(1)
            lay.addLayout(modes)
            gris = np.dstack([(prof * 255).astype(np.uint8)] * 3 + [np.full(prof.shape, 255, np.uint8)])
            self.apercu = ApercuPinceau(gris)
            self.apercu.setToolTip(tr("Clic : le point qui reste net. Avec un pinceau : peindre les endroits à "
                                      "corriger."))
            self.apercu.clic.connect(self._clic)
            self.apercu.glisse.connect(self._peindre)
            self.apercu.lache.connect(self._fin_trait)
            lay.addWidget(self.apercu, 0, Qt.AlignHCenter)
            pinceau = QHBoxLayout()
            self.c_pinceau = Curseur(tr("Taille du pinceau"), 1, 30, 6, " %")
            self.effacer_traits = QPushButton(tr("Effacer les coups de pinceau"))
            self.effacer_traits.clicked.connect(self._effacer_traits)
            pinceau.addWidget(self.c_pinceau, 1)
            pinceau.addWidget(self.effacer_traits)
            lay.addLayout(pinceau)
            self._trait_en_cours = False
            self.c_flou = Curseur(tr("Flou"), 0, 80, self.p.get("flou", 20), " px")
            self.c_zone = Curseur(tr("Zone nette"), 0, 100, self.p.get("zone", 15), " %")
            self.sujet = QCheckBox(tr("Garder net tout le sujet (personnes, objet principal)"))
            self.sujet.setToolTip(tr("Le détourage rattrape ce que la carte de profondeur met à tort au loin (par "
                                     "exemple une veste grise devant un mur gris)."))
            self.sujet.setChecked(bool(self.p.get("sujet", True)))
            self.sujet.setVisible(avec_sujet)
            self.arriere = QCheckBox(tr("Ne pas flouter ce qui est plus proche que le point net"))
            self.arriere_info = QLabel()
            self.arriere_info.setWordWrap(True)
            self.arriere.setChecked(bool(self.p.get("arriere", False)))
            for c in (self.c_flou, self.c_zone):
                c.change.connect(self._lire)
                lay.addWidget(c)
            for c in (self.sujet, self.arriere):
                c.toggled.connect(self._lire)
                lay.addWidget(c)
            lay.addWidget(self.arriere_info)
            self._montrer_point()

        def _clic(self, x, y, _mods):
            if self.modes.checkedId() != 0:
                self._peindre(x, y)
                return
            ph, pw = prof.shape
            h, w = rgba.shape[:2]
            self.p["x"], self.p["y"] = int(x * w / pw), int(y * h / ph)
            self._montrer_point()
            self.change.emit()

        def _peindre(self, x, y):
            if self.modes.checkedId() == 0:
                return
            ph, pw = prof.shape
            h, w = rgba.shape[:2]
            r = max(1, round(self.c_pinceau.valeur() / 100 * max(w, h) / 2))
            genre = "net" if self.modes.checkedId() == 1 else "flou"
            # une nouvelle liste : les valeurs gardées par la fenêtre (Réinitialiser, aperçu) ne bougent pas
            self.p["traits"] = list(self.p.get("traits") or []) + [(genre, int(x * w / pw), int(y * h / ph), r)]
            self._trait_en_cours = True
            self._montrer_point()

        def _fin_trait(self):
            if self._trait_en_cours:
                self._trait_en_cours = False
                self.change.emit()                   # aperçu recalculé au lâcher (pas à chaque mouvement)

        def _effacer_traits(self):
            if self.p.get("traits"):
                self.p["traits"] = []
                self._montrer_point()
                self.change.emit()

        def _lire(self):
            self.p["flou"] = int(self.c_flou.valeur())
            self.p["zone"] = int(self.c_zone.valeur())
            self.p["arriere"] = self.arriere.isChecked()
            self.p["sujet"] = self.sujet.isChecked()
            self.change.emit()

        def _montrer_point(self):
            # la case « plus proche » ne change rien si le point net est déjà ce qu'il y a de plus proche
            ph, pw = prof.shape
            h, w = rgba.shape[:2]
            px = min(pw - 1, int(self.p.get("x", w // 2) * pw / w))
            py = min(ph - 1, int(self.p.get("y", h // 2) * ph / h))
            rien_devant = prof[py, px] >= np.percentile(prof, 97) - 0.02
            self.arriere_info.setText(
                tr("Rien n'est plus proche que ce point : cette case ne change rien ici. Elle sert quand vous "
                   "cliquez sur quelque chose au loin.") if rien_devant else
                tr("Cochée : ce qui est devant le point net reste net aussi."))
            self.apercu.montrer_image()
            pm = QPixmap(self.apercu.pixmap())
            ph, pw = prof.shape
            h, w = rgba.shape[:2]
            k = self.apercu.k
            pt = QPointF(self.p.get("x", w // 2) * pw / w * k, self.p.get("y", h // 2) * ph / h * k)
            q = QPainter(pm)
            q.setRenderHint(QPainter.Antialiasing)
            q.setPen(Qt.NoPen)
            for genre, tx, ty, r in self.p.get("traits") or []:      # vert : garder net ; rouge : rendre flou
                q.setBrush(QColor(60, 200, 90, 110) if genre == "net" else QColor(230, 60, 60, 110))
                q.drawEllipse(QPointF(tx * pw / w * k, ty * ph / h * k), r * pw / w * k, r * ph / h * k)
            q.setBrush(Qt.NoBrush)
            for couleur, ep in ((QColor(0, 0, 0), 4), (QColor(255, 80, 40), 2)):
                q.setPen(QPen(couleur, ep))
                q.drawEllipse(pt, 7, 7)
            q.end()
            self.apercu.setPixmap(pm)

        def params(self):
            return dict(self.p)

    return PanneauProfondeur


# ------------------------------------------------------------------ actions
class ActionsPhotoIA:
    # ---------------------------------------------------------- calcul d'une carte (masque, profondeur)
    def _carte_ia(self, titre: str, fabriquer, suite, toutes: bool = False, vide_ok: bool = False):
        """Le moteur calcule une image grise (sur l'image visible) ; suite(tableau 0..255 à la taille de l'image).
        toutes : la recette a plusieurs sorties, suite reçoit la liste des tableaux. vide_ok : une recette qui peut
        ne rien trouver (SAM, masques séparés) donne une liste vide au lieu d'une erreur."""
        from .dialogues import Attente
        doc = self.doc
        png = doc.png_pour_ia(False)
        annuler = threading.Event()

        def calcul(progres):
            nom = self.moteur.envoyer_image(png)
            prompt, sorties = fabriquer(nom)
            try:
                res = self.moteur.executer(prompt, sorties, annuler, progres)
            except ErreurMoteur as e:
                if vide_ok and "size 0" in str(e):        # SAM n'a rien trouvé : lot de masques vide
                    return []
                raise
            if not res:
                if vide_ok:
                    return []
                raise ErreurMoteur(tr("Le calcul s'est arrêté sans résultat."))
            cartes = []
            for _nom, octets in (res if toutes else res[:1]):
                img = QImage.fromData(octets)
                if img.isNull():
                    raise ErreurMoteur(tr("Résultat illisible."))
                w, h = doc.taille()
                if (img.width(), img.height()) != (w, h):
                    img = img.scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                cartes.append(tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, 0].copy())
            return cartes if toutes else cartes[0]

        attente = Attente(titre, self)
        attente.annuler.connect(annuler.set)

        def ok(m):
            attente.hide()
            attente.deleteLater()
            if doc is self.doc:
                suite(m)

        def echec(message):
            attente.hide()
            attente.deleteLater()
            if message:
                QMessageBox.warning(self, titre, message)

        t = self._tache(calcul, ok, echec)
        t.progres.connect(attente.maj)
        t.lancer()
        attente.show()

    def _sam_present(self, titre: str) -> bool:
        if recettes.sam_disponible():
            return True
        QMessageBox.information(self, titre, tr(
            "Cette action a besoin du modèle SAM 3.1, qui n'est pas installé. Menu IA > Installer le moteur IA "
            "permet de l'ajouter."))
        return False

    @staticmethod
    def _masque_ciel(m: np.ndarray, rgb: np.ndarray | None = None) -> np.ndarray:
        """Masque 0..255 de la sélection du ciel (voir _masques_ciel)."""
        douce, fin = ActionsPhotoIA._masques_ciel(m, rgb)
        return np.round(np.maximum(douce, fin) * 255).astype(np.uint8)

    @staticmethod
    def _masques_ciel(m: np.ndarray, rgb: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Masque du ciel, nuages compris, bord affiné d'après les couleurs (rgb : l'image visible) et adouci. SAM
        laisse de côté les nuages et les oiseaux : tout ce qui n'est pas du ciel mais n'est pas relié au bas de
        l'image (entouré de ciel) en fait partie."""
        from PIL import ImageDraw
        h, w = m.shape
        ciel = m > 127
        img = Image.fromarray(np.where(ciel, 0, 255).astype(np.uint8)).copy()   # 255 = pas du ciel (copie : modifiable)
        for x in range(0, w, max(1, w // 400)):                               # ce qui touche le bas : le sol
            if img.getpixel((x, h - 1)) == 255:
                ImageDraw.floodfill(img, (x, h - 1), 128)
        sol = np.asarray(img) == 128
        if sol.any():
            ciel = ~sol
        r = max(1.0, max(w, h) / 900)
        # adoucir seulement ce que l'IA a trouvé ; le détail de l'affinage (les branches) reste fin
        douce = np.asarray(Image.fromarray(np.where(ciel, 255, 0).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(r)), np.float32) / 255
        fin = affiner_ciel(ciel, rgb) if rgb is not None and rgb.shape[:2] == (h, w) else douce
        fin = np.maximum(douce, fin)
        texte = ActionsPhotoIA._texte_sur_ciel(rgb, ciel) if rgb is not None and rgb.shape[:2] == (h, w) else None
        if texte is not None:
            # un titre posé sur le ciel (pochette) n'en fait pas partie : il était pris entier, ou à moitié
            # (« M » de PROMISES), et disparaissait avec Remplacer le ciel (essais du 08/12/2026)
            texte, trous = texte
            # l'intérieur des lettres (O, A, R…) couleur du ciel : du ciel (un rond de l'ancien ciel restait dans le O)
            douce, fin = np.maximum(douce, trous), np.maximum(fin, trous)
            douce, fin = douce * (1 - texte), fin * (1 - texte)
        return douce, fin

    @staticmethod
    def _texte_sur_ciel(rgb: np.ndarray, ciel: np.ndarray):
        """(lettres, intérieur) des titres qui touchent le ciel, ou None. lettres : 0..1, bord adouci compris, au plus
        près (un halo d'ancien ciel autour d'elles se verrait avec Remplacer le ciel). intérieur : 0..1, ce qui est
        dans le cadre des mots, hors des lettres, et de la couleur du ciel voisin (le creux d'un O)."""
        try:
            import cv2
            from . import fond_auto
            if not fond_auto.modele_texte_present():
                return None
            rgb = np.ascontiguousarray(rgb[..., :3])
            liste = [b for b in fond_auto.mots(rgb) if (b & ciel).any()]
            if not liste:
                return None
            lt = fond_auto.lettres(rgb, liste)
            H, W = lt.shape
            e = max(2, round(0.003 * max(H, W)))
            noyau = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1,) * 2)
            zone = cv2.dilate(lt.astype(np.uint8), noyau) > 0
            c = rgb.astype(np.float32)
            lettres = np.zeros((H, W), np.float32)
            trous = np.zeros((H, W), np.float32)
            for b in liste:
                # mot par mot : la couleur du ciel juste autour, celle des lettres ; chaque pixel du mot placé entre les
                # deux (bord adouci compris). Ce qui a la couleur du ciel, creux des lettres compris, en est.
                x, y, l, h = cv2.boundingRect(b.astype(np.uint8))
                m = 3 * e
                x0, y0, x1, y1 = max(0, x - m), max(0, y - m), min(W, x + l + m), min(H, y + h + m)
                z = zone[y0:y1, x0:x1]
                autour = ciel[y0:y1, x0:x1] & ~z
                if z.sum() < 20 or autour.sum() < 20:
                    lettres[y0:y1, x0:x1] = np.maximum(lettres[y0:y1, x0:x1], z)
                    continue
                cc = c[y0:y1, x0:x1]
                fond = np.median(cc[autour], axis=0)
                d = np.linalg.norm(cc - fond, axis=2)
                lettre = np.median(cc[z & (d >= np.percentile(d[z], 70))], axis=0)   # la couleur la plus éloignée du ciel
                D = float(np.linalg.norm(lettre - fond))
                if D < 20:                                   # lettres de la couleur du ciel : on ne sait pas les séparer
                    lettres[y0:y1, x0:x1] = np.maximum(lettres[y0:y1, x0:x1], z)
                    continue
                t = ((cc - fond) @ (lettre - fond)) / (D * D)
                a = np.clip((t - 0.25) / 0.5, 0, 1) * z
                lettres[y0:y1, x0:x1] = np.maximum(lettres[y0:y1, x0:x1], a)
                creux = z & (d < max(12.0, 0.25 * D)) & ~ciel[y0:y1, x0:x1]
                trous[y0:y1, x0:x1] = np.maximum(trous[y0:y1, x0:x1], creux * (1 - a))
            return lettres, cv2.GaussianBlur(trous, (0, 0), 0.8)
        except Exception:                                # le repérage ne doit jamais empêcher la sélection
            return None

    def _poser_selection(self, m: np.ndarray, titre: str):
        from .document import _masque_vers_selection
        from .fenetre import CommandeEtat
        avant = self.doc.etat()
        sel = _masque_vers_selection(m).convertToFormat(QImage.Format_ARGB32_Premultiplied)
        self.historique.push(CommandeEtat(self.doc, avant, (self.doc.calques, self.doc.actif, sel), titre))

    def ia_selection_ciel(self):
        titre = tr("Sélectionner le ciel")
        if not self.doc or not self._sam_present(titre):
            return

        def suite(m):
            if (m > 127).mean() < 0.002:
                QMessageBox.information(self, titre, tr("Pas de ciel trouvé dans cette image."))
                return
            self._poser_selection(self._masque_ciel(m, self.doc.rgb_pour_ia()), titre)
        self._carte_ia(titre, recettes.ciel, suite)

    def ia_remplacer_ciel(self):
        titre = tr("Remplacer le ciel")
        if not self.doc or not self._sam_present(titre) or not self._verifier_verrou(titre)                 or not self._kontext_present(titre):
            return
        cle = choix_exemple.choisir(self, titre, tr("Nouveau ciel :"), noms_ciels(), "ciel",
                                    self.reglages.value("ciel_style", "bleu"))
        if cle is None:
            return
        self.reglages.setValue("ciel_style", cle)
        texte = recettes.CIELS[cle]

        def suite(m):
            if (m > 127).mean() < 0.002:
                QMessageBox.information(self, titre, tr("Pas de ciel trouvé dans cette image."))
                return
            # Flux Kontext redessine la photo avec le nouveau ciel (lumière et horizon cohérents) ; seul le ciel
            # sélectionné en est gardé : le reste garde ses pixels d'origine
            douce, fin = self._masques_ciel(m, self.doc.rgb_pour_ia())
            self._poser_selection(np.round(fin * 255).astype(np.uint8), tr("Sélectionner le ciel"))
            taille = self.doc.taille()
            self._lancer(titre, False, lambda n: recettes.restaurer(n, taille, texte=recettes.TEXTE_CIEL.format(
                ciel=texte)), apres=self._ciel_recolle(douce, fin), nom_calque=tr("Ciel"), suffixe=tr("_ciel"))
        self._carte_ia(tr("Recherche du ciel"), recettes.ciel, suite)

    def _ciel_recolle(self, douce: np.ndarray, fin: np.ndarray):
        """Résultat de Kontext remis à la taille de la photo, seul le ciel gardé (voir composer_ciel)."""
        doc = self.doc
        w, h = doc.taille()
        original = tableau(doc.base_ia().convertToFormat(FORMAT_IMAGE)).copy()

        def apres(img: QImage) -> QImage:
            if (img.width(), img.height()) != (w, h):
                img = img.scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            from . import fond
            n = fond.en_face(np.ascontiguousarray(original[..., :3]),
                             np.ascontiguousarray(tableau(img.convertToFormat(FORMAT_IMAGE))[..., :3]), fin > 0.5)
            res = np.ascontiguousarray(composer_ciel(original, n, douce, fin))
            return QImage(res.data, w, h, w * 4, FORMAT_IMAGE).copy()
        return apres

    # ---------------------------------------------------------- récupérer le fond (Qwen-Image-Edit)
    def _fond_present(self, titre: str) -> bool:
        if recettes.fond_disponible() and recettes.description_disponible():
            return self._prevenir_memoire(titre)
        QMessageBox.information(self, titre, tr(
            "Cette action a besoin de Qwen-Image-Edit (environ 26 Go avec Qwen3.5 2B), qui n'est pas installé. "
            "Menu IA > Installer le moteur IA permet de l'ajouter (case « Récupérer le fond »)."))
        return False

    def _prevenir_memoire(self, titre: str) -> bool:
        """PC avec moins de 24 Go de mémoire vive : prévient une fois par séance (sauf « Ne plus prévenir ») que
        Récupérer le fond peut être très lent, avec des conseils. -> False si l'utilisateur renonce."""
        from PySide6.QtWidgets import QCheckBox
        from . import memoire
        if (not memoire.peu_de_memoire() or getattr(self, "_memoire_prevenu", False)
                or not self.reglages.value(memoire.CLE_PREVENIR, True, type=bool)):
            return True
        leger = "q3_k_m" in str(recettes._fond["modele"] or "").lower()
        texte = tr("Ce PC a {ram} Go de mémoire vive. Récupérer le fond utilise un très gros modèle d'IA : avec "
                   "moins de 24 Go, une proposition peut prendre de 10 à 30 minutes au lieu de 2 ou 3, et le moteur "
                   "IA peut s'arrêter s'il manque de mémoire.", ram=round(memoire.ram_go()))
        conseils = [tr("Fermez les autres programmes (navigateur, jeux, montage vidéo…) avant de commencer.")]
        if not memoire.memoire_reduite(self.reglages):
            conseils.append(tr("Activez le mode « mémoire réduite » du moteur IA (Édition > Préférences > "
                               "Intelligence artificielle)."))
        if not leger:
            conseils.append(tr("Choisissez la version légère de Qwen-Image-Edit (Édition > Préférences > "
                               "Intelligence artificielle, « Récupérer le fond » : Légère), puis « Installer ou "
                               "compléter le moteur IA » : 5 Go de moins, un peu moins précise."))
        b = QMessageBox(QMessageBox.Warning, titre, texte, QMessageBox.Ok | QMessageBox.Cancel, self)
        b.setInformativeText("\n".join("• " + c for c in conseils))
        b.button(QMessageBox.Ok).setText(tr("Continuer"))
        b.button(QMessageBox.Cancel).setText(tr("Annuler"))
        case = QCheckBox(tr("Ne plus prévenir"))
        b.setCheckBox(case)
        rep = b.exec()
        if case.isChecked():
            self.reglages.setValue(memoire.CLE_PREVENIR, False)
        if rep != QMessageBox.Ok:
            return False
        self._memoire_prevenu = True
        return True

    def ia_recuperer_fond(self):
        """IA > Récupérer le fond : la sélection (un objet, une personne…) est enlevée et le fond qu'elle cachait est
        redessiné par Qwen-Image-Edit, avec son ombre ; le reste de la photo ne bouge pas (voir fond.py)."""
        import io
        import cv2
        from . import fond, fond_choix
        from .document import masque, qimage_rgba
        titre = tr("Récupérer le fond")
        if self.doc and self.doc.selection_vide():          # sans sélection : tout ce qui gêne (fond_auto.py)
            if self._verifier_verrou(titre) and self._fond_present(titre) and self._sam_present(titre):
                self._fond_choisir(titre)
            return
        if self.doc:
            self._lueur_entiere()
        if not (self.doc and self._verifier_verrou(titre) and self._verifier_selection()
                and self._fond_present(titre)):
            return
        doc = self.doc
        sel = masque(doc.selection).copy()
        zone = fond.zone_elargie(sel)
        proteger, self._fond_proteger = getattr(self, "_fond_proteger", None), None
        temoins, self._fond_temoins = getattr(self, "_fond_temoins", None) or [], None
        bouche, self._fond_boucher = getattr(self, "_fond_boucher", None), None
        consigne, self._fond_consigne = getattr(self, "_fond_consigne", None), None
        ombres_de, self._fond_ombres_de = getattr(self, "_fond_ombres_de", None), None
        elements, self._fond_elements = getattr(self, "_fond_elements", None), None
        hors_comble, self._fond_hors_comble = getattr(self, "_fond_hors_comble", None), None
        if proteger is not None and proteger.shape == zone.shape:
            zone &= ~proteger                               # personnes gardées (Supprimer les personnes) : intactes
        if not zone.any():
            return
        if not consigne:                                    # sélection faite à la main : la lueur des lettres avec
            try:
                lueur = fond_choix.lueur_choisie(doc.base_ia(sel), sel)
                if lueur.any():
                    sel = np.maximum(sel, np.where(lueur, 255, 0).astype(np.uint8))
                    zone |= fond.zone_elargie(sel) if proteger is None else fond.zone_elargie(sel) & ~proteger
            except Exception:                               # la mesure ne doit jamais empêcher d'enlever
                pass
        base = doc.base_ia(sel)
        rgba = tableau(base.convertToFormat(FORMAT_IMAGE))
        rgb = np.ascontiguousarray(doc.rgb_pour_ia(base))
        from .document import garder_gris, noir_blanc
        gris = noir_blanc(rgba)
        c = fond.cadre(zone)
        net = fond.net_utile(c)

        def en_png(a: np.ndarray) -> bytes:
            t = io.BytesIO()
            Image.fromarray(np.ascontiguousarray(a), "RGB").save(t, "PNG", compress_level=1)
            return t.getvalue()

        # texte presque partout : rien n'est bouché, l'IA n'aurait plus d'image pour se repérer
        lisible = bool(consigne and elements) and fond_choix.trop_de_texte(
            [el[0] for el in elements], [el[1] & zone for el in elements])
        if lisible:
            bouche = None
        envoi = rgb
        aplat: dict = {}                                   # texte sur couleur unie, déjà rempli sans IA (image)
        if bouche is not None and bouche.shape == zone.shape and bouche.any():   # texte coché : lettres bouchées
            from . import fond_choix
            envoi = fond_choix.boucher(rgb, bouche & zone)
        png = en_png(fond.morceau(envoi, zone, c))
        png_entoure = en_png(fond.entoure(rgb, zone, c))
        objet = {}                                         # nommé une seule fois (pas à chaque « Autres »)
        if ombres_de is not None and ombres_de.shape == zone.shape:
            ombres_de = fond.zone_elargie(np.where(ombres_de, 255, 0).astype(np.uint8)) & zone
        else:
            ombres_de = None
        if consigne:                                       # éléments cochés (sans sélection) : consigne toute faite
            objet["nom"] = ""
        if consigne and elements is None and bouche is not None and bouche.shape == zone.shape:
            # Effacer sur du texte : un élément par morceau de texte
            nb, lab = cv2.connectedComponents(cv2.dilate(bouche.astype(np.uint8), np.ones((25, 25), np.uint8)))
            elements = [(fond_choix.TEXTE, (lab == i) & bouche, False) for i in range(1, nb)]
        groupes = None
        if consigne and elements:                         # un morceau par groupe d'éléments (meilleure définition)
            H, W = zone.shape
            zones = [fond.zone_elargie(np.where(m, 255, 0).astype(np.uint8)) & zone for _, m, _ in elements]
            # texte posé sur une couleur unie : rempli sans IA, et pas envoyé à Qwen (il y dessinait autre chose)
            from . import fond_uni
            fini = np.zeros_like(zone)                     # déjà rempli sans IA
            rempli = rgb
            # texte seul sur un fond uni ou un dégradé doux : le fond prolongé sans IA ; Qwen y inventait de faux mots
            # ou des photos (essais du 09/12/2026)
            for g in fond_choix.grouper(zones):
                if any(elements[i][0] != fond_choix.TEXTE for i in g):
                    continue
                zg = np.logical_or.reduce([zones[i] for i in g])
                if proteger is not None and proteger.shape == zg.shape:
                    zg &= ~proteger
                if not zg.any():
                    continue
                try:
                    fu = fond_uni.analyser(rgb, zg, rgba[..., 3] < 250)
                    fu = fu if fu is not None and fond_uni.tout_autour(rgb, fu) else None
                except Exception:
                    fu = None
                if fu is not None:
                    rempli = fu.remplir(rempli)
                    fini |= zg
                    for i in g:
                        zones[i] = np.zeros_like(zone)
            # puis lettre par lettre (un petit panneau de couleur) : après, car une couleur unie par lettre se verrait
            # sur un dégradé (écart de 24 niveaux au lieu de 2)
            textes = [i for i, el in enumerate(elements) if el[0] == fond_choix.TEXTE and zones[i].any()]
            rempli, faits = fond_uni.aplats(rempli, [elements[i][1] & zone for i in textes])
            for i in [i for i, ok in zip(textes, faits) if ok]:
                fini |= zones[i]
                zones[i] = np.zeros_like(zone)
            if fini.any():
                aplat["image"] = rempli
                envoi = rempli
                if bouche is not None and bouche.shape == zone.shape:
                    reste = fond_choix.a_boucher(bouche & zone, fini, [
                        el[1] & zone for i, el in enumerate(elements) if el[0] == fond_choix.TEXTE and zones[i].any()])
                    envoi = fond_choix.boucher(rempli, reste) if reste.any() else rempli
            # texte presque partout : les grandes enseignes unies vidées sans IA (lettres = trous de la plaque) ; Qwen
            # y faisait des taches floues (façade d'enseignes, 16/12/2026). Remises telles quelles après l'IA.
            if lisible:
                zt = np.zeros_like(zone)
                for i, el in enumerate(elements):
                    if el[0] == fond_choix.TEXTE and zones[i].any():
                        zt |= el[1] & zone
                if proteger is not None and proteger.shape == zt.shape:
                    zt &= ~proteger
                if zt.any():
                    try:
                        rp, plaque = fond_uni.plaques(rempli, zt)
                    except Exception:                       # le remplissage ne doit jamais empêcher d'enlever
                        rp, plaque = rempli, np.zeros_like(zone)
                    if plaque.any():
                        rempli = envoi = rp
                        aplat["image"], aplat["plaques"] = rp, plaque
            groupes = []
            mini = max(256, min(768, int(0.4 * max(H, W))))
            for g in fond_choix.grouper(zones):
                zg = np.zeros_like(zone)
                for i in g:
                    zg |= zones[i]
                if not zg.any():
                    continue
                # trous entre éléments proches comblés (morceaux de canapé, guitare entre deux personnes : défaut 6).
                # Pas pour du texte seul : le panneau entre des lettres très espacées était pris en entier, Qwen
                # enlevait tout le carré de « gonna make you sweat » (C+C, 11/12/2026)
                n = max(15, int(0.05 * max(H, W))) | 1
                zo = np.zeros_like(zone)                   # (seulement les objets ; le texte ajouté tel quel)
                for i in g:
                    if elements[i][0] != fond_choix.TEXTE:
                        zo |= zones[i]
                ferme = (cv2.morphologyEx(zo.astype(np.uint8), cv2.MORPH_CLOSE,
                                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))) > 0) | zg
                if zo.any():
                    ferme |= fond_choix.combler_trous(zo | ferme)
                if hors_comble is not None and hors_comble.shape == zg.shape:
                    ferme &= ~hors_comble | zg
                zg = ferme
                if proteger is not None and proteger.shape == zg.shape:
                    zg &= ~proteger
                objets_g = any(elements[i][0] != fond_choix.TEXTE for i in g)
                cg = fond.cadre(zg, mini=mini)
                x, y, w, h = cg
                # masque refait par Qwen plus large que le bord fondu du recollage : sinon le fondu attrapait la couture
                # entre le refait et l'original (fin trait clair, défaut 7 en 4400 px). Le fondu va jusqu'à 3 fois sa largeur, plus le décalage de Qwen rattrapé au recollage : avec 2,5 fois,
                # la couture se voyait (bandes jaunes coupées, rebord décalé, essais du 13/12/2026)
                k = 8 * max(12, int(0.012 * max(H, W))) + 1
                tour = cv2.dilate(zg.astype(np.uint8), np.ones((k, k), np.uint8))
                tour = tour[y:y + h, x:x + w] * 255
                tour[fond.ilots(None, None, tour > 0)] = 255     # îlot de décor : recoller() juge sur le dessin de l'IA
                for i, z_autre in enumerate(zones):        # jamais par-dessus la zone refaite d'un autre groupe
                    if i not in g:
                        tour[(z_autre & ~zg)[y:y + h, x:x + w]] = 0
                tw, th = fond.taille_envoi(w, h)
                agrandir = (tw, th) if tw > 1.5 * w else None     # petit morceau : agrandi par RealESRGAN
                brut = np.ascontiguousarray(envoi[y:y + h, x:x + w]) if agrandir else fond.morceau(envoi, zg, cg)
                groupes.append({"zone": zg, "c": cg, "objets": objets_g, "net": fond.net_utile(cg), "png": en_png(brut), "agrandir": agrandir,
                                "masque": en_png(np.dstack([tour] * 3)), "refait": tour > 127,
                                "consigne": fond_choix.consigne([elements[i][0] for i in g], [elements[i][1] for i in g],
                                                                any(elements[i][2] for i in g) and not lisible,
                                                                lisible)})
            import os
            trace = os.environ.get("PIXANE_TRACE_FOND")      # essais : ce qui part vers Qwen et ce qui revient
            if trace and groupes:
                from pathlib import Path
                Path(trace).mkdir(parents=True, exist_ok=True)
                Image.fromarray(envoi).save(Path(trace) / "envoi.png")
                np.savez_compressed(Path(trace) / "masques.npz", zone=zone,
                                    proteger=proteger if proteger is not None else np.zeros_like(zone),
                                    **{f"el{i}": m for i, (_, m, _) in enumerate(elements or [])},
                                    **{f"g{i}": g["zone"] for i, g in enumerate(groupes)})
                for i, g in enumerate(groupes):
                    (Path(trace) / f"groupe{i}.png").write_bytes(g["png"])
                    (Path(trace) / f"masque{i}.png").write_bytes(g["masque"])
                    (Path(trace) / f"consigne{i}.txt").write_text(str(g["c"]) + "\n" + g["consigne"],
                                                                   encoding="utf-8")
            if groupes:
                xs = [g["c"][0] for g in groupes] + [g["c"][0] + g["c"][2] for g in groupes]
                ys = [g["c"][1] for g in groupes] + [g["c"][1] + g["c"][3] for g in groupes]
                c = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))      # le canevas : tous les morceaux
                png = en_png(np.ascontiguousarray(envoi[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]))
            else:
                groupes = None
                if fini.any():                             # tout est rempli : ni Qwen, ni attente, ni mémoire prise
                    self._fond_sans_ia(doc, titre, rgb, rempli, rgba[:, :, 3], proteger)
                    return

        noms_groupes: dict = {}
        canevas_nom: dict = {}

        # propositions une par une : la première montrée dès qu'elle est prête (2 minutes au lieu de 4 sur une carte de
        # 8 Go), la suivante calculée pendant qu'on regarde ; « Autres propositions » en donne ensuite NB_FOND d'un coup
        appels = {"n": 0}

        def fabriquer(nom):
            canevas_nom["nom"] = nom
            appels["n"] += 1
            nb = 1 if appels["n"] <= recettes.NB_FOND else recettes.NB_FOND
            if groupes:
                if not noms_groupes:                       # envoyés une fois (pas à chaque « Autres propositions »)
                    for i, g in enumerate(groupes):
                        noms_groupes[i] = (self.moteur.envoyer_image(g["png"]), self.moteur.envoyer_image(g["masque"]))
                return recettes.recuperer_fond_groupes(
                    nom, [(noms_groupes[i][0], noms_groupes[i][1], (g["c"][0] - c[0], g["c"][1] - c[1], g["c"][2],
                                                                     g["c"][3]), g["net"], g["consigne"],
                           g["agrandir"]) for i, g in enumerate(groupes)], nb=nb)
            if "nom" not in objet:
                p, sorties = recettes.nommer_objet(self.moteur.envoyer_image(png_entoure))
                res = self.moteur.executer(p, sorties, threading.Event())
                objet["nom"] = fond.tout_nommer(fond.nettoyer_nom(res[0][1].decode("utf-8", "replace"))) if res else ""
            return recettes.recuperer_fond(nom, objet["nom"], (c[2], c[3]), nb=nb, net=net, consigne=consigne)

        def apres(img: QImage) -> QImage:
            res = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
            import os
            if os.environ.get("PIXANE_TRACE_FOND"):
                from pathlib import Path
                Path(os.environ["PIXANE_TRACE_FOND"]).mkdir(parents=True, exist_ok=True)
                n = len(list(Path(os.environ["PIXANE_TRACE_FOND"]).glob("retour*.png")))
                Image.fromarray(np.ascontiguousarray(res)).save(Path(os.environ["PIXANE_TRACE_FOND"]) / f"retour{n}.png")
            if groupes:                                    # groupe par groupe : couleurs et lumière calées sur
                out = aplat.get("image", rgb).copy()        # le tour de chaque zone (une marque restait au bord)
                if res.shape[:2] != (c[3], c[2]):
                    res = cv2.resize(res, (c[2], c[3]), interpolation=cv2.INTER_LANCZOS4)
                sans = np.zeros(zone.shape, bool)
                garder = np.logical_or.reduce([sans] + [t for t in [proteger, *temoins]
                                                        if t is not None and t.shape == zone.shape])
                from . import fond_uni
                for g in groupes:
                    x, y, w, h = g["c"]
                    morceau = np.ascontiguousarray(res[y - c[1]:y - c[1] + h, x - c[0]:x - c[0] + w])
                    out = fond.recoller(out, morceau, g["zone"], g["c"], ombres_de=sans, proches=g["objets"],
                                        garder=garder, refait=g["refait"])
                if "plaques" in aplat:                     # enseignes vidées sans IA : telles quelles
                    pl = aplat["plaques"] & ~garder
                    out[pl] = aplat["image"][pl]
                # personne ou objet enlevé d'un fond uni : le léger fantôme laissé par l'IA ramené à la couleur du fond,
                # l'ombre pâle enlevée, la photo d'origine remise tout autour
                objets_el = [m_el & zone for nom_el, m_el, _o in elements if nom_el != fond_choix.TEXTE]
                for m_el in objets_el:
                    fu = fond_uni.analyser(rgb, m_el, rgba[..., 3] < 250) if m_el.any() else None
                    if fu is not None:
                        autres = np.zeros(zone.shape, bool)
                        for _nom, a_el, _o in elements:
                            if not np.array_equal(a_el & zone, m_el):
                                autres |= a_el & zone
                        autres = cv2.dilate(autres.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
                        if "image" in aplat:                  # texte déjà rempli sans IA : gardé
                            autres |= np.any(aplat["image"] != rgb, axis=2)
                        out = fu.finir(fu.corriger(out), rgb, autres)
            else:
                # sélection faite à la main : l'ombre tout près, de la même couleur que le sol. L'ombre cherchée loin
                # prenait les objets sombres voisins (l'autre fauteuil, les serviettes du parasol, 14/12/2026)
                out = fond.recoller(rgb, np.ascontiguousarray(res), zone, c, ombres_de=ombres_de,
                                    proches=ombres_de is None, meme_couleur=True)
            if proteger is not None and proteger.shape == zone.shape:
                out[proteger] = rgb[proteger]               # ni ombre ni fondu sur les personnes gardées
            if gris:                                        # photo noir et blanc : pas de teinte inventée
                out = garder_gris(rgb, out)
            change = np.any(out != rgb, axis=2)
            a = np.where(change, 255, rgba[:, :, 3]).astype(np.uint8)    # zone transparente remplie, opaque
            return qimage_rgba(np.dstack([out, a]))

        # contrôle : une partie bouchée (texte, ombre) que Qwen a recopiée telle quelle (tache floue au lieu du décor :
        # défaut 2, la brume brune du défaut 3) est refaite une fois avec un autre tirage ; la meilleure est gardée
        tache = None
        if groupes and bouche is not None and bouche.shape == zone.shape:
            # (sans le texte déjà rempli sans IA : uni, il passait pour une tache et faisait recalculer Qwen pour rien)
            b = cv2.erode((bouche & zone & ~fini).astype(np.uint8), np.ones((15, 15), np.uint8))[c[1]:c[1] + c[3], c[0]:c[0] + c[2]] > 0
            e = max(15, int(0.05 * max(zone.shape))) | 1
            tour = ((cv2.dilate(zone.astype(np.uint8), np.ones((e, e), np.uint8)) > 0) & ~zone)[c[1]:c[1] + c[3],
                                                                                                    c[0]:c[0] + c[2]]
            if b.sum() > 2000 and tour.sum() > 2000:
                tache = (b, tour)

        def detail_tache(img: QImage) -> float:
            b, tour = tache
            r = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
            if r.shape[:2] != b.shape:
                r = cv2.resize(r, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_AREA)
            org = rgb[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]
            gris = lambda i: cv2.cvtColor(np.ascontiguousarray(i), cv2.COLOR_RGB2GRAY).astype(np.float32)
            det = lambda g: np.abs(g - cv2.GaussianBlur(g, (0, 0), 2))
            return float(det(gris(r))[b].mean()) / max(float(det(gris(org))[tour].mean()), 0.3)

        # contrôle : une personne cochée que Qwen a gardée (ou redessinée à sa place : une danseuse, un archer
        # restaient, essais du 09/12/2026) est cherchée par SAM dans le résultat ; un autre tirage est alors fait
        # (ou un objet coché : une voiture redessinée au lieu d'être enlevée)
        personnes_c = []                                    # (mot, masque dans le canevas)
        # petits objets cochés (un arc, une flèche : longs et fins, sous les 2 % de l'image) : pas recherchés par SAM
        # (peu fiable sur un objet fin), mais comparés à l'origine ; resté presque identique = gardé par Qwen
        fins = []
        if groupes and elements:
            from . import fond_choix
            for mot, m, _o in elements:
                if mot in fond_choix.OBJETS and m.shape == zone.shape:
                    mc = (m & zone)[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]
                    # un petit objet (faux « train » vu par SAM dans un motif de fleurs) est revu à chaque tirage :
                    # contrôlé seulement s'il est grand ; une personne toujours
                    if mc.sum() > (0.002 if mot == "person" else 0.02) * m.size:
                        personnes_c.append((mot, mc))
                    elif mot != "person" and mc.sum() > 50:
                        fins.append(mc)

        def personnes_restees(img: QImage, annuler) -> tuple[int, list]:
            """-> (nombre d'éléments cochés encore là, leurs formes dans le canevas : la trouvée et celle d'origine)."""
            if not personnes_c or annuler.is_set():
                return 0, []
            try:
                r = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
                f = min(1.0, 1024 / max(r.shape[:2]))
                sw, sh = max(16, int(r.shape[1] * f)), max(16, int(r.shape[0] * f))
                nom_r = self.moteur.envoyer_image(en_png(cv2_resize(np.ascontiguousarray(r), (sw, sh))))
                from . import fond_choix
                mots_c = sorted({mot for mot, _m in personnes_c})
                p, sorties = recettes.objets(nom_r, mots_c, (sw, sh),
                                             [fond_choix.SEUILS[fond_choix.OBJETS.index(x)] for x in mots_c], notes=True)
                vues = {x: [] for x in mots_c}
                rendu = self.moteur.executer(p, sorties, annuler)
                notes_c = {int(lib.split()[1]): fond_choix.note_de(dd.decode("utf-8", "replace"))
                           for lib, dd in rendu if lib.startswith("note ")}
                for lib, dd in rendu:
                    parts = lib.split()
                    if len(parts) < 2 or parts[0] == "note" or parts[1] == "1":
                        continue
                    k, rang = int(parts[0]), int(parts[1]) - 2
                    if rang < len(notes_c.get(k, [])) and notes_c[k][rang] < fond_choix.NOTE_RESTE:
                        continue                            # vu sans y croire : une fausse alerte coûtait un 2e calcul
                    mm = np.asarray(Image.open(io.BytesIO(dd)).convert("L")) > 127
                    vues[mots_c[int(parts[0])]].append(cv2_resize(mm.astype(np.uint8), (c[2], c[3]), proche=True) > 0)
            except Exception:                               # SAM indisponible : pas de contrôle
                return 0, []
            # même élément : une forme trouvée qui recouvre bien celle d'origine (IoU), pas une grande tache vue par
            # SAM dans un fond uni (fausse « personne » dans un fond rouge, essais du 09/12/2026) ; ou un morceau de
            # la personne redessiné à sa place (la main d'un archer sur son arc, essais du 10/12/2026) : une forme
            # assez grande, presque entièrement dans celle d'origine
            iou = lambda a, b: (a & b).sum() / max(1, (a | b).sum())
            morceau = lambda v, mc: v.sum() > 0.001 * v.size and (v & mc).sum() > 0.7 * v.sum()
            collages = []                                   # les zones refaites, dans le canevas
            for g in groupes:
                zt = np.zeros((c[3], c[2]), bool)
                x, y = g["c"][0] - c[0], g["c"][1] - c[1]
                t = np.asarray(Image.open(io.BytesIO(g["masque"])).convert("L")) > 127
                zt[y:y + t.shape[0], x:x + t.shape[1]] = t
                nt, et = cv2.connectedComponents(zt.astype(np.uint8))
                collages += [et == j for j in range(1, min(nt, 9))]
            restes = []
            for mot, mc in personnes_c:
                vues[mot] = [v for v in vues[mot] if not fond_choix.trace_collage(v, mc, collages)]
                entiers = [v for v in vues[mot] if iou(v, mc) > 0.35]
                # un morceau seul : seulement lui est effacé en dernier recours (pas toute la place de la personne)
                bouts = [v for v in vues[mot] if mot == "person" and iou(v, mc) <= 0.35 and morceau(v, mc)]
                if entiers or bouts:
                    restes.append(np.logical_or.reduce(entiers + bouts + ([mc] if entiers else [])))
            n = len(restes)
            if __import__("os").environ.get("PIXANE_TRACE_FOND"):
                print("éléments restés :", n, "sur", len(personnes_c), notes_c, flush=True)
                d_t = __import__("os").environ["PIXANE_TRACE_FOND"]         # le résultat brut de l'IA, pour l'essai
                img.save(__import__("os").path.join(d_t, f"brut_{len(__import__('glob').glob(d_t + '/brut_*'))}.png"))
            return n, restes

        def recaler(r: np.ndarray) -> np.ndarray:
            """Résultat remis en face de la photo avant de comparer des contours : Qwen décale parfois toute l'image
            (10 px sur les panneaux routiers, 13/12/2026)."""
            dans = lambda a: np.ascontiguousarray(a[c[1]:c[1] + c[3], c[0]:c[0] + c[2]])
            r = fond.caler(dans(rgb), np.ascontiguousarray(r), dans(zone))[0]
            return np.clip(fond.raccord_local(dans(rgb), r, dans(zone)), 0, 255).astype(np.uint8)

        def objets_restes(img: QImage) -> list:
            """Petits objets cochés que Qwen a laissés tels quels (l'arc et la flèche de Robin des Bois, essais du
            11/12/2026) : à leur place, le résultat ressemble encore à la photo d'origine (aussi peu changé que ce que
            Qwen devait garder autour)."""
            if not fins:
                return []
            try:
                r = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
                if r.shape[:2] != (c[3], c[2]):
                    r = cv2.resize(np.ascontiguousarray(r), (c[2], c[3]), interpolation=cv2.INTER_AREA)
                org = rgb[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]
                ecart = np.abs(r.astype(np.int16) - org.astype(np.int16)).max(axis=2)
                garde = ~zone[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]
                base = float(np.median(ecart[garde])) if garde.any() else 4.0
                from . import fond_choix
                cale = recaler(r)
                return [mc for mc in fins if float(np.median(ecart[mc])) < max(RESTE, 3.0 * base)
                        and fond_choix.meme_dessin(org, cale, mc) > fond_choix.MEME_DESSIN]   # arc gardé : 19 ; enlevé : 139
            except Exception:
                return []

        def grand_reste(restes: list) -> bool:
            """Reste trop grand pour LaMa (le corps entier de l'archer : bande floue à sa place, 11/12/2026)."""
            return bool(restes) and float(np.logical_or.reduce(restes).mean()) > GRAND_RESTE

        def effacer_restes(img: QImage, restes: list, annuler) -> QImage:
            """Dernier recours : ce que Qwen garde encore après un 2e tirage (une danseuse sur un fond blanc, la main
            d'un archer, essais du 10/12/2026) est effacé par LaMa, à partir des alentours. LaMa travaille sur le
            morceau autour des restes seulement : peu de mémoire graphique, même sur une grande photo."""
            if not restes or annuler.is_set():
                return img
            try:
                r = np.ascontiguousarray(tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3])
                h, w = r.shape[:2]
                m = cv2.resize(np.logical_or.reduce(restes).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
                k = max(5, round(0.012 * max(h, w)))          # le bord flou et l'ombre
                m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1,) * 2)) > 0
                ys, xs = np.nonzero(m)
                marge = max(32, round(0.08 * max(h, w)))
                y0, y1 = max(0, ys.min() - marge), min(h, ys.max() + 1 + marge)
                x0, x1 = max(0, xs.min() - marge), min(w, xs.max() + 1 + marge)
                morceau_r, morceau_m = r[y0:y1, x0:x1], m[y0:y1, x0:x1]
                t = io.BytesIO()
                Image.fromarray(np.dstack([morceau_r, np.where(morceau_m, 0, 255).astype(np.uint8)])).save(
                    t, "PNG", compress_level=1)
                p, sorties = recettes.supprimer(self.moteur.envoyer_image(t.getvalue()))
                res = self.moteur.executer(p, sorties, annuler)
                out = np.asarray(Image.open(io.BytesIO(res[0][1])).convert("RGB"))
                if out.shape != morceau_r.shape:
                    return img
                r = r.copy()
                r[y0:y1, x0:x1] = np.where(morceau_m[..., None], out, morceau_r)
                return qimage_rgba(np.dstack([r, np.full((h, w), 255, np.uint8)]))
            except Exception:                               # LaMa refuse (ou annulé) : le résultat tel quel
                return img

        def temoin_abime(img: QImage) -> bool:
            """Un objet fixe non coché (panneau, lampadaire) abîmé par Qwen : cette proposition passe après les autres."""
            if not temoins or not groupes:
                return False
            try:
                from . import fond_choix
                r = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
                if r.shape[:2] != (c[3], c[2]):
                    r = cv2.resize(np.ascontiguousarray(r), (c[2], c[3]), interpolation=cv2.INTER_AREA)
                dans = lambda a: a[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]
                z = np.logical_or.reduce([g["zone"] for g in groupes])
                r = recaler(r)
                return fond_choix.temoin_abime(dans(rgb), r, [dans(t) for t in temoins if t.shape == zone.shape], dans(z))
            except Exception:
                return False

        def sans_faux_mots(img: QImage, annuler, progres) -> QImage:
            """Texte enlevé : pas d'autres mots dessinés à sa place (voir inventions.faux_mots)."""
            if not groupes or not elements:
                return img
            zt = np.zeros_like(zone)
            for (nom, _m, _o), z_el in zip(elements, zones):      # (vide : déjà rempli sans IA)
                if nom == fond_choix.TEXTE:
                    zt |= z_el
            if not zt.any():
                return img
            from . import inventions
            try:
                r = np.ascontiguousarray(tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3])
                dans = lambda a: cv2.resize(a[c[1]:c[1] + c[3], c[0]:c[0] + c[2]].astype(np.uint8),
                                            (r.shape[1], r.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
                net_r = inventions.nettoyer_texte(
                    self.moteur, r, dans(zt), dans(np.logical_or.reduce([g["zone"] for g in groupes])), annuler,
                    lambda i: progres(dict(i, etape=tr("Vérification : pas de faux mots ni de personnage inventé"))),
                    grand=GRAND_FAUX_MOT if lisible else None)
            except Exception:                               # la vérification ne doit jamais empêcher de finir
                return img
            if net_r is not r and __import__("os").environ.get("PIXANE_TRACE_FOND"):
                print("faux mots refaits", flush=True)
            return img if net_r is r else qimage_rgba(np.dstack([net_r, np.full(net_r.shape[:2], 255, np.uint8)]))

        def finir_objet(img, annuler, progres):
            """Sélection faite à la main : l'IA n'a enlevé qu'une partie de ce qui est choisi (la cavalière, pas le
            cheval). Ce qui reste est entouré, nommé et enlevé à son tour, une fois. -> (image, True si c'est fini)."""
            dans = lambda a: np.ascontiguousarray(a[c[1]:c[1] + c[3], c[0]:c[0] + c[2]])
            choisi = dans(sel) > 127
            if not choisi.any():
                return img, True

            def brut(i):
                r = np.ascontiguousarray(tableau(i.convertToFormat(FORMAT_IMAGE))[:, :, :3])
                return r if r.shape[:2] == (c[3], c[2]) else cv2.resize(r, (c[2], c[3]), interpolation=cv2.INTER_AREA)
            cale = lambda r: fond.caler(dans(rgb), r, dans(zone))[0]       # rendu décalé de quelques pixels
            trace_o = lambda p: __import__("os").environ.get("PIXANE_TRACE_FOND") and print(
                f"objet choisi encore là : {p:.0%}", flush=True)
            try:
                r = brut(img)
                reste = fond.objet_reste(dans(rgb), cale(r), choisi)
                part = fond.part_restee(reste, choisi)
                trace_o(part)
                if part <= fond.OBJET_RESTE or annuler.is_set():
                    return img, True
                n = max(9, int(0.03 * max(choisi.shape))) | 1
                plein = np.zeros_like(zone)
                plein[c[1]:c[1] + c[3], c[0]:c[0] + c[2]] = (cv2.morphologyEx(
                    reste.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((n, n), np.uint8)) > 0) & choisi
                etape = lambda i: progres(dict(i, etape=tr("Une partie est restée : elle est enlevée à son tour")))
                deja = fond.recoller(rgb, r, zone, c, proches=True, meme_couleur=True)
                p, sorties = recettes.nommer_objet(self.moteur.envoyer_image(en_png(fond.entoure(deja, plein, c))))
                res = self.moteur.executer(p, sorties, annuler, etape)
                nom_r = fond.nettoyer_nom(res[0][1].decode("utf-8", "replace")) if res else ""
                if __import__("os").environ.get("PIXANE_TRACE_FOND"):
                    print("reste nommé :", nom_r, "; d'abord :", objet.get("nom"), flush=True)
                # d'abord depuis la photo, les deux objets nommés ensemble : repartir d'une image déjà refaite grossit
                # son grain (sable semé de points noirs) ; sinon depuis l'image où le premier est déjà enlevé
                premier = objet.get("nom") or ""
                essais_o = [(rgb, f"{premier} and {nom_r}")] if premier and nom_r and nom_r != premier else []
                for depart, quoi in essais_o + [(deja, nom_r)]:
                    if annuler.is_set():
                        break
                    p, sorties = recettes.recuperer_fond(
                        self.moteur.envoyer_image(en_png(fond.morceau(depart, zone, c))), quoi, (c[2], c[3]), nb=1,
                        net=net)
                    res = self.moteur.executer(p, sorties, annuler, etape)
                    autre = QImage.fromData(res[0][1]).convertToFormat(FORMAT_IMAGE) if res else None
                    if autre is None or autre.isNull():
                        continue
                    part2 = fond.part_restee(fond.objet_reste(dans(rgb), cale(brut(autre)), choisi), choisi)
                    trace_o(part2)
                    if part2 < part:
                        img, part = autre, part2
                    if part <= fond.OBJET_RESTE:
                        return img, True
                return img, False
            except Exception:                               # le contrôle ne doit jamais empêcher de finir
                return img, True

        def controler(img, annuler, progres):
            if not consigne and not groupes:
                return finir_objet(img, annuler, progres)
            img, propre = controler_restes(img, annuler, progres)
            if not annuler.is_set():
                img = sans_faux_mots(img, annuler, progres)
            if propre and not annuler.is_set() and temoin_abime(img):
                if __import__("os").environ.get("PIXANE_TRACE_FOND"):
                    print("objet gardé abîmé : proposition écartée", flush=True)
                propre = False
            return img, propre

        # contrôle : texte presque partout, Qwen « floute » parfois des enseignes au lieu de les vider (taches sans
        # détail fin, façade d'enseignes, 16/12/2026) ; un autre tirage est alors fait, le moins taché est gardé
        zone_bav = None
        if groupes and lisible:
            zone_bav = zone[c[1]:c[1] + c[3], c[0]:c[0] + c[2]].copy()
            if "plaques" in aplat:
                zone_bav &= ~aplat["plaques"][c[1]:c[1] + c[3], c[0]:c[0] + c[2]]

        def baveux(img: QImage) -> float:
            if zone_bav is None or not zone_bav.any():
                return 0.0
            r = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
            if r.shape[:2] != zone_bav.shape:
                r = cv2.resize(np.ascontiguousarray(r), (zone_bav.shape[1], zone_bav.shape[0]),
                               interpolation=cv2.INTER_AREA)
            t = fond.taches_floues(r)
            trace = __import__("os").environ.get("PIXANE_TRACE_FOND")
            if trace:                                       # essais : ce que le contrôle a vu
                from pathlib import Path
                n = len(list(Path(trace).glob("bav*.png")))
                v = np.ascontiguousarray(r).copy()
                v[t & zone_bav] = (255, 0, 255)
                v[~zone_bav] //= 3
                Image.fromarray(v).save(Path(trace) / f"bav{n}.png")
            return float(t[zone_bav].mean())

        # et des enseignes entières laissées avec leur texte : texte encore lisible mesuré, autre tirage au-delà de 2 %
        zt_bav = None
        if zone_bav is not None and elements:
            zt_bav = np.zeros_like(zone)
            for (nom_el, m_el, _o) in elements:
                if nom_el == fond_choix.TEXTE and m_el.shape == zone.shape:
                    zt_bav |= m_el & zone
            zt_bav = zt_bav[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]

        def texte_reste(img: QImage) -> float:
            if zt_bav is None or not zt_bav.any():
                return 0.0
            from . import inventions
            try:
                r = np.ascontiguousarray(tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3])
                if r.shape[:2] != zt_bav.shape:
                    r = cv2.resize(r, (zt_bav.shape[1], zt_bav.shape[0]), interpolation=cv2.INTER_AREA)
                f = inventions.faux_mots(r, zt_bav, zone[c[1]:c[1] + c[3], c[0]:c[0] + c[2]])
            except Exception:                               # la mesure ne doit jamais empêcher de finir
                return 0.0
            return 0.0 if f is None else float(f.mean())

        def note_texte(bv: float, tr_: float) -> float:     # plus bas = mieux (taches floues comptées 3 fois)
            return tr_ + 3 * bv

        def controler_restes(img, annuler, progres):
            if (tache is None and not personnes_c and not fins and zone_bav is None) or "nom" not in canevas_nom:
                return img, True
            d = detail_tache(img) if tache is not None else 1.0
            n, restes = personnes_restees(img, annuler)
            bv = baveux(img)
            tx = texte_reste(img)
            if __import__("os").environ.get("PIXANE_TRACE_FOND"):
                print("détail de la tache :", round(d, 2), "; taches floues :", round(bv, 4), "; texte resté :",
                      round(tx, 4), flush=True)
            # trop de détail aussi : Qwen a recopié des photos voisines sur un fond blanc uni (essais du 09/12/2026)
            juste = lambda x: abs(float(np.log(max(x, 1e-3))))       # 0 = autant de détail que le tour
            if annuler.is_set():
                return img, True
            if 0.4 <= d <= 3.0 and n == 0 and bv <= fond.TACHES_FLOUES and tx <= TEXTE_RESTE:
                o = objets_restes(img)
                return effacer_restes(img, o, annuler), not grand_reste(o)
            meilleur, restes_m = img, restes
            try:
                p, sorties, morceaux = recettes.recuperer_fond_groupes(
                    canevas_nom["nom"], [(noms_groupes[i][0], noms_groupes[i][1],
                                          (g["c"][0] - c[0], g["c"][1] - c[1], g["c"][2], g["c"][3]), g["net"],
                                          g["consigne"], g["agrandir"]) for i, g in enumerate(groupes)], nb=1)
                for _lib, donnees in self.moteur.executer(p, sorties, annuler, progres, morceaux):
                    autre = QImage.fromData(donnees)
                    if not autre.isNull():
                        autre = autre.convertToFormat(FORMAT_IMAGE)
                        d2 = detail_tache(autre) if tache is not None else 1.0
                        n2, restes2 = personnes_restees(autre, annuler) if n else (0, [])
                        bv2 = baveux(autre)
                        tx2 = texte_reste(autre)
                        if __import__("os").environ.get("PIXANE_TRACE_FOND"):
                            print("autre tirage : taches floues", round(bv2, 4), "; texte resté", round(tx2, 4), flush=True)
                        lisible_pire = bv > fond.TACHES_FLOUES or tx > TEXTE_RESTE
                        if n2 < n or (n2 == n and (note_texte(bv2, tx2) < note_texte(bv, tx) if lisible_pire
                                                   else juste(d2) < juste(d))):
                            meilleur, restes_m = autre, restes2
            except Exception:                               # le moteur refuse : la première reste
                pass
            tous = restes_m + objets_restes(meilleur)
            # grand reste effacé par LaMa : proposition gardée seulement s'il n'y en a pas de propre (Photo montre
            # les autres d'abord ; elle reste la seule si toutes en ont besoin)
            return effacer_restes(meilleur, tous, annuler), not grand_reste(tous)

        nouveau = self.a_ia_nouveau_calque.isChecked()
        self._lancer(titre, True, fabriquer, png=png, apres=apres, duree="fond", controler=controler,
                     placer=lambda image: doc.etat_resultat_ia(titre, image, None, nouveau),
                     suite_auto=recettes.NB_FOND - 1)

    def _fond_sans_ia(self, doc, titre: str, rgb: np.ndarray, rempli: np.ndarray, opacite: np.ndarray, proteger):
        """Récupérer le fond quand tout ce qui est coché est du texte sur une couleur unie : posé tout de suite."""
        from .document import qimage_rgba
        out = rempli.copy()
        if proteger is not None and proteger.shape == out.shape[:2]:
            out[proteger] = rgb[proteger]
        a = np.where(np.any(out != rgb, axis=2), 255, opacite).astype(np.uint8)
        nouveau = self.a_ia_nouveau_calque.isChecked()
        self._appliquer_resultat(doc, qimage_rgba(np.dstack([out, a])), titre,
                                 lambda image: doc.etat_resultat_ia(titre, image, None, nouveau))
        self.statusBar().showMessage(tr("Texte enlevé sans IA : la couleur du fond a été prolongée. Ctrl+Z pour "
                                        "annuler."), 10000)

    def _fond_choisir(self, titre: str):
        """IA > Récupérer le fond sans sélection (fond_choix.py) : textes (PP-OCRv4) et personnes / objets (SAM 3.1)
        repérés, puis cochés dans une fenêtre (« Garder seulement le fond » : tout) ; ce qui est coché devient la
        sélection et Récupérer le fond l'enlève (Qwen, consigne nommant ce qui est coché) ; le reste est protégé."""
        import io
        import cv2
        from .dialogues import Attente
        from . import fond, fond_auto, fond_choix
        doc = self.doc
        rgb = np.ascontiguousarray(doc.rgb_pour_ia(doc.base_ia()))
        H, W = rgb.shape[:2]
        annuler = threading.Event()

        def calcul(progres):
            try:
                if not fond_auto.modele_texte_present():
                    fond_auto.telecharger_modele_texte()        # 4,7 Mo, une seule fois
                mots = fond_auto.mots(rgb)
            except Exception:                                 # pas d'internet, OpenCV… : sans le texte
                mots = []
            f = min(1.0, 1536 / max(H, W))
            sw, sh = max(16, int(W * f)), max(16, int(H * f))
            t = io.BytesIO()
            Image.fromarray(cv2_resize(rgb, (sw, sh)), "RGB").save(t, "PNG", compress_level=1)
            nom = self.moteur.envoyer_image(t.getvalue())
            p, sorties = recettes.objets(nom, fond_choix.OBJETS, (sw, sh), fond_choix.SEUILS, notes=True)
            trouves = []
            notes_sam: dict[int, list[float]] = {}
            for lib, d in self.moteur.executer(p, sorties, annuler, progres):
                parts = lib.split()
                if parts[0] == "note":
                    notes_sam[int(parts[1])] = fond_choix.note_de(d.decode("utf-8", "replace"))
                    continue
                if len(parts) < 2 or parts[1] == "1":           # masque vide mis en tête de chaque liste
                    continue
                mm = np.asarray(Image.open(io.BytesIO(d)).convert("L")) > 127
                if mm.mean() > 0.0002:
                    trouves.append((int(parts[0]), int(parts[1]) - 2,
                                    cv2_resize(mm.astype(np.uint8), (W, H), proche=True) > 0))
            # (note absente : ancien ComfyUI qui ne la donne pas ; l'objet est gardé, comme avant)
            lire = lambda k, i: notes_sam[k][i] if i < len(notes_sam.get(k, [])) else 1.0
            trouves = [(fond_choix.OBJETS[k], mm, lire(k, i)) for k, i, mm in trouves]
            sujet = None                                      # sujet principal, même sans nom dans la liste
            if recettes.detourage_disponible() and not annuler.is_set():
                try:
                    p, sorties = recettes.detourer(nom)
                    for _lib, d in self.moteur.executer(p, sorties, annuler):
                        mm = np.asarray(Image.open(io.BytesIO(d)).convert("L"))
                        sujet = cv2_resize((mm > 127).astype(np.uint8), (W, H), proche=True) > 0
                except Exception:                             # le détourage ne doit pas empêcher le reste
                    sujet = None
            possibles: list = []
            ombres: list = []
            notes: list = []
            liste = fond_choix.elements(rgb, trouves, mots, sujet, possibles, ombres, notes)
            if recettes.description_disponible():              # nom douteux : l'IA de description choisit
                for i, ((mot, mm), cands) in enumerate(zip(liste, possibles)):
                    if len(cands) < 2 or annuler.is_set():
                        continue
                    try:
                        c = fond.cadre(mm)
                        t = io.BytesIO()
                        Image.fromarray(fond.entoure(rgb, mm, c), "RGB").save(t, "PNG", compress_level=1)
                        p, sorties = recettes.quel_nom(self.moteur.envoyer_image(t.getvalue()), cands)
                        res = self.moteur.executer(p, sorties, annuler)
                        if res:
                            liste[i] = (fond_choix.choisir_nom(res[0][1].decode("utf-8", "replace"), cands), mm)
                    except Exception:                         # le nom reste celui du premier mot
                        pass
            return liste, ombres, notes

        attente = Attente(titre, self)
        attente.annuler.connect(annuler.set)
        explication = QLabel(tr("L'IA cherche dans l'image le texte, le sujet principal et {n} sortes d'éléments "
                                "(personnes, véhicules, animaux, objets de la rue, meubles…), une sorte après "
                                "l'autre : cela peut prendre 2 à 3 minutes. Ensuite, vous choisissez ce qu'il faut "
                                "enlever.", n=len(fond_choix.OBJETS)))
        explication.setWordWrap(True)
        attente.layout().insertWidget(2, explication)

        def ok(res):
            attente.hide()
            attente.deleteLater()
            if doc is self.doc:
                self._fond_choisi(titre, *res)

        def echec(message):
            attente.hide()
            attente.deleteLater()
            if message:
                QMessageBox.warning(self, titre, message)

        t = self._tache(calcul, ok, echec)
        t.progres.connect(attente.maj)
        t.lancer()
        attente.show()

    def _fond_choisi(self, titre: str, liste: list, ombres: list | None = None, notes: list | None = None):
        """Fenêtre de choix des éléments trouvés, puis Récupérer le fond sur ce qui est coché."""
        import cv2
        from . import fond_choix
        from .choix_personnes import ChoixPersonnes, union
        if not liste:
            QMessageBox.information(self, titre, tr(
                "Rien à enlever n'a été trouvé (ni texte, ni personne, ni objet). Sélectionne ce qu'il faut enlever, "
                "puis relance Récupérer le fond."))
            return
        mots = [m for m, _ in liste]
        masques = [k for _, k in liste]
        notes = notes if notes and len(notes) == len(liste) else [1.0] * len(liste)
        numeros: dict = {}
        noms = []
        for m in mots:
            numeros[m] = numeros.get(m, 0) + 1
            n = fond_choix.nom_affiche(m)
            noms.append(n if mots.count(m) == 1 else f"{n} {numeros[m]}")
        d = ChoixPersonnes(self.doc.base_ia(), masques, self, noms=noms,
                           coches=fond_choix.coches_au_depart(mots, notes), titre=titre,
                           info=tr("{n} élément(s) trouvé(s). Ce qui est coché (en rouge) sera enlevé et l'IA "
                                   "reconstruit le fond derrière. Au départ, seuls le texte, les personnes, les "
                                   "véhicules, les animaux et le chantier sont cochés ; les autres objets trouvés "
                                   "(poteaux, meubles…) sont proposés sans être cochés. « Garder seulement le fond » coche tout ; « Je "
                                   "choisis » décoche tout, puis clique dans l'image (ou dans la liste) sur ce qu'il "
                                   "faut enlever. Une chose oubliée : choisis « Seulement sélectionner », puis "
                                   "ajoute-la à la sélection avant de relancer Récupérer le fond.", n=len(masques)),
                           bouton=tr("Enlever ce qui est coché"), tout=tr("Garder seulement le fond"),
                           rien=tr("Je choisis"))
        if not d.exec():
            return
        coches = d.coches()
        if not any(coches):
            return
        if d.resultat() == "effacer" and fond_choix.trop_peu_de_decor([k for k, c in zip(masques, coches) if c]):
            r = QMessageBox.question(self, titre, tr(
                "Ce qui est coché couvre presque toute l'image : il reste trop peu de décor pour que l'IA devine le "
                "fond, et le résultat sera sans doute mauvais. Continuer quand même ? (« Non » : coche moins "
                "d'éléments, par exemple seulement le texte.)"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if r != QMessageBox.StandardButton.Yes:
                self._fond_choisi(titre, liste, ombres, notes)     # la fenêtre de choix revient
                return
        # objet tenu ou porté par ce qu'on enlève (guitare, sac à dos ; pas un meuble) : enlevé avec, sinon il flottait
        # seul (défaut 6)
        enleves = np.zeros(masques[0].shape, bool)
        for mm, c in zip(masques, coches):
            if c:
                enleves |= mm
        e = max(5, int(0.02 * max(enleves.shape))) | 1
        autour = cv2.dilate(enleves.astype(np.uint8), np.ones((e, e), np.uint8)) > 0
        # (une grande guitare tenue en travers, 5 % de l'image, restait flotter : essais du 09/12/2026 ; plus grande
        # que 3 %, elle doit toucher ce qu'on enlève sur une bonne part)
        coches = [c or (m in fond_choix.PORTES and (mm & autour).sum() > 0.15 * mm.sum() and mm.sum() <= 0.03 * mm.size
                        or m in fond_choix.PORTES and (mm & autour).sum() > 0.3 * mm.sum() and mm.sum() <= 0.12 * mm.size)
                  for m, mm, c in zip(mots, masques, coches)]
        w, h = self.doc.taille()
        # l'ombre ou le reflet d'un objet coché fait partie de ce qu'on enlève (sinon il était bouché à l'envoi mais
        # l'original revenait au recollage : le bas du reflet du bateau, défaut 8)
        avec_ombre = [k | o if (c and o is not None and o.shape == k.shape) else k
                      for k, c, o in zip(masques, coches, ombres or [None] * len(masques))]
        self._poser_selection(union(avec_ombre, coches, max(3.0, max(w, h) / 250)), titre)
        if d.resultat() != "effacer":
            self.statusBar().showMessage(tr("Éléments sélectionnés. Complète la sélection si besoin, puis IA > "
                                            "Récupérer le fond."), 8000)
            return
        enleves = np.zeros(masques[0].shape, bool)
        for mm, c in zip(masques, coches):
            if c:
                enleves |= mm
        gardes = np.zeros(masques[0].shape, np.uint8)
        hors_comble = np.zeros(masques[0].shape, bool)
        genants = fond_choix.coches_au_depart(mots, notes)
        for mm, m, c, gene in zip(masques, mots, coches, genants):   # un morceau d'un objet coché (le phare d'une voiture
            if not c and (mm & enleves).sum() <= 0.5 * mm.sum():   # pris pour une lampe, défaut 7) : pas protégé
                # protégés : seulement ce qui gêne d'habitude mais qu'on garde (personne, véhicule…). Les autres
                # objets, Qwen les garde de lui-même ; protégés, ils découpaient la zone refaite au ras des personnes
                # (contours, restes, un fauteuil à moitié caché recollé en forme sombre : défaut 6)
                if gene:
                    gardes |= mm.astype(np.uint8)
                # petits objets presque entièrement hors de ce qu'on enlève : seulement pas de comblement sur eux
                # (le coin d'une affiche posée à côté d'un musicien était redessiné en canapé, défaut 6) ; protégés
                # partout, ils découpaient la zone (coussins cernés, bouteille qui flotte)
                elif mm.sum() <= 0.05 * mm.size and (mm & autour).sum() <= 0.2 * mm.sum():
                    hors_comble |= mm
                    if m in fond_choix.PLATS:
                        gardes |= mm.astype(np.uint8)
        gardes[enleves] = 0                                    # ce qui est coché l'emporte (la route prise pour un
                                                               # « tapis » protégeait l'ombre de la voiture)
        for mm, m, c in zip(masques, mots, coches):          # texte coché posé sur une personne gardée : enlevé
            if c and m == fond_choix.TEXTE:                     # quand même (« VOL. 01 » sur un passant, défaut 3)
                gardes[mm] = 0
        self._fond_temoins = fond_choix.temoins(mots, masques, coches)
        self._fond_proteger = cv2.dilate(gardes, np.ones((5, 5), np.uint8)) > 0 if gardes.any() else None
        self._fond_hors_comble = hors_comble & ~enleves if hors_comble.any() else None
        # pas de recherche d'ombre au recollage : les ombres et reflets sont trouvés par SAM, ajoutés aux objets et
        # bouchés. Celle du recollage prenait une mer sombre éclaircie par Qwen pour une ombre et la recollait jusqu'au
        # bord du morceau envoyé (coupure droite, défaut 8 du 08/12/2026)
        self._fond_ombres_de = np.zeros(masques[0].shape, bool)
        texte = [k for k, m, c in zip(masques, mots, coches) if c and m == fond_choix.TEXTE]
        self._fond_boucher = union(texte, [True] * len(texte), max(3.0, max(w, h) / 250)) > 127 if texte else None
        taches = [o for o, c in zip(ombres or [], coches) if c and o is not None and o.any()]
        if taches:                                             # ombres et reflets bouchés aussi : Qwen les recopiait
            b = union(taches, [True] * len(taches), max(3.0, max(w, h) / 250)) > 127
            self._fond_boucher = b if self._fond_boucher is None else self._fond_boucher | b
        self._fond_consigne = fond_choix.consigne([m for m, c in zip(mots, coches) if c],
                                                  [k for k, c in zip(masques, coches) if c], bool(taches))
        self._fond_elements = [(m, k, o is not None and o.any())
                               for m, k, c, o in zip(mots, avec_ombre, coches, ombres or [None] * len(mots)) if c]
        import os
        if os.environ.get("PIXANE_TRACE_FOND"):                # essais : ce qui a été coché
            print("cochés :", [(m, int(k.sum())) for m, k, c in zip(mots, masques, coches) if c], flush=True)
        self.ia_recuperer_fond()

    # ---------------------------------------------------------- Flux Kontext : coloriser, lumière
    def _kontext_present(self, titre: str) -> bool:
        if recettes.restauration_disponible():
            return True
        QMessageBox.information(self, titre, tr(
            "Cette action a besoin du modèle Flux Kontext (11,9 Go), qui n'est pas installé. Menu IA > Installer "
            "le moteur IA permet de l'ajouter (case « Flux Kontext »)."))
        return False

    def _kontext(self, titre: str, consigne: str, nom_calque: str, suffixe: str, finir=None, entier: bool = False,
                 cadrage: float | None = None):
        """Consigne toute prête (en anglais) envoyée à Flux Kontext, comme « Modifier avec une consigne » : sur la
        sélection s'il y en a une, sinon sur toute l'image. finir(original, résultat) -> résultat (RGB uint8, image
        entière) : retouche de Pixane sur chaque proposition (Coloriser : seulement la couleur de l'IA). cadrage :
        ressemblance minimale des contours (modifier_ia.meme_cadrage) ; en dessous, la proposition est écartée
        (Flux Kontext recompose parfois l'image : visage recadré, titre perdu)."""
        from . import modifier_ia
        from .document import masque
        doc = self.doc
        zone = None if doc.selection_vide() else masque(doc.selection).copy()
        prep = modifier_ia.preparer(doc, zone, self.a_ia_nouveau_calque.isChecked())
        prep.entier = entier
        visible = tableau(doc.image.convertToFormat(FORMAT_IMAGE))
        self._lancer(titre, False, lambda nom: recettes.restaurer(nom, prep.taille, texte=consigne),
                     png=prep.png, apres=lambda img: self._kontext_fini(prep, img, visible, finir),
                     controler=None if cadrage is None else
                     (lambda img, annuler, progres: (img, modifier_ia.meme_cadrage(prep, img) >= cadrage)),
                     placer=lambda image: modifier_ia.etat(doc, prep, image, nom_calque),
                     vue=lambda img: modifier_ia.vue(prep, img, visible), nom_calque=nom_calque, suffixe=suffixe)

    @staticmethod
    def _kontext_fini(prep, img: QImage, visible: np.ndarray, finir) -> QImage:
        from . import modifier_ia
        from .document import qimage_rgba
        complete = modifier_ia.image_complete(prep, img)
        if finir is None:
            return complete
        r = tableau(complete.convertToFormat(FORMAT_IMAGE))
        if r.shape[:2] != visible.shape[:2]:
            return complete
        out = r.copy()
        x, y, l, h = prep.rect                  # le morceau traité seulement : le reste, resté pareil, fausserait la remise en face
        m = (slice(y, y + h), slice(x, x + l), slice(0, 3))
        out[m] = finir(np.ascontiguousarray(visible[m]), np.ascontiguousarray(r[m]))
        return qimage_rgba(np.ascontiguousarray(out))

    @staticmethod
    def _couleur_seule(original: np.ndarray, resultat: np.ndarray) -> np.ndarray:
        """Coloriser : la lumière et les détails de la photo, la couleur de l'IA (espace Lab). Flux Kontext change un peu
        les visages et les détails, et décale ou zoome souvent toute l'image : elle est d'abord remise en face de la
        photo (sinon liseré de couleur au bord des formes, 30/12/2026). Un filtre guidé par les contours a
        été mesuré : moins bon qu'un petit flou de la couleur une fois l'image en place."""
        import cv2
        from . import fond
        resultat = fond.en_face(original, resultat)
        o = cv2.cvtColor(original.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
        r = cv2.cvtColor(resultat.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
        ab = cv2.GaussianBlur(r[..., 1:], (0, 0), 1.0)
        lab = np.dstack([o[..., 0], ab]).astype(np.float32)
        return np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB) * 255 + 0.5, 0, 255).astype(np.uint8)

    def ia_coloriser(self):
        titre = tr("Coloriser")
        if self.doc and self._verifier_verrou(titre) and self._kontext_present(titre):
            self._kontext(titre, recettes.TEXTE_COLORISER_SEUL, tr("Colorisé"), tr("_colorise"),
                          finir=self._couleur_seule, entier=True, cadrage=0.7)

    def ia_lumiere(self):
        titre = tr("Changer la lumière")
        if not self.doc or not self._verifier_verrou(titre) or not self._kontext_present(titre):
            return
        cle = choix_exemple.choisir(self, titre, tr("Nouvelle lumière :"), noms_lumieres(), "lumiere",
                                    self.reglages.value("lumiere_style", "doree"))
        if cle is None:
            return
        self.reglages.setValue("lumiere_style", cle)
        self._kontext(titre, recettes.TEXTE_LUMIERE.format(lumiere=recettes.LUMIERES[cle]), tr("Lumière"),
                      tr("_lumiere"), entier=True, cadrage=0.5)

    # ---------------------------------------------------------- supprimer les personnes
    def ia_supprimer_personnes(self):
        """IA > Supprimer les personnes : SAM 3.1 trouve chaque personne, on coche celles à effacer (pas le sujet
        principal, au départ), puis Effacer reconstruit le fond derrière elles."""
        titre = tr("Supprimer les personnes")
        if not self.doc or not self._sam_present(titre) or not self._verifier_verrou(titre):
            return

        def suite(cartes):
            masques = [c > 127 for c in cartes]
            masques = [m for m in masques if m.mean() > 0.0002]
            if not masques:
                QMessageBox.information(self, titre, tr("Aucune personne trouvée dans cette image."))
                return
            from .choix_personnes import ChoixPersonnes, union
            d = ChoixPersonnes(self.doc.base_ia(), masques, self)
            if not d.exec():
                return
            coches = d.coches()
            if not any(coches):
                return
            w, h = self.doc.taille()
            self._poser_selection(union(masques, coches, max(3.0, max(w, h) / 250)), titre)
            if d.resultat() == "effacer":     # fond retrouvé par Qwen-Image-Edit s'il est là (bien meilleur)
                if recettes.fond_disponible() and recettes.description_disponible():
                    import cv2
                    gardees = np.zeros(masques[0].shape, np.uint8)
                    for mm, c in zip(masques, coches):
                        if not c:
                            gardees |= mm.astype(np.uint8)
                    self._fond_proteger = cv2.dilate(gardees, np.ones((5, 5), np.uint8)) > 0 if gardees.any() else None
                    # une phrase par personne, placée dans l'image (comme Récupérer le fond sans sélection) : avec
                    # une seule consigne générale, Qwen gardait les 4 membres d'un groupe et changeait le décor
                    # derrière eux (essais du 08/12/2026)
                    from . import fond_choix
                    choisies = [m for m, c in zip(masques, coches) if c]
                    self._fond_consigne = fond_choix.consigne(["person"] * len(choisies), choisies)
                    self._fond_elements = [("person", m, False) for m in choisies]
                    self._fond_ombres_de = np.zeros(masques[0].shape, bool)
                    self.ia_recuperer_fond()
                else:
                    self.ia_effacer()
            else:
                self.statusBar().showMessage(tr("Personnes sélectionnées. Complète la sélection si besoin (Sélection "
                                                "d'objet, Maj + clic), puis IA > Effacer."), 8000)
        self._carte_ia(titre, recettes.personnes, suite, toutes=True, vide_ok=True)

    # ---------------------------------------------------------- retouche portrait
    def ia_portrait(self):
        """IA > Retouche portrait : SAM 3.1 trouve le visage, les yeux, les dents… ; peau lissée (grain gardé),
        yeux éclaircis, dents blanchies, avec un aperçu en direct, dans le calque choisi."""
        from . import portrait
        titre = tr("Retouche portrait")
        if not self.doc or not self._verifier_pixels(titre) or not self._sam_present(titre):
            return

        def suite(cartes):
            parties = dict(zip([nom for nom, _t in recettes.PARTIES_VISAGE], cartes))
            if "visage" not in parties or (parties["visage"] > 127).mean() < 0.0005:
                QMessageBox.information(self, titre, tr("Aucun visage trouvé dans cette image."))
                return
            z = portrait.zones(parties)
            depart = {k: int(self.reglages.value("portrait_" + k, v)) for k, v in portrait.DEPART.items()}
            panneau = portrait.panneau_portrait()(depart, {})

            def calcul(a, p):
                for k, v in p.items():
                    self.reglages.setValue("portrait_" + k, v)
                return portrait.retoucher(a, z, p)
            self._dialogue_pixels(titre, panneau, dict(portrait.NEUTRES), calcul)
        self._carte_ia(tr("Recherche du visage"), recettes.visage, suite, toutes=True)

    # ---------------------------------------------------------- créer une image d'après un texte
    def ia_creer(self):
        """IA > Créer une image d'après un texte (Flux Schnell) : une nouvelle image, ou un nouveau calque de l'image
        ouverte, à sa taille. Plusieurs propositions ; « Partir de celle-ci » pour des variantes."""
        titre = tr("Créer une image d'après un texte")
        if not recettes.schnell_disponible():
            QMessageBox.information(self, titre, tr(
                "Cette action a besoin du modèle Flux Schnell, qui n'est pas installé. Menu IA > Installer le moteur "
                "IA permet de l'ajouter (case « Flux Schnell »)."))
            return
        from .consigne import DialogueConsigne
        from .document import Document
        d = DialogueConsigne(self, nb=recettes.NB_CREER, creer=True, image_ouverte=self.doc is not None)
        if not d.exec():
            return
        texte, nb = d.consigne(), d.nombre()
        if d.nouvelle_image() or self.doc is None:
            w, h = d.taille()
            fond = QImage(w, h, QImage.Format_ARGB32_Premultiplied)
            fond.fill(QColor(255, 255, 255))
            doc = Document(fond)
            doc.nom = tr("Image créée")
            self._installer_document(doc)
            self._actualiser()
            placer = lambda image: doc.etat_calque_modifie(0, image=image.convertToFormat(
                QImage.Format_ARGB32_Premultiplied), nom=tr("Image créée"))
        else:
            doc = self.doc
            placer = lambda image: doc.etat_nouveau_calque(image, tr("Image créée"))
        taille = doc.taille()
        self._lancer(titre, False, lambda nom: recettes.creer(texte, taille, nb=nb), placer=placer,
                     vue=lambda img: img, nom_calque=tr("Image créée"), suffixe=tr("_creee"), duree="creer",
                     variante=lambda nom, force: recettes.creer(texte, taille, nb=nb, image=nom,
                                                                force=min(0.9, max(0.3, force))))

    # ---------------------------------------------------------- flou selon la profondeur
    def ia_flou_profondeur(self):
        titre = tr("Flou selon la profondeur")
        if not self.doc or not self._verifier_pixels(titre):
            return
        if not recettes.profondeur_disponible():
            QMessageBox.information(self, titre, tr(
                "Cette action a besoin du modèle Depth Anything 3 (137 Mo), qui n'est pas installé. Menu IA > "
                "Installer le moteur IA permet de l'ajouter (case « Flou selon la profondeur »)."))
            return

        avec_sujet = recettes.detourage_disponible()

        def suite(cartes):
            carte = cartes[0]
            sujet = cartes[1].astype(np.float32) / 255 if len(cartes) > 1 else None
            prof = carte.astype(np.float32) / 255
            rgba = tableau(self.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE))
            w, h = self.doc.taille()
            # point net de départ : le plus proche (le sujet, en général)
            ys, xs = np.nonzero(prof >= np.percentile(prof, 97))
            neutres = {"x": int(np.median(xs)) if len(xs) else w // 2, "y": int(np.median(ys)) if len(ys) else h // 2,
                       "flou": 0, "zone": 15, "arriere": False, "sujet": True, "traits": []}
            depart = dict(neutres, flou=int(self.reglages.value("profondeur_flou", 20)))
            petite = prof
            if max(w, h) > 700:                       # la carte montrée dans le panneau : réduite
                k = 700 / max(w, h)
                petite = np.asarray(Image.fromarray(carte).resize((max(1, round(w * k)), max(1, round(h * k))),
                                                                  Image.BILINEAR), np.float32) / 255
            panneau = panneau_profondeur(rgba, petite, sujet is not None)(depart, {})

            def calcul(a, p):
                self.reglages.setValue("profondeur_flou", p.get("flou", 20))
                return flou_profondeur(a, prof, p, sujet, texte)
            # titres et textes posés sur la photo (pochette) : gardés nets, ils ne sont pas dans le décor (essais du
            # 08/12/2026 : « HAVANA » devenait illisible)
            texte = lettres_nettes(rgba[..., :3])
            self._dialogue_pixels(titre, panneau, neutres, calcul)
        self._carte_ia(tr("Calcul de la profondeur"), lambda nom: recettes.profondeur(nom, sujet=avec_sujet), suite,
                       toutes=True)
