"""Récupérer le fond sans Qwen quand tout ce qui est coché est du texte sur une couleur unie (12/12/2026).
Sans moteur : la vraie fenêtre, avec l'envoi au moteur remplacé. Usage : essai_fond_sans_ia.py dossier_sortie"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import cv2
import numpy as np
from PIL import Image

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


from PySide6.QtWidgets import QApplication
from pixane import fond_choix
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur
Moteur.demarrer = lambda self, *a, **k: None               # jamais le vrai moteur
app = QApplication(sys.argv)
f = Fenetre()
envois = []
f._fond_present = lambda titre: True
f._lancer = lambda titre, sel, fabriquer, **k: envois.append(k)
T = fond_choix.TEXTE


def preparer(nom, fond, textes, personne=None):
    """-> (image d'origine sans texte, éléments) ; la photo est ouverte, la sélection et les éléments posés."""
    img = fond.copy()
    els = []
    for mot, pos, coul in textes:
        avant = img.copy()
        cv2.putText(img, mot, pos, cv2.FONT_HERSHEY_SIMPLEX, 1.6, coul, 4, cv2.LINE_AA)
        els.append((T, cv2.dilate(np.any(img != avant, axis=2).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0, False))
    if personne is not None:
        x0, y0, x1, y1 = personne
        img[y0:y1, x0:x1] = (30, 60, 90)
        m = np.zeros(img.shape[:2], bool)
        m[y0:y1, x0:x1] = True
        els.append(("person", m, False))
    ch = sortie / nom
    Image.fromarray(img).save(ch)
    f.charger(str(ch))
    tout = np.logical_or.reduce([m for _t, m, _o in els])
    f._poser_selection(np.where(tout, 255, 0).astype(np.uint8), "essai")
    f._fond_elements = els
    f._fond_consigne = "essai"
    f._fond_boucher = np.logical_or.reduce([m for t, m, _o in els if t == T])
    return img


lire = lambda: tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))[:, :, :3].astype(int)
pano = np.full((500, 800, 3), 255, np.uint8)
pano[300:480, 560:780] = (40, 5, 10)
mots = [("music", (60, 120), (200, 30, 70)), ("make", (590, 400), (200, 30, 70))]

img = preparer("uni.png", pano, mots)
f.ia_recuperer_fond()
verifier(not envois, "texte sur couleur unie seulement : rien envoyé au moteur")
verifier(np.abs(lire() - pano).max() <= 4, "texte enlevé, fond blanc et panneau intacts")
verifier(f.doc.selection_vide(), "sélection retirée, comme après un calcul")
f.historique.undo()
verifier(np.array_equal(lire(), img), "Ctrl+Z : la photo d'origine revient")

degrade = np.repeat(np.linspace(60, 160, 500)[:, None], 800, 1)[..., None].repeat(3, 2).astype(np.uint8)
preparer("degrade.png", degrade, [("hello", (250, 250), (250, 240, 30))])
f.ia_recuperer_fond()
verifier(not envois and np.abs(lire() - degrade).max() <= 6, "texte sur un dégradé doux : sans moteur non plus")

img = preparer("personne.png", pano, mots, (250, 180, 400, 470))
f.ia_recuperer_fond()
verifier(len(envois) == 1, "texte et personne : le moteur fait la personne")
if envois:
    from PySide6.QtGui import QImage
    import io
    recu = np.asarray(Image.open(io.BytesIO(envois[0]["png"])).convert("RGB"))
    verifier(recu.shape[0] <= 500 and np.array_equal(lire(), img), "photo pas touchée avant le choix")
    blanc = np.full_like(recu, 255)                          # le moteur rend du blanc partout
    r = envois[0]["apres"](QImage(blanc.tobytes(), blanc.shape[1], blanc.shape[0], blanc.shape[1] * 3,
                                  QImage.Format_RGB888).copy())
    verifier(np.abs(tableau(r.convertToFormat(FORMAT_IMAGE))[:, :, :3].astype(int) - pano).max() <= 4,
             "résultat : personne et textes partis, panneau intact")
envois.clear()

decor = np.clip(np.random.default_rng(2).normal(120, 45, (500, 800, 3)), 0, 255).astype(np.uint8)
preparer("decor.png", decor, [("hello", (250, 250), (250, 240, 30))])
f.ia_recuperer_fond()
verifier(len(envois) == 1, "texte sur un décor : toujours confié à l'IA")

for d in f.documents:
    d.modifie = False
print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)), flush=True)
from pixane.journal_bord import finir  # noqa: E402 : sans plantage à la destruction des fenêtres
finir(int(bool(1 if erreurs else 0)))
