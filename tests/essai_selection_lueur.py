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
from pixane.document import FORMAT_IMAGE, Document, masque, qimage_rgb, tableau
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
verifier((avec >= sans).all() and (avec > 8).sum() > 1.5 * (sans > 8).sum(), "case cochée : la lueur s'ajoute tout de suite")
dist = cv2.distanceTransform(255 - np.where(sans > 127, 255, 0).astype(np.uint8), cv2.DIST_L2, 5)
forces = [float(avec[(dist > e) & (dist <= e + 3)].mean()) for e in (2, 7, 12, 17)]
print("force de la lueur en s'éloignant :", [round(x) for x in forces])
verifier(forces[0] > 60 and all(a > b for a, b in zip(forces, forces[1:])) and forces[-1] < 60, "lueur transparente : de plus en plus légère")
entiere = f.selection_auto.zone_entiere()
verifier(entiere is not None and (entiere[avec > 0] == 255).mean() > 0.95, "actions de l'IA : toute la zone à 100 %")
# (sans copier() : le presse-papiers de l'utilisateur n'est jamais touché)
brut, place = doc.pixels_choisis()
img = tableau(f.selection_auto.sans_decor(brut, place).convertToFormat(FORMAT_IMAGE)).astype(float)
h, w = img.shape[:2]
d = dist[place.y():place.y() + h, place.x():place.x() + w]
halo = (d > 6) & (d < 14) & (img[..., 3] > 20)
verifier(halo.sum() > 500 and img[halo][:, :3].mean() > 200, f"copie : lueur claire, sans le décor sombre ({img[halo][:, :3].mean():.0f})")
brut = tableau(brut.convertToFormat(FORMAT_IMAGE)).astype(float)
verifier(brut[halo][:, :3].mean() < 170, f"(sans la correction, elle serait sombre : {brut[halo][:, :3].mean():.0f})")
verifier(np.array_equal(f.selection_auto.lettres_seules(), sans), "police semblable / remplacer : lettres sans la lueur")
verifier(f._lettres_selectionnees("x") is not None, "lettres lues malgré la lueur")
if len(sys.argv) > 1:
    f.grab().save(sys.argv[1])
f.canevas.texte_sel.emit(B, "ajouter", False)
deux, seules = pris(), f.selection_auto.lettres_seules()
verifier((deux.astype(int) >= avec.astype(int) - 1).all() and len(f.selection_auto._t["propres"]) == 2 and (deux[:, 660:] > 127).any(), "Maj + cadre : deuxième mot ajouté")
verifier(np.array_equal(seules[:, :590], sans[:, :590]), "deux mots : lettres seules justes")
f._lueur_entiere()
verifier((pris() == 255).sum() > (deux == 255).sum() and f.selection_auto.zone_entiere() is None, "avant l'IA : zone entière, une seule fois")
f.historique.undo()
verifier(np.abs(pris().astype(int) - deux).max() <= 1, "Ctrl+Z : lueur transparente revenue")
f.opt_lueur.setChecked(False)
f.canevas.texte_sel.emit(A, "nouvelle", False)
f._prendre_lueur()
verifier((pris() == 255).sum() > 1.5 * (sans == 255).sum(), "Effacer sans la case : lueur ajoutée à la sélection")
f.historique.undo()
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
from pixane.journal_bord import finir  # noqa: E402 : sans plantage à la destruction des fenêtres
finir(int(bool(bool(erreurs))))
