"""Loupe des aperçus d'image (pixane/loupe.py) : roulette = zoom à la souris, glisser = déplacer, double-clic = image
entière ; dans la fenêtre de choix de Récupérer le fond (ChoixPersonnes), un clic coche toujours l'élément sous la
souris, même zoomé, et un glisser ne coche rien. Sans moteur. Usage : essai_loupe.py [dossier_sortie]"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais")
import numpy as np
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QImage, QMouseEvent, QPixmap, QWheelEvent
from PySide6.QtWidgets import QApplication, QLabel

from pixane.choix_personnes import ChoixPersonnes
from pixane.document import qimage_rgba
from pixane.loupe import rendre_zoomable

sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else None
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


app = QApplication(sys.argv)


def roulette(w, pos, crans=1):
    e = QWheelEvent(QPointF(pos), QPointF(w.mapToGlobal(pos)), QPoint(0, 0), QPoint(0, 120 * crans), Qt.NoButton,
                    Qt.NoModifier, Qt.NoScrollPhase, False)
    QApplication.sendEvent(w, e)


def souris(w, genre, pos, bouton=Qt.LeftButton):
    boutons = Qt.NoButton if genre == QEvent.MouseButtonRelease else bouton
    e = QMouseEvent(genre, QPointF(pos), QPointF(w.mapToGlobal(pos)), bouton if genre != QEvent.MouseMove else Qt.NoButton,
                    boutons if genre != QEvent.MouseMove else bouton, Qt.NoModifier)
    QApplication.sendEvent(w, e)


# 1. un aperçu ordinaire (QLabel) : image plus petite que l'aperçu
lab = QLabel()
lab.setAlignment(Qt.AlignCenter)
lab.resize(400, 300)
img = np.zeros((200, 300, 4), np.uint8)
img[..., 3] = 255
img[:, :150, 0] = 255                  # moitié gauche rouge, moitié droite bleue
img[:, 150:, 2] = 255
lab.setPixmap(QPixmap.fromImage(qimage_rgba(img)))
loupe = rendre_zoomable(lab)
lab.show()
app.processEvents()
verifier(loupe.vers_image(QPointF(200, 150)) is not None and abs(loupe.vers_image(QPointF(200, 150))[0] - 0.5) < 0.01,
         "sans zoom : le point au centre de l'aperçu est le centre de l'image")
roulette(lab, QPoint(80, 150), 3)                 # zoom vers la partie rouge
verifier(abs(loupe.facteur - 1.25 ** 3) < 0.01, f"roulette : zoom ({loupe.facteur * 100:.0f} %)")
g = lab.grab().toImage()
c = g.pixelColor(200, 150)
verifier(c.red() > 200 and c.blue() < 50, "zoom vers la souris : le rouge sous la souris remplit le centre")
souris(lab, QEvent.MouseButtonPress, QPoint(200, 150))
for x in range(200, 0, -20):
    souris(lab, QEvent.MouseMove, QPoint(x, 150))
souris(lab, QEvent.MouseButtonRelease, QPoint(20, 150))
c = lab.grab().toImage().pixelColor(200, 150)
verifier(c.blue() > 200, "glisser vers la gauche : la partie bleue arrive au centre")
souris(lab, QEvent.MouseButtonDblClick, QPoint(200, 150))
verifier(loupe.facteur == 1.0, "double-clic : image entière")

# 2. fenêtre de choix : 3 éléments côte à côte, image plus fine que l'aperçu
H, W = 600, 1500
base = np.full((H, W, 4), 200, np.uint8)
masques = []
for k in range(3):
    m = np.zeros((H, W), bool)
    m[200:400, 100 + 500 * k:400 + 500 * k] = True
    masques.append(m)
d = ChoixPersonnes(qimage_rgba(base), masques, None, noms=["A", "B", "C"], coches=[False] * 3)
d.show()
app.processEvents()
a = d.apercu
pm = a.pixmap()
verifier(pm.width() > a.width(), f"image plus fine que l'aperçu ({pm.width()} px pour {a.width()} px)")


def point(u, v):
    r = a.loupe._rect(a.pixmap()) if a.loupe._dessinee() else None
    return QPoint(int(r.x() + u * r.width()), int(r.y() + v * r.height()))


p = point(250 / W, 300 / H)                        # milieu de l'élément A
souris(a, QEvent.MouseButtonPress, p)
souris(a, QEvent.MouseButtonRelease, p)
verifier(d.coches() == [True, False, False], f"clic sans zoom : A coché ({d.coches()})")
roulette(a, point(1250 / W, 300 / H), 4)           # zoom sur C
p = point(1250 / W, 300 / H)
souris(a, QEvent.MouseButtonPress, p)
souris(a, QEvent.MouseButtonRelease, p)
verifier(a.loupe.facteur > 2 and d.coches() == [True, False, True], f"clic zoomé : C coché ({d.coches()})")
p = point(1250 / W, 300 / H)
souris(a, QEvent.MouseButtonPress, p)
for dx in range(0, 120, 15):
    souris(a, QEvent.MouseMove, p + QPoint(dx, 0))
souris(a, QEvent.MouseButtonRelease, p + QPoint(120, 0))
verifier(d.coches() == [True, False, True], "glisser zoomé : rien coché ni décoché")
if sortie:
    sortie.mkdir(parents=True, exist_ok=True)
    d.grab().save(str(sortie / "choix_zoome.png"))
d.close()

print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)))
from pixane.journal_bord import finir  # noqa: E402 : sans plantage à la destruction des fenêtres
finir(int(bool(1 if erreurs else 0)))
