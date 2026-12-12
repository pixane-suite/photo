"""Puissance laissée au moteur IA commun de la Suite (minimum, normal, maximum) : lue et appliquée en direct par le
gardien (gardien_moteur.py). Un seul choix pour Pixane Photo, Video et Motion : un petit fichier du dossier commun."""
from __future__ import annotations

import os
from pathlib import Path

NIVEAUX = ("auto", "minimum", "normal", "maximum")


def _fichier() -> Path:
    from .moteur import DOSSIER_GARDIEN
    if os.environ.get("PIXANE_ESSAI_PUISSANCE"):              # essais : jamais le vrai réglage
        return Path(os.environ["PIXANE_ESSAI_PUISSANCE"])
    return DOSSIER_GARDIEN / "puissance"


def conseille() -> str:
    """Même règle que le gardien : minimum sur un petit processeur."""
    return "minimum" if (os.cpu_count() or 8) <= 4 else "normal"


def lire() -> str:
    try:
        v = _fichier().read_text(encoding="utf-8").strip()
    except OSError:
        return "auto"
    return v if v in NIVEAUX else "auto"


def ecrire(niveau: str) -> None:
    if niveau not in NIVEAUX or niveau == lire():
        return
    f = _fichier()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(niveau, encoding="utf-8")
