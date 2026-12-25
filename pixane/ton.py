"""Agrandir : la partie ajoutée garde la lumière et la teinte du bord de la photo.

L'IA prolonge parfois l'ombre d'un bord jusqu'au noir (sol de Neoni « Feet Don't Fail Me Now » : 50 à 70 points de clarté
perdus, 25/12/2026). Les petites variations naturelles restent ; les grandes dérives, lentes, sont ramenées près du bord.
Automatique quand un côté est refait en vue serrée (une matière : inventions.resserrer) ; sinon case « Garder la teinte du
bord », car dans une vraie scène un ciel qui change de couleur est voulu (AmEN! : le bleu virait au violet). Sans IA."""
from __future__ import annotations

import cv2
import numpy as np

CLARTE = 10.0            # dérive permise (Lab)
COULEUR = 6.0
DOUCEUR = 0.10           # part du petit côté de la photo : plus fin, c'est du dessin, pas une dérive
GAIN_GRAIN = 1.4         # le relief d'une zone très sombre n'est pas plus renforcé que cela (grain grossier)


def accorder(rgb: np.ndarray, ajout: np.ndarray, cotes=("gauche", "droite", "haut", "bas")) -> np.ndarray:
    """rgb (H, W, 3) ; ajout : pixels faits par l'IA autour de la photo (H, W bool). La photo ne change pas."""
    H, W = ajout.shape
    ys, xs = np.flatnonzero(~ajout.all(axis=1)), np.flatnonzero(~ajout.all(axis=0))
    if not ys.size or not ajout.any():
        return rgb
    y0, y1, x0, x1 = int(ys[0]), int(ys[-1]) + 1, int(xs[0]), int(xs[-1]) + 1
    petit = min(y1 - y0, x1 - x0)
    s = max(2.0, DOUCEUR * petit)
    # effet progressif : rien au bord, entier un peu plus loin (pas de marche)
    x, y = np.arange(W)[None, :], np.arange(H)[:, None]
    loin = {"gauche": x0 - x, "droite": x - x1 + 1, "haut": y0 - y, "bas": y - y1 + 1}
    poids = np.zeros((H, W), np.float32)
    for c in cotes:
        poids = np.maximum(poids, np.clip(loin[c] / (0.12 * petit), 0, 1))
    poids = (poids * poids * (3 - 2 * poids) * ajout)[..., None]
    if not poids.any():
        return rgb
    lab = cv2.cvtColor(np.ascontiguousarray(rgb[..., :3]).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)

    def flou(a, sigma):                       # grand flou : calculé en petit
        k = max(1, int(sigma // 6))
        b = cv2.resize(a, (max(4, a.shape[1] // k), max(4, a.shape[0] // k)), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(b, (0, 0), sigma / k, borderType=cv2.BORDER_REPLICATE)
        return cv2.resize(b, a.shape[1::-1], interpolation=cv2.INTER_LINEAR)
    bord = flou(np.ascontiguousarray(lab[y0:y1, x0:x1]), s)
    bord = flou(np.pad(bord, ((y0, H - y1), (x0, W - x1), (0, 0)), mode="edge"), s)
    lent = flou(lab, s)
    limite = np.array([CLARTE, COULEUR, COULEUR], np.float32)
    voulu = lent + poids * (bord + limite * np.tanh((lent - bord) / limite) - lent)
    # la dérive est remplacée partout (limitée, elle laissait une tache sombre) ; seul le relief a une limite
    relief = lab - lent
    relief[..., :1] *= np.clip(voulu[..., :1] / np.maximum(lent[..., :1], 4), 0.5, GAIN_GRAIN)
    out = voulu + relief
    res = np.clip(cv2.cvtColor(out.astype(np.float32), cv2.COLOR_LAB2RGB) * 255 + 0.5, 0, 255).astype(np.uint8)
    return np.where(poids > 0, res, rgb[..., :3])
