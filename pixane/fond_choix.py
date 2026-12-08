"""IA > Récupérer le fond SANS sélection : le programme trouve, l'utilisateur choisit (08/12/2026).

Avant, l'IA décidait seule de « ce qui gêne » (fond_auto : Qwen sur toute l'image, sujet gardé) : elle se trompait
(un panneau lumineux pris pour un échafaudage) et ne pouvait pas savoir, dans un paysage, ce qu'il fallait enlever.
Maintenant : le texte (PP-OCRv4 + lettres exactes, voir fond_auto) et les personnes et objets (SAM 3.1) sont repérés,
montrés dans une fenêtre où l'on coche ce qu'il faut enlever (choix_personnes.ChoixElements) ; « Garder seulement le
fond » coche tout, personne principale comprise. Ce qui est coché devient la sélection, puis Récupérer le fond avec
sélection (Qwen-Image-Edit, consigne nommant ce qui est coché) ; ce qui n'est pas coché est protégé.
"""
from __future__ import annotations

import cv2
import numpy as np

from .langue import tr

# ce que SAM 3.1 cherche (mot anglais pour SAM et pour la consigne de Qwen). Pas « bird », « dog », « boat » : SAM
# en voyait dans un décor (les clous d'un mur capitonné pris pour des oiseaux, Culture Beat, 08/12/2026)
OBJETS = ["person", "car", "van", "truck", "bus", "motorcycle", "bicycle", "trash can", "sign", "pole",
          "traffic cone", "construction barrier", "scaffolding", "crane", "umbrella"]
SEUIL = 0.6          # SAM doit être sûr de lui pour un objet (0,35 pour une personne)
MINI = 0.001         # objet de moins de 0,1 % de l'image : ignoré (bout de décor)
TEXTE = "text"


def nom_affiche(mot: str) -> str:
    return {TEXTE: tr("Texte"), "person": tr("Personne"), "car": tr("Voiture"), "van": tr("Camionnette"),
            "truck": tr("Camion"), "bus": tr("Bus"), "motorcycle": tr("Moto"), "bicycle": tr("Vélo"),
            "trash can": tr("Poubelle"), "sign": tr("Panneau"), "pole": tr("Poteau"),
            "traffic cone": tr("Cône de chantier"), "construction barrier": tr("Barrière de chantier"),
            "scaffolding": tr("Échafaudage"), "crane": tr("Grue"), "umbrella": tr("Parapluie")}.get(mot, mot)


def elements(rgb: np.ndarray, trouves: list[tuple[str, np.ndarray]], mots: list[np.ndarray]
             ) -> list[tuple[str, np.ndarray]]:
    """[(mot, masque bool)] montrés dans la fenêtre : les textes (un par mot repéré, lettres exactes), puis les
    personnes et objets de SAM, triés. Écartés : un masque de plus de la moitié de l'image (SAM « sign » sur toute
    une pochette), un objet surtout fait de texte (un titre pris pour un panneau) ou surtout dans une personne (une
    chanteuse prise pour un vélo), un doublon d'un élément déjà gardé."""
    from . import fond_auto
    H, W = rgb.shape[:2]
    pers = [m for mot, m in trouves if mot == "person" and m.mean() >= 0.03]
    sujet = np.zeros((H, W), bool)
    for m in pers:
        sujet |= m
    sujet = cv2.dilate(sujet.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    out: list[tuple[str, np.ndarray]] = []
    texte = np.zeros((H, W), bool)
    for b in mots:
        lt = fond_auto.lettres(rgb, [b], sujet)
        if lt.mean() > 0.0002:
            out.append((TEXTE, lt))
            texte |= lt
    gardes: list[np.ndarray] = []
    for mot, m in sorted(trouves, key=lambda t: (t[0] != "person", -t[1].sum())):
        a = m.sum()
        if a < (0.0002 if mot == "person" else MINI) * H * W or a > 0.5 * H * W:
            continue
        if (m & texte).sum() > 0.5 * a:
            continue
        if mot != "person" and (m & sujet).sum() > 0.6 * a:
            continue
        if any((m & g).sum() > 0.7 * min(a, g.sum()) for g in gardes):
            continue
        gardes.append(m)
        out.append((mot, m))
    return out


def _place(m: np.ndarray) -> str:
    """Où est l'élément dans l'image : « at the top left of », « on the right of », « in the middle of »…"""
    ys, xs = np.nonzero(m)
    if not len(xs):
        return "in the middle of"
    cx, cy = (xs.min() + xs.max()) / 2 / m.shape[1], (ys.min() + ys.max()) / 2 / m.shape[0]
    v = "top" if cy < 0.33 else "bottom" if cy > 0.66 else ""
    h = "left" if cx < 0.33 else "right" if cx > 0.66 else ""
    if v:
        return f"at the {v} {h} of".replace("  ", " ")
    return f"on the {h} of" if h else "in the middle of"


def consigne(mots: list[str], masques: list[np.ndarray]) -> str:
    """Consigne de Qwen-Image-Edit pour ce qui est coché : une phrase par personne ou objet, placé dans l'image (tout
    en une phrase, Qwen gardait la personne). Le texte, lui, est bouché avant l'envoi (voir boucher) : Qwen repeint
    seulement les taches. Lui demander d'enlever le texte ne marchait pas toujours : il gardait le titre d'une pochette
    (pris pour un logo) ou effaçait aussi le disque rouge derrière (essais du 08/12/2026)."""
    phrases = []
    for mot, m in zip(mots, masques):
        if mot == "person":
            phrases.append(f"Remove the person {_place(m)} the picture.")
    for mot, m in zip(mots, masques):
        if mot not in ("person", TEXTE):
            phrases.append(f"Remove the {mot} {_place(m)} the picture.")
    phrases = list(dict.fromkeys(phrases))
    if TEXTE in mots:
        phrases.append("Some areas are blurry smudges where text was erased: repaint them so they look exactly like "
                       "the rest of the picture (same textures, details, colours and light), without any letters.")
    if any(m != TEXTE for m in mots):
        phrases.append("Show the empty background where the removed things were: the surroundings continue "
                       "naturally.")
    return " ".join(phrases + ["Keep everything else exactly the same."])


def boucher(rgb: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Lettres bouchées avec les couleurs qui les entourent (membrane, fond._pousser_tirer), avant l'envoi à Qwen :
    il ne peut plus garder un texte qu'il ne voit plus ; il repeint seulement la matière."""
    from . import fond
    if not zone.any():
        return rgb
    v = fond._pousser_tirer(rgb.astype(np.float32), (~zone).astype(np.float32))
    return np.where(zone[..., None], np.clip(v + 0.5, 0, 255), rgb).astype(np.uint8)
