"""Copier la vraie matière d'un logo (26/12/2026) : calcul, menu Calque, assistant IA. Sans moteur IA.
Usage : essai_matiere_logo.py dossier_sortie"""
import json
import os
import sys
import time
from pathlib import Path

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-matiere"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QSettings
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication, QMessageBox

from pixane import assistant, matiere_logo
from pixane.document import FORMAT_IMAGE, FORMAT_SELECTION, _masque_vers_selection, masque, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
QSettings("Pixane", "Pixane-essais-matiere").setValue(assistant.CLE, True)
app = QApplication(sys.argv)
messages = []
QMessageBox.information = staticmethod(lambda *a, **k: messages.append(a[2]))
QMessageBox.warning = staticmethod(lambda *a, **k: messages.append(a[2]))
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def mot(texte, police, taille):
    p = ImageFont.truetype("C:/Windows/Fonts/" + police, taille)
    b = p.getbbox(texte)
    im = Image.new("L", (b[2] - b[0] + 60, b[3] - b[1] + 60))
    ImageDraw.Draw(im).text((30 - b[0], 30 - b[1]), texte, font=p, fill=255)
    return np.float32(im) / 255


def chrome(m):
    """Faux logo : ligne sombre à mi-hauteur, biseau clair en haut à gauche et sombre en bas à droite."""
    h, w = m.shape
    ys = np.nonzero(m.max(1) > 0.5)[0]
    c = np.interp((np.arange(h) - ys[0]) / (ys[-1] - ys[0]), [0, 0.45, 0.5, 0.55, 1], [235, 150, 40, 110, 250])
    d = np.minimum(matiere_logo._distance(m), 8)
    g = cv2.GaussianBlur(d, (0, 0), 1.2)
    b = np.where(d < 8, (cv2.Sobel(g, cv2.CV_32F, 1, 0, scale=1 / 8) + cv2.Sobel(g, cv2.CV_32F, 0, 1, scale=1 / 8)) * 70, 0)
    return np.clip(np.dstack([c[:, None] * k + b for k in (0.80, 0.95, 1.05)]), 0, 255).astype(np.uint8)


logo = mot("KYGO", "impact.ttf", 190)
source = chrome(logo)
lettres = mot("MAX", "ariblk.ttf", 160)
ideal = chrome(lettres).astype(np.float32)
t = time.time()
r = matiere_logo.copier(source, logo, lettres)
duree = time.time() - t
Image.fromarray(np.vstack([(r * lettres[..., None]).astype(np.uint8), (ideal * lettres[..., None]).astype(np.uint8)])).save(sortie / "max.png")
dans = lettres > 0.9
ecart = np.abs(r.astype(np.float32) - ideal)[dans].mean()
uni = np.abs(source[logo > 0.9].mean(0) - ideal[dans]).mean()
ok(ecart < 0.5 * uni, f"matière proche de l'idéal : écart {ecart:.1f}, une couleur unie donnerait {uni:.1f} ({duree:.1f} s)")
ys = np.nonzero(lettres.max(1) > 0.5)[0]
ligne = [r[y][dans[y]].mean() if dans[y].any() else 255 for y in range(ys[0] + 12, ys[-1] - 12)]
ok(abs((np.argmin(ligne) + 12) / (ys[-1] - ys[0]) - 0.5) < 0.05, "la ligne sombre du chrome reste à mi-hauteur")
palette = {tuple(p) for p in (source[logo > 0.5] // 24).reshape(-1, 3)}
pris = (r[dans] // 24).reshape(-1, 3)
part = np.mean([tuple(p) in palette for p in pris[::7]])
ok(part > 0.97, f"les couleurs viennent du logo ({100 * part:.0f} %)")
ok(np.array_equal(r, matiere_logo.copier(source, logo, lettres)), "même résultat à chaque fois")
for petit, nom in ((np.zeros((50, 50), np.float32), "rien"), (mot("i", "arial.ttf", 6), "minuscule")):
    try:
        matiere_logo.copier(source, petit, lettres)
        ok(False, f"logo {nom} refusé")
    except ValueError:
        ok(True, f"logo {nom} refusé")

# --- menu Calque, dans deux images
f = Fenetre()
f.resize(1200, 800)
f.show()
H, W = logo.shape
photo = np.full((H + 200, W + 200, 3), (70, 90, 60), np.uint8)
photo[100:100 + H, 100:100 + W] = (source * logo[..., None] + photo[100:100 + H, 100:100 + W] * (1 - logo[..., None])).astype(np.uint8)
Image.fromarray(photo).save(sortie / "logo.png")
Image.fromarray(np.full((lettres.shape[0] + 100, lettres.shape[1] + 100, 3), (20, 30, 60), np.uint8)).save(sortie / "fond.png")


def attendre(cond, limite=90):
    t0 = time.time()
    while not cond() and time.time() - t0 < limite:
        app.processEvents()
        time.sleep(0.01)
    return cond()


def outil(nom, **a):
    x = f.assistant.serveur.traiter({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nom, "arguments": a}})["result"]
    return x["content"][0]["text"], x.get("isError", False)


from pixane import matiere_logo_menu as menu
from pixane.fond_auto import modele_texte_present as menu_modele

f.charger(str(sortie / "logo.png"))
menu.coller(f)
ok(len(messages) == 1, "coller sans rien avoir copié : c'est expliqué")
menu.copier(f)
ok(len(messages) == 2 and getattr(f, "_matiere_copiee", None) is None, "copier sans sélection sur une photo : c'est expliqué")
sel = np.zeros(photo.shape[:2], np.uint8)
sel[100:100 + H, 100:100 + W] = (logo * 255).astype(np.uint8)
vraie = sel > 127


def choisir(m):
    f.doc.selection = _masque_vers_selection(m).convertToFormat(FORMAT_SELECTION)


def commun(m):
    m = m > 0.5
    return (m & vraie).sum() / (m | vraie).sum()


cadre = np.zeros_like(sel)
cadre[90:110 + H, 90:110 + W] = 255
choisir(cadre)
menu.copier(f)
if menu_modele():
    ok(commun(f._matiere_copiee.logo) > 0.9, f"cadre autour du mot : le logo seul est pris ({100 * commun(f._matiere_copiee.logo):.0f} % en commun)")
    ok(commun(masque(f.doc.selection) / 255) > 0.9, "la sélection montre ce qui a été pris")
    f.historique.undo()
    ok(commun(masque(f.doc.selection) / 255) < 0.7, "Ctrl+Z rend le cadre")
choisir(sel)
menu.copier(f)
mc = f._matiere_copiee
Image.fromarray(np.vstack([mc.rgb, np.repeat((mc.logo[..., None] * 255).astype(np.uint8), 3, 2)])).save(sortie / "prise.png")
ok(f._matiere_copiee is not None, "matière copiée depuis la sélection du logo")
f.charger(str(sortie / "fond.png"))
menu.coller(f)
ok(len(messages) == 3, "coller sur une photo pleine : c'est expliqué")
hl, wl = lettres.shape
a = np.zeros((hl + 100, wl + 100, 4), np.uint8)
a[50:50 + hl, 50:50 + wl] = np.dstack([np.full((hl, wl, 3), 255, np.uint8), (lettres * 255).astype(np.uint8)])
img = QImage(a.data, a.shape[1], a.shape[0], a.shape[1] * 4, QImage.Format_RGBA8888).copy()
f._commande_calques(f.doc.etat_nouveau_calque(img, "MAX"), "essai")
n = len(f.doc.calques)
menu.coller(f)
ok(attendre(lambda: len(f.doc.calques) == n + 1), "matière collée dans l'autre image")
ok(not f.doc.calques[1].visible and f.doc.actif == 2, "le calque d'origine est gardé, caché")
vue = tableau(f.doc.image_affichee().convertToFormat(FORMAT_IMAGE))[50:50 + hl, 50:50 + wl, :3].astype(np.float32)
Image.fromarray(vue.astype(np.uint8)).save(sortie / "vue.png")
print("       écarts", [round(float(np.abs(vue - x)[dans].mean()), 1) for x in (ideal, ideal[..., ::-1])], uni)
ok(min(np.abs(vue - x)[dans].mean() for x in (ideal, ideal[..., ::-1])) < 0.5 * uni, "elle se voit sur l'image")
f.historique.undo()
ok(len(f.doc.calques) == n and f.doc.calques[1].visible, "Ctrl+Z revient en arrière")

# --- assistant IA
t, e = outil("copy_material", action="paste", index=1)
ok(not e and len(f.doc.calques) == n + 1, "assistant : copy_material paste")
t, e = outil("copy_material", action="autre")
ok(e, "assistant : action inconnue refusée")
f.historique.undo()
outil("choose_layer", index=1)
t, e = outil("copy_material", action="copy")
ok(not e, "assistant : copy depuis un calque détouré")
QSettings("Pixane", "Pixane-essais-matiere").clear()
print(f"\n{len(erreurs)} erreur(s)", flush=True)
from fin_essai import sortir
sortir(1 if erreurs else 0)
