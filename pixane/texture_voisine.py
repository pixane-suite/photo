"""Grain et texture repris juste à côté (21/12/2026), pour Effacer et Remplir.

Sur un fond granuleux (papier aquarelle, pellicule, photo bruitée), l'IA rend une zone trop lisse (LaMa : un aplat
flou qui se voit comme un carré) ou invente des objets (Flux). Deux remèdes, sans IA :

- regrainer() : dans chaque proposition, là où la zone refaite est plus lisse que le pourtour, son détail fin (image
  moins son flou) est remplacé par celui du pourtour, pris juste à côté (même méthode que le « grain vivant » de Pixane
  Video). Une zone déjà aussi détaillée que le pourtour ne change pas.
- texture_voisine() : une proposition de plus : les couleurs du pourtour prolongées en basse résolution (dégradé doux),
  plus la texture (détail moyen et fin) prise juste à côté. C'est la méthode qui a marché sur la pochette « True
  Colors » de Cyndi Lauper (message de l'assistant IA du 21/12/2026).
"""
from __future__ import annotations

import cv2
import numpy as np


CHOIX = 12               # blocs libres voisins entre lesquels la texture est tirée


def _echelle(h: int, w: int) -> float:
    return max(0.5, max(h, w) / 1920.0)


def _detail(img: np.ndarray, sigma: float) -> np.ndarray:
    f = img.astype(np.float32)
    return f - cv2.GaussianBlur(f, (0, 0), sigma)


def _contours(img: np.ndarray, ou: np.ndarray, k: float) -> np.ndarray:
    """Dessin de l'image (visage, lettres, bord d'objet), à ne jamais prendre pour du grain : copié dans la zone, il y
    gravait des contours fantômes (visage et lettres de Curiosity répétés quatre fois dans l'ajout d'Agrandir,
    25/12/2026). Le grain disparaît dans un léger flou, un contour y reste ; une matière à gros relief (papier, herbe)
    en a partout : seul compte ce qui dépasse nettement l'habitude. ou : pixels où l'habitude est mesurée."""
    g = cv2.cvtColor(np.ascontiguousarray(img[..., :3]), cv2.COLOR_RGB2GRAY).astype(np.float32)
    d = np.abs(cv2.GaussianBlur(g, (0, 0), 1.6 * k) - cv2.GaussianBlur(g, (0, 0), 5 * k))
    habitude = float(np.median(d[ou])) if ou.any() else 0.0
    r = max(1, int(round(2 * k)))
    m = cv2.dilate((d > max(4.0, 6 * habitude)).astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8))
    n, e, st, _c = cv2.connectedComponentsWithStats(m)
    garde = np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT]) >= 16 * k     # un point du grain : gardé
    garde[0] = False
    return garde[e]


def _pose(source: np.ndarray, zone: np.ndarray, libre: np.ndarray, cote: int, mini: float, portee: int):
    """_pris_a_cote, par morceaux de plus en plus petits s'il n'y a pas assez de place entre les contours."""
    T = int(cote)
    pose, pris = _pris_a_cote(source, zone, libre, T, portee)
    while pris.sum() < 0.98 * zone.sum() and T > mini:
        T = max(int(mini), T // 2)
        pose2, pris2 = _pris_a_cote(source, zone & ~pris, libre, T, portee)
        pose = np.where(pris[..., None], pose, pose2)
        pris = pris | pris2
    return pose, pris


def _cadre(zone: np.ndarray, marge: int) -> tuple[slice, slice] | None:
    ys, xs = np.nonzero(zone)
    if ys.size == 0:
        return None
    h, w = zone.shape
    return (slice(max(0, ys.min() - marge), min(h, ys.max() + marge + 1)),
            slice(max(0, xs.min() - marge), min(w, xs.max() + marge + 1)))


def _pris_a_cote(source: np.ndarray, zone: np.ndarray, libre: np.ndarray, cote: int, portee: int):
    """Texture de la zone prise juste à côté, par morceaux entiers (carrés de « cote », qui se recouvrent à moitié et
    se fondent) : chaque morceau vient d'un seul bloc libre du pourtour, le plus près possible ; le motif reste
    naturel (copié point par point, il se répétait en rayures). Rend (valeurs, pris)."""
    h, w = zone.shape
    acc = np.zeros(source.shape, np.float32)
    poids = np.zeros((h, w), np.float32)
    ys, xs = np.nonzero(zone)
    if ys.size == 0:
        return acc, poids > 0
    T = int(max(8, cote))
    pas = max(4, T // 2)
    fen = np.outer(np.hanning(T + 2)[1:-1], np.hanning(T + 2)[1:-1]).astype(np.float32) + 1e-3
    integ = cv2.integral((~libre).astype(np.uint8))         # somme des points interdits d'un rectangle, en O(1)

    def libre_rect(y, x):
        return y >= 0 and x >= 0 and y + T <= h and x + T <= w and \
            integ[y + T, x + T] - integ[y, x + T] - integ[y + T, x] + integ[y, x] == 0
    essais = []
    for r in range(pas, portee + pas, pas):
        n = max(8, int(2 * np.pi * r / pas))
        for k in range(n):
            a = 2 * np.pi * k / n
            essais.append((int(round(r * np.sin(a))), int(round(r * np.cos(a)))))
    essais = np.array(essais, np.int64).reshape(-1, 2)
    dernier = None
    hasard = np.random.default_rng(5)                       # toujours le même résultat pour la même image
    for y0 in range(max(0, ys.min() - T // 2), min(h - T, ys.max()) + 1, pas):
        for x0 in range(max(0, xs.min() - T // 2), min(w - T, xs.max()) + 1, pas):
            if not zone[y0:y0 + T, x0:x0 + T].any():
                continue
            choisi = None
            if dernier is not None and libre_rect(y0 + dernier[0], x0 + dernier[1]):
                choisi = dernier                           # même décalage que le voisin : texture continue
            else:
                # un des blocs libres les plus proches, au hasard : toujours le premier, le même se répétait
                y, x = essais[:, 0] + y0, essais[:, 1] + x0
                bons = np.flatnonzero((y >= 0) & (x >= 0) & (y + T <= h) & (x + T <= w))
                y, x = y[bons], x[bons]
                bons = bons[integ[y + T, x + T] - integ[y, x + T] - integ[y + T, x] + integ[y, x] == 0][:CHOIX]
                if bons.size:
                    choisi = tuple(int(v) for v in essais[bons[hasard.integers(bons.size)]])
            if choisi is None:
                continue
            dernier = choisi
            sy, sx = y0 + choisi[0], x0 + choisi[1]
            acc[y0:y0 + T, x0:x0 + T] += source[sy:sy + T, sx:sx + T] * fen[..., None]
            poids[y0:y0 + T, x0:x0 + T] += fen
    pris = (poids > 0.05) & zone
    return acc / np.maximum(poids, 1e-6)[..., None], pris


def _anneau(zone: np.ndarray, r: int) -> np.ndarray:
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return (cv2.dilate(zone.astype(np.uint8), k) > 0) & ~zone


def _fondu(zone: np.ndarray, r: float) -> np.ndarray:
    """Poids 0..1 dans la zone, qui monte doucement depuis son bord (pas de couture)."""
    d = cv2.distanceTransform(zone.astype(np.uint8), cv2.DIST_L2, 3)
    return np.clip(d / max(1.0, r), 0, 1).astype(np.float32)


def regrainer(resultat: np.ndarray, original: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """resultat, original : (h, w, 3 ou 4) uint8 de même taille ; zone : bool (ce qui a été refait). Rend resultat
    avec le grain du pourtour là où la zone refaite est trop lisse (copie ; resultat tel quel si rien à faire)."""
    h, w = zone.shape
    if resultat.shape[:2] != (h, w) or original.shape[:2] != (h, w) or zone.sum() < 200:
        return resultat
    k = _echelle(h, w)
    portee = int(max(60 * k, 0.6 * max(np.ptp(np.nonzero(zone)[0]), np.ptp(np.nonzero(zone)[1]))))
    c = _cadre(zone, portee)
    z = zone[c]
    r3 = resultat[c][..., :3]
    o3 = original[c][..., :3]
    sigma = 1.6 * k
    fin_r, fin_o = _detail(r3, sigma), _detail(o3, sigma)
    anneau = _anneau(z, max(3, int(round(40 * k)))) & ~_anneau(z, max(1, int(round(4 * k)))) & ~z
    libre = ~(cv2.dilate(z.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
    dessin = _contours(o3, anneau, k)
    anneau &= ~dessin
    libre &= ~dessin
    if anneau.sum() < 100:
        return resultat
    dedans = float(np.abs(fin_r[z]).mean())
    autour = float(np.abs(fin_o[anneau]).mean())
    if autour < 1.0:                          # pourtour lisse : rien à reprendre
        return resultat
    poids = float(np.clip((0.75 - dedans / autour) / 0.45, 0, 1))
    if poids < 0.05:
        return resultat
    pose, pris = _pose(fin_o, z, libre, int(np.clip(min(z.shape) / 4, 24 * k, 96 * k)), 24 * k, portee)
    pose = np.clip(pose, -40, 40)
    p = (_fondu(z, 6 * k) * poids)[..., None] * pris[..., None]
    sortie = resultat.copy()
    nouveau = r3.astype(np.float32) + (pose - fin_r) * p
    sortie[c][..., :3] = np.clip(nouveau + 0.5, 0, 255).astype(np.uint8)
    # (sortie[c] est une vue : l'affectation ci-dessus écrit bien dans sortie)
    return sortie


def rematiere(resultat: np.ndarray, original: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Petite réparation trop lisse au milieu d'une matière marquée (pierre, herbe, vagues) : les couleurs douces de la
    réparation, plus le relief moyen et fin pris à côté. regrainer() ne remet que le grain fin : sur un mur, la tache
    floue se voyait encore (26/12/2026). (h, w, 3) uint8 ; rien ne change hors de la zone."""
    out = np.array(resultat[..., :3])
    H, W = zone.shape
    k = _echelle(H, W)
    nb, lab, st, _c = cv2.connectedComponentsWithStats(zone.astype(np.uint8), connectivity=8)
    interdit = cv2.dilate(zone.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    for i in range(1, nb):
        if st[i, cv2.CC_STAT_AREA] < 60:
            continue
        z = lab == i
        grand = max(st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT])
        portee = int(max(60 * k, grand))
        c = _cadre(z, portee)
        sigma = 7 * k
        source = _detail(np.ascontiguousarray(original[c][..., :3]), sigma)
        refait = _detail(np.ascontiguousarray(out[c]), sigma)
        bord = cv2.dilate(interdit[c].astype(np.uint8), np.ones((2 * int(sigma) + 1,) * 2, np.uint8)) > 0
        anneau = _anneau(z[c], max(8, int(30 * k))) & ~interdit[c]
        if anneau.sum() < 100:
            continue
        reste = float(np.abs(refait[z[c]]).mean()) / max(1.0, float(np.abs(source[anneau]).mean()))
        poids = float(np.clip((0.85 - reste) / 0.4, 0, 1))            # déjà aussi détaillée qu'autour : laissée
        if poids < 0.05:
            continue
        cote = int(np.clip(min(st[i, 2], st[i, 3]) / 2, 16 * k, 96 * k))
        pose, pris = _pose(source, z[c], ~bord, cote, 12 * k, portee)
        if pris.any():                        # des morceaux qui se recouvrent s'affaiblissent : force du pourtour rétablie
            force = float(np.abs(source[anneau]).mean()) / max(1.0, float(np.abs(pose[pris]).mean()))
            pose = pose * float(np.clip(force, 1.0, 1.6))
        p = (_fondu(z[c], 5 * k) * poids)[..., None] * pris[..., None]
        out[c] = np.clip(out[c].astype(np.float32) + (np.clip(pose, -90, 90) - refait) * p + 0.5, 0, 255).astype(np.uint8)
    return out


def texture_voisine(original: np.ndarray, zone: np.ndarray) -> np.ndarray | None:
    """Proposition sans IA : couleurs du pourtour prolongées doucement + texture prise juste à côté. original :
    (h, w, 4) uint8 RGBA ; zone : bool. None si la zone est trop petite ou sans pourtour."""
    h, w = zone.shape
    if original.shape[:2] != (h, w) or zone.sum() < 400:
        return None
    k = _echelle(h, w)
    ys, xs = np.nonzero(zone)
    taille = max(np.ptp(ys), np.ptp(xs)) + 1
    portee = int(max(80 * k, 0.8 * taille))
    c = _cadre(zone, portee)
    z = zone[c]
    rgb = original[c][..., :3].astype(np.float32)
    ch, cw = z.shape
    # 1) couleurs : prolongées en basse résolution (un dégradé doux, sans forme inventée)
    f = max(1, int(taille / 48))
    petit = cv2.resize(rgb, (max(4, cw // f), max(4, ch // f)), interpolation=cv2.INTER_AREA)
    zp = cv2.resize(z.astype(np.uint8) * 255, (petit.shape[1], petit.shape[0]), interpolation=cv2.INTER_AREA) > 0
    zp = cv2.dilate(zp.astype(np.uint8), np.ones((3, 3), np.uint8))
    bas = cv2.inpaint(np.clip(petit, 0, 255).astype(np.uint8), zp, 5, cv2.INPAINT_TELEA).astype(np.float32)
    bas = cv2.resize(bas, (cw, ch), interpolation=cv2.INTER_CUBIC)
    bas = cv2.GaussianBlur(bas, (0, 0), max(1.0, f * 0.8))
    # 2) texture : le détail (jusqu'à la taille des taches du papier) pris juste à côté
    sigma = max(2.0, f * 1.2)
    detail = rgb - cv2.GaussianBlur(rgb, (0, 0), sigma)
    libre = ~(cv2.dilate(z.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
    libre &= ~_contours(original[c], libre & _anneau(z, max(8, int(round(60 * k)))), k)   # matière d'à côté
    pose, pris = _pose(detail, z, libre, int(np.clip(taille / 4, 32 * k, 128 * k)),
                       max(32 * k, taille / 8), portee)            # une seule réduction : plus petit, la matière se perd
    if pris.sum() < 0.9 * z.sum():
        return None
    pose = np.clip(pose, -60, 60)
    nouveau = np.clip(bas + pose + 0.5, 0, 255).astype(np.uint8)
    sortie = original.copy()
    vue = sortie[c]
    m = z & pris
    vue[..., :3][m] = nouveau[m]
    vue[..., 3][m] = 255
    return sortie
