"""Deux versions de la même photo en une (26/12/2026) : une nette mais petite ou carrée, une large mais molle.

La nette est posée au bon endroit sur la large (recalage automatique : échelle, place, rotation légère), ses couleurs
sont accordées à celles de la large (tons larges seulement : aucun détail n'est changé), et son bord est fondu là où
les deux se ressemblent. Sans IA. Besoin réel : pochette de Kendji Girac, photo nette au centre, photo large molle.
"""
from __future__ import annotations

import cv2
import numpy as np

COTE = 1400                  # taille de travail du recalage
RESSEMBLANCE = 0.80          # corrélation des tons, une fois posées, sous laquelle ce n'est pas la même photo


class PasLaMeme(Exception):
    """Les deux images ne se recalent pas."""


def _gris(a: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2GRAY)


def _reduit(g: np.ndarray, cote: int = COTE) -> tuple[np.ndarray, float]:
    k = min(1.0, cote / max(g.shape))
    return (g if k == 1 else cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)), k


def recaler(large: np.ndarray, nette: np.ndarray) -> np.ndarray:
    """Matrice 2 x 3 (échelle, rotation, place) qui pose la nette sur la large."""
    gl, kl = _reduit(_gris(large))
    gn, kn = _reduit(_gris(nette))
    sift = cv2.SIFT_create(6000)
    pl, dl = sift.detectAndCompute(gl, None)
    pn, dn = sift.detectAndCompute(gn, None)
    if dl is None or dn is None or len(pl) < 12 or len(pn) < 12:
        raise PasLaMeme
    paires = [m for m, *r in cv2.BFMatcher().knnMatch(dn, dl, k=2) if r and m.distance < 0.75 * r[0].distance]
    if len(paires) < 12:
        raise PasLaMeme
    a = np.float32([pn[m.queryIdx].pt for m in paires])
    b = np.float32([pl[m.trainIdx].pt for m in paires])
    M, bons = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=5000, confidence=0.999)
    if M is None or int(bons.sum()) < 12:
        raise PasLaMeme
    # affiné sur toute l'image (moins d'un pixel) : la large au travers de la nette, à la taille de travail
    h, w = gn.shape
    try:
        flou = lambda g: cv2.GaussianBlur(g, (0, 0), 1.5)
        vue = cv2.warpAffine(gl, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        dedans = cv2.warpAffine(np.full(gl.shape, 255, np.uint8), M, (w, h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
        _c, plus = cv2.findTransformECC(flou(vue), flou(gn), np.eye(2, 3, dtype=np.float32), cv2.MOTION_EUCLIDEAN,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-6), dedans, 5)
        if abs(plus[0, 2]) < 4 and abs(plus[1, 2]) < 4 and abs(plus[0, 1]) < 0.01:
            # plus : point de « vue » -> point de la nette ; donc nette -> vue -> large
            M = (np.vstack([M, [0, 0, 1]]) @ np.linalg.inv(np.vstack([plus, [0, 0, 1]])))[:2]
    except cv2.error:
        pass
    return np.diag([1 / kl, 1 / kl]) @ M @ np.diag([kn, kn, 1.0])      # échelles d'origine


def _bas(a: np.ndarray, poids: np.ndarray, sigma: float) -> np.ndarray:
    """Tons larges de a, calculés seulement là où poids > 0 (en petit : rapide)."""
    k = min(1.0, 8.0 / sigma)
    H, W = poids.shape
    t = (max(1, round(W * k)), max(1, round(H * k)))
    p = cv2.resize(poids, t, interpolation=cv2.INTER_AREA)
    x = cv2.resize(a * poids[..., None], t, interpolation=cv2.INTER_AREA)
    s = sigma * k
    d = cv2.GaussianBlur(p, (0, 0), s)
    return cv2.resize(cv2.GaussianBlur(x, (0, 0), s) / np.maximum(d, 1e-4)[..., None], (W, H), interpolation=cv2.INTER_LINEAR)


def fusionner(large: np.ndarray, nette: np.ndarray, fondu: float = 0.06) -> tuple[np.ndarray, dict]:
    """large, nette : RGB 8 bits. -> (calque RGBA à la taille de la large, avec son bord fondu ; mesures).
    fondu : largeur du fondu, en part du petit côté de la nette."""
    H, W = large.shape[:2]
    h, w = nette.shape[:2]
    M = recaler(large, nette)
    k = float(np.hypot(M[0, 0], M[1, 0]))
    src = nette[..., :3]
    if k < 0.6:                                             # réduite : d'abord en douceur (sinon crénelage)
        r = max(k, 1 / 16)
        src = cv2.resize(src, (max(1, round(w * r)), max(1, round(h * r))), interpolation=cv2.INTER_AREA)
        M = M @ np.diag([w / src.shape[1], h / src.shape[0], 1.0])
        h, w = src.shape[:2]
    pose = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    dedans = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
    zone = dedans > 0.99
    if zone.sum() < 400:
        raise PasLaMeme
    L = large[..., :3].astype(np.float32)
    petit = lambda a: cv2.GaussianBlur(a.mean(axis=2), (0, 0), max(1.0, max(H, W) / 400))[zone]
    r = float(np.corrcoef(petit(pose), petit(L))[0, 1])
    if not r >= RESSEMBLANCE:
        raise PasLaMeme
    cote = np.sqrt(zone.sum())
    poids = zone.astype(np.float32)
    s = max(6.0, cote * 0.04)
    ecart = _bas(L, poids, s) - _bas(pose, poids, s)
    ecart = np.clip(ecart, -60, 60)
    pose = np.clip(pose + ecart, 0, 255)
    # bord fondu, seulement du côté où la large continue (au bord de l'image, la nette va jusqu'au bout)
    large_bord = cv2.copyMakeBorder(zone.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_REPLICATE)
    large_bord = np.pad(large_bord, int(cote * fondu) + 2, mode="edge")
    d = cv2.distanceTransform(large_bord, cv2.DIST_L2, 5)
    m = int(cote * fondu) + 3
    d = d[m:m + H, m:m + W]
    t = np.clip((d - 1) / max(2.0, cote * fondu), 0, 1)
    alpha = np.where(zone, t * t * (3 - 2 * t), 0)
    xs, ys = np.nonzero(zone.any(axis=0))[0], np.nonzero(zone.any(axis=1))[0]
    fin = lambda a: float(np.abs(cv2.Laplacian(a.mean(axis=2), cv2.CV_32F))[zone].mean())
    infos = {"echelle": k, "place": (int(xs[0]), int(ys[0]), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1), "ressemblance": r,
             "couleur": float(np.abs(ecart[zone]).mean()), "detail": fin(pose) / max(1e-3, fin(L))}
    return np.dstack([pose, alpha * 255]).round().astype(np.uint8), infos


def raccords(rgb: np.ndarray, force: float = 5.0) -> np.ndarray:
    """Vue de contrôle : l'image moins sa version très floue, amplifiée. Un raccord, une bande ou une tache presque
    invisible à l'œil nu y ressort sur du gris."""
    a = rgb[..., :3].astype(np.float32)
    H, W = a.shape[:2]
    s = max(12.0, max(H, W) * 0.02)
    k = min(1.0, 6.0 / s)
    p = cv2.resize(a, (max(1, round(W * k)), max(1, round(H * k))), interpolation=cv2.INTER_AREA)
    bas = cv2.resize(cv2.GaussianBlur(p, (0, 0), s * k), (W, H), interpolation=cv2.INTER_LINEAR)
    fin = cv2.GaussianBlur(a, (0, 0), max(0.8, max(H, W) / 1500))      # le grain caché : seuls les vrais écarts restent
    return np.clip(128 + (fin - bas) * force, 0, 255).astype(np.uint8)
