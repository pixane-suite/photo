"""Assistant : effacer seulement la forme des lettres (ai_erase, exact). LaMa est simulé (gris 90 partout) : on vérifie que
seuls les pixels choisis changent. Usage : essai_effacer_exact.py dossier_sortie"""
import os
import sys
from pathlib import Path

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-exact"
os.environ["LOCALAPPDATA"] = str(sortie / "localappdata")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from pixane import assistant, inventions
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import ErreurMoteur, Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
QSettings("Pixane", "Pixane-essais-exact").setValue(assistant.CLE, True)
app = QApplication(sys.argv)
f = Fenetre()
f.show()
app.processEvents()
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def outil(nom, **a):
    r = f.assistant.serveur.traiter({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                     "params": {"name": nom, "arguments": a}})["result"]
    return r["content"][0]["text"], r.get("isError", False)


photo = np.random.default_rng(1).integers(40, 200, (400, 600, 3), np.uint8)
im = Image.fromarray(photo)
ImageDraw.Draw(im).text((60, 150), "TITRE", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 110), fill=(255, 0, 0))
im.save(sortie / "titre.png")
depart = np.asarray(im)
rouge = (depart == (255, 0, 0)).all(axis=2)
outil("open_image", file=str(sortie / "titre.png"))
inventions._lama_un = lambda moteur, rgb, zone, annuler, progres: np.full_like(rgb, 90)
f.moteur.etat = "prêt"
image = lambda: tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))[:, :, :3].astype(int)

t, e = outil("ai_erase", exact=True)
ok(e and "Select the letters" in t, "sans sélection : expliqué")
outil("select", kind="color", color="#FF0000", tolerance=20)
t, e = outil("ai_erase", exact=True)
a = image()
change = np.abs(a - depart).max(axis=2) > 0
ok(not e and "nothing else changed" in t, t[:80])
ok((a[rouge] == 90).all(), "toutes les lettres refaites")
import cv2
large = cv2.dilate(rouge.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
ok(not (change & ~large).any(), f"rien d'autre ne change ({(change & ~large).sum()} pixels)")
outil("undo")
ok((image() == depart).all(), "Ctrl+Z : photo de départ, en une étape")


def rate(*a):
    raise ErreurMoteur("essai de panne")


inventions._lama_un = rate
t, e = outil("ai_erase", exact=True)
ok(e and "essai de panne" in t and (image() == depart).all(), "panne du moteur : dite, photo intacte")
print(f"\n{len(erreurs)} erreur(s)", flush=True)
from fin_essai import sortir
sortir(1 if erreurs else 0)
