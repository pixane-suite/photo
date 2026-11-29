"""Fenêtre « calcul en cours » : rappel sur l'IA, absent d'un téléchargement ; chapitre Astuces.
Usage : essai_attente.py [capture.png]"""
import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
from PySide6.QtWidgets import QApplication
app = QApplication([])
from pixane.dialogues import Attente

erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


a = Attente("Agrandir")
a.maj({"etape": "Calcul", "fraction": 0.4, "secondes": 65, "restant": 90})
a.show()
app.processEvents()
verifier(a.astuce is not None and "magique" in a.astuce.text(), "calcul de l'IA : rappel montré")
verifier(a.astuce.height() >= a.astuce.heightForWidth(a.astuce.width()), "rappel affiché en entier")
if len(sys.argv) > 1:
    a.grab().save(sys.argv[1])
verifier(Attente("Téléchargement", astuce=False).astuce is None, "téléchargement : pas de rappel")

# ------------------------------------------------------------ astuces qui se suivent
from PySide6.QtCore import QSettings
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QWidget
from pixane import astuces
verifier(len(a.defile.textes) == len(set(a.defile.textes)) == len(astuces.generales()) + 2, "toutes les astuces, une fois")
verifier(all(x.startswith("Agrandir") for x in a.defile.textes[:2]), "celles de l'action d'abord")
verifier(all(x.startswith("Agrandir") for x in astuces.pour("Agrandir en pleine définition")[:2]), "pleine définition aussi")
verifier(not any(x.startswith(("Agrandir", "Upscale")) for x in astuces.pour("Effacer")), "pas celles des autres actions")
verifier(len({tuple(astuces.pour("Remplir")) for _ in range(12)}) > 1, "ordre mélangé")
haut, vues = a.height(), []
for _ in a.defile.textes:
    vues.append(a.defile.text())
    a.defile.suivante()
    QTest.qWait(900)
verifier(len(set(vues)) == len(a.defile.textes) and a.defile.text() == vues[0], "elles passent toutes, puis recommencent")
verifier(a.height() == haut, "la fenêtre ne change pas de taille")
verifier(a.defile._minuterie.isActive() and a.defile._opacite.opacity() > 0.99, "minuterie en marche, texte bien visible")
a.hide()
verifier(not a.defile._minuterie.isActive(), "fenêtre fermée : arrêtées")
w = QWidget()
w.reglages = QSettings("Pixane", "Pixane-essais")
w.reglages.setValue(astuces.CLE, False)
b = Attente("Effacer", w)
verifier(b.astuce is None and b.defile is None, "case des Préférences décochée : rien")
w.reglages.remove(astuces.CLE)
verifier(Attente("Effacer", w).defile is not None, "par défaut : montrées")

for nom, phrase, titre in (("GUIDE.md", "L'IA n'est pas magique", "## 11. Astuces"),
                           ("GUIDE_en.md", "AI is not magic", "## 11. Tips")):
    t = (RACINE / "docs" / nom).read_text(encoding="utf-8")
    verifier(phrase in t.split(titre + "\n")[1].split("\n## ")[0], f"{nom} : dans les astuces")
for nom, phrase in (("README.md", "L'IA n'est pas magique"), ("README.en.md", "AI is not magic")):
    verifier(phrase in (RACINE / nom).read_text(encoding="utf-8"), f"{nom} : phrase présente")
print("ERREURS :", erreurs or "aucune")
sys.exit(1 if erreurs else 0)
