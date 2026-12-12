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
# « MADRID City » (12/12/2026) : lueur de 75 px, lettres d'un blanc uni, liseré sombre au ras des lettres, point isolé,
# bande transparente à gauche
m = np.zeros((1000, 1900), np.uint8)
cv2.putText(m, "MADRID", (330, 420), cv2.FONT_HERSHEY_DUPLEX, 7, 255, 22, cv2.LINE_AA)
cv2.putText(m, "CITY", (560, 640), cv2.FONT_HERSHEY_DUPLEX, 5, 255, 18, cv2.LINE_AA)
point = cv2.circle(np.zeros_like(m), (800, 475), 9, 255, -1)
tout = np.maximum(m, point)
dist = cv2.distanceTransform(255 - np.where(tout > 127, 255, 0).astype(np.uint8), cv2.DIST_L2, 5)
force = np.clip(1 - dist / 78, 0, 1) * 0.55 * (1 - 0.25 * np.exp(-((dist - 3) / 2) ** 2))
fond = np.clip(18 + rng.normal(0, 2, (1000, 1900, 3)), 0, 255)
img = fond + (250 - fond) * force[..., None]
img[tout > 127] = 250
img[:, :180] = 255
visible = np.ones(m.shape, bool)
visible[:, :180] = False
g = fond_choix.lueur_autour(np.clip(img, 0, 255).astype(np.uint8), m > 127, visible)
proche = (dist > 1) & (dist < 60) & visible
verifier(g[proche].mean() > 0.97, f"lueur très large (75 px) prise en entier ({100 * g[proche].mean():.0f} %)")
verifier(g[point > 127].mean() > 0.95, "point entouré par la lueur : pas de trou")
verifier(not g[dist > 110].any(), "rien de pris au-delà de la lueur")
faible = np.clip(fond + (250 - fond) * (np.clip(1 - dist / 30, 0, 1) * 0.09)[..., None], 0, 255)
faible[tout > 127] = 250
verifier(fond_choix.lueur_autour(faible.astype(np.uint8), m > 127, None, True).any(), "lueur très faible : prise avec la case")
print("\nTOUT EST BON" if not erreurs else f"\n{erreurs} ÉCHEC(S)")
sys.exit(bool(erreurs))
