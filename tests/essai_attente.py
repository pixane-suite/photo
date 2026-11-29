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
for nom, phrase, titre in (("GUIDE.md", "L'IA n'est pas magique", "## 11. Astuces"),
                           ("GUIDE_en.md", "AI is not magic", "## 11. Tips")):
    t = (RACINE / "docs" / nom).read_text(encoding="utf-8")
    verifier(phrase in t.split(titre + "\n")[1].split("\n## ")[0], f"{nom} : dans les astuces")
for nom, phrase in (("README.md", "L'IA n'est pas magique"), ("README.en.md", "AI is not magic")):
    verifier(phrase in (RACINE / nom).read_text(encoding="utf-8"), f"{nom} : phrase présente")
print("ERREURS :", erreurs or "aucune")
sys.exit(1 if erreurs else 0)
