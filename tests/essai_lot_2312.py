"""Lot du 23/12/2026 : aperçu en petit, marques pour l'assistant, lettrage récupéré, part de l'original (Upscale), grain
sans motif, bord de bombe. Sans moteur. Usage : essai_lot_2312.py [dossier d'images]"""
import json
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essai-lot2312"
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp(prefix="pixane-essai-")
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QInputDialog

from pixane import calque_forme, effets, garde_fou, lettrage, raccord
from pixane.document import Calque, Document, qimage_rgb, qimage_rgba, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur
from pixane.outils_plus import MARQUE

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
Fenetre._peut_fermer_tout = lambda self: True
SORTIE = Path(sys.argv[1]) if len(sys.argv) > 1 else None
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


# ---- image d'essai : titre rouge sur un dégradé, tracé exact connu
W, H, K = 900, 600, 4
m = Image.new("L", (W * K, H * K))
ImageDraw.Draw(m).text((150 * K, 200 * K), "Paradis", font=ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 130 * K),
                       fill=255)
exact = np.asarray(m.resize((W, H), Image.BOX)).astype(np.float32) / 255
x = np.linspace(0, 1, W)[None, :, None]
fond = np.array([230, 220, 200]) * (1 - x) + np.array([110, 140, 170]) * x
rgb = (fond * (1 - exact[..., None]) + np.array([180, 20, 30]) * exact[..., None]).astype(np.uint8)
rgb = np.broadcast_to(rgb, (H, W, 3)).copy()

app = QApplication(sys.argv)
f = Fenetre()
f.resize(1300, 850)
f.show()
app.processEvents()
f._installer_document(Document(calques=[Calque("Fond", qimage_rgb(rgb))]))
app.processEvents()
doc = f.doc
A = f.assistant.executer


def outil(nom, **k):
    return A(nom, k)


def rvb(img):
    from pixane.document import FORMAT_IMAGE
    return tableau(img.convertToFormat(FORMAT_IMAGE))


# ---- lettrage
r = outil("trace_lettering", x=130, y=190, width=640, height=190)
verifier(not getattr(r, "erreur", False) and r.png, "lettrage : outil de l'assistant, avec l'image du résultat")
c = doc.calque_actif
verifier(len(doc.calques) == 2 and c.forme is not None and bool(c.forme.svg), "lettrage : un calque SVG de plus")
a = tableau(c.image)[..., 3].astype(np.float32) / 255
accord = np.minimum(a, exact).sum() / np.maximum(a, exact).sum()
verifier(accord > 0.95, f"lettrage : à sa place exacte et fidèle (accord {accord:.3f})")
coul = rvb(c.image)[a > 0.99].mean(axis=0)[:3]
verifier(np.abs(coul - [180, 20, 30]).max() < 12, f"lettrage : couleur trouvée {coul.round()}")
f.historique.undo()
verifier(len(f.doc.calques) == 1, "lettrage : Ctrl+Z")
r = outil("trace_lettering", x=130, y=190, width=640, height=190, color="#00ff00", name="Titre")
coul = rvb(f.doc.calque_actif.image)[a > 0.99].mean(axis=0)[:3]
verifier(np.abs(coul - [0, 255, 0]).max() < 3 and f.doc.calque_actif.nom == "Titre", f"lettrage : couleur et nom choisis ({coul}, {f.doc.calque_actif.nom})")
f.historique.undo()
r = outil("trace_lettering", x=2, y=2, width=100, height=60)
print("     sur un fond vide :", r.texte[:90])
verifier(len(f.doc.calques) == 1, "lettrage : rien sur un fond vide")
outil("select", kind="none")
verifier(getattr(outil("trace_lettering"), "erreur", True), "lettrage : sans rectangle ni sélection, refusé")
outil("select", kind="rectangle", x=130, y=190, width=640, height=190)
from pixane import lettrage_fenetre


def valider():
    d = app.activeModalWidget()
    if SORTIE:
        d.grab().save(str(SORTIE / "lettrage.png"))
    d.graisse.setValue(20)
    d._valider()


QTimer.singleShot(700, valider)
f.recuperer_lettrage()
verifier(len(f.doc.calques) == 2 and f.doc.calque_actif.forme is not None, "lettrage : fenêtre, Créer le calque")
a2 = tableau(f.doc.calque_actif.image)[..., 3].astype(np.float32) / 255
verifier(a2.sum() > a.sum() * 1.05, "lettrage : Épaisseur suivie même changée juste avant de valider")
f.historique.undo()
outil("select", kind="none")

# ---- marques
propre = f.doc.modifie
avant = f.doc.image.copy()
f._choisir_outil(MARQUE)
f.canevas.ajuster()
app.processEvents()
P = lambda px, py: f.canevas.vers_ecran(QPointF(px, py)).toPoint()


def glisser(p, q, mod=Qt.NoModifier):
    QTest.mousePress(f.canevas, Qt.LeftButton, mod, p)
    QTest.mouseMove(f.canevas, (p + q) / 2)
    QTest.mouseMove(f.canevas, q)
    QTest.mouseRelease(f.canevas, Qt.LeftButton, mod, q)
    app.processEvents()


glisser(P(100, 100), P(300, 180))
glisser(P(700, 500), P(500, 420))
verifier([(q["n"], round(q["x"], -1), round(q["l"], -1)) for q in f.doc.marques] == [(1, 100, 200), (2, 500, 200)],
         f"marques : deux cadres {f.doc.marques}")
QInputDialog.getText = staticmethod(lambda *a, **k: ("tache rose", True))
QTest.mouseClick(f.canevas, Qt.LeftButton, Qt.NoModifier, P(200, 140))
e = json.loads(outil("read_state").texte)
verifier(e["marks"][0]["note"] == "tache rose" and e["marks"][1]["width"] > 190, "marques : lues par l'assistant")
verifier(f.doc.modifie == propre and f.doc.image == avant, "marques : image et « modifié » inchangés")
verifier(outil("view_image").png != outil("view_image", marks=True).png, "marques : montrées sur demande")
if SORTIE:
    f.grab().save(str(SORTIE / "marques.png"))
QTest.mouseClick(f.canevas, Qt.LeftButton, Qt.AltModifier, P(200, 140))
verifier([q["n"] for q in f.doc.marques] == [2], "marques : Alt+clic enlève")
outil("clear_marks")
verifier(not f.doc.marques, "marques : enlevées par l'assistant")

# ---- aperçu en petit
f.dock_petit.show()
app.processEvents()
petit = f.dock_petit.widget()
petit.cote.setValue(318)
petit.rafraichir()
pm = petit.image.pixmap()
verifier((pm.width(), pm.height()) == (318, 212), f"aperçu en petit : {pm.width()} × {pm.height()}")
petit.liste.setCurrentIndex(3)
petit._choisi(3)
verifier(petit.image.pixmap().width() == 64 and petit.cote.value() == 64, "aperçu en petit : autre taille")
petit.cote.setValue(318)
cle = petit.image.pixmap().cacheKey()
outil("apply_filter", type="bordure")
QTest.qWait(400)
verifier(petit.image.pixmap().cacheKey() != cle, "aperçu en petit : suit l'image")
verifier(f.dock_petit.toggleViewAction() in f.m_fenetre.actions(), "aperçu en petit : dans le menu Fenêtre")
if SORTIE:
    f.dock_petit.grab().save(str(SORTIE / "petit.png"))
f.dock_petit.hide()
f.historique.undo()

# ---- part de l'original
g = np.random.default_rng(1)
o = cv2.GaussianBlur(g.uniform(0, 255, (100, 120, 3)).astype(np.float32), (0, 0), 3)
o = np.clip((o - o.mean()) * 4 + 128, 0, 255).astype(np.uint8)
grand = cv2.resize(o, (480, 400), interpolation=cv2.INTER_CUBIC)
faux = grand.astype(np.int16)
faux[200:240, 200:240] += np.array([70, -10, 40], np.int16)          # tache rose inventée
faux = np.clip(faux, 0, 255).astype(np.uint8)
corr = garde_fou.fidele_rgb(o, faux, 0)
d0, d1 = [np.abs(z[205:235, 205:235].astype(int) - grand[205:235, 205:235]).mean() for z in (faux, corr)]
verifier(d1 < d0 * 0.35, f"Upscale : tache de couleur inventée retirée ({d0:.1f} → {d1:.1f})")
verifier(np.abs(garde_fou.fidele_rgb(o, grand, 0).astype(int) - grand).max() <= 1, "Upscale : bon résultat inchangé")
damier = grand.astype(np.int16) + (np.indices(grand.shape[:2]).sum(0) % 2 * 24 - 12)[..., None]
damier = np.clip(damier, 0, 255).astype(np.uint8)
e0, e50, e100 = [float((garde_fou.fidele_rgb(o, damier, p).astype(int) - grand).std()) for p in (0, 50, 100)]
verifier(e0 > 10 and abs(e50 - e0 / 2) < 1.5 and e100 < 1, f"Upscale : part 0 / 50 / 100 ({e0:.1f} {e50:.1f} {e100:.1f})")
from pixane.dialogues import ReglagesUpscale  # noqa: E402,F401

# ---- grain sans motif
gr = (g.standard_normal((400, 120, 3)) * 12).astype(np.float32)
vu = np.ones((400, 120), bool)
s = raccord.grain_sans_motif(gr, vu, 900, np.random.default_rng(3))
q = np.arange(900) % 240
ancien = gr[:, np.where(q < 120, q, 239 - q)]


def repetition(t):                                        # plus forte ressemblance avec soi-même décalé
    z = t[:, 100:, 0] - t[:, 100:, 0].mean()
    return max(float((z[:, :-k] * z[:, k:]).mean() / z.var()) for k in range(30, 500))


verifier(repetition(ancien) > 0.9 and repetition(s) < 0.2,
         f"grain : motif {repetition(ancien):.2f} → {repetition(s):.2f}")
forces = [float(s[:, i:i + 100].std()) for i in range(0, 900, 100)]
verifier(max(forces) < 13.5 and min(forces) > 10.5, f"grain : même force partout {[round(v, 1) for v in forces]}")
verifier(np.array_equal(s[:, 0], gr[:, 0]), "grain : continue la photo au raccord")
vu[100:200] = False
s = raccord.grain_sans_motif(gr * vu[..., None], vu, 300, np.random.default_rng(3))
verifier(np.isfinite(s).all() and np.abs(s).max() < 80, "grain : objet au bord, pas de valeur folle")

# ---- bord de bombe
t = np.zeros((H, W, 4), np.uint8)
t[..., :3], t[..., 3] = (30, 60, 200), (exact * 255).astype(np.uint8)
dep = {q[0]: q[4] for q in effets.EFFETS["bombe"]}
b = effets.bombe(t, dep)
ici = b[..., 3] > 0
verifier((b[ici][:, :3] == (30, 60, 200)).all(), "bombe : couleur gardée, gouttelettes comprises")
loin = cv2.distanceTransform((exact < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
n = cv2.connectedComponents((ici & (loin > 6)).astype(np.uint8))[0]
verifier(n > 20, f"bombe : {n} gouttelettes hors des lettres")
sans = effets.bombe(t, {**dep, "gouttes": 0})
verifier(not (sans[..., 3][loin > 12] > 0).any(), "bombe : sans gouttelettes, rien au loin")
plein = np.full((50, 50, 4), 255, np.uint8)
verifier(np.array_equal(effets.bombe(plein, dep), plein), "bombe : image sans transparence inchangée")

f.close()
print(f"{len(erreurs)} erreur(s)", flush=True)
sys.exit(1 if erreurs else 0)
