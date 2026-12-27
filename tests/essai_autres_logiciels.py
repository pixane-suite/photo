"""Fichiers d'autres logiciels : message clair à la place de l'erreur, et rien de changé pour les vraies images.
Usage : essai_autres_logiciels.py dossier_sortie"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
from PIL import Image
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox
from pixane import autres_logiciels as al
from pixane.document import EXTENSIONS_LECTURE
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


app = QApplication([])
f = Fenetre()
f.show()
vus = []


def fermer():
    b = QApplication.activeModalWidget()
    if isinstance(b, QMessageBox):
        vus.append((b.windowTitle(), b.text()))
        if len(vus) == 1:
            b.grab().save(str(sortie / "message.png"))
        b.accept()


minuterie = QTimer()
minuterie.timeout.connect(fermer)
minuterie.start(60)
toutes = [e for extensions, _t in al._liste() for e in extensions.split()]
verifier(len(toutes) == len(set(toutes)), "chaque sorte de fichier une seule fois")
lues = {e.lstrip("*.").lower() for e in EXTENSIONS_LECTURE.split()}
verifier(not lues & set(toutes), f"aucune sorte lue par Pixane Photo dans la liste {lues & set(toutes)}")
for ext in ("xcf", "ai", "psb", "ABR", "mp4"):
    p = sortie / f"essai <b>.{ext}".replace("<b>", "b")
    p.write_bytes(b"pas une image")
    n, avant = len(vus), len(f.documents)
    f.charger(str(p))
    verifier(len(vus) == n + 1 and al.conseil(p) in vus[-1][1] and len(f.documents) == avant, f".{ext} : expliqué, rien d'ouvert")
p = sortie / "inconnu.xyz"
p.write_bytes(b"rien")
f.charger(str(p))
verifier(al.conseil(p) == "" and vus[-1][1].startswith("Impossible d'ouvrir ce fichier"), "sorte inconnue : message habituel")
n = len(vus)
Image.new("RGB", (40, 30), "red").save(sortie / "vraie.png")
f.charger(str(sortie / "vraie.png"))
verifier(len(vus) == n and f.doc is not None and f.doc.taille() == (40, 30), "vraie image : ouverte sans message")
(sortie / "trompeur.ai").write_bytes((sortie / "vraie.png").read_bytes())
f.charger(str(sortie / "trompeur.ai"))
verifier(len(vus) == n, "image lisible sous un autre nom : ouverte comme avant")
print("ERREURS :", erreurs or "aucune")
sys.stdout.flush()
from pixane.journal_bord import finir  # noqa: E402 : sans plantage à la destruction des fenêtres
finir(int(bool(1 if erreurs else 0)))
