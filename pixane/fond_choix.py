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
    """Où est l'élément : « on the left of », « in the middle of », « on the right of »."""
    xs = np.nonzero(m.any(axis=0))[0]
    c = (xs.min() + xs.max()) / 2 / m.shape[1] if len(xs) else 0.5
    return "on the left of" if c < 0.35 else "on the right of" if c > 0.65 else "in the middle of"


def consigne(mots: list[str], masques: list[np.ndarray]) -> str:
    """Consigne de Qwen-Image-Edit pour ce qui est coché. Une phrase par chose, chaque personne placée dans l'image :
    « enlève la personne, l'échafaudage et le texte » en une phrase, Qwen gardait le texte ; tout en une phrase sans
    place, il gardait la personne (essais Culture Beat du 08/12/2026)."""
    phrases = []
    for mot, m in zip(mots, masques):
        if mot == "person":
            phrases.append(f"Remove the person {_place(m)} the picture.")
    autres = [m for m in mots if m not in ("person", TEXTE)]
    for mot in dict.fromkeys(autres):
        n = autres.count(mot)
        phrases.append(f"Remove the {mot}." if n == 1 else f"Remove all the {mot}s.")
    if TEXTE in mots:
        phrases.append("Remove all the text written over the picture.")
    return " ".join(phrases + ["Show only the empty background where they were: the surroundings continue "
                               "naturally. Keep everything else exactly the same."])
