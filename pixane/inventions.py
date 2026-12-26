"""Pas de texte ni de personnage inventé dans la zone refaite par l'IA (Effacer, Remplir sans consigne, ajout d'Agrandir).

Essais du 10/12/2026 : quand la zone coupe un titre, Flux et LaMa prolongent les morceaux de lettres et inventent de
faux mots (« CRDGSERO », « CHU9987 ») ; Agrandir écrivait de faux mots dans l'ajout (« SRATTLE ROU3E ») ; Effacer
posait de petits personnages à la place de la personne effacée (fenêtre de Bruno Mars).
Chaque proposition est donc relue : les lettres (PP-OCRv4, sur le processeur) et les personnages (SAM, s'il est
installé) apparus dans la zone sont refaits par LaMa seul (qui n'invente ni lettres ni personnes), puis les lettres
qui resteraient sont bouchées avec les couleurs voisines. Les lettres hors de la zone ne changent jamais.

Coût : 1 à 3 s par proposition sur le processeur, plus quelques secondes de SAM et de LaMa seulement quand il y a
quelque chose à refaire ; aucune mémoire graphique de plus (LaMa et SAM sont légers : mêmes cartes que l'outil)."""
from __future__ import annotations

import io
import threading

import cv2
import numpy as np
from PIL import Image

from . import recettes

PART_MAXI = 0.5          # « lettres » sur plus de la moitié de la zone : sans doute une matière lue comme du texte
BORD_MOT = 0.12          # bord refait autour des lettres : 12 % de la hauteur du texte
TOURS = 2                # LaMa repasse une 2e fois si des lettres se lisent encore
BLOC_COUPE = 0.2         # touche le bord de la zone sur 20 % du petit côté de l'image : pas une lettre
MINI = 20                # moins de 20 pixels de lettres : rien


def _blocs_coupes(lt: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Dans les « lettres » trouvées, les grands blocs que le bord de la zone coupe sur toute leur hauteur : une photo ou un
    cadre lu comme du texte, pas une lettre (elle ne touche le bord que par l'épaisseur de ses traits). Le bord droit de la
    photo de Curiosity était repeint en tache floue par LaMa (25/12/2026)."""
    long = BLOC_COUPE * min(zone.shape)
    contact = lt & (cv2.dilate((~zone).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    res = np.zeros_like(lt)
    if contact.sum() < long:
        return res
    _n, morceaux_ = cv2.connectedComponents(lt.astype(np.uint8))
    _m, _e, st, _c = cv2.connectedComponentsWithStats(contact.astype(np.uint8))
    for k in range(1, len(st)):
        if max(st[k, cv2.CC_STAT_WIDTH], st[k, cv2.CC_STAT_HEIGHT]) >= long:
            res |= np.isin(morceaux_, np.unique(morceaux_[_e == k]))
    return res


def lettres_dans(rgb: np.ndarray, zone: np.ndarray, mots_entiers: bool = False) -> np.ndarray | None:
    """Lettres repérées dans la zone (bool, avec leur bord adouci), ou None (rien, ou repérage absent).
    mots_entiers : bord large, proportionnel à la hauteur du texte. Essai du 11/12/2026 : LaMa sur le seul tracé
    laissait le fantôme du contour, encore lisible (« NANE ») ; le cadre entier du mot, lui, barbouillait ce qui le
    traverse (une guitare)."""
    from . import fond_auto
    if not fond_auto.modele_texte_present() or not zone.any():
        return None
    rgb = np.ascontiguousarray(rgb[..., :3])
    try:
        liste = [b for b in fond_auto.mots(rgb) if (b & zone).any()]
        if not liste:
            return None
        lt = fond_auto.lettres(rgb, liste) & zone
    except Exception:                       # le repérage ne doit jamais empêcher l'outil de finir
        return None
    lt &= ~_blocs_coupes(lt, zone)
    if lt.sum() < MINI or lt.sum() > PART_MAXI * zone.sum():
        return None
    H, W = zone.shape
    r = max(2, round(0.003 * max(H, W)))
    if mots_entiers:
        # bord proportionnel à la hauteur du texte (le contour fantôme d'un grand titre est large), sans prendre
        # tout le cadre du mot : la guitare qui traverse le titre restait barbouillée (Calogero 1987, 11/12/2026)
        hauteurs = [int(np.ptp(np.nonzero(b.any(axis=1))[0])) + 1 for b in liste]
        r = max(r, round(BORD_MOT * max(hauteurs)))
    lt = cv2.dilate(lt.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0
    return lt & zone


def personnes_dans(moteur, rgb: np.ndarray, zone: np.ndarray, annuler: threading.Event, progres) -> np.ndarray | None:
    """Personnages entièrement (ou presque) dans la zone : inventés, puisque la zone devait être vide. Ceux que le bord
    de la zone coupe (la personne continue dehors) sont de vraies personnes : gardés."""
    from . import personnages
    if not recettes.sam_disponible():
        return None
    m = personnages.a_retirer(personnages.chercher(moteur, np.ascontiguousarray(rgb[..., :3]), annuler, progres), ~zone)
    if m is None:
        return None
    H, W = zone.shape
    r = max(4, round(0.01 * max(H, W)))     # l'ombre et le bord flou du personnage
    return (cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0) & zone


LAMA = 256               # LaMa travaille toujours en 256 x 256 (extension comfyui-inpaint-nodes)
FLOU_LAMA = 3.0          # morceau réduit plus que cela avant LaMa : la réparation se voit (carrés flous)


def morceaux(zone: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Rectangles (y0, y1, x0, x1) à donner à LaMa, un par endroit à refaire (les voisins ensemble). Avant, il recevait
    l'image entière : une petite réparation revenait en carrés flous de 4 à 8 pixels (manche de « Throne », bord de
    « Can You Feel My Heart », 24/12/2026)."""
    H, W = zone.shape
    z = zone.astype(np.uint8)
    for pas in (24, 48, 96, 192):
        n, _e, stats, _c = cv2.connectedComponentsWithStats(cv2.dilate(z, np.ones((pas + 1, pas + 1), np.uint8)))
        if n <= 9:
            break
    res = []
    for x, y, w, h, _a in stats[1:]:
        ys, xs = np.nonzero(z[y:y + h, x:x + w])
        if not len(ys):
            continue
        y0, y1, x0, x1 = y + ys.min(), y + ys.max() + 1, x + xs.min(), x + xs.max() + 1
        cote = max(y1 - y0, x1 - x0)
        c = max(LAMA, cote + 2 * max(32, round(0.3 * cote)))      # carré, avec assez d'alentours

        def place(a, b, n):
            t = min(c, n)
            d = min(max(0, (a + b - t) // 2), n - t)
            return int(d), int(d + t)
        res.append((*place(y0, y1, H), *place(x0, x1, W)))
    return res


def trop_grand(zone: np.ndarray) -> bool:
    """LaMa y ferait une tache floue : la proposition passe après les autres."""
    return any(max(y1 - y0, x1 - x0) > FLOU_LAMA * LAMA for y0, y1, x0, x1 in morceaux(zone))


def _lama(moteur, rgb: np.ndarray, zone: np.ndarray, annuler: threading.Event, progres) -> np.ndarray | None:
    """La zone refaite par LaMa, morceau par morceau ; rien ne change en dehors."""
    out, reste = np.array(rgb[..., :3]), zone.copy()
    for y0, y1, x0, x1 in morceaux(zone):
        c = (slice(y0, y1), slice(x0, x1))
        if not reste[c].any():
            continue
        r = _lama_un(moteur, np.ascontiguousarray(out[c]), reste[c], annuler, progres)
        if r is None:
            return None
        out[c] = np.where(reste[c][..., None], r, out[c])
        reste[c] = False
    return out


def lama_traits(moteur, rgb: np.ndarray, zone: np.ndarray, annuler: threading.Event, progres, cote: int = 0) -> np.ndarray | None:
    """Comme _lama, pour des traits fins (lettres d'un titre) : petits morceaux à la vraie taille, qui se recouvrent. Un titre
    large donné d'un coup était réduit 4 fois pour LaMa, et revenait flou (26/12/2026)."""
    if not cote:                                         # assez de photo autour du trait le plus épais
        d = cv2.distanceTransform(zone.astype(np.uint8), cv2.DIST_L2, 3)
        cote = max(LAMA, min(4 * LAMA, int(8 * float(d.max()))))
    H, W = zone.shape
    ch, cw = min(cote, H), min(cote, W)
    out, marge = np.array(rgb[..., :3]), cote // 5
    ys, xs = np.nonzero(zone)
    cases = [(y, x) for y in range(int(ys.min()), int(ys.max()) + 1, cote - 2 * marge)
             for x in range(int(xs.min()), int(xs.max()) + 1, cote - 2 * marge)] if len(ys) else []
    for y, x in cases:
        coeur = np.zeros((H, W), bool)
        coeur[y:y + cote - 2 * marge, x:x + cote - 2 * marge] = True
        coeur &= zone
        if not coeur.any():
            continue
        y0, x0 = min(max(0, y - marge), H - ch), min(max(0, x - marge), W - cw)
        c = (slice(y0, y0 + ch), slice(x0, x0 + cw))
        r = _lama_un(moteur, np.ascontiguousarray(rgb[c][..., :3]), zone[c], annuler, progres)
        if r is None:
            return None
        out[c] = np.where(coeur[c][..., None], r, out[c])
    return out


def _lama_un(moteur, rgb: np.ndarray, zone: np.ndarray, annuler: threading.Event, progres) -> np.ndarray | None:
    t = io.BytesIO()
    Image.fromarray(np.dstack([rgb, np.where(zone, 0, 255).astype(np.uint8)])).save(t, "PNG", compress_level=1)
    p, sorties = recettes.supprimer(moteur.envoyer_image(t.getvalue()))
    res = moteur.executer(p, sorties, annuler, progres)
    if not res:
        return None
    out = np.asarray(Image.open(io.BytesIO(res[0][1])).convert("RGB"))
    return out if out.shape == rgb.shape else None


def nettoyer(moteur, rgb: np.ndarray, zone: np.ndarray, annuler: threading.Event, progres=lambda i: None,
             personnes: bool = True) -> tuple[np.ndarray, bool]:
    """rgb : proposition (H, W, 3) ; zone : pixels refaits par l'IA (H, W bool).
    -> (proposition corrigée, True si rien d'inventé n'y reste). Les erreurs du moteur remontent (Annule…)."""
    from . import fond_choix
    entree = rgb                              # rendu tel quel (même objet) quand rien n'est à refaire
    rgb = np.ascontiguousarray(rgb[..., :3])
    if zone.shape != rgb.shape[:2] or not zone.any():
        return entree, True
    lt = lettres_dans(rgb, zone, mots_entiers=True)
    pers = personnes_dans(moteur, rgb, zone, annuler, progres) if personnes else None
    if lt is None and pers is None:
        return entree, True
    a_refaire = np.zeros(zone.shape, bool)
    for m in (lt, pers):
        if m is not None:
            a_refaire |= m
    bon = not trop_grand(a_refaire)
    out = rgb
    for _tour in range(TOURS):
        refait = _lama(moteur, out, a_refaire, annuler, progres)
        if refait is None:
            break
        out = refait
        a_refaire = lettres_dans(out, zone, mots_entiers=True)
        if a_refaire is None:
            break
    # pas de lettres réinventées par LaMa (il prolonge parfois un trait) : bouchées avec les couleurs voisines
    reste = _hors_matiere(out, lettres_dans(out, zone))
    if reste is not None:
        out = fond_choix.boucher(out, reste)
    # LaMa est trop lisse sur la pierre, l'herbe, la mer : la matière d'à côté y est remise
    refait = np.abs(out.astype(np.int16) - rgb.astype(np.int16)).max(axis=2) > 0
    lisses = _hors_matiere(rgb, refait)
    dans_matiere = refait if lisses is None else refait & ~lisses
    if dans_matiere.any():
        from . import texture_voisine
        try:
            out = texture_voisine.rematiere(out, rgb, dans_matiere)
        except Exception:                     # le grain ne doit jamais empêcher l'outil de finir
            pass
    return np.ascontiguousarray(out), bon


MATIERE = 5.0            # détail fin moyen (niveaux) autour d'un endroit : au-dessus, pierre, herbe, feuillage…


def _hors_matiere(rgb: np.ndarray, m: np.ndarray | None) -> np.ndarray | None:
    """Endroits à boucher avec une couleur lisse, sans ceux entourés d'une matière : le joint d'un mur de pierres se lisait
    encore comme une lettre après deux passages de LaMa, et le bouchage y laissait une grosse tache floue (« Si
    seulement », 26/12/2026). LaMa n'invente pas de mots : son résultat est gardé tel quel."""
    if m is None:
        return None
    gris = cv2.cvtColor(np.ascontiguousarray(rgb[..., :3]), cv2.COLOR_RGB2GRAY).astype(np.float32)
    detail = np.abs(gris - cv2.GaussianBlur(gris, (0, 0), 3))
    nb, lab, st, _c = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    out = m.astype(bool).copy()
    for i in range(1, nb):
        x, y, w, h, _a = st[i]
        r = max(6, round(0.5 * min(w, h)))
        c = (slice(max(0, y - r), y + h + r), slice(max(0, x - r), x + w + r))
        ici = lab[c] == i
        autour = (cv2.dilate(ici.astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) > 0) & ~m[c].astype(bool)
        if autour.any() and float(np.median(cv2.blur(detail[c], (9, 9))[autour])) > MATIERE:
            out[c] &= ~ici
    return out if out.any() else None


FAUX_MOTS_MINI = 0.005   # part de l'image : moins, c'est un détail lu comme une lettre (bord d'un panneau vide)


def faux_mots(rgb: np.ndarray, zone_texte: np.ndarray, zone: np.ndarray) -> np.ndarray | None:
    """Récupérer le fond : mots redessinés par l'IA à la place d'un texte enlevé (concert et enseignes de nuit, essais
    du 13/12/2026). Cherchés seulement là où il y avait du texte : ailleurs, de l'herbe ou un relief se lisaient comme
    des lettres. Un mot trouvé est pris en entier, même s'il dépasse un peu de l'ancien texte. Bord mesuré mot par
    mot, sur son petit côté : avec le plus grand mot (ou un mot vertical), toute l'enseigne était refaite."""
    from . import fond_auto
    if not fond_auto.modele_texte_present() or not zone_texte.any():
        return None
    rgb = np.ascontiguousarray(rgb[..., :3])
    H, W = zone.shape
    mini = max(2, round(0.003 * max(H, W)))
    out = np.zeros(zone.shape, bool)
    try:
        for b in fond_auto.mots(rgb):
            if (b & zone_texte).sum() < 0.3 * max(1, b.sum()):
                continue
            lt = fond_auto.lettres(rgb, [b]) & zone
            if lt.any():
                cote = min(int(np.ptp(i)) + 1 for i in np.nonzero(b))
                r = max(mini, round(BORD_MOT * cote))
                out |= cv2.dilate(lt.astype(np.uint8), cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0
    except Exception:                         # le repérage ne doit jamais empêcher l'outil de finir
        return None
    out &= zone
    return out if out.mean() >= FAUX_MOTS_MINI else None


def _sur_panneau(rgb: np.ndarray, endroit_texte: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Faux mots posés sur une couleur unie : remplis de cette couleur (LaMa étalait le panneau autour)."""
    from . import fond_auto, fond_uni
    try:
        rgb_c = np.ascontiguousarray(rgb)
        masques = []
        for b in fond_auto.mots(rgb_c):
            if (b & endroit_texte).sum() < 0.3 * max(1, b.sum()):
                continue
            lt = fond_uni.lettres_plaque(rgb_c, b)
            lt = (fond_auto.lettres(rgb_c, [b]) if lt is None else lt) & zone
            if lt.any():
                masques.append(lt)
        if not masques:
            return rgb
        out, faits = fond_uni.aplats(rgb_c, masques)
        return np.where(zone[..., None], out, rgb_c) if any(faits) else rgb
    except Exception:                         # LaMa prendra la suite
        return rgb


def _sans_grands(m: np.ndarray | None, grand: float | None) -> np.ndarray | None:
    """Morceaux plus grands que grand (part de l'image) retirés : LaMa n'y fait qu'une tache floue."""
    if m is None or grand is None:
        return m
    n, lab, st, _c = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    garde = np.zeros(n, bool)
    garde[1:] = st[1:, cv2.CC_STAT_AREA] <= grand * m.size
    out = garde[lab]
    return out if out.any() else None


def nettoyer_texte(moteur, rgb: np.ndarray, zone_texte: np.ndarray, zone: np.ndarray, annuler: threading.Event,
                   progres=lambda i: None, grand: float | None = None) -> np.ndarray:
    """Faux mots refaits par LaMa (il n'invente pas de lettres), puis bouchés s'il en reste. Même objet rendu quand il
    n'y a rien à refaire. grand : seulement les morceaux plus petits que cette part de l'image (texte presque partout :
    LaMa faisait de grandes taches floues sur les enseignes laissées par Qwen, façade du 16/12/2026)."""
    from . import fond_choix
    a_refaire = _sans_grands(faux_mots(rgb, zone_texte, zone), grand)
    if a_refaire is None:
        return rgb
    endroit, out = a_refaire, _sur_panneau(rgb, endroit_texte=zone_texte, zone=zone)
    if out is not rgb:                        # mots posés sur une couleur unie : déjà remplis, proprement
        a_refaire = _sans_grands(faux_mots(out, zone_texte, zone), grand)
        if a_refaire is None:
            return np.ascontiguousarray(out)
        endroit = a_refaire
    for _tour in range(TOURS):
        refait = _lama(moteur, out, a_refaire, annuler, progres)
        if refait is None:
            break
        out = np.where(a_refaire[..., None], refait, out)
        a_refaire = _sans_grands(faux_mots(out, endroit, zone), grand)
        if a_refaire is None:
            break
    reste = _sans_grands(lettres_dans(out, endroit), grand)
    if reste is not None:
        out = fond_choix.boucher(out, reste)
    return np.ascontiguousarray(out)


CADRE_UNI = 8.0          # écart type (Lab) sous lequel une bande du bord est un aplat
CADRE_ECART = 35.0       # écart de couleur (Lab) avec l'image juste à l'intérieur au-delà duquel c'est un cadre


def cadre(rgb: np.ndarray) -> bool:
    """L'image est posée dans un cadre : sur au moins 3 côtés, une bande du bord est un aplat d'une tout autre couleur
    que l'image juste à l'intérieur (cadre noir autour de Camélia Jordana « Facile » agrandie, 11/12/2026)."""
    H, W = rgb.shape[:2]
    lab = cv2.cvtColor(np.ascontiguousarray(rgb[..., :3]), cv2.COLOR_RGB2LAB).astype(np.float32)
    b = max(2, round(0.003 * max(H, W)))          # bande du bord, fine (un cadre peut ne faire que 1 %)
    i0, i1 = round(0.04 * max(H, W)), round(0.05 * max(H, W))     # image à l'intérieur, au-delà d'un cadre épais
    cotes = [(lab[:, :b], lab[:, i0:i1]), (lab[:, W - b:], lab[:, W - i1:W - i0]),
             (lab[:b], lab[i0:i1]), (lab[H - b:], lab[H - i1:H - i0])]
    n = 0
    for dehors, dedans in cotes:
        d, i = dehors.reshape(-1, 3), dedans.reshape(-1, 3)
        if float(d.std(axis=0).mean()) < CADRE_UNI and float(np.linalg.norm(d.mean(axis=0) - i.mean(axis=0))) > CADRE_ECART:
            n += 1
    return n >= 3


def cadre_invente(original: np.ndarray, rgb: np.ndarray) -> bool:
    """Agrandir : cadre que l'IA a posé autour de la photo, au lieu de la prolonger (pas celui de l'original)."""
    return cadre(rgb) and not cadre(original)


# images collées par Flux, bord déchiré ou en zigzag : 14 à 40 ; vrais prolongements : 0 à 13
RUPTURE_MAX = 14.0
DROITE_MAX = 12.0        # coupure bien droite (médiane du saut de couleur) : images collées 15 à 60, bonnes 2 à 7
DROITE_SEULE = 6.0       # et au moins 6 fois celui des colonnes voisines
BORD_CONNU = 0.8         # bord déjà dans la photo, avec au moins 80 % de cette force : pas une coupure de l'IA
TAILLE_MESURE = 768
RAYURE_UNIE = 6.0        # écart type (Lab) dans une rayure, d'un bord à l'autre
MEME_COULEUR = 15.0      # écart (Lab) sous lequel deux rayures ont la même couleur


def _droite(T: np.ndarray, a: int, depart: np.ndarray | None, permis: np.ndarray | None) -> float:
    """Saut de couleur le long d'une seule colonne, au bord de la photo : une image collée y laisse une ligne droite de haut
    en bas, même quand les couleurs se ressemblent par endroits (portrait sur fond brun à côté du sol, 25/12/2026).
    0 si elle n'est pas nette, ou déjà dans la photo."""
    x = np.arange(max(6, a - 8), min(T.shape[1] - 6, a + 44))
    if len(x) < 20:
        return 0.0

    def saut(Q):
        return np.linalg.norm((Q[:, x] + Q[:, x - 1] - Q[:, x + 2] - Q[:, x + 3]) / 2, axis=2)
    s = saut(T) if depart is None else np.maximum(0, saut(T) - saut(depart))
    if permis is not None:
        s[permis[:, x]] = 0
    m = np.median(s, axis=0)
    force = float(m.max())
    if force <= DROITE_MAX or force <= DROITE_SEULE * (float(np.median(m)) + 1):
        return 0.0
    return 0.0 if _rayures(T, np.full(len(T), x[int(m.argmax())]), 12) else force


def _ecarts(T: np.ndarray, x: np.ndarray, k: int, haut: int = 5) -> np.ndarray:
    """Écart de couleur (Lab, 40 au plus) entre les k pixels à gauche et les k pixels à droite de chaque colonne x, moyenne
    sur `haut` lignes."""
    c = np.cumsum(np.pad(cv2.blur(T, (1, haut)).astype(np.float64), ((0, 0), (1, 0), (0, 0))), axis=1)
    gauche, droite = (c[:, x] - c[:, x - k]) / k, (c[:, x + k + 2] - c[:, x + 2]) / k
    return np.minimum(np.linalg.norm(gauche - droite, axis=2), 40.0)


def _chemin(e: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Meilleur chemin de haut en bas (3 px de côté au plus par ligne) -> colonne et écart de chaque ligne."""
    p, retour = e[0].copy(), []
    for ligne in e[1:]:
        q = np.pad(p, 3, constant_values=-1e9)
        w = np.stack([q[j:j + len(p)] for j in range(7)])
        retour.append(w.argmax(axis=0))
        p = w.max(axis=0) + ligne
    ou = [int(p.argmax())]
    for r in reversed(retour):
        ou.append(int(np.clip(ou[-1] + r[ou[-1]] - 3, 0, len(p) - 1)))
    ou = np.array(ou[::-1])
    return ou, e[np.arange(len(e)), ou]


def _rayures(T: np.ndarray, coupe: np.ndarray, k: int) -> bool:
    """La coupure est le bord d'une rayure prolongée par l'IA (drapeau, rideau, colonnes), pas celui d'une autre image :
    plus loin, une deuxième coupure aussi nette fait retrouver la couleur d'avant la première."""
    x = np.arange(int(coupe.max()) + 2 * k, T.shape[1] - k - 2)
    if len(x) < 8:
        return False
    ou, v = _chemin(_ecarts(T, x, k))
    if np.percentile(v, 10) <= RUPTURE_MAX:
        return False
    y, deux = np.arange(len(T)), x[ou]
    avant = np.mean([T[y, coupe - 8 - i] for i in range(k)], axis=0)
    apres = np.mean([T[y, np.minimum(deux + 9 + i, T.shape[1] - 1)] for i in range(k)], axis=0)
    if float(np.median(np.linalg.norm(avant - apres, axis=1))) >= MEME_COULEUR:
        return False
    # une rayure est unie d'un bord à l'autre ; une image collée entre deux morceaux du même fond ne l'est pas
    dedans = [T[r, a + 10:b - 6] for r, a, b in zip(y[::4], coupe[::4], deux[::4]) if b - a > 24]
    return not dedans or float(np.median([d.std(axis=0).mean() for d in dedans])) < RAYURE_UNIE


def _coupure(T: np.ndarray, a: int, depart: np.ndarray | None = None, permis: np.ndarray | None = None) -> float:
    """T (Lab) : photo à gauche de la colonne a, ajout à droite. Cherche la coupure la plus nette qui traverse tout le côté
    de haut en bas, même en zigzag (bord déchiré), près du raccord ; renvoie l'écart de couleur qu'elle a presque partout
    (9 lignes sur 10). depart (Lab) : image envoyée à l'IA, ses propres bords ne comptent pas ; permis (bool) : contours
    qui ont le droit d'être nets (personne de la photo continuée dans l'ajout)."""
    n, k = T.shape[1], 12
    x = np.arange(max(k + 2, a - 24), min(n - k - 2, a + int((n - a) * 0.35)))
    if n - a < 60 or len(x) < 8:                              # côté pas agrandi, ou presque
        return 0.0
    e = _ecarts(T, x, k)
    if depart is not None:
        # un vrai bord (drapeau, mur) se suit sur 31 lignes ; un sol moucheté, non : il effaçait la coupure
        e[cv2.dilate(_ecarts(depart, x, k, 31), np.ones((5, 9))) >= BORD_CONNU * e] = 0
    if permis is not None:
        e[permis[:, x]] = 0
    ou, v = _chemin(e)
    force = float(np.percentile(v, 10))
    if force > RUPTURE_MAX and _rayures(T, x[ou], k):
        force = 0.0
    droite = _droite(T, a, depart, permis)
    return max(force, RUPTURE_MAX + droite) if droite else force


def ruptures(rgb: np.ndarray, ajout: np.ndarray, depart: np.ndarray | None = None, gens=()) -> dict[str, float]:
    """Agrandir : force de la coupure entre la photo et l'ajout, côté par côté. Quand Flux ne prolonge pas et colle une
    deuxième image à côté (forêt, arbre, faux titre : Neoni « Feet Don't Fail Me Now », 23/12/2026), une ligne nette
    traverse tout le côté. Le bord d'un drapeau déjà dans la photo ou l'épaule d'un musicien continuée par l'IA faisaient
    écarter de bonnes propositions, comme ses rayures prolongées (« Drown », 25/12/2026) : depart = image envoyée à l'IA, gens = masques des personnes
    de la photo. Toujours mesuré à la même taille (petit côté de 768 px, celle des essais)."""
    h, w = ajout.shape
    if min(h, w) > 1.1 * TAILLE_MESURE:
        t = (round(w * TAILLE_MESURE / min(h, w)), round(h * TAILLE_MESURE / min(h, w)))

        def reduire(a, mode=cv2.INTER_AREA):
            return cv2.resize(np.ascontiguousarray(a), t, interpolation=mode)
        rgb, depart = reduire(rgb[..., :3]), None if depart is None else reduire(depart[..., :3])
        ajout, *gens = [reduire(m.astype(np.uint8), cv2.INTER_NEAREST) > 0 for m in (ajout, *gens)]
    dedans = ~ajout
    ys, xs = np.flatnonzero(dedans.any(axis=1)), np.flatnonzero(dedans.any(axis=0))
    if not ys.size:
        return {}
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    H, W = ajout.shape

    def en_lab(a):
        return cv2.cvtColor(np.ascontiguousarray(a[..., :3]).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    contours = None
    if len(gens):
        contours = np.zeros((H, W), np.uint8)
        for m in gens:
            contours |= cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        contours = cv2.dilate(contours, np.ones((29, 29), np.uint8)) > 0    # largeur sur laquelle _ecarts voit le contour
    cartes = [en_lab(rgb), None if depart is None else en_lab(depart), contours]

    def cote(sens: int, retourner: bool, a: int) -> float:
        vues = []
        for c in cartes:
            if c is not None:
                c = c[y0:y1] if sens == 0 else c[:, x0:x1].swapaxes(0, 1)
                c = np.ascontiguousarray(c[:, ::-1] if retourner else c)
            vues.append(c)
        return _coupure(vues[0], int(a), vues[1], vues[2])
    return {"droite": cote(0, False, x1), "gauche": cote(0, True, W - x0),
            "bas": cote(1, False, y1), "haut": cote(1, True, H - y0)}


def rupture(rgb: np.ndarray, ajout: np.ndarray, depart: np.ndarray | None = None, gens=()) -> float:
    """Le pire côté."""
    return max(ruptures(rgb, ajout, depart, gens).values(), default=0.0)


def autre_image(rgb: np.ndarray, ajout: np.ndarray, depart: np.ndarray | None = None, gens=()) -> bool:
    return rupture(rgb, ajout, depart, gens) > RUPTURE_MAX


# Vue serrée : sans description, l'IA dessinait un portrait sur le sol (3 essais sur 3) ; avec la matière du bord décrite, 8 bons
# sur 8. « Fond uni et vide » faisait un aplat lisse, avec un bord de papier déchiré.
FOND_SEUL = ("Worn textured surface, natural stains, scratches and grain continue evenly over the whole image, same colors "
             "and light")
VUE_SERREE = 0.16        # part de la photo (petit côté) montrée à l'IA


def _matiere(moteur, bord: np.ndarray, annuler: threading.Event, progres) -> str:
    """La matière du bord de la photo, décrite sur ce PC (« Décrire ») ; phrase neutre si ce n'est pas installé."""
    if not recettes.description_disponible():
        return FOND_SEUL
    from .moteur import ErreurMoteur
    try:
        t = io.BytesIO()
        Image.fromarray(np.ascontiguousarray(bord)).save(t, "PNG", compress_level=1)
        prompt, sorties = recettes.decrire(moteur.envoyer_image(t.getvalue()), recettes.CONSIGNE_MATIERE)
        res = moteur.executer(prompt, sorties, annuler, progres)
        return " ".join(res[0][1].decode("utf-8", "replace").split()) if res else FOND_SEUL
    except (ErreurMoteur, OSError):
        return FOND_SEUL


def resserrer(moteur, rgb: np.ndarray, png: bytes, texte: str, annuler: threading.Event, progres=lambda i: None,
              gens=()) -> np.ndarray:
    """Agrandir : côté où l'IA a collé une autre image, refait en ne lui montrant que la photo près du bord. Devant la
    pochette entière (titre, dessin, personne), elle voyait une affiche et mettait une deuxième image à côté, même avec
    une description (Neoni « Feet Don't Fail Me Now », 25/12/2026). Même objet rendu s'il n'y a rien à refaire."""
    envoyee = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))
    ajout = envoyee[:, :, 3] < 128
    H, W = ajout.shape
    if rgb.shape[:2] != (H, W):
        return rgb
    colles = [c for c, v in ruptures(rgb, ajout, envoyee, gens).items() if v > RUPTURE_MAX]
    if not colles:
        return rgb
    ys, xs = np.flatnonzero(~ajout.all(axis=1)), np.flatnonzero(~ajout.all(axis=0))
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    vu = max(64, round(VUE_SERREE * min(y1 - y0, x1 - x0)))
    out = np.array(rgb[..., :3])
    for cote in colles:
        horizontal = cote in ("droite", "gauche")
        n = (W - x1 if cote == "droite" else x0 if cote == "gauche" else H - y1 if cote == "bas" else y0) + vu
        n = min(-(-int(n) // 16) * 16, W if horizontal else H)            # Flux travaille par pas de 16 pixels
        fin = slice(-n, None) if cote in ("droite", "bas") else slice(0, n)
        c = (slice(None), fin) if horizontal else (fin, slice(None))
        toile, trou = np.where(ajout[c][..., None], out[c], envoyee[c][..., :3]), ajout[c].copy()
        dit = texte
        if not dit:
            gy, gx = np.flatnonzero(~trou.all(axis=1)), np.flatnonzero(~trou.all(axis=0))
            dit = _matiere(moteur, toile[gy[0]:gy[-1] + 1, gx[0]:gx[-1] + 1], annuler, progres) or FOND_SEUL
        t = io.BytesIO()
        Image.fromarray(np.dstack([toile, np.where(trou, 0, 255).astype(np.uint8)])).save(t, "PNG", compress_level=1)
        prompt, sorties = recettes.agrandir(moteur.envoyer_image(t.getvalue()), nb=1, texte=dit)
        res = moteur.executer(prompt, sorties, annuler, progres)
        r = np.asarray(Image.open(io.BytesIO(res[0][1])).convert("RGB")) if res else None
        if r is not None and r.shape == toile.shape:
            out[c] = np.where(trou[..., None], r, out[c])
            from . import ton                 # l'IA prolongeait l'ombre du bord jusqu'au noir
            out = ton.accorder(out, ajout, (cote,))
    return out
