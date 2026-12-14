"""IA > Récupérer le fond (Qwen-Image-Edit-2511).
1. Sans moteur : recette, détection des modèles, découpe, objet entouré, remise en place (recalage, zone seule).
2. Avec le vrai moteur (si une photo et son masque sont donnés) : la vraie fenêtre, la sélection posée depuis le
   masque, IA > Récupérer le fond, fenêtre des propositions capturée puis la première choisie, photo enregistrée.
Usage : essai_fond.py dossier_sortie [photo masque.png]"""
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais")
import cv2
import numpy as np

from pixane import fond, recettes

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


# ---------------------------------------------------------------- 1. sans moteur
o = lambda *noms: {"input": {"required": {k: [list(v)] for k, v in noms}}}
infos = {"UnetLoaderGGUF": o(("unet_name", [recettes.FOND_MODELE])),
         "CLIPLoader": o(("clip_name", [recettes.FOND_TEXTE, recettes.DESCRIPTION])),
         "VAELoader": o(("vae_name", [recettes.FOND_VAE])),
         "LoraLoaderModelOnly": o(("lora_name", [recettes.FOND_LORA])),
         "TextEncodeQwenImageEditPlus": {}, "FluxKontextMultiReferenceLatentMethod": {}, "TextGenerate": {},
         "PreviewAny": {}}
recettes.configurer(infos)
verifier(recettes.fond_disponible() and recettes.description_disponible(), "modèles de « Récupérer le fond » vus")
recettes.configurer({k: v for k, v in infos.items() if k != "LoraLoaderModelOnly"})
verifier(not recettes.fond_disponible(), "sans Lightning : pas disponible")
recettes.configurer(infos)
p, s = recettes.recuperer_fond("m.png", "the trash can", (1548, 2283), net=True)
ks = [n for n in p.values() if n["class_type"] == "KSampler"]
verifier(len(s) == recettes.NB_FOND and len({k["inputs"]["seed"] for k in ks}) == recettes.NB_FOND
         and all(k["inputs"]["steps"] == 8 for k in ks), "recette : 2 propositions, 8 étapes, graines différentes")
verifier("Remove the trash can." in p["26"]["inputs"]["prompt"], "consigne : l'objet nommé")
verifier(all(n["inputs"]["width"] == 1548 and n["inputs"]["height"] == 2283 for n in p.values()
             if n["class_type"] == "ImageScale") and any(n["class_type"] == "ImageUpscaleWithModel"
                                                       for n in p.values()), "résultat réagrandi (RealESRGAN) à la taille du morceau")
p, _s = recettes.nommer_objet("e.png")
verifier(p["12"]["class_type"] == "TextGenerate" and "red" in p["12"]["inputs"]["prompt"], "nommer : Qwen3.5, trait rouge")
verifier(fond.nettoyer_nom(' "The trash can."\n') == "The trash can", "nom nettoyé")

H, W = 900, 1200
rng = np.random.default_rng(1)
photo = np.clip(rng.normal(120, 12, (H, W, 3)), 0, 255).astype(np.uint8)
sel = np.zeros((H, W), np.uint8)
sel[300:600, 500:700] = 255
z = fond.zone_elargie(sel)
c = fond.cadre(z)
verifier(c[0] <= 485 and c[0] + c[2] >= 715 and c[2] >= 768 and c[1] + c[3] <= H, f"morceau autour de la zone {c}")
tw, th = fond.taille_envoi(c[2], c[3])
verifier(tw % 16 == 0 and th % 16 == 0 and 0.85e6 < tw * th <= 1024 * 1024, f"morceau envoyé environ 1 Mpx ({tw} × {th})")
e = fond.entoure(photo, z, c)
verifier(((e[..., 0] == 255) & (e[..., 1] == 0)).sum() > 500, "objet entouré de rouge")
# résultat de l'IA : la zone refaite (unie), toute l'image décalée de 12 px et agrandie de 1 % (comme Qwen)
x, y, w, h = c
res = photo[y:y + h, x:x + w].copy()
res[z[y:y + h, x:x + w]] = 120
M = np.float32([[1.01, 0, -12], [0, 1.01, -9]])
res = cv2.warpAffine(res, M, (w, h), borderMode=cv2.BORDER_REFLECT)
out = fond.recoller(photo, res, z, c)
loin = np.ones((H, W), bool)
loin[200:700, 400:800] = False
verifier(np.array_equal(out[loin], photo[loin]), "hors de la zone : la photo n'a pas bougé d'un pixel")
dedans = out[330:570, 530:670].astype(np.float32)
verifier(abs(dedans.mean() - 120) < 4 and 6 < dedans.std() < 20, f"zone refaite, grain reposé (écart {dedans.std():.1f})")
# cadre blanc uni autour de la photo (pochette) : repéré et remis tel quel au recollage
enc = photo.copy()
enc[:8] = 250; enc[-8:] = 250
bu = fond.bordure_unie(enc)
verifier(bu[:8].all() and bu[-8:].all() and not bu[8:-8].any() and not fond.bordure_unie(photo).any(),
         "cadre uni de la photo repéré (et rien sur une photo sans cadre)")
# ombre douce collée à l'objet, que Qwen a enlevée : prise ; le changement de lumière général ne compte pas
o2 = np.full((300, 300, 3), 120, np.uint8)
obj = np.zeros((300, 300), bool); obj[100:200, 100:200] = True
o2[95:205, 95:205] = 80
r2 = np.full((300, 300, 3), 135, np.uint8)                     # Qwen : tout un peu plus clair, ombre partie
op = fond.ombres_proches(o2.astype(np.float32), r2.astype(np.float32), obj)
verifier(op[96, 150] > 0 and op[20, 20] == 0, "ombre douce collée à l'objet prise, pas le reste")
# un objet sombre voisin, changé en ciel par l'IA mais coupé net à la limite de ce qu'elle redessine : pas une ombre
o3 = np.full((300, 300, 3), 180, np.uint8)
o3[40:130, 130:170] = 70                                        # le bas d'un panneau, qui touche l'objet
r3 = np.full((300, 300, 3), 180, np.uint8)
obj3 = np.zeros((300, 300), bool)
obj3[130:260, 60:240] = True
refait = np.zeros((300, 300), bool)
refait[105:285, 35:265] = True
r3[:105] = o3[:105]                                             # hors de la limite : la photo
sans, avec = (fond.ombres_proches(o3.astype(np.float32), r3.astype(np.float32), obj3, refait=x) for x in (None, refait))
verifier(sans[115, 150] > 0 and avec[115, 150] == 0, "objet coupé à la limite du dessin de l'IA : laissé, pas pris pour une ombre")
op = fond.ombres_proches(o2.astype(np.float32), r2.astype(np.float32), obj, refait=np.pad(np.ones((200, 200), bool), 50))
verifier(op[96, 150] > 0, "ombre douce loin de cette limite : toujours prise")
# grain repris large : ce qui change trop l'image n'est pas du grain (traits d'une façade posés sur des panneaux
# lisses) ; un vrai grain large est toujours posé
rng4 = np.random.default_rng(3)
o4 = (170 + rng4.normal(0, 6, (400, 400, 1))).repeat(3, axis=2).astype(np.float32)
r4 = (170 + cv2.GaussianBlur(rng4.normal(0, 60, (400, 400)), (0, 0), 2.5)[..., None]).repeat(3, axis=2).astype(np.float32)
z4 = np.zeros((400, 400), bool)
z4[100:300, 100:300] = True
vrai_grain, pose = fond.grain, {}
for force4 in (4.0, 25.0):
    fond.grain = lambda o, r, z, sig=1.0, bloc=16, f=force4, **k: r if sig == 1.0 else r + f
    pose[force4] = float(np.abs(fond.grain_adapte(o4, r4, z4) - r4)[z4].mean())
fond.grain = vrai_grain
verifier(pose[4.0] > 1 and pose[25.0] == 0, f"grain repris large : posé s'il est léger, refusé s'il raye l'image ({pose})")

# une ombre assombrit sans changer la couleur : un objet voisin d'une autre couleur (des serviettes) reste
o5 = np.full((300, 300, 3), (200, 180, 150), np.uint8)
obj5 = np.zeros((300, 300), bool)
obj5[100:200, 100:200] = True
o5[200:215, 110:150] = (40, 60, 160)                            # une serviette bleue, qui touche l'objet
o5[200:215, 160:195] = (150, 135, 112)                          # son ombre
r5 = np.full((300, 300, 3), (200, 180, 150), np.uint8)
t5 = fond.ombres_proches(o5.astype(np.float32), r5.astype(np.float32), obj5, meme_couleur=True)
verifier(t5[208, 178] > 0 and t5[208, 130] == 0, "sélection à la main : l'ombre enlevée, la serviette à côté gardée")
# photo en noir et blanc : le morceau refait aussi
rng6 = np.random.default_rng(1)
g6 = rng6.integers(60, 200, (300, 300, 1), np.uint8).repeat(3, axis=2)
sort6 = fond.recoller(g6, np.full((300, 300, 3), (120, 128, 150), np.uint8), obj5, (0, 0, 300, 300))
verifier(int((sort6.max(axis=2).astype(int) - sort6.min(axis=2)).max()) <= 1 and not fond.sans_couleur(o5),
         "photo en noir et blanc : pas de couleur dans la partie refaite")

# deux objets choisis, un seul enlevé par l'IA : vu ; les deux enlevés (et l'image décalée de 2 px) : fini
rng7 = np.random.default_rng(5)
sol7 = cv2.GaussianBlur(rng7.integers(90, 160, (400, 400, 3), np.uint8), (0, 0), 2)
o7 = sol7.copy()
for x7 in (60, 220):
    o7[120:280, x7:x7 + 120] = cv2.resize(rng7.integers(0, 255, (16, 12, 3), np.uint8), (120, 160), interpolation=0)
z7 = np.zeros((400, 400), bool)
z7[115:285, 55:345] = True
un7 = o7.copy()
un7[120:280, 60:180] = sol7[120:280, 60:180]
part7 = lambda r, z=z7: fond.part_restee(fond.objet_reste(o7, r, z), z)
verifier(part7(un7) > fond.OBJET_RESTE and part7(np.roll(un7, 2, 1)) > fond.OBJET_RESTE
         and part7(np.roll(sol7, 2, 1)) < 0.05,
         f"objet choisi resté : vu ({part7(un7):.0%}) ; tout enlevé : fini ({part7(np.roll(sol7, 2, 1)):.0%})")

# sélection large autour d'un seul objet bien enlevé : le décor gardé autour n'est pas un reste
decor8 = cv2.resize(rng7.integers(0, 255, (40, 40, 3), np.uint8), (400, 400), interpolation=0)
o8 = decor8.copy()
o8[150:250, 150:250] = cv2.resize(rng7.integers(0, 255, (10, 10, 3), np.uint8), (100, 100), interpolation=0)
z8 = np.zeros((400, 400), bool)
z8[125:275, 125:275] = True
v8 = fond.part_restee(fond.objet_reste(o8, decor8, z8), z8)
verifier(v8 < fond.OBJET_RESTE, f"sélection large, objet enlevé : pas relancé ({v8:.0%})")

# quelques oiseaux dans un ciel uni : jamais recopiés avec le grain dans la partie refaite (parasol, 14/12/2026)
ciel9 = np.clip(150 + rng7.normal(0, 2.5, (400, 400, 3)), 0, 255).astype(np.float32)
for y9, x9 in ((60, 70), (70, 200), (90, 320), (200, 60), (210, 340), (320, 80), (330, 210), (340, 330)):
    ciel9[y9:y9 + 2, x9:x9 + 3] -= 45
z9 = np.zeros((400, 400), bool)
z9[130:270, 130:270] = True
lisse9 = np.full_like(ciel9, 149)              # aussi sombre que les morceaux avec un oiseau : choisis en premier
creux9 = float(149 - fond.grain(ciel9, lisse9, z9)[140:260, 140:260].min())
force9 = float(fond.grain(ciel9, lisse9, z9)[140:260, 140:260].std())
verifier(creux9 < 20 and force9 > 1.2, f"grain remis sans recopier les oiseaux (creux {creux9:.0f}, force {force9:.1f})")

# ---------------------------------------------------------------- 2. avec le vrai moteur
if len(sys.argv) >= 4:
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication
    from pixane.dialogues import ChoixResultat
    from pixane.document import FORMAT_IMAGE, tableau
    from pixane.fenetre import Fenetre
    app = QApplication(sys.argv)
    f = Fenetre()
    f.resize(1500, 950)
    f.show()
    f.charger(sys.argv[2])
    m = cv2.imread(sys.argv[3], 0)
    from pixane.document import qimage_rgba
    from pixane.document import COULEUR_SELECTION
    sel = f.doc.selection
    from PySide6.QtGui import QImage, QPainter
    msk = np.ascontiguousarray(np.dstack([np.zeros_like(m)] * 3 + [m]))
    p = QPainter(sel)
    p.setCompositionMode(QPainter.CompositionMode_Source)
    p.drawImage(0, 0, qimage_rgba(msk).convertToFormat(sel.format()))
    p.end()
    f.doc.change.emit()
    from pixane.document import masque
    verifier(abs(int((masque(f.doc.selection) > 127).sum()) - int((m > 127).sum())) < 50, "sélection posée")
    debut = time.time()
    etat = {"choix": False}
    original = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()

    def surveiller():
        if not etat.get("lance"):
            if f.moteur.etat == "prêt":
                print(f"moteur prêt en {time.time() - debut:.0f} s", flush=True)
                etat["lance"] = time.time()
                f.ia_recuperer_fond()
            elif time.time() - debut > 600:
                verifier(False, "moteur prêt en moins de 10 min")
                app.quit()
                return
        for d in app.topLevelWidgets():
            if isinstance(d, ChoixResultat) and d.isVisible() and len(getattr(d, "images", [])) >= recettes.NB_FOND \
                    and not etat["choix"]:
                etat["choix"] = True
                print(f"{len(d.images)} propositions en {time.time() - etat['lance']:.0f} s", flush=True)
                for k in range(len(d.images)):
                    d.vignettes.setCurrentRow(k)
                    app.processEvents()
                    d.grab().save(str(sortie / f"propositions_{k}.png"))
                    d.images[k].save(str(sortie / f"proposition_{k}.png"))
                d.vignettes.setCurrentRow(0)
                QTimer.singleShot(300, d.accept)
                QTimer.singleShot(3000, fin)
                return
        if time.time() - debut > 1500:
            verifier(False, "propositions en moins de 25 min")
            app.quit()
            return
        QTimer.singleShot(500, surveiller)

    def fin():
        app.processEvents()
        apres = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
        change = np.any(apres != original, axis=2)
        dans = (cv2.dilate((m > 127).astype(np.uint8), np.ones((121, 121), np.uint8)) > 0)
        verifier(change[m > 127].mean() > 0.9, f"objet remplacé ({change[m > 127].mean():.0%} de ses pixels)")
        verifier(change[~dans].mean() < 0.02, f"le reste de la photo intact ({change[~dans].mean():.2%} changé loin)")
        f.grab().save(str(sortie / "fenetre_apres.png"))
        cv2.imwrite(str(sortie / "resultat.png"), cv2.cvtColor(apres, cv2.COLOR_RGBA2BGR))
        f.doc.modifie = False
        f.moteur.arreter()
        app.quit()

    QTimer.singleShot(1000, surveiller)
    app.exec()

print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)))
sys.exit(1 if erreurs else 0)
