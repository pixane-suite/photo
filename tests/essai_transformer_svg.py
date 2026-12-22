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

f.close()
print()
print("ERREURS :", *erreurs, sep="\n  ") if erreurs else print("ERREURS : aucune")
sys.exit(1 if erreurs else 0)
