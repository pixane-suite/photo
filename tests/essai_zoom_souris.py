"""Zoom sur la photo : molette et Ctrl++ / Ctrl+- à l'endroit de la souris (vue droite ou tournée) ; souris hors de la
photo : au milieu. Usage : essai_zoom_souris.py"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QImage, QMouseEvent, QWheelEvent
from PySide6.QtWidgets import QApplication

from pixane.canevas import Canevas
from pixane.document import Document

erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


app = QApplication(sys.argv)
im = QImage(1200, 800, QImage.Format_RGB32)
im.fill(Qt.gray)
c = Canevas()
c.resize(1000, 500)
c.definir_document(Document(im)) if hasattr(c, "definir_document") else setattr(c, "doc", Document(im))
for angle in (0, 30):
    c.angle_vue = angle
    for pos in (QPointF(250, 60), QPointF(700, 420)):
        c.ajuster()
        QApplication.sendEvent(c, QMouseEvent(QEvent.MouseMove, pos, pos, Qt.NoButton, Qt.NoButton, Qt.NoModifier))
        avant, z = c.vers_image(c.derotation(pos)), c.zoom
        for nom, faire in (("molette", lambda: QApplication.sendEvent(c, QWheelEvent(
                pos, pos, QPoint(0, 0), QPoint(0, 120), Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False))),
                ("Ctrl++", lambda: c.zoomer(1.25)), ("Ctrl+-", lambda: c.zoomer(0.8))):
            faire()
            d = (c.vers_image(c.derotation(pos)) - avant) * c.zoom
            verifier(d.manhattanLength() < 0.01, f"vue à {angle}°, souris en {pos.x():.0f} ; {pos.y():.0f}, {nom} : "
                                                 f"écart {d.manhattanLength():.4f} pixel")
        verifier(c.zoom > z, "la photo a bien été agrandie")
c.angle_vue = 0
QApplication.sendEvent(c, QEvent(QEvent.Leave))
milieu = QPointF(c.width() / 2, c.height() / 2)
avant = c.vers_image(milieu)
c.zoomer(1.25)
verifier(((c.vers_image(milieu) - avant) * c.zoom).manhattanLength() < 0.01, "souris hors de la photo : zoom au milieu")
print("ERREURS : " + str(erreurs) if erreurs else "TOUT EST JUSTE")
sys.exit(1 if erreurs else 0)
