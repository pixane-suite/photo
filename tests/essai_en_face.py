"""Image redessinée par l'IA remise en face de la photo (fond.en_face), sans moteur IA : décalages, zooms et autre lumière.
Usage : essai_en_face.py [photo] ; sinon une image dessinée ici."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from pixane import fond
from pixane.creation import garder_teint

erreurs = 0


def verifier(ok, t):
    global erreurs
    erreurs += not ok
    print(("ok    " if ok else "ÉCHEC ") + t)


if len(sys.argv) > 1:
    photo = cv2.cvtColor(cv2.imdecode(np.fromfile(sys.argv[1], np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
else:
    al = np.random.default_rng(3)
    photo = np.full((900, 1400, 3), (120, 180, 220), np.uint8)
    for _ in range(60):
        x, y = int(al.integers(0, 1400)), int(al.integers(350, 900))
        cv2.circle(photo, (x, y), int(al.integers(15, 90)), [int(v) for v in al.integers(0, 255, 3)], -1, cv2.LINE_AA)
H, W = photo.shape[:2]
ciel = np.zeros((H, W), bool)
ciel[: int(H * 0.25)] = True
bord = np.zeros((H, W), bool)
bord[60:-60, 60:-60] = True
for dx, dy, z in ((0, 0, 1), (6, -4, 1), (18, 10, 1), (-14, 0, 1.02), (25, -12, 0.98), (8, 8, 1.035)):
    M = np.float32([[z, 0, dx + (1 - z) * W / 2], [0, z, dy + (1 - z) * H / 2]])
    for nom, lumiere in (("même lumière", lambda i: i), ("soir", lambda i: np.clip(i * np.float32([0.8, 0.55, 0.4]) + 10, 0, 255).astype(np.uint8))):
        ia = lumiere(cv2.warpAffine(photo, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))
        if nom == "soir":
            ia = ia.copy()
            ia[: int(H * 0.22)] = (230, 120, 60)
        ref = lumiere(photo).astype(np.int16)
        zone = bord & ~(ciel if nom == "soir" else np.zeros_like(ciel))
        e = lambda i: float(np.percentile(np.abs(i.astype(np.int16) - ref).max(axis=2)[zone], 99))
        r = fond.en_face(photo, ia, ciel if nom == "soir" else None)
        verifier(e(r) <= max(12, 0.35 * e(ia)) if (dx, dy, z) != (0, 0, 1) else e(r) < 6,
                 f"{nom}, décalé de {dx},{dy}, zoom {z} : écart {e(ia):.0f} -> {e(r):.0f}")
        if nom != "soir":
            t = garder_teint(photo, r)
            verifier(e(t) < 14, f"  puis teint gardé : écart {e(t):.0f}")
autre = np.random.default_rng(1).integers(0, 255, (H, W, 3), dtype=np.uint8)
verifier(np.array_equal(fond.en_face(photo, autre), autre), "image sans rapport : laissée telle quelle")
uni = np.full_like(photo, 90)
verifier(np.array_equal(fond.en_face(uni, uni.copy()), uni), "image unie : rien, pas d'erreur")
# Remplacer le ciel : le sujet redessiné un peu à côté ne laisse pas de double contour dans le ciel
from pixane.ia_photo import composer_ciel  # noqa: E402
yy, xx = np.mgrid[0:600, 0:900].astype(np.float32)
bleu, soir = (np.dstack([a + b * yy, c + d * yy, e + 0 * yy]) for a, b, c, d, e in ((90, .1, 150, .1, 220), (240, -.1, 140, .05, 90)))
tete = lambda dx: np.uint8(((xx - 450 - dx) / 150) ** 2 + ((yy - 260) / 245) ** 2 < 1)
t0, t1 = tete(0), tete(-7)
vieux = np.where(t0[..., None] > 0, 60, bleu).astype(np.uint8)
neuf = np.where(t1[..., None] > 0, 60, soir).astype(np.uint8)
sam = cv2.GaussianBlur((1 - t0).astype(np.float32), (0, 0), 1)
r = composer_ciel(vieux, neuf, sam, sam)
net = cv2.dilate(t0, np.ones((7, 7), np.uint8)) == 0
e = np.abs(r.astype(np.float32) - soir).max(axis=2)[net]
verifier(np.percentile(e, 99.9) < 20, f"ciel remplacé : pas de double contour (écart {np.percentile(e, 99.9):.0f})")
# Coloriser : la couleur de l'IA, décalée ou zoomée, se pose sans liseré au bord des formes ; la lumière reste celle de la photo
from pixane.ia_photo import ActionsPhotoIA  # noqa: E402
lab = lambda i: cv2.cvtColor(np.ascontiguousarray(i).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
gris = np.dstack([cv2.cvtColor(photo, cv2.COLOR_RGB2GRAY)] * 3)
pres = cv2.dilate(cv2.Canny(gris[..., 0], 60, 120), np.ones((15, 15), np.uint8)) > 0
pres &= bord
for dx, dy, z in ((0, 0, 1), (8, -6, 1), (-14, 0, 1.02), (8, 8, 0.975)):
    M = np.float32([[z, 0, dx + (1 - z) * W / 2], [0, z, dy + (1 - z) * H / 2]])
    ia = cv2.warpAffine(photo, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    r = ActionsPhotoIA._couleur_seule(gris, ia)
    juste = ActionsPhotoIA._couleur_seule(gris, photo)           # la même, sans décalage
    e = float(np.abs(lab(r) - lab(juste))[..., 1:].max(axis=2)[pres].mean())
    verifier(e < 3, f"Coloriser, IA décalée de {dx},{dy}, zoom {z} : liseré {e:.1f}")
    lum = float(np.abs(lab(r)[..., 0] - lab(gris)[..., 0])[pres].mean())
    verifier(lum < 2.5, f"  lumière de la photo gardée (écart {lum:.1f})")
# un morceau seulement (sélection) : remis en face d'après ce morceau, le reste de la photo ne bouge pas
from types import SimpleNamespace  # noqa: E402
from pixane import modifier_ia  # noqa: E402
from pixane.document import FORMAT_IMAGE, qimage_rgba, tableau  # noqa: E402
x, y, l, h = 300, 350, 500, 400
plein = lambda i: np.dstack([i, np.full(i.shape[:2], 255, np.uint8)])
ia = gris.copy()
ia[y:y + h, x:x + l] = cv2.warpAffine(photo[y:y + h, x:x + l], np.float32([[1, 0, 7], [0, 1, -5]]), (l, h), borderMode=cv2.BORDER_REFLECT)
modifier_ia.image_complete = lambda prep, img: img
r = tableau(ActionsPhotoIA._kontext_fini(SimpleNamespace(rect=(x, y, l, h)), qimage_rgba(np.ascontiguousarray(plein(ia))), plein(gris),
                                         ActionsPhotoIA._couleur_seule).convertToFormat(FORMAT_IMAGE))[..., :3]
dans = np.zeros((H, W), bool)
dans[y + 12:y + h - 12, x + 12:x + l - 12] = True
e = float(np.abs(lab(r) - lab(juste))[..., 1:].max(axis=2)[dans & pres].mean())
verifier(e < 3, f"Coloriser une sélection, IA décalée : liseré {e:.1f}")
dans[y:y + h, x:x + l] = True
verifier(np.array_equal(r[~dans], gris[~dans]), "  le reste de la photo ne change pas")
print("TOUT EST JUSTE" if not erreurs else f"{erreurs} ERREUR(S)")
sys.exit(bool(erreurs))
