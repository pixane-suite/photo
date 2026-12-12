"""Lueur autour des lettres (Effacer, Récupérer le fond) : retours de Christophe, 12/12/2026. Sans moteur."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from pixane import fond_choix

erreurs = 0


def verifier(ok, texte):
    global erreurs
    print(("ok  " if ok else "ÉCHEC ") + texte)
    erreurs += not ok


rng = np.random.default_rng(3)
decor = np.clip(25 + cv2.GaussianBlur(rng.normal(0, 1, (700, 1300, 3)).astype(np.float32), (0, 0), 8) * 120, 0, 255)


def scene(lueur, mots=(("NEON", 80), ("CLUB", 660))):
    img, masques = decor.copy(), []
    for mot, x in mots:
        m = np.zeros(decor.shape[:2], np.uint8)
        cv2.putText(m, mot, (x, 400), cv2.FONT_HERSHEY_DUPLEX, 6, 255, 16, cv2.LINE_AA)
        if lueur:
            g = np.clip(cv2.GaussianBlur(m, (0, 0), lueur).astype(np.float32) / 255 * 1.2, 0, 1)[..., None]
            img = img + (np.array([230, 240, 255]) - img) * g * 0.7
        a = m.astype(np.float32)[..., None] / 255
        img = img * (1 - a) + 250 * a
        masques.append(m > 127)
    return np.clip(img, 0, 255).astype(np.uint8), masques


for s in (8, 14):
    img, (neon, club) = scene(s)
    g = fond_choix.lueur_autour(img, neon)
    reste = np.abs(img.astype(int) - decor).max(axis=2) > 20
    d = cv2.distanceTransform(1 - neon.astype(np.uint8), cv2.DIST_L2, 5)
    pres = reste & (d < 60) & (np.arange(1300)[None, :] < 560)
    verifier(g.any() and (pres & ~g & ~neon).sum() < 0.03 * pres.sum(), f"lueur de {s} px prise en entier")
    verifier(not (g & club).any() and not g[:, 760:].any(), "lettres voisines pas choisies : intactes")
    large = cv2.dilate(neon.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    verifier(fond_choix.lueur_autour(img, large & (np.arange(1300)[None, :] < 580)).sum() >= 0,
             "sélection large : pas d'erreur")
img, (neon, _c) = scene(0)
verifier(not fond_choix.lueur_autour(img, neon).any(), "texte sans lueur : rien d'ajouté")
photo = np.clip(120 + cv2.GaussianBlur(rng.normal(0, 1, (700, 1300, 3)).astype(np.float32), (0, 0), 20) * 1500, 0, 255).astype(np.uint8)
m = np.zeros((700, 1300), bool)
m[200:500, 400:800] = True
verifier(not fond_choix.lueur_autour(photo, m).any(), "morceau de décor choisi : rien d'ajouté")
print("\nTOUT EST BON" if not erreurs else f"\n{erreurs} ÉCHEC(S)")
sys.exit(bool(erreurs))
