"""Captures du README (docs/screenshots/pixane-2k-fr.png et -en.png) : fenêtre de Pixane Photo en 2K, sans moteur IA.
Usage : .venv\\Scripts\\python outils\\captures_readme.py photo.jpg fr|en      (réglages à part, effacés à la fin)"""
import os
import sys
from dataclasses import replace
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
langue_, REGLAGES = sys.argv[2], "Pixane-captures-readme"
os.environ["PIXANE_REGLAGES"] = REGLAGES
os.environ["QT_SCALE_FACTOR"] = "1.6"
from PySide6.QtCore import QSettings, QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from pixane import langue  # noqa: E402
from pixane.__main__ import traduire_qt  # noqa: E402
from pixane.fenetre import Fenetre  # noqa: E402
from pixane.moteur import Moteur  # noqa: E402

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("sans moteur"))
Fenetre._moteur_en_echec = lambda self, *a: None
r = QSettings("Pixane", REGLAGES)
r.setValue("theme", "sombre")
r.sync()
app = QApplication(sys.argv)
traduire_qt(app, langue.choisir(langue_))
f = Fenetre()
f.resize(1600, 980)
f.move(-4000, 0)                      # hors de l'écran : seule la fenêtre est photographiée
f.show()
f.charger(sys.argv[1])
w, h = f.doc.taille()
t = replace(f.panneau_texte.defaut, texte="Souvenirs d'été" if langue_ == "fr" else "Summer memories", x=w * 0.5, y=h * 0.2,
            taille=h * 0.11, gras=True, courbe=35.0, ombre=True)
f.assistant._pousser(f.doc.etat_nouveau_texte(t), "Texte")


def photo():
    f.grab().save(str(RACINE / "docs" / "screenshots" / f"pixane-2k-{langue_}.png"))
    f.doc.modifie = False
    QSettings("Pixane", REGLAGES).clear()
    sys.stdout.flush()
    os._exit(0)


QTimer.singleShot(2500, photo)
app.exec()
