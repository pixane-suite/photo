"""Fichier réécrit par un autre programme, « modifié » après Annuler, gros tracés SVG, arrêt d'un calcul par l'assistant
(notes de l'assistant de Photo, 22 et 23/12/2026). Sans moteur IA. Usage : essai_fichier_change.py dossier_sortie"""
import json
import os
import random
import sys
import threading
import time
from pathlib import Path

sortie = Path(sys.argv[1]).resolve()
sortie.mkdir(parents=True, exist_ok=True)
REGLAGES = "Pixane-essais-fichier-change"
os.environ["PIXANE_REGLAGES"] = REGLAGES
os.environ["LOCALAPPDATA"] = str(sortie / "localappdata")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PySide6.QtCore import QSettings, QTimer
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication, QMessageBox

from pixane import assistant
from pixane.dialogues import Attente
from pixane.document import Document
from pixane.fenetre import Fenetre
from pixane.moteur import Annule, Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
QSettings("Pixane", REGLAGES).setValue(assistant.CLE, True)
app = QApplication(sys.argv)
f = Fenetre()
f._minuteur_fichiers.stop()                       # appelé à la main
f.resize(1200, 800)
f.show()
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def outil(nom, **a):
    r = f.assistant.serveur.traiter({"id": 1, "method": "tools/call", "params": {"name": nom, "arguments": a}})["result"]
    return r["content"][0]["text"], r["isError"]


def etat():
    return json.loads(outil("read_state")[0])


def couleur():
    return QColor(f.doc.image.pixel(5, 5)).name()


def projet(chemin, teinte):
    img = QImage(300, 200, QImage.Format_ARGB32)
    img.fill(QColor(teinte))
    Document(img).enregistrer(chemin)
    os.utime(chemin, (projet.date, projet.date))
    projet.date += 5


fin = time.time() + 20
while f._taches and time.time() < fin:            # travaux du démarrage (la question attend leur fin)
    app.processEvents()
    time.sleep(0.02)
print("travaux restants :", [getattr(x.fonction, "__qualname__", "?") for x in f._taches])
projet.date = time.time() - 5000
a, b = sortie / "a.piximg", sortie / "b.piximg"
projet(a, "#ff0000")
projet(b, "#00ff00")

# ---- modifié / annuler
t, e = outil("open_image", file=str(a))
t, e = outil("open_image", file=str(a))
ok(not e and "already open" in t, f"open_image d'une image déjà montrée : {t}")
outil("add_text", text="essai", x=50, y=50)
ok(etat()["image"]["modified"], "texte ajouté : modifié")
outil("undo")
s = etat()
ok(not s["image"]["modified"] and s["undo"]["can_redo"], "annulé jusqu'à l'état du fichier : plus « modifié »")
outil("redo")
ok(etat()["image"]["modified"], "rétabli : modifié")
t, e = outil("save_project")
ok(not e and not etat()["image"]["modified"], "enregistré : pas modifié")
outil("undo")
ok(etat()["image"]["modified"], "annulé après l'enregistrement : modifié")
outil("redo")
ok(not etat()["image"]["modified"], "rétabli jusqu'à l'enregistrement : plus « modifié »")
f.doc.changer_mode("gris")
outil("undo")
outil("redo")
ok(etat()["image"]["modified"], "mode changé hors d'Annuler : reste modifié")
t, e = outil("close_image", discard=True)
outil("new_image", width=50, height=50)
f.doc.modifie = True                              # comme Fichier > Nouveau
outil("add_text", text="x", x=5, y=5)
outil("undo")
ok(f.doc.modifie, "image nouvelle jamais enregistrée : reste modifiée")
outil("close_image", discard=True)

# ---- fichier réécrit ailleurs
outil("open_image", file=str(a))
outil("open_image", file=str(b))
outil("open_image", file=str(a))
projet(a, "#0000ff")
s = etat()
ok(s["open_images_files"][0].get("changed_on_disk") and "changed_on_disk" not in s["open_images_files"][1],
   "read_state : changed_on_disk pour la bonne image")
t, e = outil("save_project")
ok(e and "reload_image" in t and Document.ouvrir(a).image.pixelColor(5, 5).name() == "#0000ff",
   "save_project : refusé, le nouveau fichier est intact")
textes = []
vraie_question = QMessageBox.question
QMessageBox.question = staticmethod(lambda _p, _t, texte, *r: (textes.append((texte, r)), QMessageBox.Cancel)[1])
f.enregistrer()
ok(textes and "autre programme" in textes[-1][0], "Ctrl+S : la question prévient")
outil("add_text", text="essai", x=50, y=50)
ok(f.doc.modifie, "changement pas enregistré")
f.assistant._dernier_outil = float("-inf")        # l'assistant ne travaille plus : la question est permise
f._fichiers_changes()
ok(len(textes) == 1, "pas de question au premier tour (fichier peut-être en cours d'écriture)")
f._fichiers_changes()
ok(len(textes) == 2 and textes[-1][1][-1] == QMessageBox.No, "document modifié : « Non » par défaut")
t, e = outil("reload_image")
ok(e and "unsaved" in t, "reload_image : refusé avec des changements")
t, e = outil("reload_image", discard=True)
ok(not e and couleur() == "#0000ff" and [d.chemin.name for d in f.documents] == ["a.piximg", "b.piximg"]
   and [f.barre_onglets.tabText(k) for k in range(2)] == ["a.piximg", "b.piximg"], f"reload_image : {t}")
ok("changed_on_disk" not in json.dumps(etat()), "après : plus « changé »")
t, e = outil("save_project")
ok(not e, "puis save_project marche")
os.utime(a, (projet.date, projet.date))
a.write_bytes(b"abime")
t, e = outil("reload_image")
ok(e and len(f.documents) == 2 and couleur() == "#0000ff", "fichier illisible : l'image ouverte est gardée")
# vraie question à l'écran pendant que l'assistant recharge
QMessageBox.question = vraie_question
projet(a, "#ffff00")
f.assistant._dernier_outil = float("-inf")
f._fichiers_changes()
QTimer.singleShot(500, lambda: textes.append(outil("reload_image")))
f._fichiers_changes()
ok(textes[-1][1] is False and couleur() == "#ffff00" and QApplication.activeModalWidget() is None,
   "question ouverte : reload_image la ferme et recharge " + str(textes[-1]))
t, e = outil("close_image", name="a.piximg")
ok("Image shown now: b.piximg" in t, t)

# ---- fichier tenu un instant par un autre programme
outil("add_text", text="essai", x=50, y=50)
tenu = open(b, "rb")
threading.Timer(0.8, tenu.close).start()
t, e = outil("save_project")
ok(not e and not list(sortie.glob("*.tmp")), "fichier tenu 0,8 s : enregistré quand même")

# ---- gros tracé SVG
random.seed(1)
d = "".join(f"M{random.random() * 1900:.1f} {random.random() * 1000:.1f}l5 0c1 1 2 2 0 5l-5 0z" for _ in range(10000))
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">{}</svg>'
(sortie / "gros.svg").write_text(svg.format(f'<path d="{d}"/>'))
(sortie / "vide.svg").write_text(svg.format(""))
outil("new_image", width=960, height=540)
t, e = outil("import_layer", file=str(sortie / "gros.svg"), fit="contain")
c = f.doc.calque_actif.image.convertToFormat(QImage.Format_ARGB32)
n = int((np.frombuffer(c.constBits(), np.uint8)[3::4] > 0).sum())
ok(not e and n > 50000, f"SVG de 10 000 morceaux en un seul tracé : {n} pixels dessinés")
k = len(f.doc.calques)
t, e = outil("import_layer", file=str(sortie / "vide.svg"))
ok(e and "draws nothing" in t and len(f.doc.calques) == k, "SVG vide : erreur claire, pas de calque")

# ---- arrêter un calcul en cours
f.moteur.etat = "prêt"
f.moteur.envoyer_image = lambda donnees: "essai.png"
vu = {}


def executer(prompt, sorties, annuler, progres, morceaux=1):
    vu["parti"] = True
    if annuler.wait(20):
        raise Annule()
    vu["fini"] = True
    yield from ()


f.moteur.executer = executer
f.ia_nettete = lambda: f._lancer("Essai", False, lambda nom: ({}, ["x"]))
t, e = outil("cancel_proposals")
ok("no computation" in t, "rien en cours : dit clairement")


def pendant():
    vu["etat"] = etat().get("busy")
    vu["reponse"] = outil("cancel_proposals")


QTimer.singleShot(1500, pendant)
debut = time.monotonic()
t, e = outil("ai_sharpen")
ok(vu.get("parti") and (vu.get("etat") or {}).get("tool") == "ai_sharpen", f"read_state pendant un calcul : {vu.get('etat')}")
ok("stopped" in vu["reponse"][0] and "fini" not in vu and time.monotonic() - debut < 10 and "no proposal" in t
   and not f._taches and not any(isinstance(w, Attente) and w.isVisible() for w in app.topLevelWidgets()),
   f"cancel_proposals arrête le calcul ({time.monotonic() - debut:.1f} s)")

for x in f.documents:
    x.modifie = False
f.assistant.arreter()
f.close()
QSettings("Pixane", REGLAGES).clear()
print("ERREURS :", ", ".join(erreurs) if erreurs else "aucune", flush=True)
sys.exit(1 if erreurs else 0)
