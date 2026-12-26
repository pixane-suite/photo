"""Agrandir : durée maximale des reprises (26/12/2026). Une proposition où l'IA a inventé un personnage est redessinée,
parfois plusieurs fois ; sur une pochette, le contrôle avait duré 22 minutes alors que d'autres propositions étaient bonnes.
1. toutes les propositions sont d'abord seulement vérifiées (« verifier ») : les bonnes sont tout de suite prêtes ;
2. les autres sont reprises, pendant un temps limité (plus court s'il y a déjà une bonne proposition) ;
3. « Voir ce qui est prêt » (fenêtre d'attente) arrête tout de suite les vérifications (« passer »).
Le temps suit la vitesse du PC : jamais moins que quelques dessins complets de l'IA."""
from __future__ import annotations

import threading
import time

SANS_BONNE = 600         # s de reprises quand aucune proposition n'est encore bonne…
AVEC_BONNE = 180         # … et quand il y en a déjà une
DESSINS_SANS, DESSINS_AVEC = 5, 2        # au moins le temps de ce nombre de propositions (PC plus lent)


class Assez(Exception):
    """Plus de nouvelle reprise : la meilleure image obtenue est rendue."""


class Limite:
    def __init__(self, annuler: threading.Event, passer: threading.Event | None = None, dessin: float = 0.0):
        """annuler : tout abandonner ; passer : montrer ce qui est prêt ; dessin : durée d'une proposition (s)."""
        self.annuler, self.passer = annuler, passer or threading.Event()
        self.dessin = dessin
        self.verifier = True             # premier tour : aucune reprise
        self.bonnes = 0
        self._debut = None

    def is_set(self) -> bool:
        """Donné au moteur à la place de `annuler` : les deux arrêtent le calcul en cours."""
        return self.annuler.is_set() or self.passer.is_set()

    def reprises(self) -> None:
        self.verifier, self._debut = False, time.monotonic()

    def duree_max(self) -> float:
        return max(AVEC_BONNE, DESSINS_AVEC * self.dessin) if self.bonnes else max(SANS_BONNE, DESSINS_SANS * self.dessin)

    def depassee(self) -> bool:
        return self.verifier or self.passer.is_set() or (
            self._debut is not None and time.monotonic() - self._debut > self.duree_max())

    def avant_reprise(self) -> None:
        if self.depassee():
            raise Assez()
