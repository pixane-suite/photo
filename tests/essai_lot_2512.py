"""Lot du 26/12/2026 (retours sur 18 pochettes) : reprises d'Agrandir limitées dans le temps et « Voir les propositions
maintenant » ; petits visages protégés dans l'Upscale ; sélection par la forme (texte, couleur, masque) pour l'assistant.
Faux moteur. Usage : essai_lot_2512.py"""
import io
import os
import sys
import tempfile
import threading
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-2512"
import cv2
import numpy as np
from PIL import Image
from PySide6.QtWidgets import QApplication

import pixane.fenetre as fe
from pixane import actions_auto, garde_fou, limite, personnages, recettes
from pixane.dialogues import Attente
from pixane.document import Document, FORMAT_IMAGE, masque, qimage_rgb, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Annule, Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def png_de(a):
    t = io.BytesIO()
    Image.fromarray(a).save(t, "PNG")
    return t.getvalue()


# ------------------------------------------------------------------ la limite seule
ev = threading.Event()
li = limite.Limite(ev, dessin=60)
ok(li.depassee(), "premier tour : aucune reprise")
li.reprises()
ok(not li.depassee() and li.duree_max() == limite.SANS_BONNE, "sans bonne proposition : durée longue")
li.bonnes = 1
ok(li.duree_max() == limite.AVEC_BONNE, "avec une bonne : durée courte")
li._debut -= limite.AVEC_BONNE + 1
ok(li.depassee(), "durée passée")
ok(limite.Limite(ev, dessin=400).duree_max() == 2000, "PC lent : durée allongée")
li.passer.set()
ok(li.is_set() and not ev.is_set(), "« passer » arrête le calcul en cours sans tout annuler")

# ------------------------------------------------------------------ dans la fenêtre
images, faits = {}, []
regle = {"mauvaises": (0,), "tetu": True, "lent": 0.0, "bloque": False}


def envoyer(self, png):
    images[str(len(images))] = png
    return str(len(images) - 1)


def executer(self, prompt, sorties, annuler, progres=lambda i: None, nb_morceaux=1):
    k = prompt["k"]
    faits.append(k if k != "agrandir" else f"agrandir{prompt['nb']}")
    progres({"secondes": 1, "etape": "", "fraction": None, "restant": None})
    if annuler.is_set():
        raise Annule()
    if k == "agrandir":
        if prompt["nb"] == 1:
            fin = time.time() + (60 if regle["bloque"] else regle["lent"])
            while time.time() < fin:                       # un dessin long, que l'on peut arrêter
                if annuler.is_set():
                    raise Annule()
                time.sleep(0.01)
        t = np.asarray(Image.open(io.BytesIO(images[prompt["image"]])))
        a = np.where(t[:, :, 3:] > 127, t[:, :, :3], 90).astype(np.uint8)
        res = []
        for i in range(prompt["nb"]):
            b = a.copy()
            if (prompt["nb"] > 1 and i in regle["mauvaises"]) or (prompt["nb"] == 1 and regle["tetu"]):
                b[60:300, -80:-40] = 255
            res.append((f"Proposition {i + 1}", png_de(b)))
        return res
    im = Image.open(io.BytesIO(images[prompt["image"]]))
    if k == "upscale":
        g = np.array(im.convert("RGB").resize((im.width * 2, im.height * 2), Image.BICUBIC))
        g[..., 0] = np.clip(g[..., 0].astype(int) + 60, 0, 255)                # « lèvres rougies » partout
        return [("x", png_de(g))]
    if k == "visages":
        if regle.get("sam_en_panne"):
            raise OSError("panne")
        res = []
        for x, y, r in regle["visages"]:
            m = np.zeros((im.height, im.width), np.uint8)
            cv2.circle(m, (x, y), r, 255, -1)
            res.append(("Visage", png_de(m)))
        return res
    return [("x", png_de((np.asarray(im.convert("L")) > 230).astype(np.uint8) * 255))]


Moteur.envoyer_image, Moteur.executer = envoyer, executer
recettes.agrandir = lambda image, nb=3, texte="", **k: ({"k": "agrandir", "image": image, "nb": nb}, {})
vraie_recette_visages, vrais_personnages = recettes.visages, recettes.personnages
recettes.personnages = lambda image: ({"k": "chercher", "image": image}, {})
recettes.visages = lambda image: ({"k": "visages", "image": image}, {})
recettes.upscale_rapide = lambda image, facteur=2: ({"k": "upscale", "image": image}, {})
recettes.sam_disponible = lambda: True
recettes.supprimer = lambda image: ({"k": "agrandir", "image": image, "nb": 1}, {})
fe.fond_prolonge = lambda *a, **k: None
app = QApplication(sys.argv)
f = Fenetre()
f.show()
noms = []
fe.ChoixResultat.exec = lambda self: (noms.append([self.vignettes.item(i).text() for i in range(self.vignettes.count())]), 0)[1]
rng = np.random.default_rng(1)


def lancer(pendant=lambda: None):
    f._installer_document(Document(qimage_rgb(rng.integers(60, 120, (400, 500, 3), np.uint8))))
    f.ia_agrandir()
    faits.clear()
    n = len(noms)
    valeurs = f.barre_agrandir.valeurs_px
    f.barre_agrandir.valeurs_px = lambda: ((0, 0, 0, 200), (0, 0, 0, 0))
    f.barre_agrandir.b_lancer.setEnabled(True)
    f._lancer_agrandir()
    f.barre_agrandir.valeurs_px = valeurs
    debut = time.time()
    while len(noms) == n and time.time() - debut < 40:
        app.processEvents()
        pendant()
        time.sleep(0.01)
    return (noms[-1] if len(noms) > n else None), time.time() - debut


r, _d = lancer()
i = next(k for k, x in enumerate(faits) if x == "agrandir1")
ok(faits[:i].count("chercher") >= 3, f"les 3 sont vérifiées avant la première reprise ({faits})")
ok(r is not None and len(r) == 2, f"la mauvaise, têtue, est écartée ({r})")
limite.AVEC_BONNE, limite.DESSINS_AVEC, regle["lent"] = 0.3, 0, 0.6
r, _d = lancer()
ok(r is not None and len(r) == 2 and faits.count("agrandir1") <= 2, f"durée passée : une reprise, plus d'autre ({r}, {faits})")
limite.AVEC_BONNE, limite.DESSINS_AVEC, regle["lent"] = 180, 2, 0.0
regle["tetu"] = False
r, _d = lancer()
ok(r is not None and len(r) == 3 and "1" in r[-1], f"reprise réussie : ajoutée après les bonnes ({r})")


def fenetre_attente():
    return next((w for w in app.topLevelWidgets() if isinstance(w, Attente) and w.isVisible()), None)


vu = {}


def cliquer():
    a = fenetre_attente()
    if a is not None and "agrandir1" in faits and not a.b_passer.isHidden() and "clic" not in vu:
        vu["clic"] = time.time()
        if len(sys.argv) > 1:
            a.grab().save(sys.argv[1])
        a.b_passer.click()


regle["bloque"] = True
r, d = lancer(cliquer)
ok("clic" in vu and r is not None and len(r) == 2 and d < 20, f"« Voir ce qui est prêt » : les 2 bonnes, tout de suite ({r}, {d:.1f} s)")
regle["mauvaises"] = (0, 1, 2)
vu.clear()
r, d = lancer(cliquer)
ok(r is not None and len(r) == 3 and all("imparfaite" in x for x in r), f"rien de bon encore : les 3, signalées ({r})")
vu.clear()


def annuler_tout():
    a = fenetre_attente()
    if a is not None and "agrandir1" in faits and "clic" not in vu:
        vu["clic"] = time.time()
        a._annuler()
    if "clic" in vu and time.time() - vu["clic"] > 1.5 and not f._taches:
        noms.append("annulé")


r, d = lancer(annuler_tout)
ok(r == "annulé" and fenetre_attente() is None, f"Annuler : tout est abandonné, rien n'est proposé ({r})")
regle.update(bloque=False, mauvaises=(0,), tetu=False)

# ------------------------------------------------------------------ petits visages
o = np.full((400, 600, 3), (120, 100, 90), np.uint8)
cv2.circle(o, (100, 100), 35, (200, 160, 140), -1)
cv2.circle(o, (420, 200), 150, (200, 160, 140), -1)
petit, grand = np.zeros((400, 600), bool), np.zeros((400, 600), bool)
cv2_m = np.zeros((400, 600), np.uint8)
petit = cv2.circle(cv2_m.copy(), (100, 100), 35, 1, -1) > 0
ia = np.array(Image.fromarray(o).resize((1200, 800), Image.LANCZOS))
ia[190:200, 180:220] = (230, 40, 40)                         # bouche rougie dans le petit visage
q = garde_fou.proteger_visages_rgb(o, ia, [petit])
ref = np.array(Image.fromarray(o).resize((1200, 800), Image.LANCZOS)).astype(int)
ok(np.abs(q[190:200, 180:220].astype(int) - ref[190:200, 180:220]).max() <= 25, "bouche changée par l'IA : celle de la photo revient")
ok((q[:, 500:] == ia[:, 500:]).all(), "ailleurs : rien ne change")
ok(garde_fou.proteger_visages_rgb(o, ia, []) is ia, "pas de visage : même image")
regle["visages"] = [(100, 100, 35), (420, 200, 150)]
v = garde_fou.trouver_visages(f.moteur, o)
ok(len(v) == 1 and v[0][100, 100], f"le grand visage n'est pas protégé ({len(v)})")
grande = np.zeros((1200, 3072, 3), np.uint8)
regle["visages"] = [(200, 200, 30)]
v = garde_fou.trouver_visages(f.moteur, grande)
ok(len(v) == 1 and v[0].shape == (1200, 3072) and v[0][400, 400], "grande photo : cherché en réduction, masque à la vraie taille")
regle["sam_en_panne"] = True
ok(garde_fou.trouver_visages(f.moteur, o) == [], "moteur en panne : l'Upscale continue sans protection")
regle["sam_en_panne"] = False
recettes.personnages = vrais_personnages
p, s = vraie_recette_visages("x.png")
liens = [e[0] for n in p.values() for e in n["inputs"].values() if isinstance(e, list)]
ok(all(x in p for x in liens) and all(x in p for x in s), "recette : tous les liens existent")
regle["visages"] = [(100, 100, 35)]
a = np.dstack([o, np.full(o.shape[:2], 255, np.uint8)])
etape = {"genre": "ia", "quoi": "upscale", "facteur": 2}
faits.clear()
avec = actions_auto.appliquer_lot(a, [etape], f.moteur)
n_avec = faits.count("visages")
sans = actions_auto.appliquer_lot(a, [dict(etape, visages=False)], f.moteur)
ok(n_avec == 1 and faits.count("visages") == 1 and avec.shape == sans.shape == (800, 1200, 4), "lot : cherché sauf si décoché")
f._installer_document(Document(qimage_rgb(o)))
prep = actions_auto.preparer_ia(f.doc, etape)
brut = actions_auto.calculer_ia(f.moteur, etape, prep, threading.Event())
ok(len(prep.get("visages") or []) == 1 and actions_auto.poser_ia(f.doc, etape, prep, brut) is not None, "Action et assistant : protégé aussi")
c, pr = f._visages_proteges(o, {"visages": False})
ok(c is None and pr("r") == "r", "case décochée : rien")

# ------------------------------------------------------------------ sélection par la forme
t = np.full((400, 600, 3), (70, 40, 60), np.uint8)
cv2.putText(t, "GAGA", (60, 220), cv2.FONT_HERSHEY_DUPLEX, 4, (255, 255, 255), 12, cv2.LINE_AA)
cv2.rectangle(t, (560, 360), (590, 390), (255, 255, 255), -1)
blanc = (t > 200).all(axis=2)
f._installer_document(Document(qimage_rgb(t)))
A = f.assistant


def sel(**a):
    try:
        return A._select(a).texte, masque(f.doc.selection) > 127
    except Exception as e:
        return f"refus : {e}", None


d, m = sel(kind="color", color="#FFFFFF", x=0, y=0, width=500, height=400)
ok(m is not None and m[blanc & (np.arange(600) < 500)].all() and not m[350:].any() and m.mean() < 0.3, f"couleur dans un cadre : {d}")
d0, m0 = sel(kind="color", color="#FFFFFF", grow=0)
ok(m0 is not None and m0[375, 575] and m0.sum() < m.sum() + 1200, f"couleur partout, exacte : {d0}")
with tempfile.TemporaryDirectory() as dos:
    ch = str(Path(dos) / "m.png")
    Image.fromarray(np.where(blanc, 255, 0).astype(np.uint8)).resize((1200, 800)).save(ch)
    d, m = sel(kind="mask", file=ch, grow=0)
    ok(m is not None and (m == blanc).mean() > 0.99, f"masque PNG deux fois plus grand : {d}")
    al = np.dstack([np.full((400, 600, 3), 255, np.uint8), np.where(blanc, 255, 0).astype(np.uint8)])
    Image.fromarray(al, "RGBA").save(ch)
    d, m = sel(kind="mask", file=ch, grow=0)
    ok(m is not None and (m == blanc).mean() > 0.99, "masque blanc sur fond transparent")
    Image.new("L", (300, 300), 255).save(ch)
    ok("proportions" in sel(kind="mask", file=ch)[0], "masque d'autres proportions : refusé")
ok("existing" in sel(kind="mask", file="rien.png")[0], "masque absent : refusé")
ok("RRGGBB" in sel(kind="color", color="zz")[0], "couleur illisible : refusée")
from pixane import fond_auto
if fond_auto.modele_texte_present():
    d, m = sel(kind="text")
    lettres = blanc & (np.arange(600) < 500)
    ok(m is not None and m[lettres].mean() > 0.97 and m.mean() < 0.35 and not m[375, 575], f"texte : les lettres seulement : {d}")
    ok("No text" in sel(kind="text", x=0, y=300, width=200, height=90)[0], "pas de texte dans le cadre : dit")
else:
    print("(repérage du texte absent : non essayé)")
d, m = sel(kind="rectangle", x=10, y=10, width=50, height=40)
ok(m is not None and m.sum() == 2000 and "rectangle 10,10 50 x 40 (replace)" in d, f"rectangle comme avant : {d}")

print("ERREURS :", erreurs or "aucune")
for d in f.documents:
    d.modifie = False
f.close()
from fin_essai import sortir      # Qt fermé dans l'ordre, puis sortie directe
sortir(1 if erreurs else 0)
