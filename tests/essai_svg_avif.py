"""SVG et AVIF : ouvrir et enregistrer (tracés vectoriels, image identique, transparence, original SVG jamais remplacé,
glisser, vignettes, exports). Usage : essai_svg_avif.py dossier_sortie"""
import os
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
import numpy as np
from PIL import Image
from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath
from PySide6.QtWidgets import QApplication, QDialog, QSpinBox

from pixane import calque_forme, svg
from pixane.document import FORMAT_IMAGE, Calque, Document, image_vide, qimage_rgb, qimage_rgba, tableau
from pixane.fenetre import Fenetre
import pixane.fenetre as fe
from pixane.moteur import Moteur
from pixane.texte import Texte

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
D = Path(sys.argv[1])
D.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def rgba(img):
    return tableau(QImage(img).convertToFormat(FORMAT_IMAGE)).astype(int)


def ecart(a, b):                                # moyenne, alpha compris, couleurs pesées par l'alpha
    a, b = a.copy(), b.copy()
    for t in (a, b):
        t[..., :3] = t[..., :3] * t[..., 3:] // 255
    return np.abs(a - b).mean()


app = QApplication(sys.argv)
f = Fenetre()
f.show()

# ------------------------------------------------------------------ ouvrir un SVG
(D / "logo.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="12" viewBox="0 0 24 12">'
                            '<rect width="12" height="12" fill="#ff0000"/><circle cx="18" cy="6" r="5" fill="#0000ff"/>'
                            '</svg>', encoding="utf-8")
(D / "sansaille.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 10">'
                                 '<rect width="30" height="10" fill="#0f0"/></svg>', encoding="utf-8")
verifier(svg.taille_svg(D / "logo.svg") == (1024, 512), f"petit dessin : proposé en grand {svg.taille_svg(D / 'logo.svg')}")
w, h = svg.taille_svg(D / "sansaille.svg")
verifier(abs(w / h - 3) < 0.02, f"SVG sans taille : proportions du dessin ({w} x {h})")
d = Document.ouvrir(D / "logo.svg", (2000, 1000))
t = rgba(d.image)
verifier(d.taille() == (2000, 1000) and tuple(t[500, 500, :]) [3] == 255 and t[5, 1995, 3] == 0
         and t[500, 500].max() == 255, "ouvert à la taille choisie, fond transparent")
bord = t[300, 990:1010, 3]
verifier(((bord > 10) & (bord < 245)).sum() <= 2, "bord net (pas un agrandissement flou)")
import gzip
(D / "logo.svgz").write_bytes(gzip.compress((D / "logo.svg").read_bytes()))
verifier(Document.ouvrir(D / "logo.svgz", (200, 100)).taille() == (200, 100), ".svgz ouvert")
(D / "casse.svg").write_text("pas un svg", encoding="utf-8")
try:
    Document.ouvrir(D / "casse.svg")
    verifier(False, "SVG abîmé refusé")
except ValueError as e:
    verifier("SVG" in str(e), f"SVG abîmé : message clair ({e})")


def exec_taille(self):
    s = self.findChildren(QSpinBox)
    s[0].setValue(600)
    exec_taille.vu = (s[0].value(), s[1].value())
    return 1


vrai = QDialog.exec
QDialog.exec = exec_taille
f.charger(str(D / "logo.svg"))
QDialog.exec = vrai
verifier(exec_taille.vu == (600, 300) and f.doc.taille() == (600, 300), "fenêtre : proportions gardées, ouvert à 600 px")
avant = (D / "logo.svg").read_bytes()
vus = []
fe.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (vus.append(a[2]), ("", ""))[1])
f.enregistrer()
verifier(vus and vus[0].endswith("logo_retouche.png") and (D / "logo.svg").read_bytes() == avant,
         f"Ctrl+S : le dessin d'origine n'est jamais remplacé ({Path(vus[0]).name if vus else None})")

# ------------------------------------------------------------------ enregistrer en SVG
W, H = 800, 500
gy, gx = np.mgrid[0:H, 0:W]
photo = np.dstack([gx * 255 // W, gy * 255 // H, (gx + gy) % 256]).astype(np.uint8)
doc = Document(qimage_rgb(np.ascontiguousarray(photo)))
doc.appliquer_etat(doc.etat_nouveau_texte(Texte(texte="Titre & <b>", x=400, y=120, taille=90, couleur="#ffffee00",
                                                contour=True, angle=8, police="Arial")))
ch = QPainterPath()
ch.addEllipse(QRectF(100, 250, 200, 150))
form = calque_forme.Forme(traces=calque_forme.traces_depuis_chemin(ch), remplissage="#c000a0ff", contour="#ff000000",
                          epaisseur=6)
vide = Calque("Forme", image_vide(W, H))
doc.calques = doc.calques + (calque_forme.calque(vide, form, W, H),)
doc._fusion = None
doc.enregistrer(D / "projet.svg")
s = (D / "projet.svg").read_text(encoding="utf-8")
verifier(f'width="{W}" height="{H}"' in s[:400] and s.count("<image") == 1 and s.count("<path") >= 2,
         f"photo en image ({s.count('<image')}), texte et forme en tracés ({s.count('<path')})")
r = Document.ouvrir(D / "projet.svg", (W, H))
e = ecart(rgba(r.image), rgba(doc.image))
r.image.save(str(D / "projet_relu.png"))
verifier(e < 1.2, f"relu : même image (écart moyen {e:.2f})")
verifier(svg.taille_svg(D / "projet.svg") == (1024, 640), "relu : bonnes proportions")
r2 = Document.ouvrir(D / "projet.svg", (W * 3, H * 3))
verifier(r2.taille() == (2400, 1500), "rouvert 3 fois plus grand (texte net)")
# effets de texte, ombre, opacité
t0 = doc.calques[1].texte
doc2 = Document(qimage_rgb(np.ascontiguousarray(photo)))
doc2.appliquer_etat(doc2.etat_nouveau_texte(replace(t0, ombre=True, fond=True)))
doc2.enregistrer(D / "ombre.svg")
e = ecart(rgba(Document.ouvrir(D / "ombre.svg", (W, H)).image), rgba(doc2.image))
verifier(e < 1.2, f"texte avec ombre et fond (écart {e:.2f})")
for nom, champs in (("opacité", {"opacite": 0.4}), ("mode produit", {"mode": "produit"})):
    d3 = Document(qimage_rgb(np.ascontiguousarray(photo)))
    d3.calques = d3.calques + (replace(doc.calques[2], **champs), replace(doc.calques[1]))
    d3._fusion = None
    d3.enregistrer(D / "x.svg")
    e = ecart(rgba(Document.ouvrir(D / "x.svg", (W, H)).image), rgba(d3.image))
    verifier(e < 1.2 and "<path" in (D / "x.svg").read_text(encoding="utf-8"),
             f"{nom} : même image, texte du dessus encore en tracés (écart {e:.2f})")
d3.calques = (d3.calques[0], replace(d3.calques[1], visible=False, mode="normal"))
d3._fusion = None
d3.enregistrer(D / "x.svg")
verifier("<path" not in (D / "x.svg").read_text(encoding="utf-8"), "calque caché : pas écrit")
transp = Document(qimage_rgba(np.ascontiguousarray(np.dstack([photo, (gx < 400).astype(np.uint8) * 255]))))
transp.enregistrer(D / "transp.svg")
r = rgba(Document.ouvrir(D / "transp.svg", (W, H)).image)
verifier(r[100, 700, 3] == 0 and r[100, 100, 3] == 255, "transparence gardée")
transp.enregistrer(D / "transp.svgz")
verifier(Document.ouvrir(D / "transp.svgz", (W, H)).taille() == (W, H), ".svgz enregistré")
transp.chemin = D / "transp.svg"
doc.chemin, doc.nom = None, "A & B <x>"
doc.exporter(D / "nom.svg")
verifier(Document.ouvrir(D / "nom.svg", (W, H)).taille() == (W, H), "nom avec & et < : fichier valable")
from pixane import filigrane
doc.exporter(D / "fili.svg", filigrane=dict(filigrane.charger(f.reglages), actif=True))
verifier((D / "fili.svg").read_text(encoding="utf-8").count("<image") == 1, "export SVG avec filigrane : à plat")

# ------------------------------------------------------------------ AVIF
doc.enregistrer(D / "a.avif")
r = Document.ouvrir(D / "a.avif")
e = ecart(rgba(r.image), rgba(doc.image))
verifier(r.taille() == (W, H) and e < 3, f"AVIF enregistré et relu (écart {e:.2f}, {(D / 'a.avif').stat().st_size // 1024} Ko)")
transp.enregistrer(D / "t.avif")
r = rgba(Document.ouvrir(D / "t.avif").image)
verifier(r[100, 700, 3] < 3 and r[100, 100, 3] > 252, "AVIF : transparence gardée")
doc.mode = "gris"
doc._fusion = None
doc.enregistrer(D / "g.avif")
a = np.asarray(Image.open(D / "g.avif").convert("RGB")).astype(int)
verifier(np.abs(a[..., 0] - a[..., 2]).max() < 6, "AVIF : niveaux de gris")
doc.mode = "rvb"
ex = Image.Exif()
ex[0x010f] = "Essai"
Image.fromarray(photo).save(D / "e.jpg", exif=ex.tobytes(), quality=95)
j = Document.ouvrir(D / "e.jpg")
j.enregistrer(D / "e.avif")
verifier(Image.open(D / "e.avif").getexif().get(0x010f) == "Essai", "AVIF : informations de l'appareil gardées")
from pixane.export import FORMATS, encoder, traiter_une
im = Image.fromarray(photo)
tailles = {k: len(encoder(im, k, 80)) for k in FORMATS}
verifier(Image.open(__import__("io").BytesIO(encoder(im, "avif", 80))).format == "AVIF", f"export web AVIF {tailles}")
c = traiter_une(D / "e.avif", D / "lot", {"format": "garder", "cote": 300})
verifier(c.suffix == ".avif" and max(Image.open(c).size) == 300, "traitement par lot : AVIF gardé")

# ------------------------------------------------------------------ fenêtre : formats proposés, vignettes
f._installer_document(doc)
fe.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (vus.append(a[3]), ("", ""))[1])
f.enregistrer_sous()
f.exporter_sous()
verifier(all("*.avif" in v and "*.svg" in v for v in vus[-2:]), "Enregistrer sous et Exporter sous : AVIF et SVG")
from pixane import interface_plus as ip
fonction = ip.apercu_fichier
for n in ("logo.svg", "a.avif"):
    v = fonction(str(D / n), 160, 120)
    verifier(not v.isNull() and v.width() <= 160, f"accueil : vignette de {n} ({v.width()} x {v.height()})")
print("ERREURS :", erreurs or "aucune")
sys.stdout.flush()
for x in f.documents:
    x.modifie = False
f.close()
sys.exit(1 if erreurs else 0)
