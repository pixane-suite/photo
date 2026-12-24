"""Agrandir dans la vraie fenêtre, avec un faux moteur : les propositions où l'IA invente un personnage sont refaites ou
écartées ; rien n'est vérifié si la description en demande. Usage : essai_personnages_fenetre.py"""
import io
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
import numpy as np
from PIL import Image
from PySide6.QtWidgets import QApplication, QDialog

import pixane.fenetre as fe
from pixane import personnages, recettes
from pixane.document import Document, qimage_rgb
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


images, faits = {}, []


def envoyer(self, png):
    images[str(len(images))] = png
    return str(len(images) - 1)


def png_de(a):
    t = io.BytesIO()
    Image.fromarray(a).save(t, "PNG")
    return t.getvalue()


def executer(self, prompt, sorties, annuler, progres=lambda i: None, nb_morceaux=1):
    faits.append(prompt["k"])
    progres({"secondes": 1, "etape": "", "fraction": None, "restant": None})
    if prompt["k"] == "agrandir":
        t = np.asarray(Image.open(io.BytesIO(images[prompt["image"]])))
        a = np.where(t[:, :, 3:] > 127, t[:, :, :3], 90).astype(np.uint8)      # la zone à peindre n'est pas vue
        res = []
        for i in range(prompt["nb"]):
            b = a.copy()
            if prompt["nb"] > 1 and i == 1 or prompt["nb"] == 1 and executer.tetu:   # la 2e a un personnage (blanc)
                b[60:300, -80:-40] = 255
            res.append((f"Proposition {i + 1}", png_de(b)))
        return res
    g = np.asarray(Image.open(io.BytesIO(images[prompt["image"]])).convert("L"))
    return [("x", png_de((g > 230).astype(np.uint8) * 255))]


executer.tetu = False
Moteur.envoyer_image, Moteur.executer = envoyer, executer
recettes.agrandir = lambda image, nb=3, texte="", **k: ({"k": "agrandir", "image": image, "nb": nb}, {})
recettes.personnages = lambda image: ({"k": "chercher", "image": image}, {})
recettes.sam_disponible = lambda: True
fe.fond_prolonge = lambda *a, **k: None
recettes.supprimer = lambda image: ({"k": "agrandir", "image": image, "nb": 1}, {})      # LaMa, en dernier recours
app = QApplication(sys.argv)
f = Fenetre()
f.show()
vus = []


def choix_exec(self):
    vus.append(self.vignettes.count())
    return 0


fe.ChoixResultat.exec = choix_exec
rng = np.random.default_rng(1)


def lancer(texte):
    f._installer_document(Document(qimage_rgb(rng.integers(60, 120, (400, 500, 3), np.uint8))))
    f.ia_agrandir()
    f.canevas.cadre  # cadre posé par ia_agrandir
    f.barre_agrandir.agrandir["droite"].setValue(40) if hasattr(f.barre_agrandir, "agrandir") else None
    f.barre_agrandir.texte.setText(texte)
    if texte == "case":
        f.barre_agrandir.personnages.setChecked(True)
    faits.clear()
    n = len(vus)
    valeurs = f.barre_agrandir.valeurs_px
    f.barre_agrandir.valeurs_px = lambda: ((0, 0, 0, 200), (0, 0, 0, 0))
    f.barre_agrandir.b_lancer.setEnabled(True)
    f._lancer_agrandir()
    f.barre_agrandir.valeurs_px = valeurs
    fin = time.time() + 75      # le vrai traducteur peut être long à démarrer
    while len(vus) == n and time.time() < fin:
        app.processEvents()
        time.sleep(0.01)
    return vus[-1] if len(vus) > n else None


n = lancer("")
verifier(n == 3 and faits.count("agrandir") == 2, f"un personnage : proposition refaite, 3 proposées ({n}, {faits})")
executer.tetu = True
n = lancer("")
verifier(n == 2 and faits.count("agrandir") >= 3, f"il revient toujours : proposition écartée ({n}, {faits})")
executer.tetu = False
decors, vrai = [], personnages.controler
personnages.controler = lambda *a, **k: (decors.append(k.get("decor")), vrai(*a, **k))[1]
n = lancer("une mer calme, sans personnage, no people")
verifier(n == 3 and "chercher" in faits and all(decors), f"« sans personnage » : vérifié, et décor seul ({n}, {faits}, {decors})")
decors.clear()
n = lancer("")
verifier(n == 3 and decors and not any(decors), "sans description : une foule de la photo peut continuer")
executer.tetu = True
n = lancer("un homme au loin")
verifier(n == 3 and "chercher" not in faits, f"demandé dans la description : rien n'est vérifié ({n}, {faits})")
n = lancer("case")
verifier(n == 3 and "chercher" not in faits, f"case cochée à la main : rien n'est vérifié ({n}, {faits})")
b = f.barre_agrandir
f._installer_document(Document(qimage_rgb(rng.integers(60, 120, (400, 500, 3), np.uint8))))
b.ouvrir(500, 400)
verifier(not b.personnages.isChecked(), "case décochée à l'ouverture, même après une description")
b.texte.setText("un ciel")
verifier(not b.personnages.isChecked(), "description sans personnage : décochée")
b.texte.setText("une foule")
verifier(b.personnages.isChecked(), "« une foule » : cochée toute seule")
b.personnages.setChecked(False)
b.texte.setText("une foule au loin")
verifier(not b.personnages.isChecked(), "décochée à la main : le reste")
b.texte.setText("un ciel")
b.texte.setText("un homme")
verifier(b.personnages.isChecked(), "de nouveau demandé : recochée")
b.texte.clear()
verifier(not b.personnages.isChecked(), "description vidée : décochée")
b.description_auto = "Stands filled with spectators."
b.texte.setText(b.description_auto)
verifier(not b.personnages.isChecked(), "« Décrire » ne la coche pas")
if len(sys.argv) > 1:
    b.grab().save(sys.argv[1])
b.hide()
print("ERREURS :", erreurs or "aucune")
sys.stdout.flush()
for d in f.documents:
    d.modifie = False
f.close()
from fin_essai import sortir      # Qt fermé dans l'ordre, puis sortie directe
sortir(1 if erreurs else 0)
