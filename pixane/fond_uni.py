"""Effacer sur un fond propre (uni, dégradé doux, avec ou sans grain) : le fond autour de la zone est mesuré et prolongé
dans la zone, sans IA. L'IA (LaMa, Flux) y laisse presque toujours une trace : une tache un peu plus claire ou plus
saturée, un reste de halo autour des lettres.

- analyser(rgb, zone) : Fond (le fond prolongé, le grain, la zone avec son halo), ou None si le fond n'est pas propre ;
- Fond.remplir(rgb) : l'image avec la zone remplie ;
- Fond.corriger(rgb) : un résultat d'IA dont la couleur est ramenée à celle du fond (sa texture est gardée), sauf s'il
  a dessiné autre chose que du fond."""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

HALO_MAXI = 14          # px : largeur du halo cherchée autour de la zone
HALO_ECART = 45         # au-delà de cet écart avec le fond (0..255), ce n'est plus un halo mais un objet voisin
PART_MINI = 0.55        # part du tour de la zone qui doit être du fond
PLAQUE_ECART = 22.0      # lettres_plaque() : écart (0..255) avec la couleur du panneau au-delà duquel c'est une lettre
PLAQUE_PART = 0.35       # part du cadre du mot qui doit être de la couleur du panneau
GRAND = 0.02             # _remplir_plaque() : zone plus épaisse que 2 % du grand côté de l'image (de part et d'autre)
APLAT_ECART = 16.0      # aplats() : écart maximal (0..255) du tour d'une lettre avec sa couleur médiane
ECART_MAXI = 5.0        # écart typique (0..255) entre le fond mesuré et ses pixels : au-delà, fond pas assez propre


@dataclass
class Fond:
    rect: tuple                  # (x0, y0, x1, y1) du morceau étudié
    lisse: np.ndarray            # (h, w, 3) float32 : le fond sans son grain, sur tout le morceau
    zone: np.ndarray             # (h, w) bool : zone à remplir (sélection, son bord et son halo)
    sigma: np.ndarray            # grain : écart type par couche
    flou: float                  # grain : étendue (0 = pixel par pixel)

    def poids(self) -> np.ndarray:
        """0..1 : zone à remplir, bord fondu sur 2 px."""
        return np.clip(cv2.GaussianBlur(self.zone.astype(np.float32), (0, 0), 1.2) * 2, 0, 1)

    def elargie(self, W: int, H: int) -> np.ndarray:
        """(H, W) uint8 0..255 : la zone avec son halo, dans l'image entière."""
        x0, y0, x1, y1 = self.rect
        m = np.zeros((H, W), np.uint8)
        m[y0:y1, x0:x1] = self.zone * np.uint8(255)
        return m

    def grain(self, graine: int = 0) -> np.ndarray:
        h, w = self.zone.shape
        rng = np.random.default_rng(graine)
        commun = rng.standard_normal((h, w, 1)).astype(np.float32)
        propre = rng.standard_normal((h, w, 3)).astype(np.float32)
        b = commun * 0.8 + propre * 0.6                    # surtout de la luminosité, un peu de couleur
        if self.flou > 0.2:
            b = cv2.GaussianBlur(b, (0, 0), self.flou)
            b /= max(1e-6, float(b.std()))
        return b * self.sigma

    def remplir(self, rgb: np.ndarray, graine: int = 0) -> np.ndarray:
        x0, y0, x1, y1 = self.rect
        k = self.poids()[..., None]
        out = rgb.copy()
        m = rgb[y0:y1, x0:x1].astype(np.float32)
        tramage = np.random.default_rng(graine + 1).random(m.shape, dtype=np.float32) - 0.5
        # (sans tramage un dégradé doux ferait des bandes ; un vrai aplat reste parfaitement uni)
        plat = float(np.ptp(self.lisse[self.zone], axis=0).max()) < 0.8 and self.sigma.max() < 0.3
        n = self.lisse + self.grain(graine) + (0 if plat else tramage)
        out[y0:y1, x0:x1] = np.clip(m * (1 - k) + n * k + 0.5, 0, 255).astype(np.uint8)
        return out

    def corriger(self, rgb: np.ndarray, origine: np.ndarray | None = None) -> np.ndarray:
        """origine : la photo avant l'IA, remise autour de la zone (l'IA déborde un peu et y laisse un contour)."""
        x0, y0, x1, y1 = self.rect
        m = rgb[y0:y1, x0:x1].astype(np.float32)
        ecart = np.abs(m - self.lisse).max(axis=2)[self.zone]
        if ecart.size == 0 or np.percentile(ecart, 95) > 30 + 3 * float(self.sigma.max()):
            return rgb                                         # l'IA a dessiné autre chose que du fond : on la garde
        k = self.poids()[..., None]
        fin = m - cv2.GaussianBlur(m, (0, 0), 3.0)             # sa texture fine, sur la couleur du fond
        maxi = 3 * np.maximum(self.sigma, 0.4)
        n = self.lisse + np.clip(fin, -maxi, maxi)
        out = rgb.copy()
        if origine is not None:
            out, m = origine.copy(), origine[y0:y1, x0:x1].astype(np.float32)
        out[y0:y1, x0:x1] = np.clip(m * (1 - k) + n * k + 0.5, 0, 255).astype(np.uint8)
        return out

    def ombre_douce(self, rgb: np.ndarray) -> np.ndarray:
        """(h, w) bool, dans rect : ombre pâle au sol reliée à la zone (un peu plus sombre que le fond, sans bord net,
        sans couleur vive). SAM ne la voit pas toujours : un bout en restait (danseur de C+C, 12/12/2026)."""
        x0, y0, x1, y1 = self.rect
        m = cv2.GaussianBlur(rgb[y0:y1, x0:x1].astype(np.float32), (0, 0), 1.0)
        d = self.lisse - m
        s = 3 * float(self.sigma.max())
        pale = (d.max(axis=2) > 2.5 + s) & (d.min(axis=2) > -2 - s) & (d.max(axis=2) < 75) \
            & (d.max(axis=2) - d.min(axis=2) < 40)
        g = m.mean(axis=2)
        net = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(g, cv2.CV_32F, 0, 1) / 8) > 14
        z = cv2.dilate(self.zone.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        _n, lab = cv2.connectedComponents(((pale & ~net) | z).astype(np.uint8))
        relies = np.unique(lab[z])
        o = np.isin(lab, relies[relies > 0]) & pale & ~self.zone
        if o.sum() < 30 or o.sum() > 0.8 * self.zone.sum():        # trop grand : un dégradé du décor, pas une ombre
            return np.zeros_like(self.zone)
        return cv2.dilate(o.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (d.max(axis=2) < 75) & ~self.zone

    def finir(self, rgb: np.ndarray, origine: np.ndarray, autres: np.ndarray) -> np.ndarray:
        """Objet enlevé d'un fond uni : son ombre pâle remplacée par le fond, et la photo d'origine remise tout autour
        (aucun fondu n'est utile sur un fond uni : il dessinait un fin contour de la personne et débordait sur le
        panneau d'à côté). autres : (H, W) bool, ce qui est enlevé d'autre, à ne pas remettre."""
        x0, y0, x1, y1 = self.rect
        ombre = self.ombre_douce(origine) & ~autres[y0:y1, x0:x1]
        o, m = origine[y0:y1, x0:x1], rgb[y0:y1, x0:x1].copy()
        # tout près seulement, et jamais un morceau qui touche la zone : un bout de la personne mal découpé reviendrait
        loin = cv2.distanceTransform(1 - self.zone.astype(np.uint8), cv2.DIST_L2, 5)
        pas_fond = np.abs(o.astype(np.float32) - self.lisse).max(axis=2) > 4 + 3 * float(self.sigma.max())
        _n, lab = cv2.connectedComponents((pas_fond & ~self.zone & ~ombre).astype(np.uint8))
        touche = np.unique(lab[(loin > 0) & (loin <= 6)])
        a_part = pas_fond & (lab > 0) & ~np.isin(lab, touche[touche > 0])
        garder = (loin > 1.5) & (loin <= max(48, 0.05 * max(rgb.shape[:2]))) & (~pas_fond | a_part) & ~ombre \
            & ~autres[y0:y1, x0:x1]
        m[garder] = o[garder]
        if ombre.any():
            m[ombre] = np.clip(self.lisse + self.grain(2) + 0.5, 0, 255).astype(np.uint8)[ombre]
        out = rgb.copy()
        out[y0:y1, x0:x1] = m
        return out


def _base(xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    return np.stack([np.ones_like(xs), xs, ys, xs * xs, xs * ys, ys * ys], axis=-1)


def _ajuster(rgb: np.ndarray, xs, ys):
    """Surface douce (degré 2) par couche, en ignorant ce qui n'est pas du fond -> (coefficients, bons)."""
    b = _base(xs, ys)
    ecart = np.abs(rgb - np.median(rgb, axis=0)).max(axis=1)      # départ : la couleur la plus fréquente autour
    poids = ecart <= max(12.0, np.percentile(ecart, 60))
    coef = None
    for _ in range(8):
        if poids.sum() < 30:
            return None
        coef, *_r = np.linalg.lstsq(b[poids], rgb[poids], rcond=None)
        r = np.abs(rgb - b @ coef).max(axis=1)
        s = 1.4826 * np.median(r[poids]) + 0.3
        n = r <= max(2.5, 3.2 * s)
        if (n == poids).all():
            break
        poids = n
    return coef, poids


def analyser(rgb: np.ndarray, zone: np.ndarray, vide: np.ndarray | None = None) -> Fond | None:
    """rgb : (H, W, 3) uint8 ; zone : (H, W) bool, ce qu'il faut effacer ; vide : pixels sans photo (transparents), à
    ne pas prendre pour du fond."""
    H, W = zone.shape
    if not zone.any() or zone.mean() > 0.8:
        return None
    ys, xs = np.nonzero(zone)
    bx0, by0, bx1, by1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    marge = int(min(160, max(28, 0.35 * min(bx1 - bx0, by1 - by0) + 12)))
    x0, y0, x1, y1 = max(0, bx0 - marge), max(0, by0 - marge), min(W, bx1 + marge), min(H, by1 + marge)
    m = rgb[y0:y1, x0:x1].astype(np.float32)
    z = zone[y0:y1, x0:x1]
    h, w = z.shape
    zu = z.astype(np.uint8)
    bord = cv2.dilate(zu, np.ones((5, 5), np.uint8)) > 0          # bord adouci de l'objet
    loin = cv2.distanceTransform(1 - zu, cv2.DIST_L2, 5)
    autour = (loin <= marge) & ~bord
    if vide is not None:
        autour &= ~vide[y0:y1, x0:x1]
    iy, ix = np.nonzero(autour)
    if len(iy) < 200:
        return None
    if len(iy) > 60000:
        c = np.random.default_rng(0).choice(len(iy), 60000, replace=False)
        iy, ix = iy[c], ix[c]
    r = _ajuster(m[iy, ix], (ix / w * 2 - 1).astype(np.float32), (iy / h * 2 - 1).astype(np.float32))
    if r is None or r[1].mean() < PART_MINI:
        return None
    coef, bons = r
    gy, gx = np.mgrid[0:h, 0:w]
    surface = (_base((gx / w * 2 - 1).astype(np.float32), (gy / h * 2 - 1).astype(np.float32))
               .reshape(-1, 6) @ coef).reshape(h, w, 3).astype(np.float32)
    reste = m - surface
    e = np.abs(reste).max(axis=2)
    s = 1.4826 * float(np.median(np.abs(reste[iy[bons], ix[bons]]).max(axis=1)))
    if s > ECART_MAXI:
        return None
    # du fond sur presque tous les côtés de la zone : sinon il serait inventé
    fond = autour & (e <= max(3.0, 3.5 * s))
    tour = autour & (loin <= 14)
    cotes = [c for c in (tour & (gy < by0 - y0), tour & (gy >= by1 - y0), tour & (gx < bx0 - x0),
                         tour & (gx >= bx1 - x0)) if c.sum() > 30]
    if sum(fond[c].mean() > 0.4 for c in cotes) < min(3, len(cotes)):
        return None
    # halo : écart léger, relié à la zone, à quelques px ; un objet voisin net garde son bord
    ed = np.abs(cv2.GaussianBlur(reste, (0, 0), 1.0)).max(axis=2)
    voisin = cv2.dilate(((e >= HALO_ECART) & (loin > 3)).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    possible = (loin <= HALO_MAXI) & ~z & (ed > max(1.6, 1.2 * s)) & (ed < HALO_ECART) & ~voisin
    graine = loin <= 1.5
    _n, lab = cv2.connectedComponents((possible | graine).astype(np.uint8))
    relies = np.unique(lab[graine])
    halo = cv2.morphologyEx((possible & np.isin(lab, relies[relies > 0])).astype(np.uint8), cv2.MORPH_CLOSE,
                            np.ones((3, 3), np.uint8)) > 0
    cible = z | (halo & ~voisin) | ((loin <= 2.5) & ~voisin)
    # petites variations que la surface ne suit pas (dégradé de ciel…) : reprises du fond tout autour
    vrai = (fond & ~(cv2.dilate(cible.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).astype(np.float32)
    corr = np.zeros_like(reste)
    pris = np.zeros((h, w, 1), np.float32)
    borne = np.clip(reste, -3 * s - 3, 3 * s + 3) * vrai[..., None]
    for sig in (max(6.0, marge / 8), max(16.0, marge / 2), max(40.0, marge * 1.5)):
        p = cv2.GaussianBlur(vrai, (0, 0), sig)[..., None]
        c = np.clip(p * 4, 0, 1) * (1 - pris)
        corr += c * cv2.GaussianBlur(borne, (0, 0), sig) / np.maximum(p, 1e-4)
        pris += c
    lisse = surface + corr
    # grain : ce qui reste du fond une fois le lisse retiré
    g = m - lisse
    pixels = g[vrai > 0.5]
    if len(pixels) < 50:
        return None
    sigma = np.clip(pixels.std(axis=0), 0, 12).astype(np.float32)
    ok = (vrai[:, 1:] > 0.5) & (vrai[:, :-1] > 0.5)
    a, b = g[:, 1:][ok].mean(axis=1), g[:, :-1][ok].mean(axis=1)
    cor = float(np.corrcoef(a, b)[0, 1]) if len(a) > 50 and a.std() > 1e-3 and b.std() > 1e-3 else 0.0
    flou = 0.0 if cor < 0.1 else min(1.6, 0.5 / float(np.sqrt(-np.log(min(0.98, cor)))))
    return Fond((x0, y0, x1, y1), lisse, cible, sigma, flou)


def tout_autour(rgb: np.ndarray, fond: Fond, ecart: float = 18.0, part: float = 0.97) -> bool:
    """Tout le tour de la zone est du fond (rien d'autre ne la touche) : le fond prolongé peut la remplir sans risque.
    Récupérer le fond s'en sert pour le texte : un titre qui traverse une silhouette ou touche une photo ne doit pas
    être rempli d'aplat (la silhouette était coupée d'une bande, essais du 09/12/2026)."""
    x0, y0, x1, y1 = fond.rect
    z = fond.zone.astype(np.uint8)
    e = max(7, int(0.01 * max(rgb.shape[:2]))) | 1
    tour = (cv2.dilate(z, np.ones((e, e), np.uint8)) > 0) & ~fond.zone
    if tour.sum() < 50:
        return False
    d = np.abs(rgb[y0:y1, x0:x1].astype(np.float32) - fond.lisse).max(axis=2)[tour]
    return float((d <= ecart + 3 * float(fond.sigma.max())).mean()) >= part


def _pave(formes: np.ndarray, cadre: int) -> bool:
    """Une forme pleine et large (une enseigne entière, un écriteau) : pas une lettre (néons, 13/12/2026)."""
    n, _lab, st, _c = cv2.connectedComponentsWithStats(formes.astype(np.uint8))
    for i in range(1, n):
        w, h, a = st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT], st[i, cv2.CC_STAT_AREA]
        if a > 0.12 * cadre and a > 0.75 * w * h and w > 1.2 * h:
            return True
    return False


def lettres_plaque(rgb: np.ndarray, mot: np.ndarray, autres: np.ndarray | None = None) -> np.ndarray | None:
    """Lettres d'un mot écrit sur un panneau de couleur unie (bool, taille de l'image), ou None si le mot n'est pas dans
    ce cas. Le bord ajouté d'habitude pour les halos débordait sur le cadre d'un petit panneau : plus rien n'était uni,
    et l'IA redessinait les panneaux de travers (panneaux routiers, 13/12/2026). Ici, dans le cadre du mot seulement :
    la couleur la plus fréquente est celle du panneau, le reste ce sont les lettres. Ce qui touche le bord du cadre
    (filet du panneau) n'en est pas. autres : cadres des autres mots (lignes serrées qui se chevauchent)."""
    ys, xs = np.nonzero(mot)
    if len(xs) < 60:
        return None
    H, W = mot.shape
    g = max(8, (ys.max() - ys.min() + 1) // 2)              # assez autour pour voir ce qui dépasse du cadre du mot
    x0, y0, x1, y1 = max(0, xs.min() - g), max(0, ys.min() - g), min(W, xs.max() + g + 1), min(H, ys.max() + g + 1)
    b = mot[y0:y1, x0:x1]
    m = rgb[y0:y1, x0:x1].astype(np.float32)
    q = (m[b] // 16).astype(np.int32)
    code = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    v, n = np.unique(code, return_counts=True)
    coul = np.median(m[b][code == v[n.argmax()]], axis=0)
    # lettres très grasses : elles couvrent plus que le panneau, et c'est lui qui était pris pour les lettres (trous des
    # « D » et des « O » bouchés, mot gardé). Le tour du cadre du mot, lui, est presque tout de la couleur du panneau
    liser = b & ~(cv2.erode(b.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=0) > 0)
    if liser.sum() >= 40:
        cb = np.median(m[liser], axis=0)
        if (np.abs(cb - coul).max() > 2 * PLAQUE_ECART
                and float((np.abs(m[liser] - cb).max(axis=1) <= PLAQUE_ECART).mean()) >= 0.6):
            coul = cb
    for _ in range(2):                                       # la couleur du panneau, sans les bords de lettres
        pres = np.abs(m - coul).max(axis=2) <= PLAQUE_ECART
        if (pres & b).sum() < PLAQUE_PART * b.sum():
            return None
        coul = np.median(m[pres & b], axis=0)
    d = np.abs(m - coul).max(axis=2)
    lt = b & (d > PLAQUE_ECART)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    bord = b & ~(cv2.erode(b.astype(np.uint8), k(1), borderValue=0) > 0)
    if autres is not None:
        bord &= ~autres[y0:y1, x0:x1]
    # une forme qui dépasse surtout hors du cadre du mot (filet du panneau, ligne voisine, pictogramme) : pas ses lettres
    _nb, lab = cv2.connectedComponents((d > PLAQUE_ECART).astype(np.uint8))
    tailles, dedans = np.bincount(lab.ravel()), np.bincount(lab[b], minlength=int(lab.max()) + 1)
    ailleurs = np.nonzero(dedans < 0.75 * np.maximum(tailles, 1))[0]
    voisin = np.isin(lab, ailleurs[ailleurs > 0])
    lt &= ~voisin
    bord &= ~voisin
    if lt.sum() < 30 or lt.sum() > 0.6 * b.sum() or float(np.median(d[lt])) < 50:
        return None                                          # pas de lettres, ou trop peu contrastées
    if _pave(lt & (d > 0.6 * np.median(d[lt])), int(b.sum())):
        return None
    # le reste du bord du cadre du mot est de la couleur du panneau : aucune lettre ni décor ne le traverse
    if bord.sum() < 10 or float((d[bord] <= 1.5 * PLAQUE_ECART).mean()) < 0.93:
        return None
    # pas de halo ni de lueur : la couleur tout près des lettres est déjà celle du panneau
    u = lt.astype(np.uint8)
    pres_l = (cv2.dilate(u, k(4)) > 0) & ~(cv2.dilate(u, k(2)) > 0) & b & ~voisin
    if pres_l.sum() < 20 or float(np.median(d[pres_l])) > 0.6 * PLAQUE_ECART:
        return None
    out = np.zeros((H, W), bool)
    out[y0:y1, x0:x1] = (cv2.dilate(u, k(2)) > 0)            # bord adouci des lettres
    return out


def _symbole_plaque(rgb: np.ndarray, t: np.ndarray, mot: np.ndarray) -> np.ndarray | None:
    """Petit symbole pris pour du texte, à côté d'un mot déjà effacé du même panneau (l'usine d'un panneau routier,
    13/12/2026) : ses formes pleines, d'après la couleur du panneau prise contre le mot ; None sinon. Confié à l'IA, il
    laissait une trace granuleuse, abîmait les panneaux voisins et coûtait un calcul entier."""
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    ys, xs = np.nonzero(t)
    ym = np.nonzero(mot)[0]
    if len(xs) < 30 or not len(ym):
        return None
    haut = ym.max() - ym.min() + 1
    g = max(8, int(haut))
    H, W = t.shape
    if ys.max() - ys.min() + 1 > 3 * haut or xs.max() - xs.min() + 1 > 4 * haut:
        return None                                          # bien plus grand que le mot : pas un symbole à côté
    x0, y0, x1, y1 = max(0, xs.min() - g), max(0, ys.min() - g), min(W, xs.max() + g + 1), min(H, ys.max() + g + 1)
    b, v = t[y0:y1, x0:x1], mot[y0:y1, x0:x1].astype(np.uint8)
    tour = (cv2.dilate(v, k(3)) > 0) & ~(v > 0) & ~b
    if tour.sum() < 20:
        return None                                          # le mot n'est pas juste à côté
    m = rgb[y0:y1, x0:x1].astype(np.float32)
    coul = np.median(m[tour], axis=0)
    d = np.abs(m - coul).max(axis=2)
    if float((d[tour] <= PLAQUE_ECART).mean()) < 0.7:
        return None
    _n, lab = cv2.connectedComponents(((d > PLAQUE_ECART) & ~(v > 0)).astype(np.uint8))
    tailles, dedans = np.bincount(lab.ravel()), np.bincount(lab[b], minlength=int(lab.max()) + 1)
    siens = np.nonzero((dedans >= 0.95 * tailles) & (tailles >= 6))[0]
    f = np.isin(lab, siens[siens > 0]).astype(np.uint8)
    if f.sum() < 30:
        return None
    contours, _h = cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(f, contours, -1, 1, -1)                 # le dessin sombre à l'intérieur part avec
    out = np.zeros((H, W), bool)
    out[y0:y1, x0:x1] = cv2.dilate(f, k(2)) > 0
    return out


EPAISSE = 6.0            # px : zone plus épaisse (de part et d'autre) remplie en rejoignant son tour


def _rejoindre(m: np.ndarray, connus: np.ndarray, z: np.ndarray, doux: np.ndarray) -> np.ndarray:
    """Couleur du tour prolongée dans z. Pour une zone épaisse (lettres élargies d'un gros titre), la moyenne locale
    n'atteint pas le milieu, rempli d'une seule couleur : taches visibles sur un dégradé (27/12/2026). La surface la
    plus douce qui rejoint tout le tour (lisse.py) la remplace. connus : pixels sûrs du panneau."""
    if cv2.distanceTransform(z.astype(np.uint8), cv2.DIST_L2, 5).max() <= EPAISSE or connus.sum() < 40:
        return doux
    from . import lisse
    v, poids = lisse._moyenne(m, connus, 4.0)
    sur = connus & (poids > 0.02)
    return lisse._harmonique(np.where(sur[..., None], v, 0).astype(np.float32), ~sur)


def _remplir_plaque(rgb: np.ndarray, out: np.ndarray, t: np.ndarray, tous: np.ndarray,
                    symbole: bool = False) -> np.ndarray | None:
    """Lettres exactes (lettres_plaque) remplies avec la couleur du panneau prise tout contre elles ; None si t n'est
    pas dans ce cas (bord large d'un halo : c'est aplats() qui juge)."""
    if t.sum() < 30:
        return None
    ys, xs = np.nonzero(t)
    H, W = t.shape
    x0, y0, x1, y1 = max(0, xs.min() - 12), max(0, ys.min() - 12), min(W, xs.max() + 13), min(H, ys.max() + 13)
    z = t[y0:y1, x0:x1]
    m = rgb[y0:y1, x0:x1].astype(np.float32)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    tous = tous[y0:y1, x0:x1]
    # une grande zone pleine doit être entourée presque partout de la même couleur : un titre posé sur des rayons de
    # lumière était bouché d'une tache grise au milieu d'une affiche dessinée (13/12/2026)
    grande = cv2.distanceTransform(z.astype(np.uint8), cv2.DIST_L2, 5).max() > GRAND * max(H, W)
    autour = 0.95 if grande else 0.8
    for plus in (0, 1, 2):                                   # bord adouci plus large (petite photo, lettres abîmées)
        if plus:
            z = (cv2.dilate(t[y0:y1, x0:x1].astype(np.uint8), k(plus)) > 0)
            tous = tous | z
        tour = (cv2.dilate(z.astype(np.uint8), k(2)) > 0) & ~tous
        if tour.sum() < 30:
            return None
        med = np.median(m[tour], axis=0)
        d = np.abs(m - med).max(axis=2)
        if float((d[tour] <= 1.5 * PLAQUE_ECART).mean()) >= autour:
            break
    else:
        return None
    if not symbole and (float((d[z] > 2 * PLAQUE_ECART).mean()) < 0.3 or _pave(
            z & (d > 0.6 * np.median(d[z & (d > 2 * PLAQUE_ECART)])), z.size)):
        return None
    p = (~tous & (d <= 1.5 * PLAQUE_ECART)).astype(np.float32)
    sig = 5.0
    poids = cv2.GaussianBlur(p, (0, 0), sig)[..., None]
    doux = (cv2.GaussianBlur(m * p[..., None], (0, 0), sig) + med * 1e-2) / (poids + 1e-2)
    doux = _rejoindre(m, p > 0, z, doux)
    sigma = np.minimum(1.4826 * np.median(np.abs(m[tour] - med), axis=0), 6.0)
    grain = np.random.default_rng(1).standard_normal(m.shape).astype(np.float32) * sigma * 0.7
    neuf = out.copy()
    c = neuf[y0:y1, x0:x1]
    c[z] = np.clip(doux + grain + 0.5, 0, 255).astype(np.uint8)[z]
    return neuf


def aplats(rgb: np.ndarray, textes: list[np.ndarray]) -> tuple[np.ndarray, list[bool]]:
    """Textes posés sur une couleur unie, jugée lettre par lettre (ou groupe de lettres) tout contre elles : remplis
    sans IA. Un petit panneau de couleur sur une pochette blanche n'est pas vu par analyser(), qui regarde plus loin
    que le panneau ; Qwen y dessinait des ronds (C+C Music Factory, 12/12/2026).
    -> (image remplie, pour chaque texte : rempli en entier ou non ; un texte à moitié uni n'est pas touché)."""
    H, W = rgb.shape[:2]
    out, faits = rgb.copy(), []
    tous = np.zeros((H, W), np.uint8)
    for t in textes:
        tous |= t.astype(np.uint8)
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    e = max(4, round(0.006 * max(H, W)))                       # largeur du tour regardé
    tous = cv2.dilate(tous, k(1))
    # grosses lettres sur un fond doux tout autour (dégradé d'une couleur à une autre) : la surface la plus douce
    if tous.any() and cv2.distanceTransform(tous, cv2.DIST_L2, 5).max() > EPAISSE:
        from . import lisse
        plein = lisse.remplir(rgb, tous > 0)
        if plein is not None:
            return plein, [True] * len(textes)
    for t in textes:
        seul = _remplir_plaque(rgb, out, t, tous > 0)
        if seul is not None:
            out = seul
            faits.append(True)
            continue
        n, lab, st, _c = cv2.connectedComponentsWithStats(cv2.dilate(t.astype(np.uint8), k(1)))
        neuf, ok = out.copy(), n > 1
        for i in range(1, n):
            x, y, w, h = st[i][:4]
            x0, y0, x1, y1 = max(0, x - 2 * e), max(0, y - 2 * e), min(W, x + w + 2 * e), min(H, y + h + 2 * e)
            z = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
            m = rgb[y0:y1, x0:x1].astype(np.float32)
            for e2 in (e, max(3, e // 2)):                    # plus près : lettre au bord de son panneau
                tour = (cv2.dilate(z, k(e2)) > 0) & ~(tous[y0:y1, x0:x1] > 0)
                if tour.sum() < 40:
                    uni = False
                    break
                med = np.median(m[tour], axis=0)
                d = np.abs(m - med).max(axis=2)
                uni = float(np.percentile(d[tour], 95)) <= APLAT_ECART
                if uni:
                    break
            if not uni:
                ok = False
                break
            # couleur du tour prolongée doucement (léger dégradé suivi), avec son grain
            p = (tour & (d <= APLAT_ECART)).astype(np.float32)
            sig = max(4.0, 0.35 * min(w, h))
            poids = cv2.GaussianBlur(p, (0, 0), sig)[..., None]
            doux = (cv2.GaussianBlur(m * p[..., None], (0, 0), sig) + med * 1e-3) / (poids + 1e-3)
            doux = _rejoindre(m, ~(tous[y0:y1, x0:x1] > 0) & (d <= APLAT_ECART), z, doux)
            sigma = np.minimum(1.4826 * np.median(np.abs(m[tour] - med), axis=0), 6.0)
            grain = np.random.default_rng(i).standard_normal(m.shape).astype(np.float32) * sigma
            a = np.clip(cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.2) * 2, 0, 1)[..., None]
            c = neuf[y0:y1, x0:x1].astype(np.float32)
            neuf[y0:y1, x0:x1] = np.clip(c * (1 - a) + (doux + grain) * a + 0.5, 0, 255).astype(np.uint8)
        if ok:
            out = neuf
        faits.append(ok)
    for i in [i for i, ok in enumerate(faits) if not ok]:      # un symbole à côté d'un mot effacé du même panneau
        for j in [j for j, ok in enumerate(faits) if ok]:
            s = _symbole_plaque(rgb, textes[i], textes[j])
            if s is None:
                continue
            autres = s.astype(np.uint8)
            for a, u in enumerate(textes):
                if a != i:
                    autres |= u.astype(np.uint8)
            neuf = _remplir_plaque(rgb, out, s, cv2.dilate(autres, k(1)) > 0, symbole=True)
            if neuf is not None:
                out, faits[i] = neuf, True
                break
    return out, faits


PLAQUE_MINI = 0.004     # plaques() : aire minimale d'une enseigne unie (part de l'image)
TRAITS_LETTRES = 0.15  # plaques() : densité de contours au-delà de laquelle un grand trou est un bloc de lettres
RESTE_TRAITS = 0.12    # plaques() : autour des lettres trouvées, au-delà : il reste du texte, enseigne laissée à l'IA
PLAQUE_TEINTE = 28.0    # plaques() : écart (0..255) avec la couleur de l'enseigne pour en faire partie


def _plaques(rgb: np.ndarray, zone: np.ndarray, mini: float = PLAQUE_MINI) -> tuple[np.ndarray, np.ndarray]:
    """Enseignes unies couvertes de lettres (façade d'enseignes, 16/12/2026) : les zones de texte y sont de grosses
    taches qui prennent toute l'enseigne, aplats() n'y trouve pas de tour uni. Ici, dans la zone, chaque grande plaque
    d'une même couleur est repérée ; ses lettres sont les trous qu'elle entoure complètement, remplis de sa couleur
    sans IA. Ce qui touche le bord de la plaque (un arbre devant) n'est pas un trou ; un trou rectangulaire plein
    (une fenêtre) est laissé. -> (image remplie, masque des plaques et de leurs lettres remplies)."""
    H, W = zone.shape
    out = rgb.copy()
    fait = np.zeros((H, W), bool)
    if zone.sum() < mini * H * W:
        return out, fait
    flou = cv2.GaussianBlur(rgb, (0, 0), 1.0).astype(np.float32)
    # traits (contours) mesurés à 1280 px de grand côté, quelle que soit la taille de la photo
    f_tr = 1280.0 / max(H, W)
    petit = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (max(1, round(W * f_tr)), max(1, round(H * f_tr))),
                       interpolation=cv2.INTER_AREA)
    traits = cv2.Canny(petit, 60, 150) > 0
    # couleurs candidates : les plus fréquentes de la zone (cases de 24 niveaux), chacune prise à sa médiane
    ech = flou[zone]
    q = (ech // 24).astype(np.int32)
    cle = q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2]
    vals, nb = np.unique(cle, return_counts=True)
    centres = []
    for v in vals[np.argsort(-nb)][:48]:
        if nb[vals == v][0] < 0.5 * mini * H * W:
            break
        col = np.median(ech[cle == v], axis=0)
        if all(np.abs(col - c).max() > 20 for c in centres):
            centres.append(col)
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    for col in centres:
        m = (np.abs(flou - col).max(axis=2) <= PLAQUE_TEINTE) & ~fait
        n, lab, st, _cc = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
        for i in range(1, n):
            x, y, w, h, aire = st[i]
            if aire < mini * H * W:
                continue
            x0, y0, x1, y1 = max(0, x - 1), max(0, y - 1), min(W, x + w + 1), min(H, y + h + 1)
            comp = lab[y0:y1, x0:x1] == i
            if float(zone[y0:y1, x0:x1][comp].mean()) < 0.5:
                continue
            # trous : ce que le dehors n'atteint pas
            dehors = np.zeros((comp.shape[0] + 2, comp.shape[1] + 2), np.uint8)
            # petites fentes du bord refermées (ombre en bas d'une bannière : les lettres touchaient le dehors)
            r = int(min(25, max(3, 0.05 * min(w, h))))
            dehors[1:-1, 1:-1] = cv2.morphologyEx(comp.astype(np.uint8), cv2.MORPH_CLOSE, k(r)) > 0
            masque_ff = np.zeros((dehors.shape[0] + 2, dehors.shape[1] + 2), np.uint8)
            cv2.floodFill(dehors, masque_ff, (0, 0), 2)
            trous = (dehors[1:-1, 1:-1] == 0)
            nt, lt, stt, _ct = cv2.connectedComponentsWithStats(trous.astype(np.uint8), connectivity=8)
            lettres = np.zeros_like(comp)
            for j in range(1, nt):
                tx, ty, tw, th, ta = stt[j]
                trou = lt == j
                if ta > 0.0005 * H * W:
                    # grand trou : un bloc de lettres est plein de traits (0,16 à 0,24) ; un panneau blanc dans un
                    # cadre noir ou une fenêtre en a peu (0,08 à 0,13) et ne doit pas être peint (essais du 16/12/2026)
                    ys_t, xs_t = np.nonzero(trou)
                    yy = np.clip(((ys_t + y0) * f_tr).astype(int), 0, traits.shape[0] - 1)
                    xx = np.clip(((xs_t + x0) * f_tr).astype(int), 0, traits.shape[1] - 1)
                    if float(traits[yy, xx].mean()) < TRAITS_LETTRES:
                        continue
                lettres |= trou
            lettres &= zone[y0:y1, x0:x1]
            if lettres.sum() < 0.02 * comp.sum():
                continue
            px = rgb[y0:y1, x0:x1][comp].astype(np.float32)
            if float(px.std(axis=0).max()) > 18.0:                 # pas une couleur unie (photo, dégradé fort)
                continue
            # enseigne vidée en entier, sinon laissée à l'IA : à moitié vidée (« Hom… St » coupé par un poteau, points
            # du décor pris pour des lettres), elle était pire que rien (LAOX, 16/12/2026)
            liseré = cv2.dilate(lettres.astype(np.uint8), k(max(2, round(0.003 * max(H, W))))) > 0
            # à l'intérieur de l'enveloppe de l'enseigne (son bord, ses plis ne comptent pas)
            env = np.zeros(comp.shape, np.uint8)
            cv2.fillConvexPoly(env, cv2.convexHull(cv2.findNonZero(comp.astype(np.uint8))), 1)
            env = cv2.erode(env, k(max(3, round(0.004 * max(H, W))))) > 0
            reste = zone[y0:y1, x0:x1] & env & ~comp & ~liseré
            if reste.sum() > 0.01 * comp.sum():
                ys_r, xs_r = np.nonzero(reste)
                yy = np.clip(((ys_r + y0) * f_tr).astype(int), 0, traits.shape[0] - 1)
                xx = np.clip(((xs_r + x0) * f_tr).astype(int), 0, traits.shape[1] - 1)
                if float(traits[yy, xx].mean()) > RESTE_TRAITS:
                    continue
            # couleur de la plaque prolongée doucement dans les lettres (léger dégradé suivi), avec son grain
            mm = rgb[y0:y1, x0:x1].astype(np.float32)
            p = comp.astype(np.float32)
            sig = max(4.0, 0.01 * max(w, h))
            med = np.median(px, axis=0)
            poids = cv2.GaussianBlur(p, (0, 0), sig)[..., None]
            doux = (cv2.GaussianBlur(mm * p[..., None], (0, 0), sig) + med * 1e-3) / (poids + 1e-3)
            sigma = np.minimum(1.4826 * np.median(np.abs(px - med), axis=0), 6.0)
            grain = np.random.default_rng(i).standard_normal(mm.shape).astype(np.float32) * sigma
            # liseré des lettres compris (photo très contrastée : un fin contour restait, fantôme du mot)
            lr = cv2.dilate(lettres.astype(np.uint8), k(max(2, round(0.003 * max(H, W))))) > 0
            p[lr] = 0                                            # la couleur prise loin du liseré
            poids = cv2.GaussianBlur(p, (0, 0), sig)[..., None]
            doux = (cv2.GaussianBlur(mm * p[..., None], (0, 0), sig) + med * 1e-3) / (poids + 1e-3)
            c = out[y0:y1, x0:x1]
            c[lr] = np.clip(doux + grain + 0.5, 0, 255).astype(np.uint8)[lr]
            fait[y0:y1, x0:x1] |= comp | lr
    return out, fait


def plaques(rgb: np.ndarray, zone: np.ndarray, mini: float = PLAQUE_MINI, passes: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Voir _plaques ; plusieurs passes, chacune sur l'image déjà nettoyée : une bannière en léger dégradé était vue
    comme deux couleurs, chacune n'en prenant que la moitié (façade, 16/12/2026)."""
    out, fait = rgb, np.zeros(zone.shape, bool)
    for _ in range(passes):
        neuf, f = _plaques(out, zone, mini)
        if not np.any(neuf != out):
            break
        out, fait = neuf, fait | f
    return (out if out is not rgb else rgb.copy()), fait
