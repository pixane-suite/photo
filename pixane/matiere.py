"""Effet de calque « Matière 3D » (24/12/2026) : lettres ou formes en pierre, marbre, métal, or, bois, rouille ou sang.

Calcul en numpy, sans IA, sans image ni téléchargement : le relief part de la distance au bord des lettres (bord arrondi,
ébréché selon l'usure), la matière est un bruit tiré d'une graine fixe (même résultat à chaque fois, et elle suit le
calque quand il bouge), puis tout est éclairé par une lampe. Le côté du volume est fait de la même matière, plus sombre."""
from __future__ import annotations

import math

import cv2
import numpy as np

MATIERES = {"pierre": "Pierre", "marbre": "Marbre", "metal": "Métal brossé", "or": "Or", "bois": "Bois",
            "rouille": "Rouille", "sang": "Sang"}
# couleur, relief de la surface, force et finesse du reflet, part « métal » (reflet du décor au lieu d'un reflet blanc)
FICHES = {"pierre": ((146, 138, 126), 1.0, 0.10, 10, 0.0), "marbre": ((206, 201, 192), 0.18, 0.22, 45, 0.0),
          "metal": ((186, 190, 196), 0.20, 0.55, 30, 1.0), "or": ((232, 172, 62), 0.16, 0.60, 40, 1.0),
          "bois": ((156, 100, 54), 0.40, 0.12, 14, 0.0), "rouille": ((146, 78, 40), 0.90, 0.14, 12, 0.25),
          "sang": ((112, 3, 5), 0.10, 0.90, 70, 0.0)}


def _bruit(h: int, w: int, pas_y: float, pas_x: float, graine: int, dx: float = 0, dy: float = 0) -> np.ndarray:
    """Bruit doux (-1..1), une valeur tous les « pas » pixels. dx, dy : origine de la matière dans l'image."""
    g = np.random.default_rng(graine).uniform(-1, 1, (64, 64)).astype(np.float32)
    xs = np.mod((np.arange(w, dtype=np.float32) - dx) / max(0.5, pas_x), 64)
    ys = np.mod((np.arange(h, dtype=np.float32) - dy) / max(0.5, pas_y), 64)
    g = np.pad(g, ((2, 3), (2, 3)), mode="wrap")
    return cv2.remap(g, np.broadcast_to(xs[None] + 2, (h, w)).copy(), np.broadcast_to(ys[:, None] + 2, (h, w)).copy(),
                     cv2.INTER_CUBIC)


def _nuage(h, w, pas, graine, dx, dy, etages=5, etire=1.0) -> np.ndarray:
    s, force, total = np.zeros((h, w), np.float32), 1.0, 0.0
    for k in range(etages):
        p = pas / 2 ** k
        if p < 1.2 and k:
            break
        s += force * _bruit(h, w, p, p * etire, graine + 17 * k, dx, dy)
        total += force
        force *= 0.55
    return s / total


def _surface(nom: str, h, w, pas, graine, dx, dy) -> tuple[np.ndarray, np.ndarray]:
    """(couleurs linéaires, hauteur de la surface de -1 à 1) de la matière, à plat."""
    base = (np.float32(FICHES[nom][0]) / 255) ** 2.2
    n = lambda p, k, e=5, etire=1.0: _nuage(h, w, max(2.0, pas * p), graine + 101 * k, dx, dy, e, etire)
    if nom == "pierre":
        a, fin = n(1, 1), n(0.10, 2, 3)
        creux = np.clip(n(0.28, 3, 4) * 2.2 - 0.75, 0, 1)                     # trous de la roche
        ton = 1 + 0.42 * a + 0.30 * fin - 0.45 * creux
        rgb = base * ton[..., None] * (1 + n(1.6, 4, 3)[..., None] * np.float32([0.14, 0.03, -0.12]))
        return rgb, 0.45 * a + 0.40 * fin - 0.9 * creux
    if nom == "marbre":
        t = n(1.4, 1)
        v = 1 - np.abs(np.sin(6 * n(1.8, 2) + 2.2 * t))
        veines = np.clip(v, 0, 1) ** 7 * np.clip(0.75 + t, 0.15, 1)
        ton = 1 + 0.10 * n(0.5, 3)
        gris = np.float32([0.16, 0.17, 0.19])
        k = np.clip(0.95 * veines + 0.14 * np.clip(-t, 0, 1), 0, 1)[..., None]
        return base * ton[..., None] * (1 - k) + gris * k, 0.3 * t - 0.5 * veines
    if nom in ("metal", "or"):
        brosse = _bruit(h, w, 1.3, max(6.0, pas * 0.9), graine + 5, dx, dy) + 0.6 * _bruit(h, w, 2.6, pas * 2.0, graine + 6, dx, dy)
        taches = n(1.2, 3)
        f = 0.10 if nom == "metal" else 0.03
        return base * (1 + f * brosse + 0.10 * taches)[..., None], (0.8 if nom == "metal" else 0.15) * brosse + 0.35 * taches
    if nom == "bois":
        onde = n(1.6, 1, 3, 5.0)
        ys = (np.arange(h, dtype=np.float32) - dy)[:, None] / max(2.0, pas * 0.16)
        cernes = 0.5 + 0.5 * np.sin(ys + 9 * onde)
        fil = _bruit(h, w, 1.6, max(8.0, pas * 0.6), graine + 7, dx, dy)
        ton = 0.62 + 0.55 * cernes ** 1.6 + 0.13 * fil + 0.12 * n(0.8, 4)
        return base * ton[..., None] * np.float32([1, 0.97, 0.90]), 0.7 * cernes + 0.35 * fil - 0.5
    if nom == "rouille":
        a, fin = n(0.8, 1), n(0.12, 2, 3)
        k = np.clip(0.5 + 1.5 * a + 0.5 * fin, 0, 1)[..., None]
        sombre, vif = (np.float32([66, 40, 30]) / 255) ** 2.2, (np.float32([196, 104, 44]) / 255) ** 2.2
        return (sombre * (1 - k) + vif * k) * (1 + 0.35 * fin)[..., None], 0.5 * a + 0.55 * fin
    return base * (1 + 0.15 * n(1.2, 1))[..., None], n(0.7, 2, 2)              # sang


def rendre(A: np.ndarray, e, origine: tuple[float, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """A : transparence du calque (0..1) ; e : l'effet ; origine : coin des lettres dans A.
    -> (couleur du côté, alpha du côté, couleur de la face, alpha de la face)."""
    h, w = A.shape
    nom = e.r("matiere") if e.r("matiere") in FICHES else "pierre"
    _c, bosse, reflet, finesse, metal = FICHES[nom]
    graine = 1000 * int(e.r("variante"))
    pas = max(4.0, float(e.r("grain")))
    dx, dy = origine
    rgb, surface = _surface(nom, h, w, pas, graine, dx, dy)
    teinter = e.r("teinter") / 100
    if teinter > 0:                                       # la couleur choisie, avec les détails de la matière
        from .styles import _rgb
        lum = rgb @ np.float32([0.2126, 0.7152, 0.0722])
        cible = _rgb(e.r("couleur")) ** 2.2
        rgb = rgb * (1 - teinter) + cible * (lum / max(1e-3, float(lum.mean())))[..., None] * teinter

    # relief : distance au bord, ébréchée par l'usure
    bord = max(0.5, float(e.r("bord")))
    usure = e.r("usure") / 100
    d = cv2.distanceTransform((A > 0.5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE).astype(np.float32)
    d = cv2.GaussianBlur(d, (0, 0), max(0.8, min(2.5, bord * 0.14)))      # marches de la distance : dents dans les reflets
    face = A.copy()
    if usure > 0:
        eclats = np.clip(_nuage(h, w, max(4.0, bord * 2.2), graine + 900, dx, dy, 4) * 1.8 - 0.25, 0, 1)
        d = d - eclats * usure * bord * 1.6
        face = np.where(eclats * usure > 0.02, A * np.clip(d + 0.5, 0, 1), A)
    t = np.clip(d / bord, 0, 1)
    H = bord * 0.75 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    H = cv2.GaussianBlur(H, (0, 0), max(0.6, bord * 0.06))
    H = H + surface * bosse * (e.r("relief") / 100) * min(6.0, max(1.0, pas * 0.035))

    gx, gy = cv2.Sobel(H, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(H, cv2.CV_32F, 0, 1, scale=1 / 8)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx * n, -gy * n, n
    az, alt = math.radians(e.r("angle")), math.radians(max(5.0, e.r("altitude")))
    lx, ly, lz = math.cos(alt) * math.cos(az), -math.cos(alt) * math.sin(az), math.sin(alt)
    lampe = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    k = math.sqrt(lx * lx + ly * ly + (lz + 1) ** 2)
    brillant = np.clip((nx * lx + ny * ly + nz * (lz + 1)) / k, 0, 1) ** finesse
    creux = np.clip(1 - (cv2.GaussianBlur(H, (0, 0), max(1.0, bord * 0.6)) - H) * 0.16, 0.35, 1.1)   # recoins plus sombres
    mat = (0.30 + 0.95 * lampe / max(0.35, lz)) * creux
    if metal > 0:                                         # le décor se reflète : ciel clair, horizon sombre, sol
        haut = -2 * ny * nz + 0.10 * _bruit(h, w, pas * 3, pas * 3, graine + 40, dx, dy)
        yy = (np.arange(h, dtype=np.float32)[:, None] - dy) / max(1.0, float(np.ptp(np.flatnonzero(A.any(axis=1)))) + 1)
        ciel = np.interp(np.clip(haut + 0.5 - 0.9 * (yy - 0.5), -1, 2), [-1, 0.0, 0.36, 0.52, 0.68, 1.0, 2],
                         [0.10, 0.32, 0.72, 0.42, 0.90, 1.55, 1.8]).astype(np.float32)
        mat = mat * (1 - metal) + (0.25 * mat + 0.80 * ciel * creux) * metal
    blanc = np.float32([1, 1, 1]) * (1 - 0.6 * metal) + rgb / np.maximum(rgb.max(axis=2, keepdims=True), 1e-3) * 0.6 * metal
    out = rgb * mat[..., None] + blanc * (brillant * reflet)[..., None]

    # côté du volume : la forme recopiée pas à pas, dans la même matière, de plus en plus sombre
    cote_rgb, cote = np.zeros((h, w, 3), np.float32), np.zeros_like(A)
    prof = float(e.r("profondeur"))
    if prof >= 1:
        from .styles import decaler
        a = math.radians(e.r("direction"))
        ux, uy = math.cos(a), -math.sin(a)
        rang = np.zeros_like(A)
        for i in range(int(math.ceil(prof)), 0, -1):
            s = decaler(face, ux * i, uy * i)
            rang = np.where(s > 0.5, i / prof, rang)
            cote = np.maximum(cote, s)
        # pan éclairé ou non : sens du bord d'où il part
        f = cv2.GaussianBlur(cote, (0, 0), max(1.0, prof * 0.35))
        fx, fy = -cv2.Sobel(f, cv2.CV_32F, 1, 0), -cv2.Sobel(f, cv2.CV_32F, 0, 1)
        k = np.maximum(np.hypot(fx, fy), 1e-4)
        pan = np.clip(0.5 + 0.5 * (fx * lx + fy * ly) / k, 0, 1)
        ton = (0.16 + 0.30 * pan) * (1 - 0.45 * np.clip(rang, 0, 1)) * (1 + 0.30 * surface)
        cote_rgb = rgb * np.clip(ton, 0.03, 1)[..., None]
    def fini(c):                                          # les fortes lumières s'arrondissent au lieu d'être coupées
        c = np.maximum(c, 0)
        c = np.where(c > 0.65, 0.65 + 0.35 * (1 - np.exp(-(c - 0.65) / 0.35)), c)
        return (c ** (1 / 2.2)).astype(np.float32)
    return fini(cote_rgb), cote.astype(np.float32), fini(out), face.astype(np.float32)
