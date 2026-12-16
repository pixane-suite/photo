"""Actions avec des étapes IA, avec le VRAI moteur : rejouées sur la photo ouverte (une étape d'Annuler) puis dans le
Traitement par lot (image aplatie). Sujet -> flou dans le sujet -> arrière-plan supprimé -> réduire le bruit ->
Upscale × 2. Réglages à part (PIXANE_REGLAGES). Usage : essai_actions_ia_moteur.py image dossier_sortie"""
import os
import sys
import threading
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-actions-ia"
import numpy as np
from PIL import Image
from PySide6.QtCore import QSettings, QTimer
from PySide6.QtWidgets import QApplication

from pixane import actions_auto, recettes
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre

image, sortie = Path(sys.argv[1]), Path(sys.argv[2])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def attendre(cond, delai):
    fin = time.monotonic() + delai
    while not cond() and time.monotonic() < fin:
        app.processEvents()
        time.sleep(0.05)
    return cond()


# image d'essai pas trop grande (l'Upscale double la taille)
im = Image.open(image).convert("RGB")
im.thumbnail((768, 768))
im.save(sortie / "depart.png")
W, H = im.size

app = QApplication(sys.argv)
f = Fenetre()
f.resize(1440, 920)
f.show()
f.charger(str(sortie / "depart.png"))
app.processEvents()
t = time.monotonic()
verifier(attendre(lambda: f.moteur.etat == "prêt", 300), f"moteur prêt ({time.monotonic() - t:.0f} s)")
verifier(recettes.detourage_disponible() and recettes.debruitage_disponible(), "détourage et SCUNet présents")

etapes = [
    {"genre": "ia", "quoi": "sujet"},
    {"genre": "filtre", "type": "flou", "params": {"rayon": 6}},
    {"genre": "selection", "quoi": "rien"},
    {"genre": "ia", "quoi": "arriere_plan"},
    {"genre": "ia", "quoi": "debruiter"},
    {"genre": "ia", "quoi": "upscale", "facteur": 2},
]
avant = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE)).copy()
n0 = f.historique.count()
t = time.monotonic()
f.jouer_action({"nom": "Essai IA", "etapes": etapes})
verifier(attendre(lambda: f.historique.count() == n0 + 1 and not f._taches, 900),
         f"rejeu sur la photo ouverte : une étape d'Annuler ({time.monotonic() - t:.0f} s)")
verifier(f.doc.taille() == (W * 2, H * 2), f"Upscale × 2 : {f.doc.taille()} (départ {W} × {H})")
apres = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE))
transparent = (apres[:, :, 3] < 20).mean()
verifier(0.05 < transparent < 0.95, f"arrière-plan supprimé ({transparent:.0%} transparent)")
Image.fromarray(apres.copy()).save(sortie / "rejeu.png")
f.historique.undo()
verifier(f.doc.taille() == (W, H) and np.array_equal(
    tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE)), avant), "Ctrl+Z : tout revient d'un coup")

# Traitement par lot : même action sur l'image aplatie, avec le moteur de la fenêtre
b = np.asarray(Image.open(sortie / "depart.png").convert("RGBA"))
res = {}


def lot():
    try:
        res["a"] = actions_auto.appliquer_lot(b, etapes, moteur=f.moteur, annuler=threading.Event())
    except Exception as ex:                    # noqa: BLE001 - montré dans le compte rendu
        res["e"] = ex


t = time.monotonic()
fil = threading.Thread(target=lot, daemon=True)
fil.start()
attendre(lambda: not fil.is_alive(), 900)
verifier("a" in res, f"lot : fini sans erreur ({time.monotonic() - t:.0f} s) {res.get('e', '')}")
if "a" in res:
    r = res["a"]
    verifier(r.shape == (H * 2, W * 2, 4), f"lot : taille {r.shape[1]} × {r.shape[0]}")
    tr_lot = (r[:, :, 3] < 20).mean()
    verifier(abs(tr_lot - transparent) < 0.05, f"lot : même détourage que le rejeu ({tr_lot:.0%} / {transparent:.0%})")
    Image.fromarray(r).save(sortie / "lot.png")

QSettings("Pixane", "Pixane-essais-actions-ia").clear()
print("ERREURS :", ", ".join(erreurs) if erreurs else "aucune", flush=True)
if f.doc:
    f.doc.modifie = False
QTimer.singleShot(200, f.close)
app.exec()
sys.exit(1 if erreurs else 0)
