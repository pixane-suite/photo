"""Récupérer le fond : enlever un objet (la sélection) et retrouver ce qu'il cachait, avec Qwen-Image-Edit-2511.

Pixane prépare un morceau de la photo autour de la sélection (environ 1 Mpx), l'IA de description nomme ce qu'il faut
enlever (entouré en rouge), Qwen-Image-Edit le retire et redessine le fond ; Pixane remet ensuite le résultat dans la
photo, seulement dans la zone (et l'ombre de l'objet) :
- recalage : Qwen décale et agrandit un peu son image (10 à 30 px, 0,5 à 2 %), corrigé sur ce qui est hors zone ;
- ombres et reflets de l'objet : là où Qwen a nettement éclairci la photo, en morceaux qui touchent l'objet ;
- couleurs recalées sur ce qui entoure la zone ; grain de la photo reposé (Qwen rend une image trop lisse) ;
- bord fondu.
Mis au point le 06/12/2026 sur six vraies photos (bancs, poubelle, touristes, randonneur, fauteuil).
"""
from __future__ import annotations

import cv2
import numpy as np

PIXELS = 1024 * 1024          # taille du morceau envoyé à Qwen-Image-Edit
DILATATION = 15               # la sélection est élargie de 15 px (bord de l'objet, halo)


def zone_elargie(zone: np.ndarray) -> np.ndarray:
    """Sélection 0..255 -> zone (bool) élargie de DILATATION px."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * DILATATION + 1,) * 2)
    return cv2.dilate((zone > 127).astype(np.uint8), k) > 0


def cadre(zone: np.ndarray, marge: float = 1.0, mini: int = 768) -> tuple[int, int, int, int]:
    """Morceau autour de la zone (x, y, l, h) : la zone plus une fois sa taille de chaque côté (le décor qui permet à
    l'IA de deviner le fond), au moins `mini` px, dans l'image."""
    ys, xs = np.nonzero(zone)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    H, W = zone.shape
    w = min(max((x1 - x0) * (1 + 2 * marge), mini), W)
    h = min(max((y1 - y0) * (1 + 2 * marge), mini), H)
    x = int(np.clip(cx - w / 2, 0, W - w))
    y = int(np.clip(cy - h / 2, 0, H - h))
    return x, y, int(w), int(h)


def taille_envoi(w: int, h: int) -> tuple[int, int]:
    """Taille du morceau envoyé : environ PIXELS, multiple de 16."""
    f = (PIXELS / (w * h)) ** 0.5
    return max(16, int(w * f) // 16 * 16), max(16, int(h * f) // 16 * 16)


def morceau(rgb: np.ndarray, zone: np.ndarray, c) -> np.ndarray:
    """Morceau envoyé à Qwen-Image-Edit (RGB, réduit ou agrandi à taille_envoi)."""
    x, y, w, h = c
    tw, th = taille_envoi(w, h)
    inter = cv2.INTER_AREA if tw < w else cv2.INTER_CUBIC
    return cv2.resize(rgb[y:y + h, x:x + w], (tw, th), interpolation=inter)


def entoure(rgb: np.ndarray, zone: np.ndarray, c, cote: int = 768) -> np.ndarray:
    """Morceau avec la zone entourée d'un trait rouge épais : l'IA de description nomme ce qu'il y a dedans."""
    x, y, w, h = c
    dec = np.ascontiguousarray(rgb[y:y + h, x:x + w]).copy()
    contours, _ = cv2.findContours(zone[y:y + h, x:x + w].astype(np.uint8), cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(dec, contours, -1, (255, 0, 0), max(3, int(max(w, h) / 150)))
    f = (cote * cote / (w * h)) ** 0.5
    return cv2.resize(dec, (max(16, int(w * f)), max(16, int(h * f))), interpolation=cv2.INTER_AREA)


def net_utile(c) -> bool:
    """Morceau nettement réduit à l'envoi : le résultat sera réagrandi par RealESRGAN (plus net)."""
    _x, _y, w, h = c
    return taille_envoi(w, h)[0] < 0.85 * w


def nettoyer_nom(texte: str) -> str:
    """Réponse de l'IA de description -> quelques mots (sans guillemets, point final, phrase autour)."""
    t = " ".join(texte.replace("\n", " ").split()).strip().strip("\"'«»“”.").strip()
    for debut in ("The object is ", "It is ", "This is "):
        if t.lower().startswith(debut.lower()):
            t = t[len(debut):]
    return t[:120]


# ------------------------------------------------------------------------------------------------ remise en place
def caler(dec: np.ndarray, res: np.ndarray, objet: np.ndarray):
    """Recalage (affine, ECC) du résultat sur le morceau d'origine, d'après ce qui est hors de la zone."""
    g = lambda i: cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
    hors = (cv2.dilate(objet.astype(np.uint8), np.ones((41, 41), np.uint8)) == 0).astype(np.uint8)
    w = np.eye(2, 3, dtype=np.float32)
    try:
        cc, w = cv2.findTransformECC(g(dec), g(res), w, cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), hors, 5)
    except cv2.error:
        return res, 0.0
    if cc < 0.5 or abs(w[0, 0] - 1) > 0.08 or abs(w[1, 1] - 1) > 0.08:    # recalage douteux : on n'y touche pas
        return res, float(cc)
    out = cv2.warpAffine(res, w, (dec.shape[1], dec.shape[0]), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                         borderMode=cv2.BORDER_REFLECT)
    return out, float(cc)


def ombres(org: np.ndarray, res: np.ndarray, objet: np.ndarray, seuil: float = 12.0) -> np.ndarray:
    """Ombres (et reflets) de l'objet, que Qwen enlève avec lui mais que la sélection ne couvrait pas : là où il a
    nettement éclairci la photo (à grande échelle : les détails refaits s'annulent au flou), en morceaux qui
    touchent l'objet, pas plus loin qu'une fois sa taille. -> float32 0/1."""
    L = lambda i: cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32)
    d = cv2.GaussianBlur(L(res) - L(org), (0, 0), 8)
    ys, xs = np.nonzero(objet)
    taille = max(xs.max() - xs.min(), ys.max() - ys.min(), 1)
    pres = cv2.distanceTransform((~objet).astype(np.uint8), cv2.DIST_L2, 5) <= taille
    cand = ((d > seuil) & pres) | objet
    _nb, etiq = cv2.connectedComponents(cand.astype(np.uint8), connectivity=8)
    garde = np.isin(etiq, np.setdiff1d(np.unique(etiq[objet]), [0])) & ~objet
    if garde.sum() > 2.0 * objet.sum():          # Qwen a changé toute la lumière : on ne prend rien
        return np.zeros(objet.shape, np.float32)
    garde = cv2.morphologyEx(garde.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    return cv2.dilate(garde, np.ones((9, 9), np.uint8)).astype(np.float32)


def grain(org: np.ndarray, res: np.ndarray, zone: np.ndarray, graine: int = 1, sig: float = 1.0,
          bloc: int = 16) -> np.ndarray:
    """Le grain fin de la photo (au-dessus d'un flou de `sig`) pris par blocs autour de la zone, dans des parties
    sans contour et aussi claires, posé dans la zone à la place du grain de Qwen (trop lisse)."""
    rng = np.random.default_rng(graine)
    hp = lambda i: i - cv2.GaussianBlur(i, (0, 0), sig)
    H, W = zone.shape
    if H <= bloc or W <= bloc:
        return res
    autour = (cv2.dilate(zone.astype(np.uint8), np.ones((151, 151), np.uint8)) > 0) & ~zone
    integ = cv2.integral((~autour).astype(np.uint8))
    sources = [(yy, xx) for yy in range(0, H - bloc, bloc // 2) for xx in range(0, W - bloc, bloc // 2)
               if integ[yy + bloc, xx + bloc] - integ[yy, xx + bloc] - integ[yy + bloc, xx] + integ[yy, xx] == 0]
    if len(sources) < 8:
        return res
    g_org = hp(org)
    lum = lambda i: cv2.GaussianBlur(i.mean(axis=2), (0, 0), bloc / 2)
    l_org, l_res = lum(org), lum(res)
    energie = np.array([np.abs(g_org[sy:sy + bloc, sx:sx + bloc]).mean() for sy, sx in sources])
    sources = [s for s, k in zip(sources, energie <= np.percentile(energie, 50)) if k]    # pas de contours
    l_src = np.array([l_org[sy + bloc // 2, sx + bloc // 2] for sy, sx in sources])
    nouveau = np.zeros_like(res)
    poids = np.zeros((H, W, 1), np.float32)
    fen = np.outer(np.hanning(bloc + 2)[1:-1], np.hanning(bloc + 2)[1:-1]).astype(np.float32)[..., None]
    ys, xs = np.nonzero(zone)
    for yy in range(max(0, ys.min() - bloc), min(H - bloc, ys.max() + 1), bloc // 2):
        for xx in range(max(0, xs.min() - bloc), min(W - bloc, xs.max() + 1), bloc // 2):
            if not zone[yy:yy + bloc, xx:xx + bloc].any():
                continue
            proches = np.argsort(np.abs(l_src - l_res[yy + bloc // 2, xx + bloc // 2]))[:12]
            sy, sx = sources[proches[rng.integers(len(proches))]]
            nouveau[yy:yy + bloc, xx:xx + bloc] += g_org[sy:sy + bloc, sx:sx + bloc] * fen
            poids[yy:yy + bloc, xx:xx + bloc] += fen ** 2
    nouveau = nouveau / np.sqrt(np.maximum(poids, 1e-6))
    return np.where(zone[..., None], res - hp(res) + nouveau, res)


def _pousser_tirer(v: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Remplit v là où p (0..1) est faible avec les valeurs voisines, de proche en proche à toutes les échelles
    (« push-pull ») : là où p = 1, v est gardé tel quel ; ailleurs, transition douce, comme une membrane."""
    h, w = p.shape
    if min(h, w) <= 4:
        tot = max(float(p.sum()), 1e-6)
        return np.broadcast_to((v * p[..., None]).sum((0, 1)) / tot, v.shape).astype(np.float32)
    vp = cv2.pyrDown(v * p[..., None])
    pp = cv2.pyrDown(p)
    if vp.ndim == 2:
        vp = vp[..., None]
    grossier = _pousser_tirer(vp / np.maximum(pp, 1e-6)[..., None], np.clip(pp * 2.0, 0, 1))
    haut = cv2.pyrUp(grossier, dstsize=(w, h))
    if haut.ndim == 2:
        haut = haut[..., None]
    return p[..., None] * v + (1 - p[..., None]) * haut


def ecart_prolonge(org: np.ndarray, res: np.ndarray, objet: np.ndarray, anneau_px: int = 24,
                   flou: float = 6.0, plafond: float = 25.0) -> np.ndarray:
    """Écart org - res mesuré dans un anneau autour de l'objet, prolongé dans l'objet (nul loin dehors)."""
    o8 = objet.astype(np.uint8)
    anneau = (cv2.dilate(o8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * anneau_px + 1,) * 2)) > 0) & ~objet
    if anneau.sum() < 50:
        return np.zeros_like(org)
    # écart mesuré sur des images adoucies (un décalage d'un px dans l'herbe ne compte pas), plafonné, et moins
    # écouté là où il varie beaucoup d'un px à l'autre (matière mal alignée, bord d'un objet)
    d = cv2.GaussianBlur(org, (0, 0), 3) - cv2.GaussianBlur(res, (0, 0), 3)
    # un reste de l'objet au bord de la zone (écart très fort) ne compte pas : il teinterait le fond refait
    fort = 1 / (1 + (np.sqrt((d * d).sum(2)) / plafond) ** 4)
    d = np.clip(d, -plafond, plafond)
    m = cv2.GaussianBlur(d, (0, 0), flou)
    var = (cv2.GaussianBlur(d * d, (0, 0), flou) - m * m).sum(2).clip(0)
    p = anneau.astype(np.float32) * fort / (1 + var / 150)
    pf = cv2.GaussianBlur(p, (0, 0), flou)
    d = cv2.GaussianBlur(d * p[..., None], (0, 0), flou) / np.maximum(pf, 1e-3)[..., None]
    d[~anneau] = 0
    p = np.where(anneau, np.clip(pf / np.maximum(cv2.GaussianBlur(anneau.astype(np.float32), (0, 0), flou), 1e-3),
                                 0, 1), 0).astype(np.float32)
    return _pousser_tirer(d.astype(np.float32), p)


def recoller(rgb: np.ndarray, res: np.ndarray, zone: np.ndarray, c, fondu: int = 12,
             avec_ombres: bool = True, ombres_de: np.ndarray | None = None) -> np.ndarray:
    """rgb : photo (h, w, 3) uint8 ; res : résultat de Qwen pour le morceau c (à la taille du morceau) ; zone : bool
    (élargie). -> photo avec le fond récupéré (uint8), changée seulement dans la zone, l'ombre et un bord fondu.
    ombres_de : seulement l'ombre de cette partie de la zone (les personnes et objets, pas le texte : un texte n'a
    pas d'ombre au sol, et le disque rouge derrière un titre, éclairci par Qwen, était pris pour son ombre)."""
    x, y, w, h = c
    if res.shape[:2] != (h, w):
        res = cv2.resize(res, (w, h), interpolation=cv2.INTER_LANCZOS4)
    org8 = rgb[y:y + h, x:x + w]
    objet = zone[y:y + h, x:x + w]
    res, _cc = caler(org8, res, objet)
    res = res.astype(np.float32)
    org = org8.astype(np.float32)
    mm = objet.astype(np.float32)
    if ombres_de is not None:
        avec_ombres = bool(ombres_de[y:y + h, x:x + w].any())
    if avec_ombres:
        mm = np.maximum(mm, ombres(org, res, objet if ombres_de is None else ombres_de[y:y + h, x:x + w] & objet))
    # couleurs et lumière : l'écart mesuré tout autour de la zone (lissé de quelques px, pour ne pas reporter la
    # matière) est prolongé dedans, à toutes les échelles (voir ecart_prolonge) : pas de marche de lumière au bord
    res = res + ecart_prolonge(org, res, mm > 0.5)
    large = cv2.dilate((mm > 0.5).astype(np.uint8), np.ones((fondu, fondu), np.uint8)) > 0
    res = grain(org, res, large)
    a = cv2.GaussianBlur(cv2.dilate(mm, np.ones((fondu, fondu), np.uint8)), (0, 0), fondu / 2)[..., None]
    out = rgb.copy()
    out[y:y + h, x:x + w] = np.clip(org * (1 - a) + res * a + 0.5, 0, 255).astype(np.uint8)
    return out
