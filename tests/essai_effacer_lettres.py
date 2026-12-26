"""Effacer (Maj+E) sur un titre : question « Seulement les lettres / Toute la zone » (effacer_lettres.py). LaMa est simulé
(gris 90 partout), le repérage du texte est le vrai. Usage : essai_effacer_lettres.py dossier_sortie"""
import os
import sys
from pathlib import Path

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-lettres"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from pixane import effacer_lettres, inventions
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
app = QApplication(sys.argv)
f = Fenetre()
f.show()
app.processEvents()
f.a_ia_nouveau_calque.setChecked(False)
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


H, W = 700, 900
rng = np.random.default_rng(4)
tissu = np.clip(110 + 35 * cv2.GaussianBlur(rng.normal(0, 6, (H, W)).astype(np.float32), (0, 0), 3)
                + rng.normal(0, 12, (H, W)), 0, 255)
fond = np.dstack([tissu, tissu * 0.7, tissu * 0.8]).astype(np.uint8)
im = Image.fromarray(fond.copy())
ImageDraw.Draw(im).text((150, 300), "SUMMER NIGHT", font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 80), fill=(250, 240, 60))
im.save(sortie / "titre.png")
depart = np.asarray(im)
encre = np.abs(depart.astype(int) - fond).max(axis=2) > 30
f.charger(str(sortie / "titre.png"))
inventions._lama_un = lambda moteur, rgb, zone, annuler, progres: np.full_like(rgb, 90)
f.moteur.etat = "prêt"
image = lambda: tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))[:, :, :3].astype(int)
questions, reponse, lances = [], ["lettres"], []


def demander(_f, fines):
    questions.append(fines)
    return reponse[0]


effacer_lettres.demander = demander
f.ia_recuperer_fond = lambda *a, **k: lances.append("fond")
f._lancer = lambda *a, **k: lances.append("flux")
f._analyser_avant_effacer = lambda: True


def cadre(x0, y0, x1, y1):
    m = np.zeros((H, W), np.uint8)
    m[y0:y1, x0:x1] = 255
    f._poser_selection(m, "essai")


def attendre():
    for _ in range(400):
        app.processEvents()
        if not f._taches:
            break
        app.thread().msleep(10)
    app.processEvents()


cadre(130, 280, 780, 410)
f.ia_effacer()
attendre()
a = image()
change = np.abs(a - depart).max(axis=2) > 0
large = cv2.dilate(encre.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
ok(questions == [True] and not lances, f"titre fin choisi : question posée, lettres conseillées ({questions}, {lances})")
ok((a[encre] == 90).all(axis=1).mean() > 0.99, "toutes les lettres refaites")
ok(not (change & ~large).any(), f"rien ne change loin des lettres ({(change & ~large).sum()} pixels)")
ok(f.doc.selection_vide(), "travail fini : plus de sélection")
f.historique.undo()
ok((image() == depart).all() and not f.doc.selection_vide(), "Ctrl+Z : photo et sélection de départ, en une étape")

questions.clear()
reponse[0] = ""
f.ia_effacer()
attendre()
ok(len(questions) == 1 and not lances and (image() == depart).all(), "Annuler : rien ne se passe")
reponse[0] = "zone"
f.ia_effacer()
attendre()
ok(len(lances) == 1, f"Toute la zone : la méthode d'avant ({lances})")

questions.clear()
cadre(20, 20, 260, 200)
f.ia_effacer()
attendre()
ok(not questions and len(lances) == 2, "pas de texte dans la sélection : pas de question")
cadre(0, 0, W, H)
f.ia_effacer()
attendre()
ok(not questions, "grande zone avec un peu de texte : pas de question")


def panne(*a):
    raise RuntimeError("repérage en panne")


cadre(130, 280, 780, 410)
vrai, effacer_lettres.chercher = effacer_lettres.chercher, panne
avant = len(lances)
f.ia_effacer()
attendre()
ok(not questions and len(lances) == avant + 1, "repérage en panne : Effacer continue comme avant")
effacer_lettres.chercher = vrai
f._choix_pilote = True
f.ia_effacer()
attendre()
f._choix_pilote = False
ok(not questions, "assistant IA : jamais de question qui le bloquerait")

# fond uni : la proposition « Fond uni » est meilleure
uni = Image.new("RGB", (W, H), (70, 90, 140))
ImageDraw.Draw(uni).text((150, 300), "SUMMER NIGHT", font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 80), fill=(250, 240, 60))
uni.save(sortie / "uni.png")
f.charger(str(sortie / "uni.png"))
cadre(130, 280, 780, 410)
f.ia_effacer()
attendre()
ok(not questions, "fond uni : pas de question")
QSettings("Pixane", "Pixane-essais-lettres").clear()
print(f"\n{len(erreurs)} erreur(s)", flush=True)
from fin_essai import sortir
sortir(1 if erreurs else 0)
