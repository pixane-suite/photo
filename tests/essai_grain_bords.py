"""Filtres > Ajouter du grain et Adoucir les bords du calque, dans la vraie fenêtre (menu, fenêtre de réglage, Annuler),
en 8 et 16 bits, sur tout le calque et dans une sélection.
Usage : essai_grain_bords.py dossier_sortie"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais")
import numpy as np
from PIL import Image
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog
from pixane import filtres as F
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


# photo : dégradé du noir au blanc (le grain doit être plus faible aux deux bouts) ; objet détouré : un rond net
H, W = 240, 360
x = np.linspace(0, 255, W, dtype=np.float32)[None, :].repeat(H, 0)
Image.fromarray(np.stack([x, x, x], -1).astype(np.uint8)).save(sortie / "degrade.png")
yy, xx = np.mgrid[0:H, 0:W]
rond = np.zeros((H, W, 4), np.uint8)
rond[..., :3] = (230, 120, 40)
rond[..., 3] = (((xx - 180) ** 2 + (yy - 120) ** 2) < 90 ** 2) * 255
Image.fromarray(rond).save(sortie / "rond.png")

app = QApplication(sys.argv)
from pixane.dialogues_reglage import DialogueReglage
from pixane.document import tableau
DialogueReglage.exec = lambda self: QDialog.Accepted
f = Fenetre()
f.resize(1300, 860)
f.show()

# 1. grain
f.charger(str(sortie / "degrade.png"))
app.processEvents()
avant = tableau(f.doc.calque_actif.image).copy()
verifier(hasattr(f, "a_filtre_grain") and hasattr(f, "a_filtre_bords"), "deux entrées dans le menu Filtres")
f.a_filtre_grain.trigger()
app.processEvents()
apres = tableau(f.doc.calque_actif.image)
ecart = apres[..., :3].astype(np.float32) - avant[..., :3]
milieu, bout = ecart[:, 160:200].std(), ecart[:, :20].std()
verifier(milieu > 4, f"grain visible dans les tons moyens (écart {milieu:.1f})")
verifier(bout < milieu * 0.6, f"moins de grain dans les sombres ({bout:.1f} contre {milieu:.1f})")
verifier(np.abs(ecart.mean()) < 1.5, "le grain ne change pas la lumière moyenne")
verifier(np.abs(ecart[..., 0] - ecart[..., 1]).max() <= 1, "grain gris par défaut (pas de couleur)")
f.doc.calque_actif.image.save(str(sortie / "grain.png"))
f.historique.undo()
verifier(np.array_equal(tableau(f.doc.calque_actif.image), avant), "Annuler : grain retiré")
c = F.ajouter_grain(avant, dict(F.defauts("grain"), couleur=100))
verifier(np.abs(c[..., 0].astype(int) - c[..., 1]).mean() > 3, "Grain de couleur à 100 % : grain coloré")
gros = F.ajouter_grain(avant, dict(F.defauts("grain"), taille=8))
fin = F.ajouter_grain(avant, F.defauts("grain"))
def voisin(a):                                  # ressemblance du grain seul entre deux pixels voisins
    g = a[100, 150:250, 0].astype(float) - avant[100, 150:250, 0]
    return np.corrcoef(g[:-1], g[1:])[0, 1]
verifier(voisin(gros) > voisin(fin) + 0.3, "Taille du grain : gros grain (pixels voisins semblables)")
f.doc.modifie = False

# 2. bords adoucis, sur tout le calque puis dans une sélection
f.charger(str(sortie / "rond.png"))
app.processEvents()
a0 = tableau(f.doc.calque_actif.image)[..., 3].copy()
f.a_filtre_bords.trigger()
app.processEvents()
a1 = tableau(f.doc.calque_actif.image)[..., 3]
verifier((a1.astype(int) <= a0).all(), "l'objet ne grossit pas (rien de nouveau hors du rond)")
verifier(a1[120, 180] == 255 and 20 < a1[120, 95] < 200, f"centre intact, bord progressif ({a1[120, 92:104].tolist()})")
f.doc.calque_actif.image.save(str(sortie / "bords.png"))
f.historique.undo()
from pixane.document import nouvelle_selection
from PySide6.QtGui import QPainter, QColor
sel = nouvelle_selection(W, H)
p = QPainter(sel)
p.fillRect(0, 0, W // 2, H, QColor(255, 255, 255))
p.end()
f.doc.selection = sel
f.a_filtre_bords.trigger()
app.processEvents()
a2 = tableau(f.doc.calque_actif.image)[..., 3]
verifier(a2[120, 95] < 200 and a2[120, 265] == a0[120, 265], "avec une sélection : seul le bord sélectionné est adouci")
f.doc.modifie = False

# 3. 16 bits
from pixane.profondeur import tab16
r16 = np.zeros((H, W, 4), np.float32)
r16[...] = rond.astype(np.float32)
b16 = F.adoucir_bords_calque(r16, {"largeur": 12})
g16 = F.ajouter_grain(r16, F.defauts("grain"))
verifier(b16.dtype == np.float32 and g16.dtype == np.float32 and 0 < b16[120, 95, 3] < 255, "16 et 32 bits : calcul sans arrondi")

print("ERREURS :", erreurs if erreurs else "aucune", flush=True)
QTimer.singleShot(200, f.close)
app.exec()
from fin_essai import sortir      # Qt fermé dans l'ordre, puis sortie directe
sortir(1 if erreurs else 0)
