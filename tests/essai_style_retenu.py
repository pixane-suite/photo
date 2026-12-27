"""Style du calque retenu d'une ouverture à l'autre ; texte aux bords renforcés. Moteur non démarré.
Usage : essai_style_retenu.py dossier_sortie"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
from dataclasses import replace

import numpy as np
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur
from pixane.texte import Texte, rendre

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sortie_style_retenu")
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


app = QApplication(sys.argv)
img = QImage(600, 300, FORMAT_IMAGE)
img.fill(QColor(120, 120, 120))
img.save(str(sortie / "fond.png"))
f = Fenetre()
f.reglages.remove("dernier_style")
f.reglages.remove("derniers_effets")
f.show()
f.charger(str(sortie / "fond.png"))


def ajouter(nom, y):
    f._commande_calques(f.doc.etat_nouveau_texte(Texte(texte=nom, taille=60.0, x=300, y=y)), "texte")


def ouvrir():
    f.style_calque()
    app.processEvents()
    return f._dialogue_style


ajouter("UN", 80)
d = ouvrir()
verifier(not d.style.effets and not d.repris, "première fois : aucun effet")
d._ajouter("contour")
cle = next(c for c, v in d.style.effets[0].reglages.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 1)
d._changer(cle, 7.0)
d.accept()
app.processEvents()

ajouter("DEUX", 200)
d = ouvrir()
verifier(d.repris and [e.type for e in d.style.effets] == ["contour"] and d.style.effets[0].r(cle) == 7.0,
         "calque suivant : le dernier style est repris, avec ses réglages")
d._apercu()
verifier(f.doc.calques[f.doc.actif].style is not None, "son aperçu est montré sur la photo")
d.reject()
verifier(f.doc.calque_actif.style is None, "Annuler : le calque reste sans style")
d = ouvrir()
d._mettre_style(type(d.style)())
d._ajouter("contour")
verifier(d.style.effets[0].r(cle) == 7.0, "Tout enlever puis Ajouter : l'effet reprend ses derniers réglages")
d._mettre_style(type(d.style)())
d.accept()
verifier(f.doc.calque_actif.style is None, "Tout enlever + OK : pas de style")
d = ouvrir()
verifier(d.repris and len(d.style.effets) == 1, "le dernier vrai style reste retenu")
d.grab().save(str(sortie / "style_repris.png"))
d.accept()
d = ouvrir()
verifier(not d.repris and len(d.style.effets) == 1, "calque qui a déjà un style : le sien")
d.reject()

# bords renforcés
t = Texte(texte="Petit texte net", taille=18.0, x=150, y=30, couleur="#ffffffff", police="Segoe UI")


def alpha(t):
    return tableau(rendre(t, 300, 60).convertToFormat(FORMAT_IMAGE))[:, :, 3].astype(float) / 255


a0, a1, a2 = alpha(t), alpha(replace(t, renfort=50.0)), alpha(replace(t, renfort=100.0))


def gris(a):
    return float(((a > .1) & (a < .9)).sum() / max(1, (a > .1).sum()))


verifier(gris(a1) < 0.75 * gris(a0) and gris(a2) < gris(a1), f"moins de pixels flous au bord : {gris(a0):.2f} > {gris(a1):.2f} > {gris(a2):.2f}")
verifier(a0.sum() < a2.sum() < 1.45 * a0.sum(), f"un peu plus fort, pas gras (encre {a2.sum() / a0.sum():.2f})")
verifier(Texte.depuis_dict(replace(t, renfort=40.0).vers_dict()).renfort == 40.0 and Texte.depuis_dict({"texte": "a"}).renfort == 0,
         "enregistré dans le projet ; anciens projets : 0")
g = replace(t, contour=True, ombre=True, fond=True, renfort=60.0)
verifier(alpha(g).max() > .99, "avec contour, ombre et fond")
f.panneau_texte.afficher(replace(t, renfort=30.0))
verifier(f.panneau_texte.renfort.value() == 30, "réglage montré dans le panneau Texte")
from PIL import Image
v = [rendre(replace(t, renfort=r, texte="Petit texte net 0123"), 300, 60).convertToFormat(FORMAT_IMAGE) for r in (0.0, 50.0, 100.0)]
pile = np.concatenate([(25 + 230 * (tableau(x)[:, :, 3] / 255.0)).astype(np.uint8) for x in v])
Image.fromarray(pile).resize((1200, 720), Image.NEAREST).save(sortie / "bords.png")
f.doc.modifie = False
print("ERREURS :", erreurs or "aucune")
from pixane.journal_bord import finir  # noqa: E402 : sans plantage à la destruction des fenêtres
finir(int(bool(1 if erreurs else 0)))
