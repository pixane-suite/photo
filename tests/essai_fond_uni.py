"""Effacer sur un fond propre : le fond prolongé sans IA (pas de tache, pas de halo, grain gardé, objets voisins intacts),
et correction d'un résultat d'IA qui laisse une tache. Usage : essai_fond_uni.py dossier_sortie"""
import io
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from pixane import fond_uni as fu

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []
rng = np.random.default_rng(3)
W, H = 900, 600


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def police(t):
    return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", t)


def cas(nom, grain, degrade, halo, jpeg):
    gy, gx = np.mgrid[0:H, 0:W]
    f = np.array([30, 70, 160]) + degrade * np.stack([gx / W, gy / H, (gx + gy) / W], -1) * 40
    if grain:
        b = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.6)
        f = f + (b / b.std() * grain)[..., None]
    lisse = np.array([30, 70, 160]) + degrade * np.stack([gx / W, gy / H, (gx + gy) / W], -1) * 40
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))
    d, d2 = Image.new("L", (W, H)), Image.new("L", (W, H))
    ImageDraw.Draw(d).text((200, 200), "TEXTE", fill=255, font=police(140))
    ImageDraw.Draw(d2).text((200, 380), "GARDER", fill=255, font=police(100))
    if halo:
        im = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), im,
                             d.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.12)))
    im = Image.composite(Image.new("RGB", (W, H), (250, 240, 60)), im, d)
    im = Image.composite(Image.new("RGB", (W, H), (250, 250, 250)), im, d2)
    if jpeg:
        b = io.BytesIO()
        im.save(b, "JPEG", quality=jpeg)
        im = Image.open(b).convert("RGB")
    a = np.asarray(im).copy()
    z = cv2.dilate((np.asarray(d) > 100).astype(np.uint8), np.ones((5, 5))) > 0
    t = time.time()
    F = fu.analyser(a, z)
    t = time.time() - t
    if F is None:
        verifier(False, nom + " : fond propre reconnu")
        return
    r = F.remplir(a)
    Image.fromarray(np.hstack([a, r])).save(sortie / f"{nom}.png")
    doux = cv2.GaussianBlur(r.astype(np.float32) - lisse.astype(np.float32), (0, 0), 5)
    zone = cv2.dilate(z.astype(np.uint8), np.ones((21, 21))) > 0
    zone[372:] = False
    maxi = np.abs(doux)[zone].max()
    verifier(maxi < 3.0, f"{nom} : aucune tache (écart doux max {maxi:.2f} sur 255, {t:.2f} s)")
    if grain:
        vrai = (a[20:120, 20:400].astype(float) - cv2.GaussianBlur(a[20:120, 20:400], (0, 0), 3)).std()
        z2 = cv2.erode(z.astype(np.uint8), np.ones((9, 9))) > 0
        fait = (r.astype(float) - cv2.GaussianBlur(r, (0, 0), 3))[z2].std()
        verifier(0.7 < fait / vrai < 1.35, f"{nom} : même grain ({fait:.2f} pour {vrai:.2f})")
    verifier((r[400:] == a[400:]).all(), f"{nom} : le texte voisin n'est pas touché")
    # une IA qui laisse une tache plus claire
    ia = a.astype(np.float32)
    m = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 2)[..., None]
    ia = np.clip(ia * (1 - m) + (lisse + 9 + rng.standard_normal((H, W, 1)) * grain) * m, 0, 255).astype(np.uint8)
    c = F.corriger(ia)
    d1 = np.abs(cv2.GaussianBlur(ia.astype(np.float32) - lisse.astype(np.float32), (0, 0), 5))[z].mean()
    d2_ = np.abs(cv2.GaussianBlur(c.astype(np.float32) - lisse.astype(np.float32), (0, 0), 5))[z].mean()
    verifier(d2_ < 1.5 < d1, f"{nom} : tache de l'IA corrigée ({d1:.1f} -> {d2_:.1f})")
    autre = a.copy()
    cv2.circle(autre, (400, 270), 60, (200, 30, 30), -1)
    verifier((F.corriger(autre) == autre).all(), f"{nom} : un vrai objet dessiné par l'IA est gardé")


for c in (("uni", 0, 0, 0, 0), ("degrade", 0, 1, 0, 0), ("grain", 1.5, 1, 0, 0), ("halo", 0, 0, 1, 0),
          ("halo_grain_jpeg", 1.5, 1, 1, 90), ("gros_grain", 3.5, 1, 0, 88), ("jpeg75", 0, 0, 1, 75)):
    cas(*c)
bruit = rng.integers(0, 255, (400, 400, 3)).astype(np.uint8)
z = np.zeros((400, 400), bool)
z[150:250, 150:250] = True
verifier(fu.analyser(bruit, z) is None, "fond de bruit : refusé")
verifier(fu.analyser(cv2.GaussianBlur(bruit, (0, 0), 6), z) is None, "fond texturé : refusé")
deux = np.full((400, 400, 3), 60, np.uint8)
deux[:, 200:] = (200, 180, 40)
verifier(fu.analyser(deux, z) is None, "zone à cheval sur deux couleurs : refusée")
# gros titre sur un dégradé d'une couleur à une autre : aplats() le remplissait de taches de couleur (27/12/2026)
y, x = np.mgrid[0:500, 0:1000].astype(np.float32)
vrai = np.dstack([70 + 0.12 * x, 130 - 0.03 * x + 15 * np.sin(y / 60), 210 - 0.06 * x]).astype(np.float32)
photo = np.clip(vrai + rng.normal(0, 3, vrai.shape), 0, 255).astype(np.uint8)
lettres = np.zeros((500, 1000), np.uint8)
cv2.putText(lettres, "BONJOUR", (120, 300), cv2.FONT_HERSHEY_SIMPLEX, 5, 255, 34, cv2.LINE_AA)
photo[lettres > 0] = (250, 240, 220)
large = cv2.dilate(lettres, np.ones((9, 9), np.uint8)) > 0
rendu, faits = fu.aplats(photo, [large])
ecart = np.abs(cv2.GaussianBlur(rendu.astype(np.float32), (0, 0), 5) - cv2.GaussianBlur(vrai, (0, 0), 5)).max(axis=2)
verifier(faits == [True] and np.percentile(ecart[large], 99) < 8,
         f"gros titre sur un dégradé : pas de taches (écart {np.percentile(ecart[large], 99):.1f})")
print("ERREURS :", erreurs or "aucune")
sys.exit(1 if erreurs else 0)
