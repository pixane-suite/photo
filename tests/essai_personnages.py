"""Agrandir : pas de personnage inventé (analyse, reprises, description, foule), avec un faux moteur ; couture du raccord.
Usage : essai_personnages.py   (le moteur n'est pas démarré)"""
import io
import sys
import threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image

from pixane import personnages as p, recettes
from pixane.raccord import couture

erreurs = []


def verifier(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


# ------------------------------------------------------------ description
verifier(not p.demandes("", "") and not p.demandes("un ciel nuageux, de l'herbe", ""), "décor seul : pas demandé")
verifier(all(p.demandes(t) for t in ("une foule", "deux Hommes au loin", "a crowd", "des joueurs", "un garçon")),
         "personnages demandés (français, anglais)")
verifier(not p.demandes("Stands filled with spectators.", "Stands filled with spectators."),
         "mots de « Décrire » : pas une demande")
verifier(p.demandes("Stands filled with spectators and a woman.", "Stands filled with spectators."),
         "mot ajouté à la description automatique : demandé")

# ------------------------------------------------------------ analyse
H, W = 400, 600
photo = np.zeros((H, W), bool)
photo[:, :350] = True


def bloc(y0, y1, x0, x1):
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m


verifier(p.a_retirer([bloc(50, 350, 100, 200)], photo) is None, "personnage de la photo : gardé")
verifier(p.a_retirer([bloc(50, 350, 300, 400)], photo) is None, "personnage coupé par le bord : continué")
z = p.a_retirer([bloc(50, 350, 100, 200), bloc(100, 350, 450, 520)], photo)
verifier(z is not None and z[200, 480] and not z[200, 150], "personnage inventé : trouvé")
verifier(p.a_retirer([bloc(100, 105, 450, 452)], photo) is None, "tache minuscule : ignorée")
foule = [bloc(200, 260, 10 + 40 * i, 40 + 40 * i) for i in range(6)]
verifier(p.a_retirer(foule + [bloc(200, 265, 400, 430), bloc(200, 250, 450, 480)], photo) is None, "foule continuée")
z = p.a_retirer(foule + [bloc(200, 265, 400, 430), bloc(20, 380, 480, 580)], photo)
verifier(z is not None and z[300, 500] and not z[230, 410], "foule : un grand personnage de plus est retiré")
verifier(not any(p.demandes(t) for t in ("dark forest, no people", "mer calme, sans personnage", "empty street without anybody or people")),
         "« no people », « sans personnage » : pas une demande")
z = p.a_retirer(foule + [bloc(200, 265, 400, 430)], photo, decor=True)
verifier(z is not None and z[230, 410] and not z[230, 20], "décor seul demandé : la foule n'est pas continuée")
groupe = [bloc(100, 380, 10 + 60 * i, 60 + 60 * i) for i in range(5)]
z = p.a_retirer(groupe + [bloc(100, 380, 420, 480)], photo)
verifier(z is not None and z[300, 450] and not z[300, 30], "groupe de 5 musiciens : pas de sixième")
c = p.cadres(bloc(100, 350, 450, 520) | bloc(10, 60, 370, 390), photo)
verifier(c[330, 540] and not c[:, :350].any() and not c[200, 400], "cadre autour de chacun, jamais dans la photo")

# ------------------------------------------------------------ reprises, avec un faux moteur
fond = np.full((H, W, 3), 90, np.uint8)


def avec_homme():
    a = fond.copy()
    a[100:350, 450:520] = 250
    return a


class FauxMoteur:
    """Trouve comme personnage tout ce qui est blanc ; redessine selon la liste `suite`."""

    def __init__(self, suite):
        self.suite, self.redessins, self.images = list(suite), [], {}

    def envoyer_image(self, png):
        n = str(len(self.images))
        self.images[n] = png
        return n

    def executer(self, prompt, sorties, annuler, progres=None, nb=1):
        t = io.BytesIO()
        if prompt["k"] == "chercher":
            a = np.asarray(Image.open(io.BytesIO(self.images[prompt["image"]])).convert("L"))
            Image.fromarray((a > 200).astype(np.uint8) * 255).save(t, "PNG")
        else:
            self.redessins.append(np.asarray(Image.open(io.BytesIO(self.images[prompt["image"]])))[:, :, 3])
            Image.fromarray(self.suite.pop(0)).save(t, "PNG")
        return [("x", t.getvalue())]


recettes.personnages = lambda image: ({"k": "chercher", "image": image}, {})
recettes.supprimer = lambda image: ({"k": "agrandir", "image": image}, {})
recettes.agrandir = lambda image, nb=1, texte="": ({"k": "agrandir", "image": image}, {})
png = p._png(fond, ~photo)
ev = threading.Event()
m = FauxMoteur([])
r, bon = p.controler(m, fond, png, ev)
verifier(r is fond and bon and not m.redessins, "personne : rien n'est refait")
m = FauxMoteur([fond])
r, bon = p.controler(m, avec_homme(), png, ev)
verifier(bon and r.max() < 100 and len(m.redessins) == 1 and (m.redessins[0][:, :350] == 255).all()
         and m.redessins[0][200, 480] == 0 and m.redessins[0][200, 390] == 255, "redessiné seulement autour de lui")
m = FauxMoteur([avec_homme(), fond])
r, bon = p.controler(m, avec_homme(), png, ev)
verifier(bon and r.max() < 100 and len(m.redessins) == 2 and (m.redessins[1][:, 350:] == 0).all(),
         "revenu : tout l'ajout est refait")
m = FauxMoteur([avec_homme(), avec_homme(), avec_homme()])
r, bon = p.controler(m, avec_homme(), png, ev)
verifier(not bon and len(m.redessins) == 2, "toujours là après deux reprises : écartée, sans LaMa (il serait flou)")


def homme(a, y0, y1, x0, x1):
    a = a.copy()
    a[y0:y1, x0:x1] = 250
    return a


reste1 = homme(np.full((H, W, 3), 70, np.uint8), 150, 250, 450, 500)          # reprise 1 : il en reste un tiers
m = FauxMoteur([reste1, np.full((H, W, 3), 50, np.uint8)])
r, bon = p.controler(m, avec_homme(), png, ev)
verifier(bon and len(m.redessins) == 2 and m.redessins[1][200, 480] == 0 and m.redessins[1][20, 580] == 255
         and m.redessins[1][340, 480] == 255 and r[340, 480, 0] == 70 and r[200, 480, 0] == 50 and r[20, 580, 0] == 90,
         "il en reste moins de la moitié : seul cet endroit est refait, sur la meilleure image")
# foule dans la photo : l'IA ne voit pas les gens (décor), puis seulement une bande au bord pour finir ceux qu'il coupe
foule_photo = fond.copy()
for i in range(6):
    foule_photo = homme(foule_photo, 200, 260, 14 + 58 * i, 40 + 58 * i)           # le dernier : 304 à 330
foule_photo = homme(foule_photo, 100, 160, 330, 350)                              # coupé par le bord de la photo
png_f = p._png(foule_photo, ~photo)


def separes(moteur, rgb, annuler, progres):                                        # un masque par personnage
    n, e = __import__("cv2").connectedComponents((rgb[:, :, 0] > 200).astype(np.uint8))
    return [e == i for i in range(1, n)]


avant_chercher, p.chercher = p.chercher, separes
m = FauxMoteur([np.full((H, W, 3), 60, np.uint8), homme(np.full((H, W, 3), 50, np.uint8), 100, 160, 350, 365)])
gens = []
r, bon = p.controler(m, homme(foule_photo, 100, 350, 450, 520), png_f, ev, decor=True, gens=gens)
verifier(bon and len(m.redessins) == 2 and m.redessins[0][230, 20] == 0 and m.redessins[0][20, 20] == 255
         and (m.redessins[0][:, 350:] == 0).all(), "foule : le décor est peint sans voir les gens de la photo")
verifier(m.redessins[1][130, 370] == 0 and m.redessins[1][130, 450] == 255 and m.redessins[1][350, 370] == 255
         and (m.redessins[1][:, :350] == 255).all(), "puis une bande étroite, seulement à côté de la personne coupée")
verifier((r[:, :350] == foule_photo[:, :350]).all() and r[130, 358, 0] > 200 and r[20, 580, 0] == 60 and len(gens) == 7,
         "la photo est intacte, la personne coupée est finie")
p.chercher = avant_chercher
petit = homme(fond, 200, 230, 450, 470)
m = FauxMoteur([petit, petit, fond[:256, :256]])
r, bon = p.controler(m, petit, png, ev)
verifier(bon and r.max() < 100 and len(m.redessins) == 3, "tout petit personnage qui revient : effacé par LaMa")
verifier(p.petits(bloc(200, 230, 450, 470)) and not p.petits(bloc(200, 260, 450, 470)), "taille limite pour LaMa")

# ------------------------------------------------------------ couture
e = np.full((40, 300), 20.0, np.float32)
chemin = (20 + 8 * np.sin(np.arange(300) / 25)).astype(int)
for x, y in enumerate(chemin):
    e[y - 2:y + 3, x] = 0
c, q = couture(e)
verifier(np.abs(c - chemin).mean() < 2 and q.mean() < 14, f"couture : suit le chemin de ressemblance ({np.abs(c - chemin).mean():.1f} px)")
c, q = couture(np.full((40, 300), 0.5, np.float32))
verifier(q.mean() > 12 and (c - q).min() >= -1 and (c + q).max() <= 41, "fond uni : fondu large, dans la bande")
c, q = couture(np.full((40, 300), 30.0, np.float32))
verifier(q.mean() < 5, "matière différente : fondu étroit (pas de traînée floue)")
c, q = couture(np.full((40, 300), 20.0, np.float32), np.ones((40, 300), np.float32))
verifier(q.mean() > 12, "différent mais sans matière (gradins flous) : fondu large")
c, q = couture(np.full((40, 300), 45.0, np.float32), np.ones((40, 300), np.float32))
verifier(q.mean() < 5, "franchement différent (photo sombre, papier blanc) : fondu étroit, pas de traînée")
print("ERREURS :", erreurs or "aucune")
sys.exit(1 if erreurs else 0)
