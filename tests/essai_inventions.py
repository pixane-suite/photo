"""Essai de pixane/inventions.py, sans moteur IA (un faux moteur remplace LaMa) : les faux mots écrits dans la zone
sont repérés et refaits, une zone sans texte n'est pas touchée, les lettres hors de la zone ne changent pas.
Usage : python tests/essai_inventions.py <dossier de sortie>"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pixane import fond_auto, inventions, recettes  # noqa: E402

sortie = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
sortie.mkdir(parents=True, exist_ok=True)
erreurs = 0


def verifier(ok, texte):
    global erreurs
    print(("ok   " if ok else "ECHEC") + " " + texte)
    erreurs += not ok


if not fond_auto.modele_texte_present():
    print("PP-OCRv4 absent : essai sauté")
    sys.exit(0)
recettes.sam_disponible = lambda: False          # pas de SAM : les personnes ne sont pas cherchées ici


class FauxMoteur:
    """Remplace LaMa : la zone transparente est remplie par la couleur moyenne de son bord (comme un fond uni)."""
    def __init__(self):
        self.appels = 0
        self.png = None

    def envoyer_image(self, donnees):
        import io
        self.png = np.asarray(Image.open(io.BytesIO(donnees)).convert("RGBA"))
        return "image.png"

    def executer(self, p, sorties, annuler, progres):
        import io
        self.appels += 1
        rgb, z = self.png[..., :3].copy(), self.png[..., 3] < 128
        bord = cv2.dilate(z.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        bord &= ~z
        rgb[z] = rgb[bord].mean(0).astype(np.uint8)
        t = io.BytesIO()
        Image.fromarray(rgb).save(t, "PNG")
        return [("LaMa", t.getvalue())]


def police(taille):
    for nom in ("arialbd.ttf", "arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()


# une « pochette » : dégradé + un vrai titre en haut (hors zone) ; la zone (ovale au milieu) contient un faux mot
W, H = 1024, 576
y, x = np.mgrid[0:H, 0:W]
fond = np.dstack([60 + x * 120 // W, 90 + y * 80 // H, np.full((H, W), 150)]).astype(np.uint8)
img = Image.fromarray(fond)
d = ImageDraw.Draw(img)
d.text((40, 20), "CALOGERO", font=police(70), fill=(250, 250, 250))
avant = np.asarray(img).copy()
d.text((380, 250), "CHU9987", font=police(80), fill=(250, 250, 250))
avec_faux = np.asarray(img).copy()
zone = np.zeros((H, W), bool)
cv2.ellipse(zone.view(np.uint8), (W // 2, H // 2), (230, 130), 0, 0, 360, 1, -1)

m = FauxMoteur()
propre, bon = inventions.nettoyer(m, avec_faux, zone, None)
Image.fromarray(np.hstack([avec_faux, propre])).save(sortie / "inventions.png")
lt = inventions.lettres_dans(propre, zone)
verifier(m.appels == 1, f"faux mot dans la zone : refait une fois ({m.appels} appel)")
verifier(lt is None, "plus de lettres dans la zone après le contrôle")
verifier(np.abs(propre.astype(int) - avec_faux.astype(int))[~zone].max() == 0, "rien de changé hors de la zone")
haut = (slice(0, 120), slice(0, 600))
verifier((propre[haut] == avant[haut]).all(), "le vrai titre (hors zone) est intact")

m2 = FauxMoteur()
r2, bon2 = inventions.nettoyer(m2, avant, zone, None)
verifier(m2.appels == 0 and r2 is avant, "zone sans texte : proposition rendue telle quelle, pas de calcul")

# faux mot vu dans une matière (mur de pierres, 26/12/2026) : jamais une tache lisse à la place
hasard = np.random.default_rng(4)
bruit = lambda c, f: cv2.GaussianBlur(hasard.normal(0, 1, (600, 900)).astype(np.float32), (0, 0), c) * f
pierre = np.clip(np.array([200, 165, 110], np.float32) + (bruit(3, 160) + bruit(1.2, 40))[..., None], 0, 255).astype(np.uint8)
ou = np.zeros((600, 900), bool)
ou[200:380, 420:500] = True
vraies = inventions.lettres_dans
inventions.lettres_dans = lambda rgb, zone, mots_entiers=False: ou            # lu comme une lettre à chaque passage
r3, _bon3 = inventions.nettoyer(FauxMoteur(), pierre, np.ones((600, 900), bool), None)
lisse = np.full((600, 900, 3), 120, np.uint8)
r4, _bon4 = inventions.nettoyer(FauxMoteur(), lisse, np.ones((600, 900), bool), None)
inventions.lettres_dans = vraies
fin = lambda a: float(np.abs(a.astype(np.float32) - cv2.GaussianBlur(a.astype(np.float32), (0, 0), 3))[230:350, 435:485].mean())
Image.fromarray(np.hstack([pierre, r3])).save(sortie / "pierre.png")
verifier(fin(r3) > 0.7 * fin(pierre), f"dans la pierre : la matière est là ({fin(r3):.1f}, autour {fin(pierre):.1f})")
verifier((r3[~ou] == pierre[~ou]).all(), "autour, rien ne change")
verifier(fin(r4) < 1, "sur un fond lisse : pas de grain ajouté")

# vraie pochette d'essai (si présente) : un mot coupé par la zone n'est pas réinventé dedans
print(f"\n{'TOUT EST JUSTE' if erreurs == 0 else 'ERREURS'} ({erreurs} erreur(s)) ; image : {sortie / 'inventions.png'}")
sys.exit(1 if erreurs else 0)
