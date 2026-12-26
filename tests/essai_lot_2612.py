"""Notes de l'assistant du 26/12/2026 (6 pochettes) : fond continué sans IA avec son dégradé, vue des raccords, version
nette posée sur une version large, polices proches d'un lettrage. Sans moteur IA ; a besoin des vraies polices (pas
d'affichage « offscreen »). Usage : essai_lot_2612.py dossier_sortie"""
import base64
import json
import os
import sys
import time
from pathlib import Path

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-lot2612"
os.environ["LOCALAPPDATA"] = str(sortie / "localappdata")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QMessageBox

from pixane import assistant, fusion_versions, raccord
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
QSettings("Pixane", "Pixane-essais-lot2612").setValue(assistant.CLE, True)
app = QApplication(sys.argv)
f = Fenetre()
f.resize(1300, 850)
f.show()
app.processEvents()
messages = []
QMessageBox.information = staticmethod(lambda *a, **k: messages.append(a[2]))
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def outil(nom, **a):
    r = f.assistant.serveur.traiter({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                     "params": {"name": nom, "arguments": a}})["result"]
    image = next((np.asarray(Image.open(__import__("io").BytesIO(base64.b64decode(c["data"]))).convert("RGB"))
                  for c in r["content"] if c["type"] == "image"), None)
    return r["content"][0]["text"], r.get("isError", False), image


def ecrire(nom, a):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(sortie / nom)
    return str(sortie / nom)


def montree():
    return tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))[:, :, :3].astype(np.float32)


hasard = np.random.default_rng(3)
flou = lambda a, s=8: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)

# ------------------------------------------------------------------ dégradé continué
H, W = 600, 1066
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
mur = np.array([150, 120, 100], np.float32) * (np.exp(-((x - W / 2) / 760) ** 2 - ((y - H / 2) / 760) ** 2) * 1.15)[..., None]
photo = mur + hasard.normal(0, 2, mur.shape)
x0, x1 = 233, 833
carre = ecrire("mur.png", photo[:, x0:x1])
outil("open_image", file=carre)
t, e, _ = outil("ai_outpaint", width=W, without_ai=True)
ok(not e and f.doc.taille() == (W, H), f"fond continué sans IA ni moteur : {t[:90]}")
a = montree()
dehors = np.ones(W, bool)
dehors[x0:x1] = False
ecart = np.abs(flou(a) - flou(mur))[:, dehors].mean()
plat = np.concatenate([np.abs(flou(mur)[:, :x0] - flou(mur)[:, x0:x0 + 1]), np.abs(flou(mur)[:, x1:] - flou(mur)[:, x1 - 1:x1])], axis=1).mean()
ok(ecart < 0.65 * plat, f"dégradé continué : écart au vrai mur {ecart:.1f} ({plat:.1f} si le ton restait celui du bord)")
change = np.abs(a[:, x0:x1] - np.asarray(Image.open(carre))).max(axis=2) > 0
ok(change.mean() < 0.001, f"la photo elle-même n'a pas changé ({change.sum()} pixels, colonnes {np.unique(np.nonzero(change)[1])[:12]})")
bande = lambda c: flou(a, 2)[:, c - 6:c + 6].mean(axis=(0, 2))
saut = max(np.abs(np.diff(bande(x0))).max(), np.abs(np.diff(bande(x1))).max())
ok(saut < 1.0, f"aucune marche au raccord ({saut:.2f})")
t, e, _ = outil("undo")
ok(not e and f.doc.taille() == (x1 - x0, H), "Ctrl+Z : photo de départ")

nuages = np.array([120, 130, 150], np.float32) + flou(hasard.normal(0, 1, (H, 600, 1)), 30)[..., None] * 900
geo = raccord.preparer(np.clip(nuages, 0, 255).astype(np.uint8), haut=0, bas=0, gauche=30, droite=30, enlever_lisere=False)[1]
p = raccord._pente(np.clip(nuages, 0, 255)[:, :90].astype(np.float32))
ok(float(np.abs(p).max()) * 180 < 0.12, f"nuages : presque aucune pente inventée ({float(np.abs(p).max()) * 180:.3f})")
cheveux = mur.copy()
cheveux[400:, x0:x0 + 120] = 25
s1 = raccord._pente(mur[:, x0:x0 + 80])
s2 = raccord._pente(cheveux[:, x0:x0 + 80])
ok(np.abs(s1 - s2).max() < 0.35 * np.abs(s1).max(), "un sujet près du bord ne fausse pas la pente")

barre = photo[:, x0:x1].copy()
barre = np.ascontiguousarray(np.clip(barre, 0, 255).astype(np.uint8))
for k in range(5):                                        # des disques coupés par le bord gauche
    cv2.circle(barre, (15, 60 + 120 * k), 45, (20, 20, 200) if k % 2 else (230, 230, 30), -1, cv2.LINE_AA)
outil("open_image", file=ecrire("barres.png", barre))
t, e, _ = outil("ai_outpaint", left=200, without_ai=True)
ok(e and "touches an edge" in t and f.doc.taille() == (600, H) and not messages, "sujet au bord : refusé, sans fenêtre bloquante")
t, e, _ = outil("ai_outpaint", right=200, without_ai=True)
ok(not e and f.doc.taille() == (800, H), "de l'autre côté : fait")
# par la barre, à la souris
outil("open_image", file=ecrire("mur2.png", photo[:, x0:x1]))
f.ia_agrandir()
app.processEvents()
b = f.barre_agrandir
ok(b.b_sans_ia.isVisible() and not b.b_sans_ia.isEnabled(), "bouton « Fond seul (sans IA) » : grisé tant que rien n'est ajouté")
b.definir_px((0, 0, 100, 100), (0, 0, 0, 0))
f.canevas.definir_cadre([0, 0, 100, 100], [0, 0, 0, 0])
app.processEvents()
ok(b.b_sans_ia.isEnabled(), "bouton actif")
f.grab().save(str(sortie / "barre.png"))
b.b_sans_ia.click()
ok(f.doc.taille() == (800, H) and not b.isVisible(), "bouton : fond continué, barre fermée")

# ------------------------------------------------------------------ vue des raccords
r = mur.copy()
r[:, 500:] += 2.0                                         # marche de 2 niveaux : invisible à l'œil
outil("open_image", file=ecrire("marche.png", r))
_t, _e, normale = outil("view_image")
t, e, vue = outil("view_image", seams=True)
marche = lambda im: abs(float(im[:, 502:508].mean()) - float(im[:, 490:496].mean()))
k = normale.shape[1] / W
autour = lambda im: abs(float(im[:, int(503 * k):int(509 * k)].mean()) - float(im[:, int(491 * k):int(497 * k)].mean()))
ok(not e and "amplified" in t and autour(vue) > 3 * autour(normale), f"marche de 2 niveaux : {autour(normale):.1f} -> {autour(vue):.1f}")
ok(120 < float(np.median(vue)) < 136, "le reste est gris")
_t, e, zone = outil("view_image", seams=True, x=400, y=100, width=200, height=150)
ok(not e and zone.shape[:2] == (150, 200), "aussi sur une zone à 100 %")

# ------------------------------------------------------------------ version nette sur version large
base = np.full((900, 1600, 3), (90, 110, 130), np.uint8)
for _ in range(260):
    c = tuple(int(v) for v in hasard.integers(0, 255, 3))
    p1 = tuple(int(v) for v in hasard.integers(0, (1600, 900)))
    cv2.circle(base, p1, int(hasard.integers(8, 60)), c, -1, cv2.LINE_AA) if hasard.random() < 0.5 else \
        cv2.rectangle(base, p1, tuple(int(p + q) for p, q in zip(p1, hasard.integers(10, 120, 2))), c, -1)
base = np.clip(base + hasard.normal(0, 14, base.shape), 0, 255).astype(np.uint8)
molle = cv2.GaussianBlur(cv2.resize(cv2.resize(base, (400, 225), interpolation=cv2.INTER_AREA), (1600, 900), interpolation=cv2.INTER_CUBIC), (0, 0), 2)
nette = cv2.resize(base[60:840, 420:1200], (1000, 1000), interpolation=cv2.INTER_CUBIC)
nette = np.clip(nette.astype(np.float32) * (1.08, 0.97, 0.9) + 6, 0, 255)       # autre développement de la photo
fn = ecrire("nette.png", nette)
outil("open_image", file=ecrire("molle.png", molle))
t, e, _ = outil("add_sharp_version", file=fn)
ok(not e and len(f.doc.calques) == 2, f"version nette posée : {t[:150]}")
a = montree()
centre = (slice(200, 700), slice(560, 1060))
avant, apres = np.abs(molle[centre].astype(float) - base[centre]).mean(), np.abs(a[centre] - base[centre]).mean()
ok(apres < 0.75 * avant, f"centre plus proche de la vraie photo : écart {avant:.1f} -> {apres:.1f}")
ok(np.abs(a[:, :400] - molle[:, :400]).max() <= 1 and np.abs(a[:, 1230:] - molle[:, 1230:]).max() <= 1, "les côtés n'ont pas changé")
teinte = np.abs(flou(a, 40)[centre] - flou(molle, 40)[centre]).mean()
ok(teinte < 4, f"couleurs accordées à la version large ({teinte:.1f} / 255)")
n = len(f.doc.calques)
t, e, _ = outil("add_sharp_version", file=carre)
ok(e and "same photo" in t and len(f.doc.calques) == n, "autre photo : refusée")
t, e, _ = outil("undo")
ok(len(f.doc.calques) == 1, "Ctrl+Z")
M = fusion_versions.recaler(molle, nette.astype(np.uint8))
coin = M @ [500, 500, 1]
ok(np.hypot(coin[0] - (420 + 390), coin[1] - (60 + 390)) < 1.0, f"placée à moins d'un pixel ({np.hypot(coin[0] - 810, coin[1] - 450):.2f})")

# ------------------------------------------------------------------ polices proches
im = Image.new("RGB", (900, 260), (30, 30, 60))
ImageDraw.Draw(im).text((60, 60), "HELENA", font=ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 130), fill=(240, 240, 240))
outil("open_image", file=ecrire("titre.png", np.asarray(im)))
t, e, _ = outil("find_fonts", text="HELENA")
ok(e and "Select the letters" in t, "sans sélection : expliqué")
outil("select", kind="color", color="#F0F0F0", grow=0)
debut = time.time()
t, e, _ = outil("find_fonts", text="HELENA", count=5)
noms = [] if e else [p["font"] for p in json.loads(t[:t.rindex("}") + 1])["fonts"]]
ok(not e and len(noms) == 5 and "Georgia" in noms[:3], f"polices proches en {time.time() - debut:.0f} s : {noms or t}")
outil("select", kind="rectangle", x=50, y=50, width=400, height=150)
t, e, _ = outil("find_fonts", text="HELENA")
ok(e and "full block" in t, "bloc plein refusé")

print(f"\n{len(erreurs)} erreur(s)", flush=True)
from fin_essai import sortir
sortir(1 if erreurs else 0)
