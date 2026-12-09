"""Actions plus complètes : la sélection, les calques et les outils IA s'enregistrent et se rejouent (une étape
d'Annuler), aussi dans le Traitement par lot. Le moteur IA est simulé (masque, image agrandie, image nettoyée).
Usage : essai_actions_plus.py dossier_sortie"""
import io
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
import numpy as np
from PIL import Image
from PySide6.QtCore import QSettings, QTimer
from PySide6.QtWidgets import QApplication, QDialog
from pixane import actions_auto, recettes
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
QSettings("Pixane", "Pixane-essais").remove("actions")
rng = np.random.default_rng(2)
img = (rng.random((100, 160, 3)) * 120 + 60).astype(np.uint8)
Image.fromarray(img).save(sortie / "a.png")
erreurs = []
appels = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


# ---- moteur simulé : détourage = moitié gauche ; upscale = × 2 ; bruit = image grise
def faux_executer(moteur, png, recette, annuler, progres=lambda *a: None):
    im = Image.open(io.BytesIO(png)).convert("RGB")
    w, h = im.size
    appels.append(recette)
    if recette == "detourer":
        m = np.zeros((h, w), np.uint8)
        m[:, : w // 2] = 255
        res = Image.fromarray(m, "L")
    elif recette == "upscale":
        res = im.resize((w * 2, h * 2), Image.LANCZOS)
    else:
        res = Image.new("RGB", (w, h), (128, 128, 128))
    b = io.BytesIO()
    res.save(b, "PNG")
    return b.getvalue()


actions_auto._executer = faux_executer
actions_auto._recette = lambda e: {"sujet": "detourer", "arriere_plan": "detourer", "upscale": "upscale"}.get(
    e["quoi"], "debruiter")
recettes.detourage_disponible = lambda: True
recettes.debruitage_disponible = lambda: True

app = QApplication(sys.argv)
from pixane.document import FORMAT_IMAGE, masque, tableau
f = Fenetre()
f.resize(1440, 920)
f.show()
f.charger(str(sortie / "a.png"))
app.processEvents()
pa = f.panneau_actions
f.moteur.etat = "prêt"

# 1. enregistrer : sélection, calques, IA
pa.commencer("Complète")
f._modifier_selection("tout")
f._modifier_selection("inverser")
f._modifier_selection("rien")
f.calques.dupliquer()
f.calques.nouveau()
f.calques.fusionner()
m = np.zeros((100, 160), np.uint8)
m[:, :80] = 255
f._detourage = lambda titre, suite: suite(m.copy())
f.selectionner_sujet()
f.noter_action({"genre": "filtre", "type": "flou", "params": {"rayon": 3}})
f._modifier_selection("rien")
f.supprimer_arriere_plan()
f.noter_action({"genre": "ia", "quoi": "debruiter"})
f.noter_action({"genre": "ia", "quoi": "upscale", "facteur": 2})
pa.arreter()
a = pa.liste_actions[-1]
noms = [actions_auto.nom_etape(e) for e in a["etapes"]]
print("   étapes :", noms)
genres = [(e["genre"], e.get("quoi")) for e in a["etapes"]]
verifier(genres[:6] == [("selection", "tout"), ("selection", "inverser"), ("selection", "rien"),
                        ("calque", "dupliquer"), ("calque", "nouveau"), ("calque", "fusionner")],
         "sélection et calques enregistrés")
verifier(("ia", "sujet") in genres and ("ia", "arriere_plan") in genres, "outils IA (sujet, arrière-plan) enregistrés")
verifier(all(isinstance(n, str) and n for n in noms), "chaque étape a un nom lisible")

# 2. rejouer sur une autre image : sujet -> flou dans la sélection -> arrière-plan -> bruit -> upscale
Image.fromarray(img[:, ::-1].copy()).save(sortie / "b.png")
f.charger(str(sortie / "b.png"))
app.processEvents()
f.moteur.etat = "prêt"
avant = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE)).copy()
n0 = f.historique.count()
appels.clear()
action = {"nom": "Rejeu", "etapes": [
    {"genre": "ia", "quoi": "sujet"},
    {"genre": "filtre", "type": "flou", "params": {"rayon": 4}},
    {"genre": "selection", "quoi": "rien"},
    {"genre": "ia", "quoi": "arriere_plan"},
    {"genre": "ia", "quoi": "upscale", "facteur": 2},
]}
f.jouer_action(action)
fin = time.monotonic() + 30
while f.historique.count() == n0 and time.monotonic() < fin:
    app.processEvents()
    time.sleep(0.02)
verifier(f.historique.count() == n0 + 1, "rejeu avec IA : une seule étape d'Annuler")
verifier(appels == ["detourer", "detourer", "upscale"], f"moteur appelé dans l'ordre ({appels})")
verifier(f.doc.taille() == (320, 200), f"Upscale × 2 : 320 × 200 ({f.doc.taille()})")
apres = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE))
verifier(apres[100, 300, 3] == 0 and apres[100, 20, 3] == 255, "arrière-plan supprimé (moitié droite transparente)")
verifier(f.doc.selection_vide(), "sélection enlevée à la fin, comme dans l'action")
f.historique.undo()
retour = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE))
verifier(f.doc.taille() == (160, 100) and np.array_equal(retour, avant), "Ctrl+Z : tout revient d'un coup")

# flou limité à la sélection du sujet (sans upscale ni arrière-plan)
n0 = f.historique.count()
f.jouer_action({"nom": "Flou du sujet", "etapes": action["etapes"][:2]})
fin = time.monotonic() + 30
while f.historique.count() == n0 and time.monotonic() < fin:
    app.processEvents()
    time.sleep(0.02)
apres = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE)).astype(int)
gauche = np.abs(apres[10:90, 10:60, :3] - avant[10:90, 10:60, :3].astype(int)).mean()
droite = np.abs(apres[10:90, 100:150, :3] - avant[10:90, 100:150, :3].astype(int)).mean()
verifier(gauche > 5 and droite < 0.5, f"flou seulement dans le sujet (gauche {gauche:.1f}, droite {droite:.1f})")
f.historique.undo()

# réduire le bruit dans la sélection du sujet
n0 = f.historique.count()
f.jouer_action({"nom": "Bruit", "etapes": [{"genre": "ia", "quoi": "sujet"}, {"genre": "ia", "quoi": "debruiter"}]})
fin = time.monotonic() + 30
while f.historique.count() == n0 and time.monotonic() < fin:
    app.processEvents()
    time.sleep(0.02)
apres = tableau(f.doc.calque_actif.image.convertToFormat(FORMAT_IMAGE)).astype(int)
verifier(np.abs(apres[10:90, 10:60, :3] - 128).max() <= 2 and
         np.abs(apres[10:90, 100:150, :3] - avant[10:90, 100:150, :3].astype(int)).max() == 0,
         "réduire le bruit (IA) rejoué dans la sélection du sujet seulement")
f.historique.undo()

# moteur pas prêt : message, rien de changé
f.moteur.etat = "arrêté"
from PySide6.QtWidgets import QMessageBox
messages = []
QMessageBox.warning = staticmethod(lambda *a, **k: messages.append(a[2]))
n0 = f.historique.count()
f.jouer_action(action)
app.processEvents()
verifier(messages and f.historique.count() == n0 and f.doc.taille() == (160, 100),
         "moteur pas prêt : message, image inchangée")
f.moteur.etat = "prêt"

# 3. traitement par lot (image aplatie)
b = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
r = actions_auto.appliquer_lot(b, action["etapes"][:2], moteur=object())
g = np.abs(r[10:90, 10:60, :3].astype(int) - b[10:90, 10:60, :3]).mean()
d = np.abs(r[10:90, 100:150, :3].astype(int) - b[10:90, 100:150, :3]).mean()
verifier(g > 5 and d < 0.5, f"lot : flou seulement dans le sujet (gauche {g:.1f}, droite {d:.1f})")
r = actions_auto.appliquer_lot(b, action["etapes"], moteur=object())
verifier(r.shape == (200, 320, 4) and r[100, 300, 3] == 0 and r[100, 20, 3] == 255,
         "lot : arrière-plan supprimé puis upscale × 2")
r = actions_auto.appliquer_lot(b, [{"genre": "selection", "quoi": "tout"}, {"genre": "calque", "quoi": "nouveau"},
                                   {"genre": "geometrie", "quoi": "h"}])
verifier(np.array_equal(r, b[:, ::-1]), "lot : étapes de calques sans effet, retournement fait")
try:
    actions_auto.appliquer_lot(b, [{"genre": "ia", "quoi": "debruiter"}], moteur=None)
    verifier(False, "lot sans moteur : erreur attendue")
except Exception as ex:
    verifier("moteur" in str(ex), "lot sans moteur : message clair")

QSettings("Pixane", "Pixane-essais").remove("actions")
print("ERREURS :", erreurs if erreurs else "aucune")
for doc in list(getattr(f, "_docs", [])):
    doc.modifie = False
if f.doc:
    f.doc.modifie = False
sys.stdout.flush()
QTimer.singleShot(200, f.close)
app.exec()
sys.exit(1 if erreurs else 0)
