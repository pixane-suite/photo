"""Sélection de texte, case « Avec la lueur ». Sans moteur. Usage : essai_selection_lueur.py [capture.png]"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
import cv2
import numpy as np
from PySide6.QtCore import QRectF
from PySide6.QtWidgets import QApplication
from pixane.canevas import SEL_TEXTE
from pixane.document import Document, masque, qimage_rgb
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
erreurs = 0


def verifier(ok, texte):
    global erreurs
    print(("ok  " if ok else "ÉCHEC ") + texte)
    erreurs += not ok


def scene(lueur):
    rng = np.random.default_rng(3)
    img = np.clip(25 + cv2.GaussianBlur(rng.normal(0, 1, (700, 1300, 3)).astype(np.float32), (0, 0), 8) * 120, 0, 255)
    for mot, x in (("NEON", 80), ("CLUB", 660)):
        m = np.zeros((700, 1300), np.uint8)
        cv2.putText(m, mot, (x, 400), cv2.FONT_HERSHEY_DUPLEX, 6, 255, 16, cv2.LINE_AA)
        if lueur:
            g = np.clip(cv2.GaussianBlur(m, (0, 0), 10).astype(np.float32) / 255 * 1.2, 0, 1)[..., None]
            img = img + (np.array([230, 240, 255]) - img) * g * 0.7
        a = m.astype(np.float32)[..., None] / 255
        img = img * (1 - a) + 250 * a
    return np.clip(img, 0, 255).astype(np.uint8)


app = QApplication(sys.argv)
f = Fenetre()
f.resize(1280, 800)
f.show()
f.opt_pleines.setChecked(False)
f.opt_lueur.setChecked(False)
doc = Document(qimage_rgb(scene(True)))
f._installer_document(doc)
f._choisir_outil(SEL_TEXTE)
app.processEvents()
A, B = QRectF(30, 200, 560, 260), QRectF(610, 200, 600, 260)
pris = lambda: masque(doc.selection).copy()
f.canevas.texte_sel.emit(A, "nouvelle", False)
sans = pris()
f.opt_lueur.setChecked(True)
avec = pris()
print("pixels pris :", (sans > 127).sum(), "->", (avec > 127).sum())
verifier((avec >= sans).all() and (avec > 127).sum() > 1.3 * (sans > 127).sum(), "case cochée : la lueur s'ajoute tout de suite")
verifier(np.array_equal(f.selection_auto.lettres_seules(), sans), "police semblable / remplacer : lettres sans la lueur")
verifier(f._lettres_selectionnees("x") is not None, "lettres lues malgré la lueur")
if len(sys.argv) > 1:
    f.grab().save(sys.argv[1])
f.canevas.texte_sel.emit(B, "ajouter", False)
deux, seules = pris(), f.selection_auto.lettres_seules()
verifier((deux >= avec).all() and (deux[:, 660:] > 127).any(), "Maj + cadre : deuxième mot ajouté")
verifier(np.array_equal(seules[:, :590], sans[:, :590]), "deux mots : lettres seules justes")
f.opt_lueur.setChecked(False)
f.canevas.texte_sel.emit(A, "nouvelle", False)
verifier(np.array_equal(pris(), sans) and f.selection_auto.lettres_seules() is None, "case décochée : comme avant")
doc = Document(qimage_rgb(scene(False)))
f._installer_document(doc)
f.canevas.texte_sel.emit(A, "nouvelle", False)
s = pris()
f.opt_lueur.setChecked(True)
verifier(np.array_equal(pris(), s) and "lueur" in f.statusBar().currentMessage(), "texte sans lueur : rien d'ajouté, message")
f.opt_lueur.setChecked(False)
print("\nTOUT EST BON" if not erreurs else f"\n{erreurs} ÉCHEC(S)")
sys.stdout.flush()
os._exit(bool(erreurs))
