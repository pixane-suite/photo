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
MINI = 20                # moins de 20 pixels de lettres : rien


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


def _lama(moteur, rgb: np.ndarray, zone: np.ndarray, annuler: threading.Event, progres) -> np.ndarray | None:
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
    reste = lettres_dans(out, zone)
    if reste is not None:
        out = fond_choix.boucher(out, reste)
    return np.ascontiguousarray(out), True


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
