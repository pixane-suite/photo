"""Astuces montrées l'une après l'autre dans la fenêtre « calcul en cours » (dialogues.Attente)."""
from __future__ import annotations

import random

from .langue import tr

DUREE = 10_000                # ms : temps d'affichage d'une astuce
CLE = "astuces_calcul"        # réglage (Édition > Préférences > Intelligence artificielle)


def generales() -> list[str]:
    return [
        tr("Travaille par petites zones, l'une après l'autre."),
        tr("Plus l'image de départ est de bonne qualité, meilleur est le résultat."),
        tr("Résultat décevant ? Relance : l'IA ne donne jamais deux fois la même chose."),
        tr("Proposition presque bonne ? « Partir de celle-ci » en fait des variantes (Effacer, Remplir, Agrandir)."),
        tr("L'IA écrit mal les textes : ajoute-les ensuite avec l'outil Texte."),
        tr("L'IA travaille sur le calque choisi, et lui seul."),
        tr("L'IA travaille sur ton ordinateur, pas en ligne : c'est plus long, mais gratuit, et tes photos restent chez toi."),
        tr("Fichiers de Photoshop : les .psd, pinceaux .abr, motifs .pat et nuanciers .aco marchent ; pas les actions, plugins et scripts (liste dans Aide > Astuces)."),
        tr("Envie de Pixane Photo dans ta langue ? Préférences > Affichage > Traduire dans une autre langue."),
    ]


def par_action() -> dict[str, list[str]]:
    """Début du titre de la fenêtre -> astuces de cette action."""
    return {
        tr("Effacer"): [
            tr("Effacer : peins un peu plus large que l'objet, ombre comprise."),
            tr("Petit défaut (fil, tache, poussière) : l'outil Supprimer (J) suffit. Gros objet : préfère Effacer (Maj+E)."),
        ],
        tr("Agrandir"): [
            tr("Agrandir : par petites étapes (20 à 30 %) plutôt que 100 % d'un coup."),
            tr("Agrandir : la Description guide ce que l'IA ajoute (ciel nuageux, fumée…)."),
        ],
        tr("Upscale"): [
            tr("Upscale : la force 0,35 convient dans la plupart des cas."),
        ],
    }


def pour(titre: str) -> list[str]:
    """Astuces pour ce calcul, dans un ordre mélangé : celles de l'action d'abord, puis les générales."""
    propres = [t for action, textes in par_action().items() if titre.startswith(action) for t in textes]
    autres = generales()
    random.shuffle(propres)
    random.shuffle(autres)
    return propres + autres
