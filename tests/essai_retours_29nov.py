"""Retours de Christophe du 29/11/2026 : texte redimensionné par son cadre, formes par points et à main levée, traits
visibles sur fond clair, affichage pixel pour pixel (interface à 85 %, 125 %), plantages du journal d'erreurs.
Usage : essai_retours_29nov.py dossier_sortie   (le moteur n'est pas démarré)"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
if len(sys.argv) > 2:
    os.environ["QT_SCALE_FACTOR"] = sys.argv[2]
import numpy as np
from PIL import Image
from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QImage, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QApplication
from pixane import calque_forme as cf
from pixane.canevas import DEPLACER, FORMES, LASSO, RECTANGLE, TEXTE, pointilles, reduire_ecran
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur
from pixane.texte import Texte, contour_bloc

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1)
Image.fromarray(rng.integers(0, 255, (1200, 1600, 3), np.uint8)).save(sortie / "bruit.png")
Image.fromarray(np.full((300, 400, 3), 250, np.uint8)).save(sortie / "clair.png")
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


app = QApplication(sys.argv)
f = Fenetre()
f.resize(1200, 800)
f.show()
app.processEvents()


def souris(genre, pt, mods=Qt.NoModifier, bouton=Qt.LeftButton, image=True):
    c = f.canevas
    q = c.vers_ecran(pt) if image else pt
    types = {"presse": QEvent.MouseButtonPress, "bouge": QEvent.MouseMove, "lache": QEvent.MouseButtonRelease,
             "double": QEvent.MouseButtonDblClick}
    boutons = Qt.NoButton if genre == "lache" else bouton
    e = QMouseEvent(types[genre], q, c.mapToGlobal(q), bouton if genre != "bouge" else Qt.NoButton, boutons, mods)
    getattr(c, {"presse": "mousePressEvent", "bouge": "mouseMoveEvent", "lache": "mouseReleaseEvent",
                "double": "mouseDoubleClickEvent"}[genre])(e)
    app.processEvents()


def glisser(a, b, mods=Qt.NoModifier, pas=6):
    souris("presse", a, mods)
    for k in range(1, pas + 1):
        souris("bouge", a + (b - a) * (k / pas), mods)
    souris("lache", b, mods)


def touche(k):
    f.canevas.keyPressEvent(QKeyEvent(QEvent.KeyPress, k, Qt.NoModifier))
    app.processEvents()


# ------------------------------------------------ 7. affichage pixel pour pixel
f.ouvrir_fichier(str(sortie / "bruit.png")) if hasattr(f, "ouvrir_fichier") else f.charger(str(sortie / "bruit.png"))
app.processEvents()
c = f.canevas
dpr = c.devicePixelRatioF()
print("devicePixelRatio :", dpr)
c.ajuster()
app.processEvents()
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QWidget
QTest.qWait(900)                             # l écran d accueil s est caché
for w_ in c.findChildren(QWidget):           # barre contextuelle : pas dans la photo
    w_.hide()
app.processEvents()
c.ajuster()
vue = c.grab().toImage().convertToFormat(FORMAT_IMAGE)
w, h = round(1600 * c.zoom * dpr), round(1200 * c.zoom * dpr)
attendu = tableau(reduire_ecran(f.doc.image, w, h).convertToFormat(FORMAT_IMAGE))[..., :3].astype(int)
x, y = round(c.decalage.x() * dpr), round(c.decalage.y() * dpr)
vu = tableau(vue)[y:y + h, x:x + w, :3].astype(int)
m = 12
ecart = np.abs(vu[m:-m, m:-m] - attendu[m:vu.shape[0] - m, m:vu.shape[1] - m])
verifier(ecart.max() <= 2, f"photo réduite posée pixel pour pixel (écart max {ecart.max()}, zoom {c.zoom_reel():.2f})")
for w_ in c.findChildren(QWidget):
    w_.hide()
c.zoom_100()
app.processEvents()
verifier(abs(c.zoom_reel() - 1) < 1e-6 and f.valeur_zoom.text() == "100 %", f"100 % : 1 pixel = 1 pixel ({f.valeur_zoom.text()})")
vue = tableau(c.grab().toImage().convertToFormat(FORMAT_IMAGE))[..., :3].astype(int)
# au centre : chaque pixel de l'écran est un pixel de la photo, sans mélange
cx, cy = vue.shape[1] // 2, vue.shape[0] // 2
bloc = vue[cy - 40:cy + 40, cx - 40:cx + 40]
photo = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))[..., :3].astype(int)
centre = c.vers_image(QPointF((cx - 40) / dpr, (cy - 40) / dpr))
bons = min(np.abs(photo[int(centre.y()) + j:int(centre.y()) + j + 80, int(centre.x()) + i:int(centre.x()) + i + 80]
                  - bloc).max() for i in (-1, 0, 1) for j in (-1, 0, 1))
verifier(bons == 0, f"100 % : pixels de la photo exacts à l'écran (écart {bons})")

# ------------------------------------------------ 3. traits visibles sur fond clair
for fond in (255, 250, 128, 0):
    img = QImage(60, 20, FORMAT_IMAGE)
    img.fill(0xff000000 | fond * 0x010101)
    from PySide6.QtGui import QPainter
    p = QPainter(img)
    pointilles(p, lambda: p.drawLine(QPointF(0, 10.5), QPointF(60, 10.5)))
    p.end()
    a = tableau(img)[10, :, 0].astype(int)
    verifier(np.abs(a - fond).max() > 110, f"trait visible sur fond {fond} (contraste {np.abs(a - fond).max()})")
f.ouvrir_fichier(str(sortie / "clair.png")) if hasattr(f, "ouvrir_fichier") else f.charger(str(sortie / "clair.png"))
app.processEvents()
c = f.canevas
for outil in (RECTANGLE, LASSO):
    f._choisir_outil(outil)
    souris("presse", QPointF(60, 60))
    souris("bouge", QPointF(150, 80))
    souris("bouge", QPointF(200, 160))
    a = tableau(c.grab().toImage().convertToFormat(FORMAT_IMAGE))[..., :3]
    q = c.vers_ecran(QPointF(150, 60 if outil == RECTANGLE else 80))
    X, Y = int(q.x() * dpr), int(q.y() * dpr)
    verifier(a[Y - 4:Y + 5, X - 6:X + 7].min() < 60, f"{outil} en cours : trait sombre visible sur fond clair")
    c.grab().save(str(sortie / f"trait_{outil}.png"))
    souris("lache", QPointF(200, 160))

# ------------------------------------------------ 2. formes par points, main levée
f.doc.selection.fill(0)
f._choisir_outil(FORMES)
f.opt_genre.setCurrentIndex(f.opt_genre.findData("points"))
f.opt_remplir.setChecked(True)
n0 = len(f.doc.calques)
for pt in ((50, 50), (150, 40), (180, 120), (60, 140)):
    souris("presse", QPointF(*pt))
    souris("lache", QPointF(*pt))
c.grab().save(str(sortie / "forme_points.png"))
verifier(len(c._forme_points) == 4, "4 points posés")
touche(Qt.Key_Backspace)
verifier(len(c._forme_points) == 3, "Retour arrière : dernier point retiré")
souris("presse", QPointF(60, 140))
souris("lache", QPointF(60, 140))
souris("presse", QPointF(50, 50))            # clic sur le premier point : fermé
souris("lache", QPointF(50, 50))
fo = cf.valide(f.doc.calque_actif)
verifier(len(f.doc.calques) == n0 + 1 and fo is not None and len(fo.traces[0][1]) == 4 and fo.traces[0][0],
         "forme fermée par un clic sur le premier point : calque de forme à 4 points")
verifier(tableau(f.doc.calque_actif.image)[90, 100, 3] > 200, "forme remplie")
for pt in ((200, 50), (300, 50), (250, 150)):
    souris("presse", QPointF(*pt))
    souris("lache", QPointF(*pt))
touche(Qt.Key_Return)
verifier(len(f.doc.calques) == n0 + 2 and cf.valide(f.doc.calque_actif) is not None, "Entrée ferme la forme")
souris("presse", QPointF(20, 20))
souris("lache", QPointF(20, 20))
touche(Qt.Key_Escape)
verifier(c._forme_points is None and len(f.doc.calques) == n0 + 2, "Échap abandonne")
f.opt_genre.setCurrentIndex(f.opt_genre.findData("libre"))
souris("presse", QPointF(300, 200))
for k in range(1, 40):
    a = k / 40 * 2 * np.pi
    souris("bouge", QPointF(250 + 50 * np.cos(a), 200 + 50 * np.sin(a)))
souris("lache", QPointF(300, 200))
fo = cf.valide(f.doc.calque_actif)
verifier(len(f.doc.calques) == n0 + 3 and fo.genre == "libre" and 8 <= len(fo.traces[0][1]) <= 40,
         f"main levée : calque de forme ({len(fo.traces[0][1])} points)")
f.groupe_historique.undo()
verifier(len(f.doc.calques) == n0 + 2, "Annuler retire la forme")
f.opt_genre.setCurrentIndex(0)

# ------------------------------------------------ 1. texte redimensionné
t = Texte(texte="Bonjour", taille=40, couleur="#ff202020", x=200, y=150)
f.doc.appliquer_etat(f.doc.etat_nouveau_texte(t))
app.processEvents()
for angle in (0.0, 30.0):
    f._choisir_outil(TEXTE)
    i = f.doc.actif
    from dataclasses import replace
    f.doc.appliquer_etat(f.doc.etat_texte_modifie(i, replace(f.doc.calques[i].texte, angle=angle, taille=40.0)))
    t0 = f.doc.calques[i].texte
    po = c._poignees_texte(t0)
    a, b = c.vers_image(po["bd"]), c.vers_image(po["hg"])
    glisser(a, a + (a - b) * 0.5)
    t1 = f.doc.calques[i].texte
    verifier(t1 is not None and abs(t1.taille / t0.taille - 1.5) < 0.12 and f.doc.calques[i].texte.texte == "Bonjour",
             f"outil Texte, {angle:.0f}° : coin tiré, taille {t0.taille:.0f} -> {t1.taille:.1f}, toujours un texte")
    b2 = c.vers_image(c._poignees_texte(t1)["hg"])
    verifier((b2 - b).manhattanLength() < 2.5, "le coin opposé n'a pas bougé")
    f.groupe_historique.undo()
    verifier(abs(f.doc.calques[i].texte.taille - 40) < 0.01, "Annuler rend la taille")
    f._choisir_outil(DEPLACER)
    app.processEvents()
    po = c._points_cadre_deplacer(c.rect_deplacer())
    a, b = c.vers_image(po["bd"]), c.vers_image(po["hg"])
    glisser(a, a + (b - a) * 0.4)
    verifier(c.transfo is not None and c.transfo.texte is not None, "outil Déplacer : poignée du texte attrapée")
    touche(Qt.Key_Return)
    t2 = f.doc.calques[i].texte
    verifier(t2 is not None and abs(t2.taille / 40 - 0.6) < 0.05 and abs(t2.angle - angle) < 0.1,
             f"Déplacer, {angle:.0f}° : texte réduit ({t2.taille if t2 else None}), toujours modifiable")
    b2 = c.vers_image(c._poignees_texte(t2)["hg"])
    verifier((b2 - b).manhattanLength() < 4, f"le coin opposé n'a pas bougé ({(b2 - b).manhattanLength():.1f})")
    f.groupe_historique.undo()
f.transformer()
verifier(c.transfo is not None and c.transfo.texte is not None, "Ctrl+T sur un texte")
touche(Qt.Key_Escape)
verifier(f.doc.calques[f.doc.actif].texte is not None, "Échap : texte intact")
f.transformer("perspective")
touche(Qt.Key_Return)
verifier(f.doc.calques[f.doc.actif].texte is None, "Perspective : devient une image, comme avant")
f.groupe_historique.undo()
t3 = Texte(texte="Un paragraphe assez long pour plusieurs lignes", taille=20, cadre_l=120.0, x=200, y=150)
t4 = c._taille_texte(t3, "d", QPointF(0, 0), QPointF(60, 0), False)
verifier(abs(t4.cadre_l - 180) < 0.1 and t4.taille == 20, "texte en cadre : un côté change la largeur du cadre seul")
t5 = c._taille_texte(t, "d", QPointF(0, 0), QPointF(60, 0), False)
verifier(t5.echelle_h > 105 and abs(t5.taille - t.taille) < 0.01, "texte libre : un côté étire les lettres")

# ------------------------------------------------ plantages du journal d'erreurs
from pixane import polices_semblables as ps
from pixane.langue import tr
entree = ps.lettres_police("Arial")
verifier(ps.assembler("AB", "Arial", {"Arial": entree + ("arial", "OFL")}) is not None,
         "police semblable : entrée Google (7 champs) acceptée")
vus = []
for nom in ("recadrage_conseille", "nettoyer_document", "deformation_marionnette", "ia_vetements", "ia_nouveau_fond"):
    cls = type(f)
    ancienne = getattr(cls, nom)
    setattr(cls, nom, lambda self, *a, _n=nom, **k: vus.append((_n, a)))
g = Fenetre()
for cle in ("a_recadrage_conseille", "a_nettoyer_document", "a_marionnette", "a_ia_vetements", "a_ia_nouveau_fond"):
    getattr(g, cle).setEnabled(True)
    getattr(g, cle).trigger()
verifier(len(vus) == 5 and all(a == () for _n, a in vus), f"menus : pas de booléen donné aux commandes {vus}")
from PySide6.QtCore import QTimer
from pixane import dialogues_reglage, retouche_plus
from pixane.dialogues_reglage import DialogueReglage
d = DialogueReglage(None, "t", "e", retouche_plus.panneau_force("x")({"force": 80}, {}), {"force": 0})
verifier(d.valeurs() == {"force": 80}, "visages flous : fenêtre de force ouverte")
d.reinitialiser()
verifier(d.valeurs() == {"force": 0}, "réinitialiser")
d = DialogueReglage(None, "t", "e", retouche_plus.panneau_fluidite()(dict(retouche_plus.FLUIDITE_NEUTRES), {}),
                    dict(retouche_plus.FLUIDITE_NEUTRES))
verifier(d.valeurs() == retouche_plus.FLUIDITE_NEUTRES, "fluidité : fenêtre ouverte")

print("\nÉCHECS :", erreurs or "aucun")
sys.stdout.flush()
from fin_essai import sortir      # Qt fermé dans l'ordre, puis sortie directe
sortir(1 if erreurs else 0)
