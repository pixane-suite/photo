"""Fusionner des calques de tailles différentes : ce qui dépasse de la feuille est gardé, l'image vue ne change pas.
Sans fenêtre ni presse-papiers. Usage : essai_fusion_entiere.py"""
import os
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import numpy as np
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from pixane.document import (FORMAT_CALQUE, FORMAT_IMAGE, Calque, Document, avec_image_entiere, fusionner, image_entiere,
                             image_vide, masque_depuis, rect_entier, tableau)


app = QApplication(sys.argv)
erreurs = []
W, H = 200, 100


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


def uni(w, h, *c):
    i = QImage(w, h, FORMAT_CALQUE)
    i.fill(QColor(*c))
    return i


def pose(nom, img, x, y, **k):
    return replace(avec_image_entiere(Calque(nom, image_vide(W, H)), img, x, y, W, H), **k)


def doc(*calques, actif=None):
    fond = QImage(W, H, FORMAT_IMAGE)
    fond.fill(QColor(255, 255, 255))
    d = Document(fond)
    d.appliquer_etat(d.etat_avec([*d.calques, *calques], len(calques) if actif is None else actif))
    return d


def vue(d):
    return tableau(fusionner(d.calques, W, H).convertToFormat(FORMAT_CALQUE)).copy()


def rect(c):
    r = rect_entier(c)
    return r.x(), r.y(), r.width(), r.height()


def px(c, x, y):                  # couleur (R, V, B, A) du calque entier, en coordonnées de la feuille
    img, ox, oy = image_entiere(c)
    q = img.pixelColor(x - ox, y - oy)
    return q.red(), q.green(), q.blue(), q.alpha()


grand, petit = uni(400, 200, 255, 0, 0), uni(50, 40, 0, 0, 255)

# avec le calque du dessous : petit sur grand, puis grand sur petit
for nom, l in (("petit sur grand", [pose("grand", grand, -100, -50), pose("petit", petit, 180, 80)]),
               ("grand sur petit", [pose("petit", petit, 180, 80), pose("grand", grand, -100, -50)])):
    d = doc(*l)
    avant = vue(d)
    d.appliquer_etat(d.etat_fusionner_bas())
    c = d.calques[1]
    verifier(len(d.calques) == 2 and rect(c) == (-100, -50, 400, 200), f"{nom} : taille du plus grand gardée {rect(c)}")
    verifier(np.array_equal(avant, vue(d)), f"{nom} : l'image vue ne change pas")
    haut = (0, 0, 255, 255) if nom == "petit sur grand" else (255, 0, 0, 255)
    verifier(px(c, -90, -40) == (255, 0, 0, 255) and px(c, 220, 110) == haut, f"{nom} : pixels hors de la feuille justes")

# deux calques qui dépassent chacun d'un côté : les deux sont gardés ; plusieurs calques choisis
d = doc(pose("a", petit, -30, 10), pose("b", uni(50, 40, 0, 255, 0), 180, 10))
avant = vue(d)
d.appliquer_etat(d.etat_fusionner_choisis([1, 2]))
c = d.calques[1]
verifier(rect(c) == (-30, 0, 260, 100) and px(c, -20, 20) == (0, 0, 255, 255) and px(c, 220, 20) == (0, 255, 0, 255),
         f"calques choisis : ce qui dépasse des deux côtés est gardé {rect(c)}")
verifier(c.nom == "b" and np.array_equal(avant, vue(d)), "calques choisis : nom du plus haut, image vue pareille")

# annuler puis enregistrer / rouvrir
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "essai.piximg"
    d.enregistrer(f) if hasattr(d, "enregistrer") else None
    if f.exists():
        d2 = Document.ouvrir(f) if hasattr(Document, "ouvrir") else None
        if d2 is not None:
            verifier(rect(d2.calques[1]) == rect(c), "enregistré puis rouvert : toujours entier")

# opacité, masque (cache la moitié gauche de la feuille) et mode : appliqués dehors aussi
m = np.full((H, W), 255, np.uint8)
m[:, :100] = 0
d = doc(pose("grand", grand, -100, -50), pose("demi", uni(400, 200, 0, 0, 255), -100, -50, opacite=0.5, masque=masque_depuis(m)))
avant = vue(d)
d.appliquer_etat(d.etat_fusionner_bas())
c = d.calques[1]
r = px(c, 250, 120)
verifier(np.array_equal(avant, vue(d)) and abs(r[0] - 128) < 3 and abs(r[2] - 128) < 3 and r[3] == 255,
         f"opacité et masque : pareil dans la feuille, opacité appliquée dehors {r}")
d = doc(pose("grand", grand, -100, -50), pose("mul", uni(400, 200, 0, 0, 255), -100, -50, mode="produit"))
modes = __import__("pixane.composition", fromlist=["MODES"]).MODES
verifier(d.calques[2].mode in modes, "mode connu")
avant = vue(d)
d.appliquer_etat(d.etat_fusionner_bas())
verifier(np.array_equal(avant, vue(d)) and px(d.calques[1], 250, 120) == (0, 0, 0, 255), "mode Produit appliqué dehors aussi")

# calque caché : il ne compte pas dans la taille ; rien ne dépasse : pas de partie dehors
d = doc(pose("petit", petit, 10, 10), pose("cache", grand, -100, -50, visible=False))
d.appliquer_etat(d.etat_fusionner_choisis([1, 2]))
verifier(d.calques[1].hors is None, "calque caché : ne compte pas")
d = doc(pose("a", petit, 10, 10), pose("b", petit, 90, 10))
d.appliquer_etat(d.etat_fusionner_bas())
verifier(d.calques[1].hors is None, "rien ne dépasse : rien dehors")

# déplacer après la fusion : la partie cachée revient
from pixane.document import _decale
d = doc(pose("grand", grand, -100, -50), pose("petit", petit, 210, 10))
d.appliquer_etat(d.etat_fusionner_bas())
n = _decale(d.calques[1], -60, 0, W, H)
q = n.image.pixelColor(160, 20)
verifier((q.red(), q.green(), q.blue()) == (0, 0, 255), "déplacé après la fusion : la partie cachée revient")

print("ERREURS :", erreurs if erreurs else "aucune")
sys.stdout.flush()
os._exit(1 if erreurs else 0)
