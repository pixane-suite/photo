"""Pendant un calcul : zoom et déplacement de la photo possibles, tout le reste bloqué ; fenêtres de travail avec
réduire / agrandir / fermer (demandes du 12/12/2026). Sans moteur. Usage : essai_attente_libre.py dossier_sortie"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import numpy as np
from PIL import Image
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


from pixane.dialogues import Attente, ChoixResultat
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import CommandeEtat, Fenetre
from pixane.moteur import Moteur
Moteur.demarrer = lambda self, *a, **k: None
app = QApplication(sys.argv)
f = Fenetre()
f.resize(1300, 850)
f.show()
Image.fromarray(np.random.default_rng(1).integers(0, 255, (600, 900, 3), dtype=np.uint8)).save(sortie / "a.png")
f.charger(str(sortie / "a.png"))
app.processEvents()
c = f.canevas
depart = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()
calques = len(f.doc.calques)
milieu = QPoint(c.width() // 2, c.height() // 2)


def roulette():
    e = QWheelEvent(QPointF(milieu), QPointF(c.mapToGlobal(milieu)), QPoint(0, 0), QPoint(0, 120), Qt.NoButton,
                    Qt.NoModifier, Qt.NoScrollPhase, False)
    app.sendEvent(c, e)


a = Attente("Essai", f)
a.show()
app.processEvents()
f.grab().save(str(sortie / "fenetre.png"))
a.grab().save(str(sortie / "attente.png"))
verifier(not a.isModal() and a.isVisible(), "fenêtre d'attente qui ne bloque plus l'image")
z = c.zoom
roulette()
verifier(c.zoom > z, "roulette : zoom")
d = QPointF(c.decalage)
outil = c.outil
f.canevas.definir_outil("pinceau")
QTest.mousePress(c, Qt.LeftButton, Qt.NoModifier, milieu)
QTest.mouseMove(c, milieu + QPoint(60, 30))
QTest.mouseRelease(c, Qt.LeftButton, Qt.NoModifier, milieu + QPoint(60, 30))
verifier((c.decalage - d).manhattanLength() > 50, "glisser : la photo se déplace")
verifier(f.doc.selection_vide() and np.array_equal(tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)), depart)
         and len(f.doc.calques) == calques, "même avec le pinceau : rien n'est peint")
z = c.zoom
c.setFocus()
QTest.keyClick(c, Qt.Key_Plus, Qt.ControlModifier)
verifier(c.zoom > z, "Ctrl++ : zoom")
z = c.zoom
QTest.keyClick(a, Qt.Key_Minus, Qt.ControlModifier)
verifier(c.zoom < z, "Ctrl+- depuis la fenêtre d'attente : zoom")
pile = f.historique.count()
QTest.keyClick(c, Qt.Key_A, Qt.ControlModifier)
QTest.keyClick(c, Qt.Key_Delete)
verifier(f.doc.selection_vide() and f.historique.count() == pile, "raccourcis qui modifient : bloqués")
appuis = []
f.b_effacer.clicked.connect(lambda: appuis.append(1)) if hasattr(f.b_effacer, "clicked") else None
QTest.mouseClick(f.b_effacer, Qt.LeftButton)
verifier(not appuis, "boutons de la fenêtre : bloqués")
f.close()
verifier(f.isVisible(), "Pixane ne se ferme pas pendant le calcul")
# ---- Avant / après pendant un calcul
verifier(a.b_avant.isVisible() and not a.b_avant.isEnabled(), "Avant / après : grisé tant que la photo n'a pas changé")
QTest.keyClick(a, Qt.Key_B, Qt.ControlModifier | Qt.AltModifier)
verifier(not c.comparer, "rien à comparer : Ctrl+Alt+B ne fait rien")
a.hide()
f.canevas.definir_outil(outil)
from PySide6.QtGui import QColor, QImage
from pixane.document import FORMAT_CALQUE
rouge = QImage(f.doc.image.size(), FORMAT_CALQUE)
rouge.fill(QColor(200, 30, 30))
f.historique.push(CommandeEtat(f.doc, f.doc.etat(), f.doc.etat_calque_modifie(f.doc.actif, image=rouge), "essai"))
c.ajuster()
a = Attente("Essai", f)
a.show()
app.processEvents()
pile = f.historique.count()
verifier(a.b_avant.isEnabled(), "photo changée : Avant / après possible")
QTest.mouseClick(a.b_avant, Qt.LeftButton)
app.processEvents()
verifier(c.comparer and f.a_comparer.isChecked() and a.b_avant.isChecked(), "bouton : le rideau s'ouvre pendant le calcul")
c.repaint()
vue = c.grab().toImage()
k = c.devicePixelRatioF()
xr, yr = c._x_rideau(), c.height() * 0.3
d_ = vue.pixelColor(int((xr + 120) * k), int(yr * k))
gauche_ = [vue.pixelColor(int((xr - 120 - i) * k), int(yr * k)) for i in range(12)]
verifier((d_.red(), d_.green()) == (200, 30) and any(abs(g.green() - 30) > 25 for g in gauche_),
         "à gauche la photo d'avant, à droite la photo actuelle")
f.grab().save(str(sortie / "avant_apres.png"))
a.grab().save(str(sortie / "attente_avant.png"))
dec = QPointF(c.decalage)
p0 = QPoint(round(xr), milieu.y())
QTest.mousePress(c, Qt.LeftButton, Qt.NoModifier, p0)
QTest.mouseMove(c, p0 + QPoint(-90, 0))
QTest.mouseRelease(c, Qt.LeftButton, Qt.NoModifier, p0 + QPoint(-90, 0))
verifier(abs(c._x_rideau() - (xr - 90)) < 2 and c.decalage == dec, "tirer le trait : le rideau bouge, pas la photo")
p1 = QPoint(round(c._x_rideau()) + 150, milieu.y())
QTest.mousePress(c, Qt.LeftButton, Qt.NoModifier, p1)
QTest.mouseMove(c, p1 + QPoint(40, 20))
QTest.mouseRelease(c, Qt.LeftButton, Qt.NoModifier, p1 + QPoint(40, 20))
verifier(c.decalage != dec, "tirer ailleurs : la photo se déplace")
for _i in range(12):
    roulette()
verifier(0 <= c._x_rideau() <= c.width(), "zoom fort : le rideau reste à portée")
QTest.keyClick(a, Qt.Key_Escape)
verifier(not c.comparer and not a.b_avant.isChecked() and a.isVisible() and a.verrou is not None,
         "Échap : finit Avant / après, le calcul continue")
QTest.keyClick(a, Qt.Key_Escape)
verifier(a.isVisible(), "Échap encore : la fenêtre d'attente reste")
QTest.keyClick(c, Qt.Key_B, Qt.ControlModifier | Qt.AltModifier)
verifier(c.comparer and a.b_avant.isChecked(), "Ctrl+Alt+B pendant le calcul")
verifier(f.historique.count() == pile, "rien n'est modifié")
a.hide()
verifier(not c.comparer and not f.a_comparer.isChecked(), "fin du calcul : Avant / après se referme")
f.a_comparer.setChecked(True)
a = Attente("Essai", f)
a.show()
verifier(a.b_avant.isChecked() and c.comparer, "ouvert avant le calcul : reste ouvert")
a.hide()
verifier(c.comparer, "et encore ouvert après")
f.a_comparer.setChecked(False)
a = Attente("Essai", f)
a.show()
app.processEvents()
annule = []
a.annuler.connect(lambda: annule.append(1))
QTest.mouseClick(a.bouton, Qt.LeftButton)
verifier(bool(annule), "bouton Annuler : répond")
a.hide()
verifier(not c.consulter and a.verrou is None, "fin du calcul : tout est rendu")
QTest.keyClick(c, Qt.Key_A, Qt.ControlModifier)
app.processEvents()
f.canevas.definir_outil(outil)

par_dessus = QDialog(f)
par_dessus.setModal(True)
par_dessus.show()
b = Attente("Essai 2", f)
b.show()
verifier(b.isModal(), "par-dessus une autre fenêtre : bloquante, comme avant")
b.hide()
par_dessus.close()

r = ChoixResultat("Essai", f.doc.image, f)
drapeaux = r.windowFlags()
verifier(bool(drapeaux & Qt.WindowMaximizeButtonHint) and bool(drapeaux & Qt.WindowMinimizeButtonHint)
         and bool(drapeaux & Qt.WindowCloseButtonHint), "fenêtre des propositions : réduire / agrandir / fermer")
for doc in f.documents:
    doc.modifie = False
print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)), flush=True)
from fin_essai import sortir      # Qt fermé dans l'ordre : os._exit plantait à la sortie
sortir(1 if erreurs else 0)
