"""Halo d'un objet lumineux (néon, titre qui brille) qui dépasse de la sélection d'Effacer (22/12/2026, Ekoh
« Butterfly » : des morceaux de halo restaient coupés net autour du rectangle effacé).

Le halo est cherché autour de la zone : plus clair que le fond d'à côté, de la couleur de la lumière de l'objet,
doux (sans bord net : un objet voisin, la main, le papillon, a des contours), relié à la zone et qui s'éteint en
s'éloignant. Il est ajouté à la sélection (visible, Ctrl+Z l'enlève), comme « la lueur » des lettres."""
from __future__ import annotations

import cv2
import numpy as np

PORTEE = 0.05          # distance maximale cherchée autour de la zone, part du grand côté de l'image
EXCES_MINI = 10.0      # (0..255) le halo est au moins de cet écart plus clair que le fond
NET_MAXI = 9.0         # gradient (0..255 / px) au-delà duquel c'est un bord d'objet, pas un halo
FOND_SOMBRE = 60.0     # (0..255) luminosité du fond au-delà de laquelle ce n'est pas un néon sur fond sombre
PART_MINI = 0.02       # halo trouvé plus petit que cette part de la zone : rien à ajouter


def _lumi(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def halo(rgb: np.ndarray, zone: np.ndarray) -> np.ndarray | None:
    """rgb : (H, W, ≥3) uint8 ; zone : bool. Renvoie le halo (bool, hors de la zone) ou None s'il n'y en a pas."""
    H, W = zone.shape
    if not zone.any() or zone.mean() > 0.5:
        return None
    portee = int(max(12, PORTEE * max(H, W)))
    ys, xs = np.nonzero(zone)
    x0, y0 = max(0, xs.min() - portee - 40), max(0, ys.min() - portee - 40)
    x1, y1 = min(W, xs.max() + portee + 41), min(H, ys.max() + portee + 41)
    z = zone[y0:y1, x0:x1]
    m = cv2.GaussianBlur(rgb[y0:y1, x0:x1, :3].astype(np.float32), (0, 0), 1.5)
    L = _lumi(m).astype(np.float32)
    loin = cv2.distanceTransform(1 - z.astype(np.uint8), cv2.DIST_L2, 5)
    # fond : ce qui est au-delà de la portée (médiane, par couche) ; il doit être plus sombre que l'objet
    fond_px = (loin > portee) & (loin <= portee + 40)
    if fond_px.sum() < 200:
        return None
    fond = np.median(m[fond_px], axis=0)
    l_fond = float(np.median(L[fond_px]))
    dedans = L[z]
    l_objet = float(np.percentile(dedans, 95))
    if l_objet < l_fond + 3 * EXCES_MINI or l_fond > FOND_SOMBRE:
        return None                                  # rien de lumineux dans la zone, ou fond clair (pas de néon)
    # couleur de la lumière : les pixels clairs de la zone, moins le fond
    clairs = z & (L > l_fond + 0.5 * (l_objet - l_fond))
    lumiere = m[clairs].mean(axis=0) - fond
    if np.linalg.norm(lumiere) < 1e-3:
        return None
    direction = lumiere / np.linalg.norm(lumiere)
    ecart = m - fond
    long_ = ecart @ direction                                 # part de l'écart dans la couleur de la lumière
    travers = np.linalg.norm(ecart - long_[..., None] * direction, axis=2)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8
    # doux : ni bord net, ni texture (aile de papillon, peau, tissu) ; le halo n'a que le grain du fond
    L32 = L.astype(np.float32)
    tex = np.sqrt(cv2.GaussianBlur((L32 - cv2.GaussianBlur(L32, (0, 0), 4)) ** 2, (0, 0), 3))
    tex_fond = float(np.median(tex[fond_px]))
    doux = (np.hypot(gx, gy) < NET_MAXI) & (tex < max(2.0, 2.5 * tex_fond))
    possible = (~z) & (loin <= portee) & (long_ > EXCES_MINI) & (travers < 0.6 * long_ + 8) & doux
    # relié à la zone, de proche en proche ; on ne remonte pas vers plus clair en s'éloignant (un autre objet)
    graine = (loin > 0) & (loin <= 2.5) & possible
    if not graine.any():
        return None
    # une lueur s'éteint : tout près de la zone, nettement plus claire qu'au bout de la portée
    pres = (~z) & (loin <= 6) & doux
    bout = (~z) & (loin > 0.7 * portee) & (loin <= portee) & doux
    if pres.sum() < 30 or bout.sum() < 30:
        return None
    v_pres, v_bout = float(np.percentile(long_[pres], 80)), float(np.median(long_[bout]))
    if v_pres < 1.5 * EXCES_MINI or v_pres < 3 * max(v_bout, 1.0):
        return None
    _n, lab = cv2.connectedComponents((possible | z).astype(np.uint8), connectivity=8)
    relies = np.unique(lab[z])
    h = possible & np.isin(lab, relies[relies > 0])
    # s'éteint en s'éloignant : par anneau, l'excès moyen doit baisser ; on coupe au premier anneau qui remonte
    anneaux = np.minimum((loin / 3).astype(np.int32), 10000)
    garde_jusqu = portee
    precedent = None
    for k in range(1, int(portee / 3) + 1):
        a = h & (anneaux == k)
        if a.sum() < 10:
            garde_jusqu = k * 3
            break
        v = float(long_[a].mean())
        if precedent is not None and v > precedent * 1.15 + 2:
            garde_jusqu = k * 3
            break
        precedent = v
    h &= loin <= garde_jusqu
    # tout contre la zone, la lueur est forte et son bord marqué (pas « douce ») : prise quand même, hors objet texturé
    h |= (~z) & (loin <= 3) & (long_ > EXCES_MINI) & (tex < max(2.0, 2.5 * tex_fond) * 2)
    h = cv2.morphologyEx(h.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
    h &= ~z
    if h.sum() < PART_MINI * z.sum():
        return None
    # un peu de marge : le bout du halo, très faible, est pris aussi (sinon un liseré)
    h = cv2.dilate(h.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    h &= ~z
    sortie = np.zeros((H, W), bool)
    sortie[y0:y1, x0:x1] = h
    return sortie
