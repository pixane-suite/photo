"""Fond lisse sans IA et raccord de ton (22/12/2026, retours de l'assistant sur 19 pochettes).

- remplir() : proposition « Lisse (sans IA) » d'Effacer / Remplir. La zone est remplie par un remplissage harmonique
  (équation de Laplace : la surface la plus douce qui rejoint exactement le tour de la zone), puis le grain mesuré
  autour est remis. Sur un aplat ou un dégradé numérique (Daddy Yankee « Con Calma »), l'IA y laissait des taches
  brunes floues ou des carrés pixelisés.
- raccorder() : une proposition dont le ton ne rejoint pas celui d'à côté (rectangle effacé plus sombre : un trait
  vertical et un trait horizontal, Ekoh) est corrigée en basse fréquence : l'écart mesuré au bord est réparti en
  douceur dans toute la zone (membrane), le détail de la proposition est gardé.

Les deux ne servent que si le pourtour de la zone est lisse (aplat, dégradé, papier, fond granuleux) : voir possible().
"""
from __future__ import annotations

import cv2
import numpy as np

DETAIL_MAXI = 4.0      # écart (0..255) entre flou léger et flou large au-delà duquel un pixel du tour est « du détail »
PART_LISSE = 0.85      # part du tour qui doit être lisse
_NOYAU = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], np.float32)


def _cadre(zone: np.ndarray, marge: int) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(zone)
    H, W = zone.shape
    return (max(0, int(xs.min()) - marge), max(0, int(ys.min()) - marge),
            min(W, int(xs.max()) + 1 + marge), min(H, int(ys.max()) + 1 + marge))


def _moyenne(img: np.ndarray, ou: np.ndarray, sig: float) -> tuple[np.ndarray, np.ndarray]:
    """Moyenne locale de img sur les seuls pixels `ou` (convolution normalisée) -> (moyenne, poids)."""
    p = cv2.GaussianBlur(ou.astype(np.float32), (0, 0), sig)
    s = cv2.GaussianBlur(img * ou[..., None], (0, 0), sig)
    return s / np.maximum(p, 1e-4)[..., None], p


def _harmonique(v: np.ndarray, inconnu: np.ndarray, iterations: int = 60) -> np.ndarray:
    """Remplit `inconnu` par la solution de Laplace (les autres pixels de v sont fixes) ; multigrille simple."""
    h, w = inconnu.shape
    if not inconnu.any():
        return v
    connu = ~inconnu
    if min(h, w) > 16 and inconnu.sum() > 64 and connu.any():
        w2, h2 = max(2, w // 2), max(2, h // 2)
        k = cv2.resize(connu.astype(np.float32), (w2, h2), interpolation=cv2.INTER_AREA)
        vs = cv2.resize(v * connu[..., None], (w2, h2), interpolation=cv2.INTER_AREA) / np.maximum(k, 1e-6)[..., None]
        inc = k < 0.999                               # un pixel grossier n'est fixe que s'il n'est fait que de connus
        if inc.all():
            inc = k <= 0
        sol = _harmonique(vs.astype(np.float32), inc, iterations)
        depart = cv2.resize(sol, (w, h), interpolation=cv2.INTER_LINEAR)
        n = iterations
    else:
        depart = np.broadcast_to(v[connu].mean(axis=0) if connu.any() else 0.0, v.shape).astype(np.float32)
        n = max(iterations, 4 * max(h, w))
    x = np.where(inconnu[..., None], depart, v).astype(np.float32)
    for _ in range(n):
        m = cv2.filter2D(x, -1, _NOYAU, borderType=cv2.BORDER_REPLICATE)
        x[inconnu] = m[inconnu]
    return x


def _anneau(zone: np.ndarray, a: float, b: float) -> np.ndarray:
    loin = cv2.distanceTransform(1 - zone.astype(np.uint8), cv2.DIST_L2, 5)
    return (loin > a) & (loin <= b)


def possible(rgb: np.ndarray, zone: np.ndarray) -> bool:
    """Le tour de la zone est-il lisse (aplat, dégradé, papier, fond à grain fin) ? rgb : (H, W, ≥3) ; zone : bool."""
    if not zone.any() or zone.mean() > 0.6:
        return False
    x0, y0, x1, y1 = _cadre(zone, 48)
    z = zone[y0:y1, x0:x1]
    m = rgb[y0:y1, x0:x1, :3].astype(np.float32)
    tour = _anneau(z, 4, 40)
    if tour.sum() < 300:
        return False
    d = np.abs(cv2.GaussianBlur(m, (0, 0), 1.5) - cv2.GaussianBlur(m, (0, 0), 6.0)).max(axis=2)
    return float((d[tour] < DETAIL_MAXI).mean()) >= PART_LISSE


def _grain(m: np.ndarray, lisse: np.ndarray, ou: np.ndarray, forme: tuple, graine: int) -> np.ndarray:
    """Grain de même force et de même finesse que celui mesuré sur `ou` (m - lisse)."""
    g = (m - lisse)
    px = g[ou]
    if len(px) < 50:
        return np.zeros(forme + (3,), np.float32)
    # écart médian (robuste) : un bout d'objet resté dans le tour ne doit pas compter pour du grain (22/12/2026 :
    # le C d'un logo coupé par la sélection donnait un grain 10 fois trop fort)
    med = np.median(px, axis=0)
    sigma = np.clip(1.4826 * np.median(np.abs(px - med), axis=0), 0, 14).astype(np.float32)
    ok = ou[:, 1:] & ou[:, :-1]
    a, b = g[:, 1:][ok].mean(axis=1), g[:, :-1][ok].mean(axis=1)
    cor = float(np.corrcoef(a, b)[0, 1]) if len(a) > 50 and a.std() > 1e-3 and b.std() > 1e-3 else 0.0
    flou = 0.0 if cor < 0.1 else min(1.6, 0.5 / float(np.sqrt(-np.log(min(0.98, cor)))))
    rng = np.random.default_rng(graine)
    br = rng.standard_normal(forme + (1,)).astype(np.float32) * 0.8 + rng.standard_normal(forme + (3,)).astype(np.float32) * 0.6
    if flou > 0.2:
        br = cv2.GaussianBlur(br, (0, 0), flou)
    br /= max(1e-6, float(br.std()))
    return br * sigma


def remplir(img: np.ndarray, zone: np.ndarray, graine: int = 0) -> np.ndarray | None:
    """Proposition « Lisse (sans IA) ». img : (H, W, 3 ou 4) uint8 ; zone : bool. None si le tour n'est pas lisse."""
    if not possible(img, zone):
        return None
    x0, y0, x1, y1 = _cadre(zone, 48)
    z = zone[y0:y1, x0:x1]
    m = img[y0:y1, x0:x1, :3].astype(np.float32)
    # le bord adouci de l'objet (2 px) est refait aussi ; le tour sert, débarrassé de son grain
    travail = cv2.dilate(z.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    dehors = ~travail
    lisse_dehors, _p = _moyenne(m, dehors, 1.5)
    v = np.where(travail[..., None], 0, lisse_dehors).astype(np.float32)
    plein = _harmonique(v, travail)
    tour = _anneau(travail, 2, 30)
    lisse_tour, _p = _moyenne(m, dehors, 2.0)
    n = plein + _grain(m, lisse_tour, tour, z.shape, graine)
    if float(np.median(np.abs(m - lisse_tour)[tour])) < 0.5:          # dégradé numérique : tramage, sinon des bandes
        n += np.random.default_rng(graine + 1).random(n.shape, dtype=np.float32) - 0.5
    k = np.clip(cv2.GaussianBlur(travail.astype(np.float32), (0, 0), 1.0) * 1.5, 0, 1)[..., None]
    sortie = img.copy()
    morceau = np.clip(m * (1 - k) + n * k + 0.5, 0, 255).astype(np.uint8)
    sortie[y0:y1, x0:x1, :3] = morceau
    if img.shape[2] == 4:
        sortie[y0:y1, x0:x1, 3][travail] = 255
    return sortie


DEBORD = 24             # px : jusqu'où une proposition peut déborder de la sélection
OBJET_DETAIL = 5.0      # détail (0..255) de l'original à partir duquel c'est un bord d'objet


def raccorder(res: np.ndarray, orig: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Marche de ton au bord de la zone refaite : l'écart (basse fréquence) entre le dehors d'origine et le dedans
    de la proposition, mesuré au bord, est réparti en douceur dans la zone. Rien si le tour n'est pas lisse ou s'il
    n'y a pas d'écart. res, orig : (H, W, 3 ou 4) uint8 ; zone : bool."""
    if res.shape != orig.shape or not possible(orig, zone):
        return res
    x0, y0, x1, y1 = _cadre(zone, 32 + DEBORD)
    z = zone[y0:y1, x0:x1]
    o = orig[y0:y1, x0:x1, :3].astype(np.float32)
    r = res[y0:y1, x0:x1, :3].astype(np.float32)
    # la proposition déborde de la sélection (masque élargi, fondu) et l'IA y laisse souvent une bande plus sombre ou
    # plus claire (liseré juste au-dessus d'un logo effacé, 22/12/2026) : sur ce fond lisse, l'original y est remis,
    # sauf sur un bord d'objet (son contour adouci doit partir aussi) ; la marche se corrige alors au bord même
    autour = cv2.dilate(z.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * DEBORD + 1,) * 2)) > 0
    detail_o = np.abs(o - _moyenne(o, np.ones(z.shape, bool), 1.5)[0]).max(axis=2)
    objet = cv2.dilate((detail_o > OBJET_DETAIL).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    pres_sel = z
    remis = autour & ~pres_sel & ~objet
    k_remis = cv2.GaussianBlur(remis.astype(np.float32), (0, 0), 1.0)[..., None] * (~z)[..., None]
    r = r * (1 - k_remis) + o * k_remis
    change = autour & ~remis & (np.abs(r - o).max(axis=2) > 2)      # le contour adouci d'un objet, refait
    z = z | change
    z = cv2.morphologyEx(z.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
    dedans = cv2.distanceTransform(z.astype(np.uint8), cv2.DIST_L2, 5)
    dehors = _anneau(z, 3, 14)
    interieur = z & (dedans > 1) & (dedans <= 12)
    if dehors.sum() < 100 or interieur.sum() < 100:
        return res
    # référence : le ton du dehors tout près du bord, plus sa pente (mesurée un peu plus loin) prolongée jusqu'au
    # dedans ; comparer le dehors au dedans tel quel trompait sur un dégradé (la pente cachait une marche de 4 niveaux,
    # 22/12/2026)
    pres, loin = _anneau(z, 0, 4), _anneau(z, 6, 11)
    o1, p1 = _moyenne(o, pres, 4.0)
    o2, p2 = _moyenne(o, loin, 4.0)
    pente = np.clip(o1 - o2, -12, 12) * 0.9                  # du milieu de « loin » à celui de « près », 5,5 px
    r_moy, pr = _moyenne(r, interieur & (dedans <= 5), 4.0)
    o_moy = o1 + np.where((p2 > 0.02)[..., None], pente, 0.0)
    ecart = np.where(((p1 > 0.02) & (pr > 0.02))[..., None], o_moy - r_moy, 0.0)
    ecart = np.clip(ecart, -60, 60).astype(np.float32)
    bord = z & (dedans <= 2.5)
    e_bord = ecart[bord]
    if len(e_bord) < 20:
        return res
    fort = np.abs(e_bord).max(axis=1)
    moyen, haut = float(fort.mean()), float(np.percentile(fort, 90))
    if not (haut < 1.5 or moyen > 25.0):                    # sinon : déjà raccordé, ou un objet voulu touche le bord
        r = r + _marche(z, dedans, bord, ecart)
    sortie = res.copy()
    sortie[y0:y1, x0:x1, :3] = np.clip(r + 0.5, 0, 255).astype(np.uint8)
    return sortie


def _marche(z, dedans, bord, ecart) -> np.ndarray:
    """Écart mesuré au bord, réparti en douceur dans toute la zone (marche de ton d'ensemble)."""
    inconnu = z & (dedans > 2.5)
    # hors de la zone intérieure : l'écart du point du bord le plus proche (sinon les zéros lointains faussent la
    # multigrille et la correction reste faible)
    _d, lab = cv2.distanceTransformWithLabels((~bord).astype(np.uint8), cv2.DIST_L2, 5,
                                              labelType=cv2.DIST_LABEL_PIXEL)
    by, bx = np.nonzero(bord)
    valeurs = np.zeros((lab.max() + 1, 3), np.float32)
    valeurs[lab[by, bx]] = ecart[by, bx]
    proche = valeurs[lab]
    corr = _harmonique(np.where(inconnu[..., None], 0, proche).astype(np.float32), inconnu)
    corr = cv2.GaussianBlur(corr, (0, 0), 2.0)
    k = np.clip(cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.0) * 1.5, 0, 1)[..., None]
    return corr * k
