"""Pendant un calcul, l'image reste consultable : zoom (roulette, Ctrl++ / Ctrl+-), déplacement (glisser), ajuster, Avant / après.
Tout le reste de la fenêtre est bloqué : le résultat est calculé pour l'image telle qu'elle était au lancement.
(Avant, la fenêtre « calcul en cours » bloquait tout : demande de Christophe, 12/12/2026.)"""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtWidgets import QApplication, QWidget

SOURIS = {QEvent.MouseButtonPress, QEvent.MouseButtonRelease, QEvent.MouseButtonDblClick, QEvent.MouseMove}
BLOQUES = SOURIS | {QEvent.Wheel, QEvent.KeyPress, QEvent.KeyRelease, QEvent.ContextMenu, QEvent.DragEnter,
                    QEvent.DragMove, QEvent.Drop, QEvent.TabletPress, QEvent.TabletMove, QEvent.TabletRelease,
                    QEvent.Shortcut, QEvent.ShortcutOverride, QEvent.NonClientAreaMouseButtonDblClick}
LIBRES = ("FenetreGuide",)                                  # fenêtres à part, sans effet sur l'image


class Verrou(QObject):
    """Filtre posé sur l'application tant que la fenêtre d'attente est visible."""

    def __init__(self, fenetre: QWidget, attente: QWidget):
        super().__init__(attente)
        self.fenetre, self.attente, self.canevas = fenetre, attente, fenetre.canevas
        self.actif = False
        self.comparait = False                                # Avant / après déjà montré avant le calcul

    def poser(self):
        if not self.actif:
            self.actif = True
            self.comparait = self.canevas.comparer
            self.canevas.consultation(True)
            QApplication.instance().installEventFilter(self)

    def enlever(self):
        if self.actif:
            self.actif = False
            QApplication.instance().removeEventFilter(self)
            self.canevas.consultation(False)
            if self.canevas.comparer and not self.comparait:  # ouvert pendant le calcul : refermé avec lui
                self.fenetre.a_comparer.setChecked(False)

    def comparable(self) -> bool:
        """La photo a changé depuis son ouverture : il y a quelque chose à comparer."""
        return self.fenetre.historique.index() > 0 and self.canevas.image_avant() is not None

    def comparer(self, oui: bool):
        if not oui or self.comparable():
            self.fenetre.a_comparer.setChecked(oui)

    def _clavier(self, e) -> bool:
        c, ctrl = self.canevas, bool(e.modifiers() & Qt.ControlModifier)
        if e.key() == Qt.Key_Escape:                          # finit Avant / après ; n'arrête jamais le calcul
            self.comparer(False)
            return True
        if not ctrl:
            return False
        if e.key() == Qt.Key_B and e.modifiers() & Qt.AltModifier:
            self.comparer(not c.comparer)
            return True
        if e.key() in (Qt.Key_Plus, Qt.Key_Equal):
            c.zoomer(1.25)
        elif e.key() == Qt.Key_Minus:
            c.zoomer(0.8)
        elif e.key() in (Qt.Key_0, Qt.Key_Agrave):           # (Agrave : la touche 0 d'un clavier AZERTY)
            c.ajuster()
        elif e.key() in (Qt.Key_1, Qt.Key_Ampersand):
            c.zoom_100()
        else:
            return False
        return True

    def eventFilter(self, objet, e):
        t = e.type()
        if t == QEvent.Close and objet is self.fenetre:       # comme avant : Pixane ne se ferme pas pendant un calcul
            e.ignore()
            self.attente.raise_()
            return True
        if t not in BLOQUES or not isinstance(objet, QWidget):
            return t == QEvent.Shortcut and self._dehors()
        if QApplication.activeModalWidget() is not None or QApplication.activePopupWidget() is not None:
            return False                                      # un message par-dessus : il répond normalement
        f = objet.window()
        if f is self.attente and t == QEvent.KeyPress:        # la fenêtre d'attente a le clavier : Ctrl++ marche quand même
            return self._clavier(e)
        if f is self.attente or type(f).__name__ in LIBRES:
            return False
        if objet is self.canevas and (t in SOURIS or t == QEvent.Wheel):
            return False                                      # le canevas ne fait alors que zoomer et déplacer
        if t == QEvent.ShortcutOverride:
            e.accept()                                        # le raccourci du menu n'est pas déclenché
        elif t == QEvent.KeyPress:
            self._clavier(e)
        return True

    def _dehors(self) -> bool:
        return QApplication.activeModalWidget() is None and QApplication.activeWindow() is self.fenetre


def placer(attente: QWidget, fenetre: QWidget) -> None:
    """En bas à droite de la photo : elle la cache le moins possible."""
    c = fenetre.canevas
    attente.adjustSize()
    coin = c.mapToGlobal(QPoint(c.width(), c.height()))
    cadre = attente.frameGeometry()
    haut = max(30, cadre.height() - attente.height())
    ecran = fenetre.screen().availableGeometry()
    x = min(coin.x(), ecran.right()) - attente.width() - 24
    y = min(coin.y(), ecran.bottom()) - attente.height() - haut - 8
    attente.move(max(ecran.left(), x), max(ecran.top(), y))
