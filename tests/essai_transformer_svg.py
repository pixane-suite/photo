"""Ctrl+T sur un calque SVG (ou de forme) : aperçu net avant Entrée, et le calque reste vectoriel si l'assistant IA ou
une autre commande modifie l'image pendant la transformation. Sans moteur. Usage : essai_transformer_svg.py"""
import json
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp(prefix="pixane-essai-")
import numpy as np
from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QApplication

from pixane import calque_forme as cf
from pixane.document import Calque, Document, qimage_rgb, tableau
from pixane.fenetre import CommandeEtat, Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
Fenetre._peut_fermer_tout = lambda self: True
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


SVG = (b'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="60" viewBox="0 0 200 60"><g fill="none" '
       b'stroke="#fff" stroke-width="3"><circle cx="30" cy="30" r="22"/><path d="M70 50L95 10L120 50M130 10C190 10 '
       b'190 50 130 50Z"/></g></svg>')
app = QApplication(sys.argv)
f = Fenetre()
f.resize(1200, 800)
f.show()
app.processEvents()
pilote = f.assistant


def nouveau(forme):
    f._installer_document(Document(calques=[Calque("Fond", qimage_rgb(np.full((700, 1000, 3), 40, np.uint8)))]))
    f.historique.push(CommandeEtat(f.doc, f.doc.etat(), f.doc.etat_nouvelle_forme(forme, "Dessin"), "Dessin"))
    app.processEvents()
    return f.doc


def agrandir(k=3.25):
    f.transformer()
    t = f.canevas.transfo
    t.sx, t.sy, t.centre = k, k, QPointF(500, 350)
    f.canevas._apercu_transfo(lisse=True)


def flous(img):
    a = tableau(img)[..., 3]
    return int(((a > 8) & (a < 247)).sum())


svg = cf.depuis_svg(SVG, 100, 100, 200, 60)
rect = cf.Forme(cf.depuis_svg(SVG, 100, 100, 200, 60).traces, "#ffff0000", "#ffffffff", 3.0)
for nom, forme in (("SVG", svg), ("forme", rect)):
    # 1. aperçu = résultat validé
    doc = nouveau(forme)
    agrandir()
    apercu = doc.calques[1].image.copy()
    f._valider_transfo()
    final = doc.calques[1].image
    verifier(cf.valide(doc.calques[1]) is not None, f"{nom} : toujours vectoriel après Entrée")
    ecart = np.abs(tableau(apercu).astype(int) - tableau(final).astype(int)).max()
    verifier(ecart <= 2, f"{nom} : aperçu aussi net que le résultat (bords doux {flous(apercu)} / {flous(final)}, "
                         f"écart {ecart})")
    # 2. commande ajoutée pendant Ctrl+T (résultat d'un calcul, autre fonction…)
    doc = nouveau(forme)
    depart = doc.calques[1].image.copy()
    agrandir()
    calques = list(doc.calques)
    calques[0] = Calque("Fond 2", calques[0].image.copy())
    f.historique.push(CommandeEtat(doc, doc.etat(), doc.etat_avec(calques), "Autre commande"))
    verifier(f.canevas.transfo is None and cf.valide(doc.calques[1]) is not None
             and doc.calques[1].image == depart and doc.calques[0].nom == "Fond 2",
             f"{nom} : autre commande pendant Ctrl+T : transformation abandonnée, calque intact")
    f.historique.undo()
    verifier(cf.valide(doc.calques[1]) is not None and doc.calques[1].image == depart
             and doc.calques[0].nom == "Fond", f"{nom} : Annuler ensuite : calque intact")
    f.historique.redo()
    verifier(cf.valide(doc.calques[1]) is not None and doc.calques[0].nom == "Fond 2", f"{nom} : Rétablir : intact")
    # 3. échap
    agrandir()
    f._annuler_transfo()
    verifier(cf.valide(doc.calques[1]) is not None and doc.calques[1].image == depart, f"{nom} : Échap : intact")

# 4. outils de l'assistant pendant Ctrl+T
doc = nouveau(svg)
agrandir()
e = json.loads(pilote.executer("read_state", {}).texte)["layers"][1]
verifier(e["kind"] == "svg" and e.get("transform_in_progress") is True, "read_state : transformation signalée")
verifier(f.canevas.transfo is not None, "read_state ne termine pas la transformation")
r = pilote.executer("layer", {"action": "rename", "index": 0, "name": "Papier"})
verifier(not r.erreur, f"outil layer : {r.texte[:80]}")
c = doc.calques[1]
verifier(cf.valide(c) is not None and f.canevas.transfo is None and doc.calques[0].nom == "Papier",
         "outil de l'assistant pendant Ctrl+T : transformation validée, SVG gardé")
verifier(doc.bornes([1]).width() > 450, "la nouvelle taille est gardée")
f.historique.undo()
verifier(doc.calques[0].nom == "Fond" and doc.bornes([1]).width() > 450, "1er Annuler : seulement le nom")
f.historique.undo()
verifier(doc.bornes([1]).width() < 210 and cf.valide(doc.calques[1]) is not None, "2e Annuler : taille d'origine")

# 5. calque dont les pixels ont été changés : plus annoncé comme SVG
img = doc.calques[1].image.copy()
img.invertPixels()
f.historique.push(CommandeEtat(doc, doc.etat(), doc.etat_calque_modifie(1, image=img), "Négatif"))
e = json.loads(pilote.executer("read_state", {}).texte)["layers"][1]
verifier(e["kind"] == "pixels" and e.get("was") == "svg", f"read_state après pixels changés : {e['kind']}")

# 6. outil Déplacer : flèches, souris, plusieurs calques ; le calque reste vectoriel, au même endroit que ses pixels
from dataclasses import replace

from pixane import calque_dynamique as cdy
from pixane import calque_pinceau as cp
from pixane.canevas import DEPLACER
from pixane.document import image_entiere, vectoriel
from pixane.styles import Style


def souris(dx, dy):
    c = f.canevas
    c._calque_glisse = (f.doc.actif, QPointF(0, 0), image_entiere(f.doc.calque_actif), f.doc.etat())
    c._decalage_calque = (dx, dy)
    c._lacher_calque()


def fleches(dx, dy):
    f.canevas.pousser(dx, dy)
    f.canevas.finir_fleches()


def lot(dx, dy):
    c = f.canevas
    avant, choisis = f.doc.etat(), c._lot_debut([1, 2])
    c._lot_apercu(choisis, dx, dy)
    c._lot_fin(choisis, dx, dy, avant)


def place(i=1):
    r = f.doc.bornes([i])
    return r.x(), r.y(), r.width(), r.height()


for nom, geste in (("souris", souris), ("flèches", fleches), ("plusieurs calques", lot)):
    doc = nouveau(svg)
    st = Style()
    doc.appliquer_etat(doc.etat_calque_modifie(1, style=st))
    if geste is lot:
        doc.appliquer_etat(doc.etat_nouvelle_forme(rect, "Rect"))
    f._choisir_outil(DEPLACER)
    x, y, l, h = place()
    depart = doc.calques[1].image.copy()
    n = f.historique.index()
    geste(37, -21)
    c1 = doc.calques[1]
    verifier(all(vectoriel(c) for c in doc.calques[1:]) and place() == (x + 37, y - 21, l, h) and c1.style is st,
             f"Déplacer ({nom}) : toujours vectoriel, bonne place, style gardé {place()}")
    a, b = tableau(depart).astype(int), tableau(c1.image).astype(int)
    verifier(np.abs(a[30:300, :800] - b[9:279, 37:837]).max() <= 2, f"Déplacer ({nom}) : mêmes pixels, décalés")
    verifier(f.historique.index() == n + 1, f"Déplacer ({nom}) : une étape d'Annuler")
    f.historique.undo()
    verifier(place() == (x, y, l, h) and vectoriel(doc.calques[1]), f"Déplacer ({nom}) : Annuler")
    f.historique.redo()
    geste(-250, 0)
    geste(250, 0)
    verifier(place() == (x + 37, y - 21, l, h) and vectoriel(doc.calques[1]),
             f"Déplacer ({nom}) : sorti de la feuille puis revenu entier")
    agrandir()
    f._valider_transfo()
    verifier(cf.valide(doc.calques[doc.actif]) is not None, f"Déplacer ({nom}) puis agrandir : vectoriel")

# 7. Aligner, Répartir ou une autre commande de calque pendant un Ctrl+T non validé
doc = nouveau(svg)
agrandir()
f.aligner("haut")
verifier(cf.valide(doc.calques[1]) is not None and doc.bornes([1]).y() == 0 and doc.bornes([1]).width() > 450,
         "Aligner pendant Ctrl+T : agrandi, aligné, vectoriel")
f.historique.undo()
f.historique.undo()
verifier(cf.valide(doc.calques[1]) is not None and doc.bornes([1]).width() < 210, "Annuler deux fois : taille d'origine")
agrandir()
f._commande_calques(doc.etat_aligner([1], "bas"), "Commande qui réécrit le calque")
verifier(cf.valide(doc.calques[1]) is not None, "commande qui réécrit le calque pendant Ctrl+T : toujours vectoriel")
f.historique.undo()
verifier(cf.valide(doc.calques[1]) is not None and doc.bornes([1]).width() < 210, "Annuler : taille d'origine")

# 8. objet dynamique déplacé : il le reste
doc = nouveau(svg)
doc.appliquer_etat(doc.etat_calque_modifie(1, forme=None))
doc.appliquer_etat(doc.etat_convertir_dynamique(1))
verifier(cdy.valide(doc.calques[1]) is not None, "objet dynamique au départ")
x, y, l, h = place()
f._choisir_outil(DEPLACER)
souris(15, 10)
verifier(cdy.valide(doc.calques[1]) is not None and place() == (x + 15, y + 10, l, h), "Déplacer : toujours objet dynamique")

f.close()
print()
print("ERREURS :", *erreurs, sep="\n  ") if erreurs else print("ERREURS : aucune")
sys.exit(1 if erreurs else 0)
