"""Récupérer un lettrage : le titre ou le logo d'une image devient un calque SVG net (assistant de Photo, 23/12/2026).

Méthode : la couleur de l'encre et celle du fond (prise juste autour, elle peut changer d'un endroit à l'autre) donnent
la part d'encre de chaque pixel ; agrandie, lissée et seuillée, elle donne le bord exact des lettres, que vtracer change
en courbes. Sans IA : les lettres sont celles de l'image, jamais redessinées ni inventées."""
from __future__ import annotations

import re

import cv2
import numpy as np

COTE_TRAVAIL = 4000        # plus grand côté de l'image agrandie avant de tracer
PIXELS_TRAVAIL = 9_000_000
TRAIT_FIN = 4.0            # traits moins épais (pixels) : traitement des écritures fines


def _lab(rgb: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(np.ascontiguousarray(rgb).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def trouver_encre(rgb: np.ndarray, dedans: np.ndarray) -> np.ndarray:
    """Couleur de l'encre (RVB) : parmi les couleurs de la zone, celle qui touche le moins son bord et qui contraste
    avec lui. rgb (h, w, 3), dedans : zone (bool)."""
    h, w = dedans.shape
    k = min(1.0, 500 / max(h, w))
    p = cv2.resize(rgb, (max(8, round(w * k)), max(8, round(h * k))), interpolation=cv2.INTER_AREA)
    z = cv2.resize(dedans.astype(np.uint8), (p.shape[1], p.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    lab = _lab(p)
    r = max(1, round(min(z.shape) * 0.04))
    bord = z & ~(cv2.erode(np.pad(z.astype(np.uint8), 1), np.ones((2 * r + 1,) * 2, np.uint8))[1:-1, 1:-1] > 0)
    px = lab[z]
    if len(px) < 20:
        return np.zeros(3, np.uint8)
    n = min(5, len(np.unique(px.round(), axis=0)))
    if n < 2:
        return p[z][0]
    cv2.setRNGSeed(1)
    _e, lien, centres = cv2.kmeans(px, n, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.3), 3,
                                   cv2.KMEANS_PP_CENTERS)
    lien = lien.ravel()
    part = np.bincount(lien, minlength=n) / len(lien)
    lb = lien[bord[z]]
    part_bord = np.bincount(lb, minlength=n) / max(1, len(lb))
    fond = int(np.argmax(part_bord))
    ecart = np.linalg.norm(centres - centres[fond], axis=1)
    note = ecart * np.sqrt(part) * np.clip(1 - part_bord / np.maximum(part, 1e-3), 0.05, 1)
    note[fond] = -1
    encre = int(np.argmax(note))
    # trait fin : ce groupe n'est qu'un mélange de l'encre et du fond ; l'encre est au bout du même axe
    pleins = rgb[dedans].astype(np.float32)
    lab = _lab(pleins.reshape(-1, 1, 3)).reshape(-1, 3) - centres[fond]
    axe = (centres[encre] - centres[fond]) / max(1e-3, float(ecart[encre]))
    le_long = lab @ axe
    meme = (le_long > 0.8 * ecart[encre]) & (le_long > 0.88 * np.linalg.norm(lab, axis=1))
    if meme.sum() < 8:
        return np.median(p[z][lien == encre], axis=0).round().astype(np.uint8)
    haut = np.percentile(le_long[meme], 80)
    bout = meme & (le_long >= haut * 0.93) & (le_long <= haut * 1.07 + 1)
    return np.median(pleins[bout], axis=0).round().astype(np.uint8)


def couverture(rgb: np.ndarray, dedans: np.ndarray, encre, tolerance: float = 50) -> np.ndarray:
    """Part d'encre (0..1) de chaque pixel. tolerance 0..100 : plus haut = des teintes plus éloignées comptent."""
    I = rgb.astype(np.float32)
    e = np.asarray(encre, np.float32)
    ecart = np.linalg.norm(_lab(I) - _lab(e.reshape(1, 1, 3)), axis=2)
    h, w = dedans.shape
    # fond : ce qui est loin de l'encre ; sous les lettres, repris tout autour (basse résolution)
    loin = ecart > max(12.0, np.percentile(ecart[dedans], 90) * 0.55)
    r = max(1, round(min(h, w) * 0.006))
    loin = cv2.erode(loin.astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) > 0
    if not loin.any():
        loin = ecart >= np.percentile(ecart, 80)
    fond = np.zeros_like(I)
    poids = np.zeros((h, w), np.float32)
    for s in (max(3.0, min(h, w) * f) for f in (0.03, 0.12, 0.6)):      # le plus près d'abord
        q = cv2.GaussianBlur(loin.astype(np.float32), (0, 0), s)
        m = cv2.GaussianBlur(I * loin[..., None], (0, 0), s)
        reste = (1 - poids) * np.clip(q / 0.05, 0, 1)
        fond += m / np.maximum(q, 1e-6)[..., None] * reste[..., None]
        poids += reste
    fond += np.median(I[loin], axis=0) * (1 - poids)[..., None]
    axe = e - fond
    n2 = (axe * axe).sum(axis=2)
    a = ((I - fond) * axe).sum(axis=2) / np.maximum(n2, 1.0)
    cote = np.linalg.norm(I - fond - np.clip(a, 0, 1.3)[..., None] * axe, axis=2)       # autre couleur que l'encre
    lim = (0.15 + 0.7 * tolerance / 100) * np.sqrt(np.maximum(n2, 1.0)) + 6
    a = np.clip(a, 0, 1) * np.clip(2.0 - cote / lim, 0, 1)
    a[n2 < 15 ** 2] = 0                                                                # fond de la couleur de l'encre
    return a.astype(np.float32) * dedans


def epaisseur(a: np.ndarray) -> float:
    """Épaisseur habituelle des traits, en pixels de l'image (0 : pas de trait plein)."""
    b = (cv2.resize(a, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) > 0.4).astype(np.uint8)
    if not b.any():
        return 0.0
    d = cv2.distanceTransform(b, cv2.DIST_L2, 5)
    crete = (d >= cv2.dilate(d, np.ones((3, 3), np.uint8)) - 1e-3) & (d > 1.2)
    return float(np.average(d[crete], weights=d[crete])) * 2 / 4 if crete.any() else 0.0


def relever(rgb: np.ndarray, dedans: np.ndarray | None = None, encre=None, tolerance: float = 50, lissage: float = 30,
            graisse: float = 0.0, poussieres: float = 20,
            fins: bool | None = None) -> dict | None:
    """rgb : (h, w, 3) uint8, la partie de l'image avec le titre ; dedans : zone (bool). encre : (r, v, b), None =
    trouvée. lissage 0..100 ; graisse : pixels ajoutés (ou enlevés) au bord ; poussieres 0..100 : petites taches
    retirées ; fins : écriture fine (None = reconnue à l'épaisseur des traits). -> {"svg", "encre" "#rrggbb", "masque" (h, w) 0..1, "formes"} ou None (rien trouvé)."""
    import vtracer
    from PIL import Image
    h, w = rgb.shape[:2]
    rgb = np.ascontiguousarray(rgb[..., :3])
    dedans = np.ones((h, w), bool) if dedans is None else dedans
    if min(h, w) < 4 or dedans.sum() < 16:
        return None
    encre = trouver_encre(rgb, dedans) if encre is None else np.asarray(encre, np.uint8)
    a = couverture(rgb, dedans, encre, tolerance)
    if (epaisseur(a) < TRAIT_FIN) if fins is None else fins:
        # encre plus pâle là où le trait est plus fin qu'un pixel ou deux : jugée d'après le plus fort juste à côté
        # (pas sur des lettres pleines : leur contour d'une autre couleur ou leur ombre seraient pris pour de l'encre)
        r = 2 if min(h, w) < 400 else 3
        fort = cv2.dilate(cv2.GaussianBlur(a, (0, 0), 0.5),
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2))
        a = np.clip(a / np.clip(cv2.GaussianBlur(fort, (0, 0), r), 0.3, 1), 0, 1)
    k = min(6.0, COTE_TRAVAIL / max(h, w), (PIXELS_TRAVAIL / (h * w)) ** 0.5)
    k = max(1.0, k)
    W, H = round(w * k), round(h * k)
    g = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    s = (0.35 + 1.6 * lissage / 100) * k
    g = cv2.GaussianBlur(g, (0, 0), s * 0.6)
    plein = (g > 0.5).astype(np.uint8)
    # bosses du bord (compression JPEG, grain) : la distance au bord lissée garde les coins mieux qu'un grand flou
    d = cv2.distanceTransform(plein, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - plein, cv2.DIST_L2, 5)
    d = np.clip(d, -4 * s, 4 * s)
    if lissage > 0:
        d = cv2.GaussianBlur(d, (0, 0), s * 0.7)
    plein = (d + graisse * k > 0).astype(np.uint8)
    n, lab, st, _c = cv2.connectedComponentsWithStats(plein, connectivity=8)
    if n < 2:
        return None
    aires = st[1:, cv2.CC_STAT_AREA]
    mini = max((1.5 * k) ** 2, aires.max() * (poussieres / 100) ** 2 * 0.12)
    garde = np.zeros(n, bool)
    garde[1:] = aires >= mini
    plein = garde[lab].astype(np.uint8)
    trous, lab, st, _c = cv2.connectedComponentsWithStats(1 - plein, connectivity=4)      # piqûres dans les lettres
    petits = np.zeros(trous, bool)
    petits[1:] = st[1:, cv2.CC_STAT_AREA] < max((1.5 * k) ** 2, mini * 0.15)
    plein[petits[lab]] = 1
    if not plein.any():
        return None
    import io
    m = 2                                                 # marge : une lettre au bord reste fermée
    q = np.pad(plein, m)
    t = io.BytesIO()
    Image.fromarray(np.where(q > 0, 0, 255).astype(np.uint8)).convert("RGB").save(t, "PNG", compress_level=1)
    svg = vtracer.convert_raw_image_to_svg(t.getvalue(), img_format="png", colormode="binary", hierarchical="stacked",
                                           mode="spline", filter_speckle=2, corner_threshold=60, length_threshold=4.0,
                                           splice_threshold=45, path_precision=2)
    traces = re.findall(r'<path d="([^"]+)"[^>]*?(?:transform="([^"]+)")?\s*/>', svg)
    if not traces:
        return None
    couleur = "#%02x%02x%02x" % tuple(int(v) for v in encre)
    corps = "".join(f'<path d="{d_}"' + (f' transform="{tr_}"' if tr_ else "") + "/>" for d_, tr_ in traces)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g fill="{couleur}" '
           f'fill-rule="evenodd" transform="scale({w / W:.6f} {h / H:.6f}) translate({-m} {-m})">{corps}</g></svg>')
    net = cv2.resize(plein.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    return {"svg": svg, "encre": couleur, "masque": net, "formes": len(traces)}
