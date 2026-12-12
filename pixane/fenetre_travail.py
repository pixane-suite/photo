"""Fenêtres de travail (propositions, réglages, filtres, listes…) : boutons réduire / agrandir / fermer.
Windows n'en met pas d'office sur une fenêtre liée à une autre (demande de Christophe, 12/12/2026)."""
from __future__ import annotations

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtWidgets import QDialog


class DialogueTravail(QDialog):
    def __init__(self, parent=None, *args):
        super().__init__(parent, *args)
        self.setWindowFlags(self.windowFlags() | Qt.WindowTitleHint | Qt.WindowSystemMenuHint
                            | Qt.WindowMinMaxButtonsHint | Qt.WindowCloseButtonHint)

    def changeEvent(self, e):
        """Réduire : toute l'application part dans la barre des tâches et revient d'un clic. Seule, la fenêtre
        deviendrait un petit bout de titre en bas de l'écran, avec Pixane bloqué derrière."""
        super().changeEvent(e)
        if e.type() == QEvent.WindowStateChange and self.isMinimized() and self.parentWidget() is not None:
            QTimer.singleShot(0, self._reduire_tout)

    def _reduire_tout(self):
        principale = self.parentWidget().window()
        while principale.parentWidget() is not None:
            principale = principale.parentWidget().window()
        self.setWindowState(self.windowState() & ~Qt.WindowMinimized)
        principale.setWindowState(principale.windowState() | Qt.WindowMinimized)
