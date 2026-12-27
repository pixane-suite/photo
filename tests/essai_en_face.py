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
print("TOUT EST JUSTE" if not erreurs else f"{erreurs} ERREUR(S)")
sys.exit(bool(erreurs))
