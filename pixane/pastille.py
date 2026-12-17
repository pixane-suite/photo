"""Pastilles de la barre d'état colorées en entier (Moteur IA, Assistant IA), comme dans Pixane Video : gris = en veille /
pas branché, orange (qui clignote si demandé) = en cours, vert = prêt / connecté, rouge = problème. Texte blanc ou noir
selon la clarté du fond."""
from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QLabel

GRIS, ORANGE, VERT, ROUGE = "gris", "orange", "vert", "rouge"


def couleur(etat: str, c) -> str:
    """Couleur du fond ; c : couleurs du thème (theme.Couleurs)."""
    return {VERT: c.vert, ORANGE: c.orange, ROUGE: c.rouge}.get(etat, "#6B7280")  # gris lisible en clair et en sombre


def _peindre(l: QLabel):
    f = QColor(l.property("fond"))
    if l.property("pale"):
        f = f.lighter(150)
    clarte = 0.299 * f.redF() + 0.587 * f.greenF() + 0.114 * f.blueF()      # clarté vue par l'œil
    texte = "#111111" if clarte > 0.6 else "#FFFFFF"
    l.setStyleSheet(f"QLabel {{ background: {f.name()}; color: {texte}; border-radius: 10px; padding: 2px 10px; }}")


def colorer(l: QLabel, etat: str, c, clignote: bool = False):
    """Fond de la pastille ; clignote : alterne avec une teinte plus pâle toutes les 0,6 s."""
    minuterie = l.findChild(QTimer, "clignotement")
    if minuterie is None:
        minuterie = QTimer(l)
        minuterie.setObjectName("clignotement")
        minuterie.setInterval(600)
        minuterie.timeout.connect(lambda: (l.setProperty("pale", not l.property("pale")), _peindre(l)))
    l.setProperty("etat", etat)
    l.setProperty("fond", couleur(etat, c))
    l.setProperty("pale", False)
    if not clignote:
        minuterie.stop()
    elif not minuterie.isActive():
        minuterie.start()
    _peindre(l)
