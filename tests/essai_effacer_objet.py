"""Effacer un objet par la méthode de Récupérer le fond, sans moteur (faux moteur) : choix du chemin, objet oublié par
l'IA enlevé à son tour, aucune relance quand tout est enlevé. Usage : python tests/essai_effacer_objet.py"""
import io
import os
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_TRACE_FOND"] = tempfile.mkdtemp(prefix="pixane_essai_")      # écrit aussi ce qui se passe
import cv2
import numpy as np
from PIL import Image
from PySide6.QtWidgets import QApplication

from pixane import memoire, recettes
from pixane.document import FORMAT_IMAGE, qimage_rgb, tableau
from pixane.fenetre import Fenetre

erreurs = []


def verifier(ok, texte):
    print("ok " if ok else "ÉCHEC", texte, flush=True)
    if not ok:
        erreurs.append(texte)


rng = np.random.default_rng(4)
sol = cv2.resize(cv2.GaussianBlur(rng.integers(60, 190, (300, 300, 3), np.uint8), (0, 0), 2), (900, 900))
photo = sol.copy()
for x in (300, 460):
    photo[330:570, x:x + 140] = cv2.resize(rng.integers(0, 255, (24, 14, 3), np.uint8), (140, 240), interpolation=0)
un_seul = photo.copy()
un_seul[330:570, 300:440] = sol[330:570, 300:440]
chemin = Path(os.environ["PIXANE_TRACE_FOND"]) / "photo.png"
Image.fromarray(photo).save(chemin)

app = QApplication(sys.argv)
recettes.fond_disponible = recettes.description_disponible = lambda: True
memoire.peu_de_memoire = lambda: False
Fenetre._analyser_avant_effacer = lambda self: True
Fenetre._fond_present = lambda self, titre: True
f = Fenetre()
f.charger(str(chemin))
zone = np.zeros((900, 900), np.uint8)
zone[325:575, 295:605] = 255
lances = []
f._lancer = lambda titre, sel, fab, **k: lances.append((titre, k))

f._poser_selection(zone, "essai")
f.ia_effacer()
verifier(len(lances) == 1 and lances[0][1].get("duree") == "fond", "Effacer un objet : méthode de Récupérer le fond")
controler, png = lances[0][1]["controler"], lances[0][1]["png"]
w, h = 0, 0
appels = []


class FauxMoteur:
    etat = "prêt"

    def envoyer_image(self, octets):
        return "image.png"

    def executer(self, prompt, sorties, annuler, progres=None, morceaux=None):
        if len(appels) % 2 == 0:
            appels.append("nom")
            return [("Objet", b"the second thing")]
        appels.append("image")
        t = io.BytesIO()
        Image.fromarray(morceau(sol)).save(t, "PNG")
        return [("Proposition", t.getvalue())]


from pixane import fond
cx, cy, cw, ch = fond.cadre(fond.zone_elargie(zone))
morceau = lambda a: np.ascontiguousarray(a[cy:cy + ch, cx:cx + cw])
f.moteur = FauxMoteur()
img, bon = controler(qimage_rgb(morceau(un_seul)), threading.Event(), lambda i: None)
r = tableau(img.convertToFormat(FORMAT_IMAGE))[:, :, :3]
verifier(appels == ["nom", "image"] and bon and np.array_equal(r, morceau(sol)),
         f"un objet oublié par l'IA : nommé puis enlevé à son tour ({appels})")
appels.clear()
img, bon = controler(qimage_rgb(morceau(sol)), threading.Event(), lambda i: None)
verifier(not appels and bon, "tout est enlevé : aucun calcul de plus")

# l'IA rend toute l'image décalée : l'objet resté doit être vu quand même (cheval annoncé enlevé, 14/12/2026)
appels.clear()
img, bon = controler(qimage_rgb(morceau(np.roll(un_seul, (12, 14), (0, 1)))), threading.Event(), lambda i: None)
verifier(appels == ["nom", "image"] and bon, f"image rendue décalée : l'objet oublié est vu ({appels})")

lances.clear()
memoire.peu_de_memoire = lambda: True
f._poser_selection(zone, "essai")
f.ia_effacer()
verifier(len(lances) == 1 and lances[0][1].get("duree") != "fond", "PC avec peu de mémoire : méthode d'avant")
lances.clear()
memoire.peu_de_memoire = lambda: False
recettes.fond_disponible = lambda: False
f._poser_selection(zone, "essai")
f.ia_effacer()
verifier(len(lances) == 1 and lances[0][1].get("duree") != "fond", "Récupérer le fond pas installé : méthode d'avant")
for d in list(f.documents):
    d.modifie = False
print("ERREURS :", erreurs if erreurs else "aucune", flush=True)
from pixane import journal_bord
journal_bord.finir(1 if erreurs else 0)          # comme le logiciel : pas de plantage en quittant
