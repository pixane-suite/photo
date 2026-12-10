"""Barre d'accès rapide personnalisable : commandes par défaut retrouvées, liste à soi, retour par défaut, mêmes
identifiants en français et en anglais.
Usage : essai_barre_rapide.py [fr|en] [image.png de la fenêtre de choix]"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
from PySide6.QtWidgets import QApplication

from pixane import barre_perso, langue
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
langue.choisir(sys.argv[1] if len(sys.argv) > 1 else "fr")
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


app = QApplication(sys.argv)
f = Fenetre()
f.reglages.remove("barre_rapide_commandes")
f._remplir_barre_rapide()
defaut = [i for i in f.barre_rapide_defaut if i != barre_perso.SEPARATEUR]
trouves = [i for i in defaut if barre_perso.trouver(f, i) is not None]
verifier(len(defaut) == 17 and len(trouves) == len(defaut), f"barre par défaut : {len(trouves)} sur {len(defaut)}")
nb_defaut = len(f.barre_rapide.actions())
# une commande des menus sans clé (identifiant « Menu/Texte » en français)
sans_cle = [a.objectName() for a in f.findChildren(type(f.a_ouvrir)) if "/" in a.objectName()]
verifier(len(sans_cle) > 10, f"commandes nommées d'après leur menu : {len(sans_cle)} (ex. {sans_cle[:2]})")
print("   ids :", sorted(sans_cle)[:6])
f.reglages.setValue("barre_rapide_commandes", ["a_ouvrir", barre_perso.SEPARATEUR, sans_cle[0]])
f._remplir_barre_rapide()
verifier(len(f.barre_rapide.actions()) == 3, f"barre à soi : {len(f.barre_rapide.actions())} actions (2 + séparateur)")
if len(sys.argv) > 2:
    d = barre_perso.DialogueBarre(f, ["a_ouvrir", barre_perso.SEPARATEUR, sans_cle[0]], f.barre_rapide_defaut)
    d.show()
    app.processEvents()
    d.grab().save(sys.argv[2])
    verifier(d.choisis() == ["a_ouvrir", barre_perso.SEPARATEUR, sans_cle[0]], "fenêtre de choix : même liste")
    d.close()
f.reglages.remove("barre_rapide_commandes")
f._remplir_barre_rapide()
verifier(len(f.barre_rapide.actions()) == nb_defaut, "retour à la barre par défaut")
f.reglages.clear()
print("\nTOUT EST JUSTE" if not erreurs else f"\n{len(erreurs)} ÉCHEC(S)")
sys.stdout.flush()
for d in f.documents:
    d.modifie = False
f.close()
sys.exit(1 if erreurs else 0)
