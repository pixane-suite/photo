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

import re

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


# « la femme qui monte le cheval » : Qwen n'enlevait que la femme, le cheval restait (cavalière, 15/12/2026) ; un second
# tour coûtait une proposition de plus. Les deux sont nommés dès le départ. Seulement pour ce qu'une personne porte, monte
# ou mène (pas « sur la plage » : le décor serait enlevé).
_AVEC = re.compile(r"^(.+?)\s+(?:who is\s+|that is\s+)?(riding|carrying|pushing|pulling|walking|leading|holding|"
                   r"on(?=\s+(?:a|an|the|his|her|their)\s+(?:\w+\s+)?(?:horse|pony|bike|bicycle|motorbike|motorcycle|"
                   r"scooter|skateboard|surfboard|camel|donkey)\b))\s+(.+)$", re.IGNORECASE)


def tout_nommer(nom: str) -> str:
    """« the woman riding the horse » -> « the woman and the horse » (les deux enlevés ensemble)."""
    m = _AVEC.match(nom.strip())
    if not m or " and " in nom:
        return nom
    return f"{m.group(1)} and {m.group(3)}"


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


def en_face(photo: np.ndarray, res: np.ndarray, change: np.ndarray | None = None) -> np.ndarray:
    """Image entière redessinée par l'IA, remise en face de la photo (même taille, RGB) : Flux Kontext zoome ou décale
    souvent tout de quelques pixels à 2 % (double contour autour d'une personne après Remplacer le ciel, halo après
    Retouche du visage, 27/12/2026). D'abord en petit (grands décalages), puis en entier.
    change : ce que l'IA devait changer (le ciel), pas comparé. Recalage douteux : rendue telle quelle."""
    H, W = photo.shape[:2]
    if res.shape != photo.shape or min(H, W) < 64:
        return res
    hors = np.ones((H, W), np.uint8)
    if change is not None:
        r = max(3, round(0.01 * max(H, W)))
        hors = (cv2.dilate(change.astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) == 0).astype(np.uint8)
    if hors.mean() < 0.03:
        return res
    gris = lambda i: cv2.cvtColor(np.ascontiguousarray(i), cv2.COLOR_RGB2GRAY).astype(np.float32)

    def contours(g):                                     # la lumière a pu changer (coucher de soleil) : le dessin seul
        return cv2.GaussianBlur(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)), (0, 0), 1.5)
    a, b = gris(photo), gris(res)
    w = np.eye(2, 3, dtype=np.float32)
    cc = 0.0
    fait = 1.0
    for cote in (300, 1200):
        k = min(1.0, cote / max(H, W))
        t = (max(16, round(W * k)), max(16, round(H * k)))
        petit = lambda i: cv2.resize(i, t, interpolation=cv2.INTER_AREA)
        w[:, 2] *= k / fait
        fait = k
        try:
            cc, w = cv2.findTransformECC(contours(petit(a)), contours(petit(b)), w, cv2.MOTION_AFFINE,
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6),
                                         cv2.resize(hors, t, interpolation=cv2.INTER_NEAREST), 5)
        except cv2.error:
            return res
    w[:, 2] /= fait
    # place des coins : jamais plus de 8 % de l'image
    coins = np.float32([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]])
    if cc < 0.35 or np.abs(coins @ w.T - coins[:, :2]).max() > 0.08 * max(H, W):
        return res
    out = cv2.warpAffine(res, w, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    # gardé seulement si le résultat ressemble plus à la photo qu'avant
    m = hors > 0
    ecart = lambda i: float(np.abs(contours(gris(i)) - contours(a))[m].mean())
    return out if ecart(out) < ecart(res) else res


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


LIMITE_REFAIT = 0.008      # bande mesurée juste dans la limite de ce que l'IA a redessiné (part du morceau)
OBJET_COUPE = 28.0         # éclairci de plus de 28 niveaux jusqu'à cette limite : pas une ombre, un objet coupé

AUTRE_COULEUR = 12.0       # écart de couleur (a, b) d'un objet voisin ; une ombre : 1 à 9 (vélos, fauteuil, parasol)


def ombres_proches(org: np.ndarray, res: np.ndarray, objet: np.ndarray, seuil: float = 8.0,
                   refait: np.ndarray | None = None, meme_couleur: bool = False) -> np.ndarray:
    """Ombre douce juste autour de l'objet, que Qwen a enlevée avec lui : là où il a éclairci la photo plus que tout
    autour (son changement de lumière général est retiré), près de l'objet (un cinquième de sa taille), relié à lui,
    sans toucher le bord du morceau (sinon : une coupure droite dans la mer, défaut 8). Sans elle, l'ombre d'une
    personne allongée revenait en cerne sombre autour du sol refait (défaut 6).
    refait : pixels que l'IA a pu redessiner. Une « ombre » encore franche à cette limite est un objet coupé en deux
    (le bas d'un panneau rond remplacé par du ciel, affiche de rue, 14/12/2026) : laissé tel quel.
    meme_couleur : une ombre assombrit sans changer la couleur ; un morceau d'une autre couleur (des serviettes à côté
    du parasol enlevé) est un objet voisin, gardé. -> float32 0/1."""
    if not objet.any():
        return np.zeros(objet.shape, np.float32)
    L = lambda i: cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32)
    d = cv2.GaussianBlur(L(res) - L(org), (0, 0), 3)
    ys, xs = np.nonzero(objet)
    taille = max(xs.max() - xs.min(), ys.max() - ys.min(), 1)
    loin = max(6, int(0.2 * taille))
    dist = cv2.distanceTransform((~objet).astype(np.uint8), cv2.DIST_L2, 5)
    anneau = (dist > loin) & (dist <= 2 * loin)
    if anneau.sum() < 50:
        return np.zeros(objet.shape, np.float32)
    d = d - np.median(d[anneau])
    cand = ((d > seuil) & (dist <= loin)) | objet
    _nb, etiq = cv2.connectedComponents(cand.astype(np.uint8), connectivity=8)
    garde = np.isin(etiq, np.setdiff1d(np.unique(etiq[objet]), [0])) & ~objet
    bord = np.zeros_like(garde)
    bord[[0, -1], :] = True
    bord[:, [0, -1]] = True
    nb, et2 = cv2.connectedComponents(garde.astype(np.uint8), connectivity=8)
    touche = np.setdiff1d(np.unique(et2[bord & garde]), [0])
    garde &= ~np.isin(et2, touche)
    if refait is not None and refait.any() and not refait.all():
        limite = cv2.distanceTransform(cv2.copyMakeBorder(refait.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_REPLICATE),
                                       cv2.DIST_L2, 5)[1:-1, 1:-1] <= LIMITE_REFAIT * max(h for h in objet.shape)
        for i in np.setdiff1d(np.unique(et2[limite & garde]), [0]):
            au_bord = (et2 == i) & limite & refait
            if au_bord.sum() >= 20 and float(np.percentile(d[au_bord], 75)) > OBJET_COUPE and float(
                    np.median(d[et2 == i])) > 0.75 * OBJET_COUPE:
                garde &= et2 != i
    if meme_couleur and garde.any():
        ab = lambda i: cv2.GaussianBlur(cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8),
                                                     cv2.COLOR_RGB2LAB)[..., 1:].astype(np.float32), (0, 0), 2)
        ecart = np.linalg.norm(ab(res) - ab(org), axis=2)
        nb, et3 = cv2.connectedComponents(garde.astype(np.uint8), connectivity=8)
        for i in range(1, nb):
            m = et3 == i
            if m.sum() >= 30 and float(np.percentile(ecart[m], 80)) > AUTRE_COULEUR:
                garde &= ~m
    garde = cv2.morphologyEx(garde.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return cv2.dilate(garde, np.ones((5, 5), np.uint8)).astype(np.float32)


COHERENCE_GRAIN = 0.5      # au-delà, un bloc a une direction (rainures, joints) : ce n'est pas du grain
GRAIN_POINTE = 1.6         # pointe d'un bloc de grain, face à la pointe médiane : au-delà, il contient un objet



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
    # couleur (Lab) de chaque bloc : la luminosité seule prenait le bardage à rainures d'un hangar, aussi clair que le
    # sable, et posait ses rayures sur le sable refait (cavalière, 16/12/2026)
    lab = lambda i: cv2.GaussianBlur(cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB)
                                     .astype(np.float32), (0, 0), bloc / 2)
    l_org, l_res = lab(org), lab(res)
    # ni rainure ni joint : un vrai grain n'a pas de direction. Le grain large (flou 5) prenait les rainures d'un
    # bardage et les posait en rayures verticales sur le sable (cavalière, 16/12/2026). Cohérence du tenseur de
    # structure : grain 0,1 à 0,3 ; rainures 0,6 et plus
    gg = g_org.mean(axis=2)
    gx, gy = cv2.Sobel(gg, cv2.CV_32F, 1, 0), cv2.Sobel(gg, cv2.CV_32F, 0, 1)

    def coherence(sy, sx):
        a_, b_, c_ = (float((m[sy:sy + bloc, sx:sx + bloc]).sum()) for m in (gx * gx, gy * gy, gx * gy))
        return np.hypot(a_ - b_, 2 * c_) / max(a_ + b_, 1e-6)
    sans_direction = [s for s in sources if coherence(*s) < COHERENCE_GRAIN]
    if len(sans_direction) >= 8:                          # (avant le tri par force : le bardage, très lisse, était
        sources = sans_direction                          # presque tout ce qui restait)
    energie = np.array([np.abs(g_org[sy:sy + bloc, sx:sx + bloc]).mean() for sy, sx in sources])
    # le vrai grain est partout : sa force se lit dans les parties les plus lisses. La moitié la plus lisse ne suffisait
    # pas : entourée de feuillage, c'était encore du feuillage, posé sur un panneau et une barrière (13/12/2026)
    base = max(float(np.percentile(energie, 5)), 0.15)
    garde = energie <= 1.7 * base
    if garde.sum() < 8:
        garde = energie <= np.sort(energie)[min(len(energie), 8) - 1]
    # ni oiseau ni caillou : un point isolé change à peine la force d'un bloc, mais recopié partout il sème le ciel et le
    # sable de points (parasol, cheval, 14/12/2026). Il se voit à sa pointe, comparée à celle des autres blocs
    pointe = np.array([np.abs(g_org[sy:sy + bloc, sx:sx + bloc]).max() for sy, sx in sources])
    sans_point = garde & (pointe <= GRAIN_POINTE * np.median(pointe[garde]))
    if sans_point.sum() >= 8:
        garde = sans_point
    sources = [s for s, k in zip(sources, garde) if k]
    force = float(energie[garde].mean())
    # rien de lisse tout autour (un buisson, du goudron) : le grain du reste de la photo fait foi (le ciel, un mur)
    moyen = cv2.boxFilter(np.abs(g_org).mean(axis=2), -1, (bloc, bloc))
    clair = cv2.boxFilter(org.mean(axis=2).astype(np.float32), -1, (bloc, bloc))
    juge = (clair > 12) & (clair < 243) & (cv2.dilate(zone.astype(np.uint8), np.ones((bloc, bloc), np.uint8)) == 0)
    if juge.sum() > 4000:                                 # (ni le noir ni le blanc purs, qui n'ont pas de grain)
        photo = max(0.15, 1.3 * float(np.percentile(moyen[juge], 5)))
        if force > 1.5 * photo:
            g_org = g_org * (photo / force)
            force = photo
    l_src = np.array([l_org[sy + bloc // 2, sx + bloc // 2] for sy, sx in sources])
    p_src = np.array([(sy + bloc / 2, sx + bloc / 2) for sy, sx in sources], np.float32)
    loin = 20.0 / max(H, W)                                # le plus proche aussi : la même matière, en général
    nouveau = np.zeros_like(res)
    poids = np.zeros((H, W, 1), np.float32)
    fen = np.outer(np.hanning(bloc + 2)[1:-1], np.hanning(bloc + 2)[1:-1]).astype(np.float32)[..., None]
    ys, xs = np.nonzero(zone)
    for yy in range(max(0, ys.min() - bloc), min(H - bloc, ys.max() + 1), bloc // 2):
        for xx in range(max(0, xs.min() - bloc), min(W - bloc, xs.max() + 1), bloc // 2):
            if not zone[yy:yy + bloc, xx:xx + bloc].any():
                continue
            ecart = np.linalg.norm(l_src - l_res[yy + bloc // 2, xx + bloc // 2], axis=1)
            ecart += loin * np.hypot(p_src[:, 0] - (yy + bloc / 2), p_src[:, 1] - (xx + bloc / 2))
            proches = np.argsort(ecart)[:12]
            sy, sx = sources[proches[rng.integers(len(proches))]]
            nouveau[yy:yy + bloc, xx:xx + bloc] += g_org[sy:sy + bloc, sx:sx + bloc] * fen
            poids[yy:yy + bloc, xx:xx + bloc] += fen ** 2
    nouveau = nouveau / np.sqrt(np.maximum(poids, 1e-6))
    # le grain de Qwen est remplacé là où il n'y a que du grain ; un vrai détail (bord, feuille, fissure) est gardé
    fin = hp(res)
    local = cv2.GaussianBlur(np.abs(fin).mean(axis=2), (0, 0), 2.0)
    k = np.clip(2.0 - local / (1.5 * force + 0.3), 0, 1)[..., None]
    return np.where(zone[..., None], res - k * fin + nouveau, res)


def _taches_claires(img: np.ndarray, ou: np.ndarray, contraste: float = 10.0):
    """Petites taches claires (flocons, poussières) : masque, nombre pour 10 000 px de `ou`, taille médiane."""
    L = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32)
    th = cv2.morphologyEx(L, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    m = ((th > contraste) & ou).astype(np.uint8)
    n, etiq, st, _ = cv2.connectedComponentsWithStats(m)
    a = st[1:, cv2.CC_STAT_AREA]
    bons = np.nonzero((a >= 2) & (a <= 150))[0] + 1
    return np.isin(etiq, bons), len(bons) / max(int(ou.sum()), 1) * 1e4, float(np.median(a[bons - 1])) if len(bons) else 0.0


GRAIN_MAXI = 10.0          # changement moyen (niveaux) au-delà duquel le grain repris large n'est plus du grain


def grain_adapte(org: np.ndarray, res: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Grain de la photo reposé dans la zone. Quand Qwen a dessiné de plus grosses taches claires que celles de la
    photo autour (la neige fine refaite en gros tirets, défaut 2), le grain est reposé à plus grande échelle dans les
    parties unies (ciel, mur) : ses tirets y sont remplacés par la neige de la photo. Sinon (et sur les contours),
    seulement le grain le plus fin, pour garder ses détails (les fentes d'un plancher, défaut 6)."""
    g1 = grain(org, res, zone, sig=1.0)
    anneau = (cv2.dilate(zone.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0) &         ~(cv2.dilate(zone.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)
    if zone.sum() < 2000 or anneau.sum() < 2000:
        return g1
    _t, nb, taille = _taches_claires(res, zone)
    _t, nb_o, taille_o = _taches_claires(org, anneau)
    # … ou quand la texture de Qwen est plus grossière que le grain de la photo : des « vers » de 4 à 6 px dans un
    # grain fin d'un pixel (défaut 5). Mesure : part du détail moyen (entre flous 1 et 3) face au détail fin
    gris = lambda i: cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    def grossier(i, ou):
        g = gris(i)
        b1, b3 = cv2.GaussianBlur(g, (0, 0), 1), cv2.GaussianBlur(g, (0, 0), 3)
        return float(np.abs(b1 - b3)[ou].mean()) / max(float(np.abs(g - b1)[ou].mean()), 0.5)
    taches = nb >= 15 and nb_o >= 15 and taille >= 1.4 * max(taille_o, 1.0)
    if not taches and grossier(res, zone) < 1.6 * grossier(org, anneau):
        return g1
    L = cv2.GaussianBlur(cv2.cvtColor(np.clip(res, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32),
                         (0, 0), 4)
    pente = np.hypot(cv2.Sobel(L, cv2.CV_32F, 1, 0), cv2.Sobel(L, cv2.CV_32F, 0, 1))
    w = np.clip(1 - (pente - 2) / 6, 0, 1)[..., None]
    if not taches:                                      # vers de Qwen : grain repris plus large, jusque sur leurs
        w = np.clip(1 - (pente - 5) / 8, 0, 1)[..., None]   # bords (leur pente compte peu)
        large = grain(org, res, zone, sig=5.0, bloc=32)
    else:
        large = grain(org, res, zone, sig=3.0)
    # trop fort pour du grain : les joints et les lettres d'une façade, posés en rayures sur des panneaux que l'IA
    # avait refaits lisses (enseignes, 14/12/2026). Grains des autres photos : 0,1 à 6 niveaux ; là : 15 à 21
    if float(np.abs(large - res)[zone].mean()) > GRAIN_MAXI:
        return g1
    return w * large + (1 - w) * g1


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


def raccord_local(org: np.ndarray, res: np.ndarray, objet: np.ndarray) -> np.ndarray:
    """Recalage local du résultat sur la photo, par flux optique (DIS) mesuré tout autour de la zone et prolongé
    dedans : Qwen décale un peu les lignes (vagues de la mer, planches) et le bord de la zone faisait une coupure
    (défaut 8). Décalage limité à 2 % de la taille du morceau."""
    H, W = objet.shape
    if H < 32 or W < 32 or not objet.any():
        return res
    large = max(15, int(0.03 * max(H, W))) | 1
    anneau = (cv2.dilate(objet.astype(np.uint8), np.ones((large, large), np.uint8)) > 0) & ~objet
    if anneau.sum() < 200:
        return res
    gris = lambda i: cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    try:
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        f = dis.calc(gris(org), gris(res), None)
    except cv2.error:
        return res
    maxi = 0.02 * max(H, W)
    f = np.clip(f, -maxi, maxi)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    # confiance : le décalage n'est écouté que là où il rapproche vraiment le résultat de la photo, et où la photo a
    # du relief (dans une partie unie ou un cadre blanc, le flux est du bruit : planches tordues, défaut 6)
    go, gr = gris(org).astype(np.float32), gris(res).astype(np.float32)
    avant = cv2.GaussianBlur(np.abs(gr - go), (0, 0), 4)
    apres = cv2.GaussianBlur(np.abs(cv2.remap(gr, gx + f[..., 0], gy + f[..., 1], cv2.INTER_LINEAR,
                                              borderMode=cv2.BORDER_REFLECT) - go), (0, 0), 4)
    gain = np.clip((avant - apres) / (avant + 2), 0, 1)
    relief = np.clip(cv2.GaussianBlur(np.hypot(cv2.Sobel(go, cv2.CV_32F, 1, 0), cv2.Sobel(go, cv2.CV_32F, 0, 1)),
                                      (0, 0), 4) / 20, 0, 1)
    p = (anneau * gain * relief).astype(np.float32)
    if p.sum() < 50:
        return res
    fl = _pousser_tirer((f * p[..., None]).astype(np.float32), p)
    return cv2.remap(res.astype(np.float32), gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT)


def nettete_accordee(org: np.ndarray, res: np.ndarray, zone: np.ndarray, sig: float = 1.5) -> np.ndarray:
    """Le fond refait aussi net que la photo autour : Qwen rend un fond plus doux, surtout sur une petite image
    (500 px, défaut 6, « manque de netteté »). Le piqué de la photo est mesuré tout autour de la zone et prolongé
    dedans (chaque endroit est comparé à ce qui l'entoure de près : la route à la route, pas aux buissons, défaut 7) ;
    le détail fin est renforcé là où le fond refait est nettement plus doux, au plus 2 fois."""
    if not zone.any():
        return res
    gris = lambda i: cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    detail = lambda g: cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), sig)), (0, 0), 6)
    e = max(9, int(0.03 * max(zone.shape))) | 1
    anneau = (cv2.dilate(zone.astype(np.uint8), np.ones((e, e), np.uint8)) > 0) & ~zone
    if anneau.sum() < 200:
        return res
    p = anneau.astype(np.float32)
    vise = _pousser_tirer((detail(gris(org)) * p)[..., None].astype(np.float32), p)[..., 0]
    d_res = detail(gris(res))
    k = np.clip(vise / np.maximum(d_res, 0.3), 1.0, 2.0)
    k = np.where(k < 1 / 0.75, 1.0, k) - 1          # seulement là où c'est nettement plus doux
    k = k * np.clip(d_res - 0.8, 0, 1)                # une partie lisse n'a rien à renforcer que son grain
    k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 8)[..., None] * zone[..., None]
    if not k.any():
        return res
    return res + k * (res - cv2.GaussianBlur(res, (0, 0), sig))


def bordure_unie(rgb: np.ndarray, maxi: float = 0.05) -> np.ndarray:
    """Cadre uni autour de la photo (pochette au liseré blanc) : rangées et colonnes du bord, d'une seule couleur, au
    plus `maxi` de la taille. Remis tel quel après le recollage (il se salissait de traits gris, défaut 6)."""
    H, W = rgb.shape[:2]
    out = np.zeros((H, W), bool)
    f = rgb.astype(np.float32)

    def unie(ligne, ref):
        return ligne.std(axis=0).max() < 4 and np.abs(ligne.mean(axis=0) - ref).max() < 8

    for cote in range(4):
        n = int(maxi * (H if cote < 2 else W))
        lignes = [f[i] if cote == 0 else f[H - 1 - i] if cote == 1 else f[:, i] if cote == 2 else f[:, W - 1 - i]
                  for i in range(n)]
        if not lignes:
            continue
        ref = lignes[0].mean(axis=0)
        k = 0
        while k < n and unie(lignes[k], ref):
            k += 1
        if k:
            if cote == 0:
                out[:k] = True
            elif cote == 1:
                out[H - k:] = True
            elif cote == 2:
                out[:, :k] = True
            else:
                out[:, W - k:] = True
    return out


ILOT_MAXI = 0.06         # un îlot de décor gardé : au plus 6 % du morceau…
ILOT_TOUR = 0.6          # … entouré à plus de 60 % par ce qui est refait…
ILOT_ECART = 30.0        # … et que l'IA a redessiné tout autrement (écart médian, 0..255)


def ilots(org: np.ndarray | None, res: np.ndarray | None, zone: np.ndarray, garder: np.ndarray | None = None) -> np.ndarray:
    """Morceaux de la photo restés entre les personnes enlevées, alors que l'IA a dessiné autre chose à cet endroit :
    un bout de table et un pied de micro flottaient au milieu du mur refait (concert, 13/12/2026). Ils sont refaits
    aussi. Un décor que l'IA a gardé tel quel ne change pas, ni ce que l'utilisateur garde (garder).
    org et res None : tous les morceaux de cette forme (masque du moteur, qui doit rendre son dessin là aussi).
    -> (h, w) bool, à ajouter à la zone."""
    h, w = zone.shape
    out = np.zeros((h, w), bool)
    if zone.mean() < 0.2:
        return out
    e = min(1.0, 700 / max(h, w))                            # calcul sur une copie réduite
    petit = (max(1, round(w * e)), max(1, round(h * e)))
    z = cv2.resize(zone.astype(np.uint8), petit, interpolation=cv2.INTER_NEAREST)
    d = None
    if org is not None:
        a, b = (cv2.resize(np.clip(i, 0, 255).astype(np.uint8), petit, interpolation=cv2.INTER_AREA) for i in (org, res))
        d = np.abs(cv2.GaussianBlur(a, (0, 0), 3).astype(np.float32) - cv2.GaussianBlur(b, (0, 0), 3)).max(axis=2)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    r = max(3, round(0.025 * max(petit)))                    # un îlot tient parfois au reste par un couloir étroit
    ajout = np.zeros_like(z)
    for _tour in range(2):                                   # 2e fois : le milieu d'un îlot dont les bords sont pris
        libre = 1 - (z | ajout)
        n, lab, _st, _c = cv2.connectedComponentsWithStats(cv2.erode(libre, k(r), borderValue=1), connectivity=4)
        grands = [((cv2.dilate((lab == i).astype(np.uint8), k(r + 1)) > 0) & (libre > 0)) for i in range(1, n)]
        # les morceaux minces comptent aussi : ce qui reste quand les grands sont remis à leur taille
        reste = (libre > 0) & ~np.logical_or.reduce(grands) if grands else libre > 0
        n2, lab2 = cv2.connectedComponents(reste.astype(np.uint8), connectivity=4)
        for m in grands + [lab2 == i for i in range(1, n2)]:
            if not 20 <= m.sum() <= ILOT_MAXI * z.size or (d is not None and float(np.median(d[m])) < ILOT_ECART):
                continue
            tour = (cv2.dilate(m.astype(np.uint8), k(1)) > 0) & ~m
            if tour.sum() and float((libre[tour] == 0).mean()) >= ILOT_TOUR:
                ajout |= m.astype(np.uint8)
    if not ajout.any():
        return out
    # 1 px réduit de plus : pas de fin liseré entre l'îlot et la zone
    out = cv2.resize(cv2.dilate(ajout, k(1)), (w, h), interpolation=cv2.INTER_NEAREST) > 0
    out &= ~zone
    if garder is not None and garder.any():
        _n, lab = cv2.connectedComponents(out.astype(np.uint8))
        touche = np.bincount(lab[garder], minlength=int(lab.max()) + 1) > 0.1 * np.bincount(lab.ravel())
        touche[0] = False
        out &= ~touche[lab]
    return out




OBJET_RESTE = 0.25         # part de la sélection encore dessinée pareil : l'objet (ou l'un des objets) est resté


def objet_reste(org: np.ndarray, res: np.ndarray, objet: np.ndarray) -> np.ndarray:
    """Ce que l'IA a laissé dans la sélection : endroits où le dessin (les contours, au meilleur décalage près) est
    encore celui de la photo. La cavalière enlevée mais pas son cheval : 45 à 68 % ; objets bien enlevés : 0 à 5 %
    (14/12/2026). res : déjà recalé (caler), sinon un résultat rendu décalé passe pour un
    objet enlevé (cheval resté, vu à 0 %). Détails fins ignorés : l'IA redessine ce qu'elle laisse. -> (h, w) bool."""
    h, w = objet.shape
    e = min(1.0, 640 / max(h, w))
    t = (max(1, round(w * e)), max(1, round(h * e)))
    gris = lambda i: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(np.ascontiguousarray(i), t, interpolation=cv2.INTER_AREA),
                                                   cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 3)
    pente = lambda i: (cv2.Sobel(i, cv2.CV_32F, 1, 0), cv2.Sobel(i, cv2.CV_32F, 0, 1))
    flou = lambda i: cv2.GaussianBlur(i, (0, 0), 10)
    a, b = gris(org), gris(res)
    ax, ay = pente(a)
    ea = flou(ax * ax + ay * ay)
    mieux = np.full(a.shape, -1.0, np.float32)
    for dy in range(-6, 7, 2):
        for dx in range(-6, 7, 2):
            bx, by = pente(np.roll(b, (dy, dx), (0, 1)))
            mieux = np.maximum(mieux, flou(ax * bx + ay * by) / np.sqrt(np.maximum(ea * flou(bx * bx + by * by), 1e-3)))
    m = cv2.resize(objet.astype(np.uint8), t, interpolation=cv2.INTER_NEAREST) > 0
    r = (m & (ea > 60 / 9) & (mieux > 0.75)).astype(np.uint8)
    return (cv2.resize(r, (w, h), interpolation=cv2.INTER_NEAREST) > 0) & objet



def part_restee(reste: np.ndarray, objet: np.ndarray) -> float:
    """Part de l'objet encore là, mesurée au cœur de chaque morceau de la sélection : sur ses bords, une sélection
    large prend aussi le décor, que l'IA garde avec raison (la grille autour d'un écriteau enlevé : 29 % de la
    sélection, 3 % de son cœur ; le cheval resté : 70 %)."""
    coeur = np.zeros(objet.shape, bool)
    n, lab = cv2.connectedComponents(objet.astype(np.uint8))
    for i in range(1, n):
        d = cv2.distanceTransform((lab == i).astype(np.uint8), cv2.DIST_L2, 5)
        coeur |= d > 0.25 * d.max()
    return float((reste & coeur).sum()) / max(1, int(coeur.sum()))


def sans_couleur(rgb: np.ndarray) -> bool:
    """Photo en noir et blanc (gris purs, à la compression près). Une photo sépia n'en est pas une."""
    p = rgb[::4, ::4, :3].astype(np.int16)
    return float(np.percentile(p.max(axis=2) - p.min(axis=2), 99.5)) <= 3


def recoller(rgb: np.ndarray, res: np.ndarray, zone: np.ndarray, c, fondu: int = 12,
             avec_ombres: bool = True, ombres_de: np.ndarray | None = None, proches: bool = False,
             garder: np.ndarray | None = None, refait: np.ndarray | None = None,
             meme_couleur: bool = False) -> np.ndarray:
    """rgb : photo (h, w, 3) uint8 ; res : résultat de Qwen pour le morceau c (à la taille du morceau) ; zone : bool
    (élargie). -> photo avec le fond récupéré (uint8), changée seulement dans la zone, l'ombre et un bord fondu.
    ombres_de : seulement l'ombre de cette partie de la zone (les personnes et objets, pas le texte : un texte n'a
    pas d'ombre au sol, et le disque rouge derrière un titre, éclairci par Qwen, était pris pour son ombre).
    refait : (taille du morceau) pixels que l'IA a pu redessiner."""
    x, y, w, h = c
    # bord fondu à la taille de la photo : 12 px sur 2 560 px laissaient une coupure nette là où Qwen avait
    # décalé les vagues (défaut 8)
    fondu = max(fondu, int(0.012 * max(rgb.shape[:2])))
    if res.shape[:2] != (h, w):
        res = cv2.resize(res, (w, h), interpolation=cv2.INTER_LANCZOS4)
    org8 = rgb[y:y + h, x:x + w]
    if sans_couleur(rgb):                     # photo en noir et blanc : l'IA teintait un peu les pavés refaits
        res = cv2.cvtColor(cv2.cvtColor(np.ascontiguousarray(res), cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
    objet = zone[y:y + h, x:x + w]
    res, _cc = caler(org8, res, objet)
    res = raccord_local(org8, res, objet).astype(np.float32)
    objet = objet | ilots(org8, res, objet, None if garder is None else garder[y:y + h, x:x + w])
    org = org8.astype(np.float32)
    mm = objet.astype(np.float32)
    if ombres_de is not None:
        avec_ombres = bool(ombres_de[y:y + h, x:x + w].any())
    if proches:                                # par groupe : seulement l'ombre douce collée à l'objet
        mm = np.maximum(mm, ombres_proches(org, res, objet, refait=refait, meme_couleur=meme_couleur))
    elif avec_ombres:
        mm = np.maximum(mm, ombres(org, res, objet if ombres_de is None else ombres_de[y:y + h, x:x + w] & objet))
    # couleurs et lumière : l'écart mesuré tout autour de la zone (lissé de quelques px, pour ne pas reporter la
    # matière) est prolongé dedans, à toutes les échelles (voir ecart_prolonge) : pas de marche de lumière au bord
    res = res + ecart_prolonge(org, res, mm > 0.5)
    large = cv2.dilate((mm > 0.5).astype(np.uint8), np.ones((fondu, fondu), np.uint8)) > 0
    res = grain_adapte(org, res, large)               # le vrai grain d'abord (jugé sur le rendu de Qwen), puis le
    res = nettete_accordee(org, res, mm > 0.5)        # piqué là où il en manque encore
    # fondu tout entier hors de la zone : plein dès son bord (avant, 3 % de la photo restaient un peu dedans, et le
    # bord blanc d'une voiture enlevée dessinait un fin trait clair, défaut 7) ; il s'étend sur 2 fois `fondu` dehors,
    # dans le masque refait par Qwen (élargi d'autant)
    a = cv2.GaussianBlur(cv2.dilate(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * fondu + 1, 2 * fondu + 1))),
                         (0, 0), fondu / 3)[..., None]
    out = rgb.copy()
    out[y:y + h, x:x + w] = np.clip(org * (1 - a) + res * a + 0.5, 0, 255).astype(np.uint8)
    cadre_photo = bordure_unie(rgb)
    out[cadre_photo] = rgb[cadre_photo]
    return out


TACHES_FLOUES = 0.01    # part de la zone en taches floues au-delà de laquelle un autre tirage est fait


def taches_floues(rgb: np.ndarray) -> np.ndarray:
    """Taches floues laissées par Qwen à la place d'enseignes (16/12/2026) : des variations de couleur sans aucun
    détail fin. Une enseigne vide n'a ni l'un ni l'autre, une vraie photo les deux. Mesuré à 1280 px de grand côté.
    Pas pour une photo de nuit (le flou de l'arrière-plan y ressemble) : seulement quand le texte couvre presque tout."""
    H, W = rgb.shape[:2]
    f = min(1.0, 1280.0 / max(H, W))
    g = cv2.cvtColor(np.ascontiguousarray(rgb), cv2.COLOR_RGB2GRAY).astype(np.float32)
    if f < 1.0:
        g = cv2.resize(g, (max(1, round(W * f)), max(1, round(H * f))), interpolation=cv2.INTER_AREA)
    fin = cv2.blur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.2)), (17, 17))
    lf = cv2.GaussianBlur(g, (0, 0), 3)
    mu = cv2.blur(lf, (17, 17))
    ecart = np.sqrt(np.maximum(cv2.blur(lf * lf, (17, 17)) - mu * mu, 0))
    t = (ecart > 10) & (fin < 0.08 * ecart)
    return t if f >= 1.0 else cv2.resize(t.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
