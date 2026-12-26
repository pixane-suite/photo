"""Copier la vraie matière d'un logo (chrome, or, feu, craie…) sur d'autres lettres (26/12/2026).

Aucune IA ni couleur inventée : chaque point des nouvelles lettres est un vrai pixel du logo. Pour choisir lequel, on compare
ce qui fait l'aspect d'une lettre en relief : la distance au bord (en part de l'épaisseur du trait), de quel côté est ce bord
(clair en haut, sombre à droite…), la hauteur dans le mot (reflet d'un chrome), puis les pixels voisins déjà posés, pour que
les morceaux se suivent. Recherche par propagation (« PatchMatch »), du plus grossier au plus fin."""
from __future__ import annotations

import cv2
import numpy as np

from .langue import tr
from .moteur import Annule

COTE = 1500            # plus grand côté des lettres pendant le calcul ; au-delà : même carte de pixels, relue en grand
VOISINS = [(0, 0), (-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1), (-4, 0), (4, 0), (0, -4), (0, 4)]


def _cadre(m: np.ndarray, marge: int) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(m > 0.5)
    if len(ys) < 60:
        raise ValueError(tr("Zone trop petite pour en copier la matière."))
    h, w = m.shape
    return max(0, xs.min() - marge), max(0, ys.min() - marge), min(w, xs.max() + 1 + marge), min(h, ys.max() + 1 + marge)


def _distance(m: np.ndarray) -> np.ndarray:
    return cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE).astype(np.float32)


def _demi_trait(m: np.ndarray) -> float:
    """Demi-épaisseur courante des traits (crêtes de la distance au bord)."""
    d = _distance(m)
    cretes = d[(d >= cv2.dilate(d, np.ones((3, 3))) - 1e-3) & (d > 1)]
    return float(np.percentile(cretes, 70)) if len(cretes) else max(1.0, float(d.max()))


def _guides(m: np.ndarray, r: float, hauteur: float = 1.0) -> np.ndarray:
    """h x w x 4 : profondeur, direction du bord (y, x), hauteur dans la ligne."""
    d = _distance(m)
    lisse = cv2.GaussianBlur(d, (0, 0), max(0.7, r * 0.12))
    gx, gy = cv2.Sobel(lisse, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(lisse, cv2.CV_32F, 0, 1, scale=1 / 8)
    n = np.sqrt(gx * gx + gy * gy) + 1e-3
    prof = np.clip(d / r, 0, 1.3)
    force = np.clip(n * 1.5, 0, 1) * np.clip(1.15 - 0.6 * prof, 0.25, 1)      # au milieu du trait, le bord compte moins
    ys = np.nonzero((m > 0.5).any(1))[0]
    haut = (np.arange(m.shape[0], dtype=np.float32) - ys[0]) / max(1, ys[-1] - ys[0])
    return np.dstack([3.2 * prof, 0.8 * gy / n * force, 0.8 * gx / n * force, np.repeat(hauteur * haut[:, None], m.shape[1], 1)]).astype(np.float32)


def _part_hauteur(rgb: np.ndarray, m: np.ndarray) -> float:
    """Part de l'aspect du logo due à la hauteur (0 : matière pareille partout ; 1 : reflet horizontal d'un chrome)."""
    k = _distance(m) > 0.35 * _demi_trait(m)
    if k.sum() < 100:
        return 0.0
    lum = rgb.mean(2)
    v = lum[k]
    n = k.sum(1)
    moyenne = np.where(n > 0, np.where(k, lum, 0).sum(1) / np.maximum(1, n), 0)
    return float(np.clip((n * (moyenne - v.mean()) ** 2).sum() / max(1e-3, ((v - v.mean()) ** 2).sum()), 0, 1))


def _nettoyer_bord(rgb: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Les pixels du tour (mêlés au fond) prennent la couleur du pixel franc le plus proche."""
    franc = (_distance(m) > min(2.0, 0.45 * _demi_trait(m)))
    if not franc.any():
        return rgb
    _, ident = cv2.distanceTransformWithLabels((~franc).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros((ident.max() + 1, 3), np.float32)
    table[ident[franc]] = rgb[franc]
    return np.where(franc[..., None], rgb, table[ident])


class _Niveau:
    """Une taille de calcul : source et cible, avec leurs guides ; carte : pixel de la source pour chaque pixel posé."""

    def __init__(self, src, ms, mc, r, hauteur):
        self.src, self.ms = src, ms > 0.5
        self.gs, self.gc = _guides(ms, r, hauteur), _guides(mc, r, hauteur)
        self.yc, self.xc = np.nonzero(mc > 0.5)
        self.forme, self.dans = mc.shape, mc > 0.5
        self.rang = np.full(mc.shape, -1, np.int32)
        self.rang[self.yc, self.xc] = np.arange(len(self.yc))
        self.ys, self.xs = np.nonzero(self.ms)
        self.couleur = None

    def depart(self, g):                                          # au hasard parmi les points de même guide
        k = g.integers(0, len(self.ys), len(self.yc))
        return self.ys[k].astype(np.int32), self.xs[k].astype(np.int32)

    def cout(self, y, x, poids):
        """Écart de chaque point de la cible avec le point (y, x) de la source, voisins compris."""
        hs, ws = self.ms.shape
        hc, wc = self.forme
        total = np.zeros(len(self.yc), np.float32)
        compte = np.zeros(len(self.yc), np.float32)
        for i, (dy, dx) in enumerate(VOISINS):
            yc, xc = self.yc + dy, self.xc + dx
            ys, xs = y + dy, x + dx
            ok = (yc >= 0) & (yc < hc) & (xc >= 0) & (xc < wc)
            oks = (ys >= 0) & (ys < hs) & (xs >= 0) & (xs < ws)
            yc, xc, ys, xs = np.clip(yc, 0, hc - 1), np.clip(xc, 0, wc - 1), np.clip(ys, 0, hs - 1), np.clip(xs, 0, ws - 1)
            dc, ds = self.dans[yc, xc] & ok, self.ms[ys, xs] & oks
            e = np.where(dc != ds, 0.6, 0).astype(np.float32)
            if i < 5:
                dg = self.gc[yc, xc] - self.gs[ys, xs]
                e += np.where(dc & ds, (dg * dg).sum(1), 0) * (3.0 if i == 0 else 1.0)
            if poids > 0 and self.couleur is not None:
                dr = (self.couleur[yc, xc] - self.src[ys, xs]) / 255
                e += np.where(dc & ds, (dr * dr).sum(1), 0) * poids
            total += e
            compte += 1
        dedans = (y >= 0) & (y < hs) & (x >= 0) & (x < ws)
        dedans &= self.ms[np.clip(y, 0, hs - 1), np.clip(x, 0, ws - 1)]
        return total / compte + np.where(dedans, 0, 1e3)

    def chercher(self, y, x, poids, tours, g, annuler):
        hs, ws = self.ms.shape
        meilleur = self.cout(y, x, poids)
        portee = max(hs, ws)
        for tour in range(tours):
            if annuler is not None and annuler.is_set():
                raise Annule()
            for pas in ((8, 1) if tour % 2 == 0 else (3, 1)):
                for dy, dx in ((-pas, 0), (pas, 0), (0, -pas), (0, pas)):
                    yv, xv = self.yc + dy, self.xc + dx
                    ok = (yv >= 0) & (yv < self.forme[0]) & (xv >= 0) & (xv < self.forme[1])
                    k = np.where(ok, self.rang[np.clip(yv, 0, self.forme[0] - 1), np.clip(xv, 0, self.forme[1] - 1)], -1)
                    ny = np.where(k >= 0, y[k] - dy, y)
                    nx = np.where(k >= 0, x[k] - dx, x)
                    c = self.cout(ny, nx, poids)
                    mieux = c < meilleur
                    y, x, meilleur = np.where(mieux, ny, y), np.where(mieux, nx, x), np.where(mieux, c, meilleur)
            rayon = portee
            while rayon >= 2:
                ny = np.clip(y + g.integers(-rayon, rayon + 1, len(y)), 0, hs - 1).astype(np.int32)
                nx = np.clip(x + g.integers(-rayon, rayon + 1, len(x)), 0, ws - 1).astype(np.int32)
                c = self.cout(ny, nx, poids)
                mieux = c < meilleur
                y, x, meilleur = np.where(mieux, ny, y), np.where(mieux, nx, x), np.where(mieux, c, meilleur)
                rayon //= 4
        return y.astype(np.int32), x.astype(np.int32)

    def voter(self, y, x, fin=False):
        """Couleur de chaque point : moyenne de ce que proposent ses voisins (deux seulement à la fin, pour rester net)."""
        hs, ws = self.ms.shape
        somme, compte = np.zeros((len(y), 3), np.float32), np.zeros(len(y), np.float32)
        for dy, dx in VOISINS[:1] if fin else VOISINS[:9]:
            yv, xv = np.clip(self.yc + dy, 0, self.forme[0] - 1), np.clip(self.xc + dx, 0, self.forme[1] - 1)
            k = self.rang[yv, xv]
            ys, xs = np.where(k >= 0, y[k] - dy, y), np.where(k >= 0, x[k] - dx, x)
            ok = (ys >= 0) & (ys < hs) & (xs >= 0) & (xs < ws)
            ys, xs = np.clip(ys, 0, hs - 1), np.clip(xs, 0, ws - 1)
            p = (ok & self.ms[ys, xs] & (k >= 0)).astype(np.float32)
            somme += self.src[ys, xs] * p[:, None]
            compte += p
        self.couleur = np.zeros((*self.forme, 3), np.float32)
        self.couleur[self.yc, self.xc] = np.where(compte[:, None] > 0, somme / np.maximum(1, compte)[:, None], self.src[y, x])


def copier(rgb: np.ndarray, logo: np.ndarray, lettres: np.ndarray, annuler=None, progres=None) -> np.ndarray:
    """rgb : image du logo (h x w x 3) ; logo : sa découpe (0..1) ; lettres : transparence des lettres à habiller (0..1).
    -> couleurs (h x w x 3, uint8) à la taille de « lettres » ; la transparence reste celle des lettres."""
    x0, y0, x1, y1 = _cadre(logo, 2)
    src, ms = rgb[y0:y1, x0:x1].astype(np.float32), logo[y0:y1, x0:x1].astype(np.float32)
    a0, b0, a1, b1 = _cadre(lettres, 2)
    mc = lettres[b0:b1, a0:a1].astype(np.float32)
    src = _nettoyer_bord(src, ms)
    hauteur = 1 + 7 * _part_hauteur(src, ms)
    # même épaisseur de trait des deux côtés, à une taille de calcul raisonnable
    reduit = min(1.0, COTE / max(mc.shape))
    rc = _demi_trait(mc) * reduit
    k = rc / _demi_trait(ms)
    k = min(k, COTE / max(ms.shape))                              # logo immense aux traits fins
    def taille(im, f, inter=None):
        h, w = max(8, round(im.shape[0] * f)), max(8, round(im.shape[1] * f))
        return cv2.resize(im, (w, h), interpolation=inter or (cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC))
    etages = max(1, min(4, int(np.log2(max(1.0, rc / 3.0))) + 1))
    g = np.random.default_rng(26)
    y = x = None
    for e in reversed(range(etages)):
        f = 0.5 ** e
        n = _Niveau(np.clip(taille(src, k * f), 0, 255), taille(ms, k * f), taille(mc, reduit * f), max(1.5, rc * f), hauteur)
        if not len(n.ys) or not len(n.yc):
            raise ValueError(tr("Lettres trop fines pour cette matière."))
        if y is None:
            y, x = n.chercher(*n.depart(g), 0, 6, g, annuler)
        else:                                                      # carte de l'étage d'avant, deux fois plus grande
            yv, xv = np.minimum(n.yc // 2, carte.shape[0] - 1), np.minimum(n.xc // 2, carte.shape[1] - 1)
            c = carte[yv, xv]
            y = np.clip(c[:, 0] * 2 + n.yc % 2, 0, n.ms.shape[0] - 1).astype(np.int32)
            x = np.clip(c[:, 1] * 2 + n.xc % 2, 0, n.ms.shape[1] - 1).astype(np.int32)
        for passe in range(3 if e else 2):
            n.voter(y, x)
            y, x = n.chercher(y, x, 6.0, 2 if e else 1, g, annuler)
            if progres is not None:
                progres(1 - (e + 1 - (passe + 1) / 3) / etages)
        carte = np.zeros((*n.forme, 2), np.float32)
        carte[n.yc, n.xc] = np.column_stack([y, x])
        if (~n.dans).any():                                        # le tour prend la carte du bord (agrandissement)
            _, ident = cv2.distanceTransformWithLabels((~n.dans).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            table = np.zeros((ident.max() + 1, 2), np.float32)
            table[ident[n.dans]] = carte[n.dans]
            carte = np.where(n.dans[..., None], carte, table[ident])
    # rendu : votes doux seulement là où deux morceaux se touchent, pixels d'origine ailleurs
    n.voter(y, x)
    doux = n.couleur.copy()
    n.voter(y, x, True)
    net = n.couleur
    dy, dx = np.mgrid[0:n.forme[0], 0:n.forme[1]].astype(np.float32)
    ecart = carte - np.dstack([dy, dx])
    coupe = np.zeros(n.forme, np.float32)
    coupe[1:] = np.maximum(coupe[1:], (np.abs(np.diff(ecart, axis=0)).sum(2) > 1.5))
    coupe[:, 1:] = np.maximum(coupe[:, 1:], (np.abs(np.diff(ecart, axis=1)).sum(2) > 1.5))
    coupe = np.clip(cv2.GaussianBlur(cv2.dilate(coupe, np.ones((3, 3))), (0, 0), 0.8), 0, 1)[..., None]
    pose = net * (1 - coupe) + doux * coupe
    vide = ~n.dans
    if vide.any():
        _, ident = cv2.distanceTransformWithLabels(vide.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        table = np.zeros((ident.max() + 1, 3), np.float32)
        table[ident[n.dans]] = pose[n.dans]
        pose = np.where(vide[..., None], table[ident], pose)
    pose = cv2.resize(pose, (mc.shape[1], mc.shape[0]), interpolation=cv2.INTER_CUBIC)
    sortie = np.zeros((*lettres.shape, 3), np.uint8)
    sortie[b0:b1, a0:a1] = np.clip(pose + 0.5, 0, 255).astype(np.uint8)
    return sortie
