"""Titre tout blanc (ou tout noir) sur un fond presque de la même teinte : les lettres exactes (« Abracadabra », 26/12/2026).
Sans moteur ni fenêtre. Usage : essai_lettres_unies.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pixane import fond_auto

erreurs = 0


def ok(cond, texte):
    global erreurs
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    erreurs += not cond


hasard = np.random.default_rng(3)
bosses = cv2.GaussianBlur(hasard.normal(0, 1, (640, 640)).astype(np.float32), (0, 0), 5)[..., None] * 150
tissu = np.clip(205 + bosses + hasard.normal(0, 5, (640, 640, 3)), 0, 238).astype(np.uint8)
police = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 56)


def poser(fond, textes, teinte):
    im, seul = Image.fromarray(fond), Image.new("L", (640, 640), 0)
    for x, y, t in textes:
        ImageDraw.Draw(im).text((x, y), t, font=police, fill=teinte)
        ImageDraw.Draw(seul).text((x, y), t, font=police, fill=255)
    return np.asarray(im).copy(), np.asarray(seul) > 128


def mot(x, y, w, h):
    m = np.zeros((640, 640), bool)
    m[y:y + h, x:x + w] = True
    return m


croix = [(60, 300, "A B R A C A D"), (60, 238, "L"), (60, 362, "D")]
for nom, fond, teinte in (("blanc sur tissu clair", tissu, (255, 255, 255)), ("noir sur tissu sombre", 255 - tissu, (0, 0, 0))):
    rgb, vrai = poser(fond, croix, teinte)
    r = fond_auto.lettres_unies(rgb, [mot(55, 305, 500, 60)])       # le lecteur de texte n'a vu que la ligne
    ok(r is not None, nom + " : trouvé")
    if r is not None:
        prises, surface = (r[0] & vrai).sum() / vrai.sum(), r[0].sum() / vrai.sum()
        ok(prises > 0.98 and surface < 1.8, f"{nom} : {100 * prises:.0f} % des lettres, {surface:.2f} fois leur surface")
        ok((r[0] & vrai)[:300].any() and (r[0] & vrai)[372:].any(), nom + " : lettres oubliées au-dessus et en dessous reprises")
        ok(r[1] == [0], nom + " : le mot n'est plus cherché autrement")
ok(fond_auto.lettres_unies(tissu, [mot(55, 305, 500, 60)]) is None, "tissu sans titre : rien")
rgb, _ = poser(tissu, [(60, 300, "A B C")], (255, 255, 255))
ok(fond_auto.lettres_unies(rgb, [mot(55, 305, 200, 60)]) is None, "trois formes seulement : recherche ordinaire")
rgb, _ = poser(tissu, croix, (200, 40, 40))
ok(fond_auto.lettres_unies(rgb, [mot(55, 305, 500, 60)]) is None, "titre rouge : recherche ordinaire")
print(f"\n{erreurs} erreur(s)")
sys.exit(1 if erreurs else 0)
