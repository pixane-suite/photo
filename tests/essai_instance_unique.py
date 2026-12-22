"""Une seule fenêtre pour ouvrir des fichiers : une deuxième session lancée avec un fichier le passe à la fenêtre déjà
ouverte (nouvel onglet) puis s'arrête ; sans fenêtre ouverte, elle s'ouvre normalement. Réglages à part.
Sans moteur. Usage : essai_instance_unique.py dossier_sortie"""
import os
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-unique"
import numpy as np
from PIL import Image
from PySide6.QtWidgets import QApplication
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur
from pixane import instance_unique

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
for i, couleur in enumerate(((200, 40, 40), (40, 160, 60))):
    Image.fromarray(np.full((120, 160, 3), couleur, np.uint8)).save(sortie / f"image{i}.png")
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


app = QApplication(sys.argv)
racine = str(Path(__file__).resolve().parents[1])
envoi = [sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); from PySide6.QtCore import QCoreApplication; "
         "app = QCoreApplication([]); from pixane import instance_unique; "
         "sys.exit(0 if instance_unique.envoyer(sys.argv[2:]) else 3)", racine]

# 1. aucune fenêtre : l'envoi échoue (la session s'ouvrirait normalement)
r = subprocess.run(envoi + [str(sortie / "image0.png")], env=os.environ, timeout=60)
verifier(r.returncode == 3, "sans fenêtre ouverte : la nouvelle session s'ouvre elle-même")

# 2. une fenêtre écoute : le fichier lui arrive, dans un nouvel onglet
f = Fenetre()
f.show()
f.charger(str(sortie / "image0.png"))
canal = instance_unique.ecouter(f)
verifier(canal is not None and canal.isListening(), "la fenêtre écoute")
p = subprocess.Popen(envoi + [str(sortie / "image1.png")], env=os.environ)
fin = time.time() + 30
while time.time() < fin and (p.poll() is None or len(f.documents) < 2):
    app.processEvents()
    time.sleep(0.01)
verifier(p.poll() == 0, f"la deuxième session s'arrête après l'envoi (code {p.poll()})")
verifier(len(f.documents) == 2 and f.doc is not None and f.doc.chemin is not None
         and f.doc.chemin.name == "image1.png", "image ouverte dans un nouvel onglet de la fenêtre ouverte")

# 3. le même fichier une deuxième fois : on revient à son onglet (pas de doublon)
p = subprocess.Popen(envoi + [str(sortie / "image0.png")], env=os.environ)
fin = time.time() + 30
while time.time() < fin and p.poll() is None:
    app.processEvents()
    time.sleep(0.01)
for _ in range(50):
    app.processEvents()
    time.sleep(0.01)
verifier(len(f.documents) == 2 and f.doc.chemin.name == "image0.png", "fichier déjà ouvert : son onglet est repris")

# 4. le canal des essais n'est pas celui de la vraie installation
verifier(instance_unique.nom_canal().endswith("Pixane-essais-unique"), f"canal à part : {instance_unique.nom_canal()}")
for d in list(f.documents):
    d.modifie = False
f.close()
from pixane.fenetre import reglages
reglages().clear()
print("ERREURS :", ", ".join(erreurs) if erreurs else "aucune")
sys.exit(1 if erreurs else 0)
