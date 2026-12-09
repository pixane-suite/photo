"""Objet dynamique : réglages et filtres modifiables après coup (Calque > Objet dynamique).
Usage : essai_objet_dynamique.py dossier_sortie   (une image d'essai est fabriquée ; le moteur n'est pas démarré)"""
import os
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
import numpy as np
from PIL import Image
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from pixane import calque_dynamique as cd
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
x = np.linspace(0, 255, 400, dtype=np.float32)
fond = np.dstack([np.tile(x, (300, 1)), np.full((300, 400), 120, np.float32), np.tile(x[::-1], (300, 1))])
fond[100:200, 150:250] = (250, 250, 250)
Image.fromarray(fond.astype(np.uint8)).save(sortie / "dynamique.png")
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


app = QApplication(sys.argv)
from pixane.document import FORMAT_IMAGE, Document, tableau
fen = Fenetre()
fen.resize(1440, 920)
fen.show()
fen.charger(str(sortie / "dynamique.png"))
app.processEvents()
doc = fen.doc


def px():
    return tableau(doc.calque_actif.image.convertToFormat(FORMAT_IMAGE)).astype(int)


origine = px()
fen.convertir_dynamique()
d = cd.valide(doc.calque_actif)
verifier(d is not None and not d.etapes and (px() == origine).all(), "converti : objet dynamique, pixels inchangés")
verifier(fen.historique.undoText() == "Convertir en objet dynamique", "une étape d'Annuler")

# un réglage et un filtre posés comme le ferait la fenêtre (étapes ajoutées)
base = {"luminosite": 60, "contraste": 0, "saturation": 0, "teinte": 0, "temperature": 0, "nettete": 0}
doc.appliquer_etat(doc.etat_dynamique(doc.actif, replace(d, etapes=(
    {"genre": "reglage", "type": "base", "params": base, "visible": True},
    {"genre": "filtre", "type": "flou", "params": {"rayon": 6}, "visible": True}))))
a = px()
verifier(cd.valide(doc.calque_actif) is not None, "toujours un objet dynamique après deux filtres")
verifier(a[20, 200, :3].mean() > origine[20, 200, :3].mean() + 10,
         f"réglage : plus clair ({origine[20, 200, :3].tolist()} -> {a[20, 200, :3].tolist()})")
verifier(abs(a[150, 150, 0] - a[150, 149, 0]) < abs(origine[150, 150, 0] - origine[150, 149, 0]), "flou : bord adouci")

# la fenêtre « Filtres modifiables » : cacher, monter / descendre, supprimer
from pixane.dialogue_dynamique import DialogueDynamique
dlg = DialogueDynamique(fen)
verifier(dlg.liste.count() == 2, "fenêtre : 2 filtres listés")
from PySide6.QtCore import Qt
dlg.liste.item(1).setCheckState(Qt.Unchecked)
a2 = px()
verifier(abs(a2[150, 150, 0] - a2[150, 149, 0]) > abs(a[150, 150, 0] - a[150, 149, 0]), "flou caché : bord net de nouveau")
verifier(fen.historique.undoText() == "Cacher le filtre", "cacher : une étape d'Annuler")
dlg.liste.setCurrentRow(1)
dlg.deplacer(-1)
verifier(cd.valide(doc.calque_actif).etapes[0]["type"] == "flou", "flou monté avant le réglage")
dlg.liste.setCurrentRow(0)
dlg.supprimer()
verifier(len(cd.valide(doc.calque_actif).etapes) == 1, "flou supprimé")
fen.historique.undo()
fen.historique.undo()
fen.historique.undo()
dlg.remplir()
verifier(len(cd.valide(doc.calque_actif).etapes) == 2 and dlg.liste.item(1).checkState() == Qt.Checked,
         "Annuler trois fois : les deux filtres reviennent, visibles")

# modifier un filtre (fenêtre rouverte avec ses valeurs : on simule « Appliquer » avec un autre rayon)
from pixane import dialogues_reglage
ancien_exec = dialogues_reglage.DialogueReglage.exec


def faux_exec(self):
    valeurs = self.valeurs()
    verifier(valeurs.get("rayon") == 6, f"fenêtre du filtre rouverte avec ses valeurs ({valeurs})")
    self.valeurs = lambda: dict(valeurs, rayon=20)
    return QDialog.Accepted


dialogues_reglage.DialogueReglage.exec = faux_exec
verifier(fen.modifier_etape_dynamique(1), "filtre modifié")
dialogues_reglage.DialogueReglage.exec = ancien_exec
e = cd.valide(doc.calque_actif).etapes[1]
verifier(e["params"]["rayon"] == 20 and fen.historique.undoText().startswith("Modifier"), "rayon 6 -> 20 retenu")
a3 = px()
verifier(abs(a3[150, 150, 0] - a3[150, 140, 0]) < abs(a[150, 150, 0] - a[150, 140, 0]), "flou plus fort")

# déplacé et agrandi : l'origine suit, les filtres sont recalculés
base0 = tableau(cd.valide(doc.calque_actif).base.convertToFormat(FORMAT_IMAGE)).astype(int)
doc.appliquer_etat(doc.etat_taille(200, 150))
d2 = cd.valide(doc.calque_actif)
verifier(d2 is not None and d2.base.width() == 200, "image réduite : origine réduite, toujours modifiable")
doc.appliquer_etat(doc.etat_taille(400, 300))
d3 = cd.valide(doc.calque_actif)
base1 = tableau(d3.base.convertToFormat(FORMAT_IMAGE)).astype(int)
verifier(d3.origine is not None and base1.shape == base0.shape and np.abs(base1 - base0).max() <= 1,
         "réagrandie : origine revenue telle quelle (sans perte)")
verifier(len(d3.etapes) == 2 and px().shape == (300, 400, 4), "filtres recalculés à la nouvelle taille")

# enregistré puis rouvert
fichier = Path(os.environ.get("TEMP", ".")) / "essai_objet_dynamique.piximg"
doc.enregistrer(fichier)
d4 = Document.ouvrir(fichier)
r = [cd.valide(c) for c in d4.calques if cd.valide(c) is not None]
verifier(len(r) == 1 and len(r[0].etapes) == 2 and r[0].etapes[1]["params"]["rayon"] == 20,
         "rouvert : objet dynamique avec ses 2 filtres")
fichier.unlink(missing_ok=True)

# pinceau, gomme… : devient une image ; Pixelliser > Objet dynamique aussi
fen.pixelliser("dynamique")
verifier(cd.valide(doc.calque_actif) is None and doc.calque_actif.dynamique is None, "Pixelliser : image ordinaire")
fen.historique.undo()
verifier(cd.valide(doc.calque_actif) is not None, "Ctrl+Z : de nouveau objet dynamique")
# le vrai chemin : Filtres > Flou… sur l'objet dynamique (fenêtre validée telle quelle)
dialogues_reglage.DialogueReglage.exec = lambda self: QDialog.Accepted
n = len(cd.valide(doc.calque_actif).etapes)
fen.filtre("flou")
verifier(cd.valide(doc.calque_actif) is not None and len(cd.valide(doc.calque_actif).etapes) == n + 1,
         "Filtres > Flou : ajouté à la liste de l'objet dynamique")
doc.selection.fill(0)
from PySide6.QtGui import QPainter, QColor
p = QPainter(doc.selection)
p.fillRect(10, 10, 50, 50, QColor(255, 255, 255))
p.end()
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Yes)
fen.filtre("flou")
verifier(len(cd.valide(doc.calque_actif).etapes) == n + 2, "avec une sélection, « Oui » : sur tout l'objet, modifiable")
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.No)
fen.filtre("flou")
verifier(cd.valide(doc.calque_actif) is None, "« Non » : dans la sélection, le calque devient une image")
fen.historique.undo()
doc.selection.fill(0)
dialogues_reglage.DialogueReglage.exec = ancien_exec
app.processEvents()
fen.grab().save(str(sortie / "objet_dynamique.png"))
dlg.remplir()
dlg.show()
app.processEvents()
dlg.grab().save(str(sortie / "fenetre_filtres.png"))
dlg.close()

print("ERREURS :", erreurs if erreurs else "aucune")
doc.modifie = False
sys.stdout.flush()
QTimer.singleShot(200, fen.close)
app.exec()
sys.exit(1 if erreurs else 0)
