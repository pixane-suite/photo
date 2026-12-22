"""Halo d'un néon pris dans la sélection d'Effacer (halo.py, 22/12/2026). Sans moteur ni fenêtre."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from pixane.halo import halo

erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


rng = np.random.default_rng(1)
H, W = 400, 600
fond = np.full((H, W, 3), (12, 14, 20), np.float32) + rng.normal(0, 1.5, (H, W, 3))
# néon rose : trait vif + lueur large qui s'éteint
trait = np.zeros((H, W), np.uint8)
cv2.putText(trait, "NEON", (170, 230), cv2.FONT_HERSHEY_SIMPLEX, 3.0, 255, 9)
trait = trait.astype(np.float32) / 255
lueur = cv2.GaussianBlur(trait, (0, 0), 14) * 4
img = fond + np.clip(lueur, 0, 1)[..., None] * np.array([230, 60, 150]) + trait[..., None] * np.array([255, 200, 230])
# objet texturé (aile) collé à la zone, à gauche : ne doit pas être pris
aile = np.zeros((H, W), bool)
aile[150:260, 110:160] = True
img[aile] = np.array([30, 70, 160]) + rng.normal(0, 25, (int(aile.sum()), 3))
img = np.clip(img, 0, 255).astype(np.uint8)
zone = np.zeros((H, W), bool)
zone[150:260, 160:460] = True                     # serrée sur les lettres : la lueur dépasse
h = halo(img, zone)
ok(h is not None and h.sum() > 2000, f"néon sur fond sombre : halo trouvé ({0 if h is None else int(h.sum())} px)")
if h is not None:
    ok(not (h & zone).any(), "le halo est hors de la zone")
    ok((h & aile).sum() < 0.05 * aile.sum(), f"l'objet texturé d'à côté n'est pas pris ({int((h & aile).sum())} px)")
    reste = np.clip(lueur, 0, 1) > 0.15
    ok((reste & ~zone & ~aile & ~h).sum() < 0.25 * (reste & ~zone & ~aile).sum(),
       "presque toute la lueur visible est prise")
# même chose sur un fond clair (titre sur une photo de jour) : rien
clair = np.clip(img.astype(np.int32) + 150, 0, 255).astype(np.uint8)
ok(halo(clair, zone) is None, "fond clair : pas de halo")
# texte net sans lueur sur fond sombre : rien
net = np.clip(fond + trait[..., None] * 230, 0, 255).astype(np.uint8)
h2 = halo(net, zone)
ok(h2 is None or h2.sum() < 300, f"texte sans lueur : pas de halo ({0 if h2 is None else int(h2.sum())} px)")
# sélection vide ou énorme : rien
ok(halo(img, np.zeros((H, W), bool)) is None, "sélection vide : rien")
ok(halo(img, np.ones((H, W), bool)) is None, "sélection de toute l'image : rien")
print("ERREURS :", len(erreurs) or "aucune")
sys.exit(1 if erreurs else 0)
