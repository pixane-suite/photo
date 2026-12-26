"""Agrandir, sans moteur : détection des bords abîmés (cadre, liseré, bord flou, bandes unies ; pas de fausse
alerte sur un ciel en dégradé ou une photo saine) et raccord (bandes plus claires de Flux retirées dans les fonds
unis, dessins de Flux gardés, original intact), tourbillons de Flux lissés, proposition « Fond prolongé »
(sans IA). Usage : essai_raccord.py"""
import io
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image, ImageFilter

from pixane.raccord import finaliser, fond_prolonge, lisere_auto, lisser_tourbillons, preparer, retirer_bandes

erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte)
    if not cond:
        erreurs.append(texte)


rng = np.random.default_rng(1)
H, W = 600, 800
yy, xx = np.mgrid[0:H, 0:W]
base = (np.sin(xx / 9) * np.cos(yy / 13) * 40 + 120 + rng.normal(0, 6, (H, W))).clip(0, 255)


def rgb(a):
    return np.dstack([a, a * 0.9, a * 0.8]).clip(0, 255).astype(np.uint8)


# ------------------------------------------------------------ détection
verifier(lisere_auto(rgb(base)) == (0, 0, 0, 0), "photo saine : aucun bord")
f = base.copy()
f[:12], f[-12:], f[:, :12], f[:, -12:] = 20, 20, 20, 20
verifier(lisere_auto(rgb(f)) == (12, 12, 12, 12), f"cadre foncé de 12 px ({lisere_auto(rgb(f))})")
f = base.copy()
f[:3] = 250
verifier(lisere_auto(rgb(f)) == (3, 0, 0, 0), "liseré clair de 3 px")
verifier(lisere_auto(rgb(base * 0.3 + yy / H * 160)) == (0, 0, 0, 0), "ciel en dégradé : pas un bord")
im = Image.fromarray(rgb(base))
flou = np.asarray(im.filter(ImageFilter.GaussianBlur(4)))
g = np.asarray(im).copy()
g[:15], g[:, -15:] = flou[:15], flou[:, -15:]
verifier(lisere_auto(g) == (15, 0, 0, 15), f"bord flou de 15 px ({lisere_auto(g)})")
f = base.copy()
f[-15:] = 188
verifier(lisere_auto(rgb(f))[1] == 15, "barre blanche unie en bas (miniature YouTube)")
b = io.BytesIO()
Image.fromarray(rgb(base)).resize((400, 300)).save(b, "JPEG", quality=60)
verifier(lisere_auto(np.asarray(Image.open(b).convert("RGB"))) == (0, 0, 0, 0), "JPEG réduit : pas de fausse alerte")

# ------------------------------------------------------------ raccord : fond uni + bandes claires de Flux
h, w = 400, 400
fond = np.dstack([np.full((h, w), 10.0), np.full((h, w), 20.0), 40 + np.arange(h)[:, None] * 0.3 * np.ones((1, w))])
orig = (fond + rng.normal(0, 1.5, fond.shape)).clip(0, 255).astype(np.uint8)
png, geo, o2 = preparer(orig, 0, 0, 50, 50, enlever_lisere=False)
Wt, Ht = geo.travail
mh, mb, mg, md = geo.marges
# faux Flux : l'original prolongé, plus clair de 4 niveaux et avec des bandes verticales, et un objet net à gauche
toile = np.asarray(Image.fromarray(orig).resize((Wt, round(Wt * h / (w + mg + md))))).astype(np.float32)
pad = np.pad(toile, ((0, 0), (round(mg * Wt / geo.taille[0]),) * 2, (0, 0)), mode="edge")
flux = np.asarray(Image.fromarray(pad.clip(0, 255).astype(np.uint8)).resize((Wt, Ht))).astype(np.float32)
xs = np.arange(Wt)[None, :, None]
dehors = (xs < mg * Wt / geo.taille[0]) | (xs > (mg + w) * Wt / geo.taille[0])
flux = flux + dehors * (4 + 3 * np.sin(xs / 30.0))
flux[10:50, 20:60] = [220, 180, 40]                                # objet dessiné par Flux (net)
flux = flux.clip(0, 255).astype(np.uint8)
R = finaliser(o2, flux, geo).astype(np.float32)
verifier(np.abs(R[:, mg + 30:mg + w - 30] - orig[:, 30:w - 30]).max() < 1, "l'original reste intact")
gauche = R[200:380, 5:mg - 10, 2].mean(axis=0)
droite = R[200:380, mg + w + 10:-5, 2].mean(axis=0)
bord = orig[200:380, :20, 2].mean()
verifier(abs(gauche.mean() - bord) < 1.5 and abs(droite.mean() - bord) < 1.5,
         f"fond ajouté au niveau de l'original ({gauche.mean():.1f} / {droite.mean():.1f} pour {bord:.1f})")
# bandes de Flux : 6 niveaux d'écart ; il en reste moins de la moitié (le grain de l'original vaut déjà ~1)
verifier(np.ptp(gauche) < 3 and np.ptp(droite) < 3,
         f"bandes réduites de plus de moitié (écart {np.ptp(gauche):.1f} / {np.ptp(droite):.1f}, au lieu de 6)")
k = geo.taille[0] / Wt
objet = R[int(18 * k):int(42 * k), int(28 * k):int(52 * k)].mean(axis=(0, 1))
verifier(objet[0] > 180 and objet[2] < 90, f"l'objet dessiné par Flux est gardé ({objet.round(0)})")

# ------------------------------------------------------------ tourbillons de Flux (fond uni ajouté)
rt = np.random.default_rng(3)
Ht2, Wt2 = 300, 900
yy2, xx2 = np.mgrid[0:Ht2, 0:Wt2].astype(np.float32)
fond2 = 30 + yy2 * 0.15                                             # dégradé de haut en bas
tourb = 2.0 * np.sin(xx2 / 23) * np.cos(yy2 / 17)                  # tourbillons de 2 niveaux
grain = rt.normal(0, 1.0, (Ht2, Wt2))
I = np.repeat((fond2 + grain)[:, :, None], 3, axis=2).astype(np.float32)
I[:, :300] += tourb[:, :300, None]
I[:, 600:] += tourb[:, 600:, None]
I[100:130, 100:130] += 60                                           # une étoile nette dans l'ajout : gardée
L = lisser_tourbillons(I.copy(), (0, 0, 300, 300), (300, 0, 300, Ht2), 20)
mi = lambda a: float((a - fond2[150:290, 20:260, None]).std())
avant, apres = mi(I[150:290, 20:260]), mi(L[150:290, 20:260])
verifier(apres < avant * 0.75, f"tourbillons atténués ({avant:.2f} -> {apres:.2f}, grain gardé)")
verifier(abs(L[150:290, 20:260, 0].mean() - I[150:290, 20:260, 0].mean()) < 0.5, "dégradé gardé")
verifier(L[105:125, 105:125].mean() > fond2[105:125, 105:125].mean() + 50, "l'étoile nette est gardée")
verifier(np.abs(L[:, 300:600] - I[:, 300:600]).max() < 1e-3, "la photo n'est pas touchée")

# ------------------------------------------------------------ « Fond prolongé » (sans IA)
_png, geo2, o3 = preparer(orig, 0, 0, 50, 50, enlever_lisere=False)
F = fond_prolonge(o3, geo2)
verifier(F is not None and F.shape == (geo2.taille[1], geo2.taille[0], 3), "fond uni : Fond prolongé proposé")
if F is not None:
    mh2, mb2, mg2, md2 = geo2.marges
    verifier(np.array_equal(F[:, mg2:mg2 + w], o3), "l'original reste intact")
    g2 = F[:, 5:mg2 - 5].astype(np.float32)
    ligne = o3[:, :10].astype(np.float32).mean(axis=1)            # niveau de chaque ligne au bord
    verifier(np.abs(g2.mean(axis=1) - ligne).max() < 2.5, "le dégradé continue, ligne par ligne")
    verifier(0.5 < float(g2[:, :, 2].std(axis=1).mean()) < 3.0, "grain présent, du même ordre que la photo")
objet = orig.copy()
objet[150:250, :60] = [230, 200, 30]                                # un objet touche le bord gauche
_png, geo3, o4 = preparer(objet, 0, 0, 50, 50, enlever_lisere=False)
verifier(fond_prolonge(o4, geo3) is None, "objet au bord : pas de Fond prolongé (il serait étiré)")

# ------------------------------------------------------------ matière (herbe) : ni lissée, ni plus plate que la photo
from pixane.raccord import _bandes_detail, _flou, renforcer_matiere
r5 = np.random.default_rng(5)
brins = _flou(r5.standard_normal((400, 700, 1)).astype(np.float32), 1.6)[:, :, 0]
brins = brins / brins.std()
vert = np.array([40.0, 80.0, 8.0], np.float32)


def herbe(force):
    return (vert * (1 + (brins * force / 60))[:, :, None]).astype(np.float32)


R5 = herbe(6.0)
R5[:, 400:] = herbe(2.2)[:, 400:]                                   # l'ajout de Flux : plus plat
avant5 = R5.copy()
m5, o5 = (0, 0, 0, 300), (0, 0, 400, 400)
fin5 = lambda a, x0, x1: float(_bandes_detail(a)[1][:, x0:x1].std())
L5 = lisser_tourbillons(R5.copy(), m5, o5, 24)
verifier(fin5(L5, 450, 690) > 0.93 * fin5(avant5, 450, 690), "herbe sombre : pas lissée comme un fond uni")
G5 = renforcer_matiere(L5.copy(), m5, o5, herbe(6.0)[:, :400], 24)
verifier(1.4 * fin5(L5, 450, 690) < fin5(G5, 450, 690) < 1.1 * fin5(avant5, 20, 380),
         f"herbe de l'ajout renforcée ({fin5(L5, 450, 690):.2f} -> {fin5(G5, 450, 690):.2f}, "
         f"photo {fin5(avant5, 20, 380):.2f})")
verifier(np.abs(G5[:, 450:].mean(axis=(0, 1)) - avant5[:, 450:].mean(axis=(0, 1))).max() < 1, "teinte moyenne gardée")
verifier(np.array_equal(G5[:, :400], L5[:, :400]), "la photo n'est pas touchée")
uni5 = R5.copy()
uni5[:, 400:] = vert + r5.normal(0, 0.8, (400, 300, 1))
verifier(np.abs(renforcer_matiere(uni5.copy(), m5, o5, R5[:, :400], 24) - uni5).mean() < 0.15,
         "fond uni à côté de l'herbe : rien à renforcer")
autre5 = R5.copy()
autre5[:, 400:] = herbe(2.2)[:, 400:] + [90, 20, 90]
verifier(np.abs(renforcer_matiere(autre5.copy(), m5, o5, R5[:, :400], 24) - autre5).mean() < 0.15,
         "autre couleur que la photo : pas touchée")

# ------------------------------------------------------------ trame de Flux (lignes répétées tous les 16 px)
from pixane.raccord import PIXELS_PLEINS, _garder_matiere, detramer
fond6 = np.clip(60 + r5.normal(0, 2, (480, 640, 1)) + np.array([0, 30, -20]), 0, 255)
fond6[100:300, 200:260] += 90                                        # un objet
trame6 = 3 * (np.arange(640) % 16 == 0)[None, :, None]
avec6 = np.clip(fond6 + trame6, 0, 255).astype(np.uint8)
sans6 = detramer(avec6).astype(float)
prof = lambda a: float(np.ptp(a[320:, 16:624].mean(axis=(0, 2)).reshape(-1, 16).mean(0)))
verifier(prof(avec6.astype(float)) > 2.5 and prof(sans6) < 0.7, f"trame retirée ({prof(avec6.astype(float)):.1f} -> {prof(sans6):.1f})")
verifier(np.abs(sans6[100:300, 200:260] - fond6[100:300, 200:260]).mean() < 1.5, "objet et grain gardés")
verifier(np.abs(detramer(fond6.astype(np.uint8)).astype(float) - fond6.astype(np.uint8)).mean() < 0.6,
         "image sans trame : presque rien ne change")
h7 = herbe(2.2)
ok7 = _garder_matiere(h7, np.broadcast_to(h7.mean(axis=(0, 1)), h7.shape).astype(np.float32))
verifier(ok7.max() < 0.1, "herbe effacée par RealESRGAN : agrandissement simple gardé")
verifier(_garder_matiere(h7, h7).min() > 0.9, "RealESRGAN utilisé là où il n'efface rien")
_p, g7, _o = preparer(np.zeros((1080, 960, 3), np.uint8), 0, 0, 50, 50, enlever_lisere=False, pixels=PIXELS_PLEINS)
verifier(g7.travail == (1920, 1088), f"pleine définition : dessiné à la taille de la photo {g7.travail}")

# ------------------------------------------------------------ écart de ton dans une matière (mer, 26/12/2026)
import cv2


def mer(graine, force):
    v = cv2.GaussianBlur(np.random.default_rng(graine).normal(0, 1, (480, 960)).astype(np.float32), (0, 0), sigmaX=7, sigmaY=2)
    return np.array([20, 85, 150], np.float32) + v[..., None] / v.std() * force * np.array([0.6, 0.9, 1.0], np.float32)


for nom, force, objet in (("mer agitée", 22, False), ("mer calme", 6, False), ("mer et objet blanc au bord", 22, True)):
    sans = 0.0                                             # référence : le même ajout, sans décalage
    for ton in (0, -15, 8):
        o8 = np.clip(mer(1, force)[:, 240:720], 0, 255).astype(np.uint8)
        f8 = mer(2, force) + ton
        if objet:
            f8[160:280, 200:320] = 250
        _p, g8, _o = preparer(o8, haut=0, bas=0, gauche=50, droite=50, enlever_lisere=False)
        L8, H8 = g8.taille
        r8 = finaliser(o8, np.clip(cv2.resize(f8, g8.travail), 0, 255).astype(np.uint8), g8).astype(float)
        reste = float(r8[:, L8 - g8.marges[3] + 20:L8 - 20].mean()) - sans
        if ton == 0:
            sans = reste
            continue
        verifier(abs(reste) < 2.5, f"{nom}, ajout décalé de {ton:+d} : reste {reste:+.1f}")

print()
print("ÉCHECS :" if erreurs else "Tout est bon.", *erreurs, sep="\n  ")
sys.exit(1 if erreurs else 0)
