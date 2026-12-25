"""Notes de l'assistant de Photo du 24/12/2026 : mélange de propositions, LaMa sur un morceau, question « Fichier modifié »
pas posée pendant que l'assistant travaille, deux fenêtres de Pixane Photo (liaison reprise). Sans moteur IA.
Usage : essai_lot_2412.py dossier_sortie"""
import io
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-lot2412"
os.environ["LOCALAPPDATA"] = str(sortie / "localappdata")
RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
import cv2
import numpy as np
from PIL import Image
from PySide6.QtCore import QBuffer, QIODevice, QSettings, QTimer
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication, QMessageBox

from pixane import assistant, inventions, melange, recettes
from pixane.document import FORMAT_IMAGE, pil_vers_qimage, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + str(texte), flush=True)
    if not cond:
        erreurs.append(texte)


# ------------------------------------------------------------ LaMa : petit morceau, pas l'image entière
class FauxLama:
    """Comme l'extension : réduit à 256 x 256, remplit, agrandit ; hors de la zone rien ne change."""
    tailles = []

    def envoyer_image(self, png):
        self.png = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))
        return "x"

    def executer(self, prompt, sorties, annuler, progres=None, nb=1):
        rgb, z = self.png[..., :3], self.png[..., 3] < 128
        self.tailles.append(rgb.shape[:2])
        p = cv2.resize(VRAI[ORIGINE[0]:ORIGINE[0] + rgb.shape[0], ORIGINE[1]:ORIGINE[1] + rgb.shape[1]]
                       if rgb.shape != VRAI.shape else VRAI, (256, 256), interpolation=cv2.INTER_AREA)
        g = cv2.resize(p, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_CUBIC)
        t = io.BytesIO()
        Image.fromarray(np.where(z[..., None], g, rgb)).save(t, "PNG")
        return [("LaMa", t.getvalue())]


H, W = 1024, 1820
yy, xx = np.mgrid[:H, :W]
VRAI = np.dstack([128 + 90 * np.sin(xx / 2.5), 128 + 90 * np.sin(yy / 3), np.full((H, W), 100.0)]).astype(np.uint8)
zone = np.zeros((H, W), bool)
zone[500:620, 60:150] = True
ORIGINE = inventions.morceaux(zone)[0][0::2]
sale = VRAI.copy()
sale[zone] = 0
m = FauxLama()
r = inventions._lama(m, sale, zone, threading.Event(), None)
entier = m.executer  # l'image entière, comme avant
m.png = np.dstack([sale, np.where(zone, 0, 255).astype(np.uint8)])
avant = np.asarray(Image.open(io.BytesIO(m.executer(None, None, None)[0][1])))
e_avant = np.abs(avant[zone].astype(int) - VRAI[zone]).mean()
e_apres = np.abs(r[zone].astype(int) - VRAI[zone]).mean()
ok(m.tailles[0] == (256, 256) and e_apres < e_avant / 10, f"LaMa sur un morceau de {m.tailles[0]} : écart {e_avant:.1f} -> {e_apres:.1f}")
ok((r[~zone] == sale[~zone]).all(), "hors de la zone : rien ne change")
deux = zone.copy()
deux[20:60, 1700:1810] = True
ms = inventions.morceaux(deux)
couvert = np.zeros_like(deux)
for y0, y1, x0, x1 in ms:
    couvert[y0:y1, x0:x1] = True
ok(len(ms) == 2 and couvert[deux].all(), "deux endroits éloignés : deux morceaux, tout est couvert")
grand = np.zeros((H, W), bool)
grand[100:900, 100:900] = True
ok(inventions.trop_grand(grand) and not inventions.trop_grand(zone), "grande zone : signalée (LaMa y serait flou)")
poussiere = np.zeros((H, W), bool)
poussiere[np.random.default_rng(1).integers(0, H, 300), np.random.default_rng(2).integers(0, W, 300)] = True
c = np.zeros_like(poussiere)
for y0, y1, x0, x1 in inventions.morceaux(poussiere):
    c[y0:y1, x0:x1] = True
ok(c[poussiere].all(), "beaucoup de petits endroits : tous couverts")

# ------------------------------------------------------------ Agrandir : une vraie coupure, pas un bord déjà dans la photo
depart = np.full((400, 700, 3), 60, np.uint8)               # photo : colonnes 200 à 700, un drapeau clair dès 250
depart[:, 250:] = (200, 60, 50)
aj = np.zeros((400, 700), bool)
aj[:, :240] = True
ok(inventions.autre_image(depart, aj) and not inventions.autre_image(depart, aj, depart),
   "bord net déjà dans la photo : pas une image collée")
collee = depart.copy()
collee[:, :190] = (30, 60, 160)
ok(inventions.autre_image(collee, aj, depart), "image collée à côté : toujours refusée")
raye = depart.copy()                                         # rayures rouges et blanches continuées dans l'ajout
raye[:, :250] = (200, 60, 50)
raye[:, 170:210] = raye[:, 90:130] = raye[:, 10:50] = (240, 240, 240)
uni = np.full((400, 700, 3), (200, 60, 50), np.uint8)
ok(not inventions.autre_image(raye, aj, uni), "rayures continuées : pas une image collée")
cadree = uni.copy()
cadree[:, :215], cadree[:, :170] = (240, 240, 240), (30, 60, 160)
ok(inventions.autre_image(cadree, aj, uni), "image collée avec un bord blanc : refusée")
entre = uni.copy()                                           # image variée collée entre deux morceaux du même fond
entre[:, 100:200] = np.random.default_rng(1).integers(0, 90, (400, 10, 3), np.uint8).repeat(10, axis=1)
ok(inventions.autre_image(entre, aj, uni), "image collée au milieu du même fond : refusée, ce n'est pas une rayure")

alea = np.random.default_rng(2)                              # sol moucheté ; à côté, un gris qui lui ressemble par endroits
sol = np.clip(150 + alea.normal(0, 8, (400, 700, 1)), 0, 255).repeat(3, axis=2).astype(np.uint8)
sol[:120] = 100
colle2 = sol.copy()
colle2[:, :215] = (100, 100, 105)
ok(inventions.autre_image(colle2, aj, sol), "coupure bien droite, couleurs proches par endroits : refusée")
ok(not inventions.autre_image(sol, aj, sol), "le même sol moucheté : gardé")


class FauxFlux:                                              # note ce que l'IA voit, rend un fond uni
    def __init__(self):
        self.vues, self.textes = [], []

    def envoyer_image(self, png):
        self.vues.append(np.asarray(Image.open(io.BytesIO(png))))
        return "vue"

    def executer(self, prompt, sorties, annuler, progres=None):
        self.textes.append(prompt["24"]["inputs"]["text"])
        t = io.BytesIO()
        Image.new("RGB", self.vues[-1].shape[1::-1], (90, 90, 90)).save(t, "PNG")
        return [("x", t.getvalue())]


tampon = io.BytesIO()
Image.fromarray(np.dstack([depart, np.where(aj, 0, 255).astype(np.uint8)])).save(tampon, "PNG")
ff = FauxFlux()
inventions.recettes.description_disponible = lambda: False
ok(inventions.resserrer(ff, depart, tampon.getvalue(), "", threading.Event()) is depart and not ff.vues,
   "rien de collé : rien n'est refait")
r = inventions.resserrer(ff, collee, tampon.getvalue(), "", threading.Event())
ok(len(ff.vues) == 1 and ff.vues[0].shape[1] % 16 == 0 and 240 < ff.vues[0].shape[1] <= 336
   and ff.textes == [inventions.FOND_SEUL], "image collée : l'IA ne voit que la photo près du bord, avec une matière décrite")
ok((r[:, 240:] == depart[:, 240:]).all() and (np.abs(r[:, 230:240].astype(int) - 90) < 12).all() and r[:, :100].std() < 60, "seul l'ajout de ce côté est refait")

# ------------------------------------------------------------ grain remis : jamais les contours de la photo
from pixane import texture_voisine as tv
r5 = np.random.default_rng(6)
papier = np.full((500, 1000, 3), 190, np.float32) + r5.normal(0, 7, (500, 1000, 1))
papier = np.clip(papier, 0, 255).astype(np.uint8)
lettres = papier.copy()
for y in (120, 380):                          # un titre et un rond tout près de l'ajout
    cv2.putText(lettres, "TITRE", (330, y), cv2.FONT_HERSHEY_DUPLEX, 3.0, (30, 30, 60), 8, cv2.LINE_AA)
cv2.circle(lettres, (520, 250), 50, (200, 40, 40), 6, cv2.LINE_AA)
plus5 = np.zeros((500, 1000), bool)
plus5[:, 640:] = True
lettres[plus5] = 190                          # ajout tout lisse
gris = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)
fantome = lambda a: float(np.abs(cv2.GaussianBlur(gris(a), (0, 0), 1.6) - cv2.GaussianBlur(gris(a), (0, 0), 5))[:, 660:].max())
g5 = tv.regrainer(lettres, lettres, plus5)
ok((g5[:, :640] == lettres[:, :640]).all() and g5[:, 660:].std() > 4, f"grain du papier remis ({g5[:, 660:].std():.1f} pour 7)")
ok(fantome(g5) < 2 * fantome(papier) + 1, f"aucune lettre gravée dans l'ajout ({fantome(g5):.1f}, papier seul {fantome(papier):.1f})")
trou5 = np.zeros((500, 1000), bool)
trou5[150:330, 660:900] = True
lettres[plus5] = papier[plus5]
t5 = tv.texture_voisine(np.dstack([lettres, np.full((500, 1000), 255, np.uint8)]), trou5)
ok(t5 is not None and fantome(t5[..., :3]) < 2 * fantome(papier) + 1, "« Texture d'à côté » : papier repris, sans les lettres")

# ------------------------------------------------------------ « faux mots » : une photo coupée par le bord n'en est pas un
zone6 = np.zeros((400, 700), bool)
zone6[:, 400:] = True
lt6 = np.zeros((400, 700), bool)
lt6[80:300, 400:440] = True                   # bord droit d'une photo, lu comme du texte
lt6[330:380, 400:408] = True                  # trait d'une lettre coupée
lt6[330:380, 450:458] = True                  # autre lettre
b6 = inventions._blocs_coupes(lt6, zone6)
ok(b6[80:300, 400:440].all() and not b6[330:380].any(), "bord d'une photo : pas des lettres ; vraies lettres gardées")

# ------------------------------------------------------------ Agrandir : garder la teinte du bord
from pixane import ton
sombre = np.full((400, 900, 3), 170, np.float32)
sombre[:, 400:] -= np.linspace(0, 150, 500)[None, :, None]    # l'ajout s'éteint jusqu'au noir
sombre = np.clip(sombre + np.random.default_rng(3).normal(0, 4, (400, 900, 1)), 0, 255).astype(np.uint8)
plus = np.zeros((400, 900), bool)
plus[:, 400:] = True
t1 = ton.accorder(sombre, plus)
ok((t1[:, :400] == sombre[:, :400]).all() and t1[:, 800:].mean() > 115 > 60 > sombre[:, 800:].mean(),
   f"ajout qui s'éteint : ramené près du bord ({sombre[:, 800:].mean():.0f} -> {t1[:, 800:].mean():.0f}), photo intacte")
ok(np.abs(np.diff(t1.astype(float).mean(axis=(0, 2)))).max() < 4, "aucune marche au bord de la photo")
ok(t1[:, 800:].std() < 3 * sombre[:, :400].std() + 6, "grain pas exagéré")
ok((ton.accorder(sombre, plus, ("gauche",)) == sombre).all(), "un autre côté : rien ne change")
calme = np.full((400, 900, 3), 170, np.uint8)
calme[:, 600:] = 160
ok(np.abs(ton.accorder(calme, plus).astype(int) - calme).max() <= 4, "petite variation naturelle : gardée")
coin = np.zeros((900, 900), bool)
coin[:, 500:] = coin[500:] = True
t2 = ton.accorder(np.where(coin[..., None], 30, 170).astype(np.uint8).repeat(3, axis=2), coin)
ok(t2[850, 850, 0] > 90 and np.abs(np.diff(t2[850, 520:, 0].astype(int))).max() < 6, "deux côtés et le coin : même teinte, sans ligne")
inventions.resserrer(ff, collee, tampon.getvalue(), "old wall", threading.Event())
ok(ff.textes[-1] == "old wall", "la description de l'utilisateur est gardée")
inventions.recettes.description_disponible = lambda: True
vrai_executer = ff.executer
ff.executer = lambda prompt, *a, **k: ([("d", b"Red worn\n fabric.")] if any(n["class_type"] == "TextGenerate" for n in prompt.values())
                                       else vrai_executer(prompt, *a, **k))
inventions.resserrer(ff, collee, tampon.getvalue(), "", threading.Event())
ok(ff.textes[-1] == "Red worn fabric." and ff.vues[-2].shape[1] < 160, "sans description : la matière du bord est décrite")
suite = depart.copy()                                        # épaule claire coupée par la photo, continuée à gauche
suite[20:, 170:330] = (240, 240, 240)
corps = np.zeros((400, 700), bool)
corps[20:, 170:330] = True
ok(inventions.autre_image(suite, aj, depart) and not inventions.autre_image(suite, aj, depart, [corps]),
   "personne de la photo continuée : sa silhouette n'est pas une coupure")

# ------------------------------------------------------------ mélange
rouge, vert = QImage(400, 200, FORMAT_IMAGE), QImage(400, 200, FORMAT_IMAGE)
rouge.fill(QColor(200, 0, 0))
vert.fill(QColor(0, 200, 0))
g = tableau(melange.melanger(rouge, vert, melange.masque_cote(400, 200, "right")))
ok(tuple(g[100, 150, :3]) == (200, 0, 0) and tuple(g[100, 250, :3]) == (0, 200, 0) and 80 < g[100, 200, 0] < 120, "moitié droite, fondu au milieu")
g = tableau(melange.melanger(rouge, vert, melange.masque_zone(400, 200, 0, 50, 120, 80)))
ok(tuple(g[90, 0, :3]) == (0, 200, 0) and tuple(g[90, 121, :3]) == (200, 0, 0) and tuple(g[49, 5, :3]) == (200, 0, 0), "zone : jusqu'au bord de l'image, rien en dehors")
clair = QImage(400, 200, FORMAT_IMAGE)
clair.fill(QColor(0, 0, 0, 0))
g = tableau(melange.melanger(rouge, clair, melange.masque_cote(400, 200, "right")))
ok(g[100, 200, 0] > 195 and 100 < g[100, 200, 3] < 156 and g[100, 390, 3] == 0, "transparence : pas de bord sombre")

# ------------------------------------------------------------ matière 3D
from pixane import matiere, styles
bloc = np.zeros((300, 500, 4), np.uint8)
bloc[80:200, 100:380] = 255
q = pil_vers_qimage(Image.fromarray(bloc, "RGBA"))
rendu = lambda **k: tableau(styles.rendre_style(q, styles.Style((styles.Effet.nouveau("matiere", **k),))).convertToFormat(FORMAT_IMAGE)).copy()
for nom in matiere.MATIERES:
    r = rendu(matiere=nom, usure=0)
    ok(r[90:190, 110:370, 3].min() == 255 and r[205, 385, 3] == 255 and r[60, 90, 3] == 0 and r[90:190, 110:370, :3].std() > 2,
       f"{nom} : face pleine, épaisseur en bas à droite, matière visible")
a, b = rendu(), rendu(variante=2)
ok((a == rendu()).all() and (a != b).any(), "même résultat à chaque fois ; une autre variante est différente")
bouge = np.roll(bloc, (13, 21), (0, 1))
r = tableau(styles.rendre_style(pil_vers_qimage(Image.fromarray(bouge, "RGBA")), styles.Style((styles.Effet.nouveau("matiere"),))).convertToFormat(FORMAT_IMAGE))
ok(np.abs(r[113:200, 141:380].astype(int) - a[100:187, 120:359]).max() <= 2, "la matière suit le calque quand il bouge")
r = rendu(usure=100, bord=20)
ok((r[80:200, 100:380, 3] < 128).any() and rendu(teinter=100, couleur="#0000ff")[140, 240, 2] > 100, "usure : bords ébréchés ; teinte")
bord = np.zeros((300, 500, 4), np.float32)
bord[80:200, 100:380] = 255
bord = np.dstack([np.zeros((300, 500, 1)), np.full((300, 500, 1), 255), np.zeros((300, 500, 1)), cv2.GaussianBlur(bord[..., 3], (0, 0), 1)]).astype(np.uint8)
r = tableau(styles.rendre_style(pil_vers_qimage(Image.fromarray(bord, "RGBA")), styles.Style((styles.Effet.nouveau("matiere", profondeur=0),))).convertToFormat(FORMAT_IMAGE)).astype(int)
ok((r[..., 1] - r[..., 0])[r[..., 3] > 20].max() < 25, "pas de liseré de la couleur du calque")
s2 = styles.Style.depuis_json(styles.Style((styles.Effet.nouveau("matiere", grain=50),)).vers_json()).mis_a_l_echelle(2)
ok(s2.effets[0].r("grain") == 100 and s2.effets[0].r("usure") == 25, "enregistré ; les tailles suivent l'agrandissement")

# ------------------------------------------------------------ dans Pixane Photo, piloté
Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
QSettings("Pixane", "Pixane-essais-lot2412").setValue(assistant.CLE, True)
app = QApplication(sys.argv)
f = Fenetre()
f.resize(1300, 850)
f.show()
app.processEvents()
srv = f.assistant.serveur


def outil(nom, **a):
    r = srv.traiter({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nom, "arguments": a}})["result"]
    return r["content"][0]["text"], r.get("isError", False)


def tourner(s):
    fin = time.time() + s
    while time.time() < fin:
        app.processEvents()
        time.sleep(0.01)


f.moteur.etat = "prêt"
f.moteur.envoyer_image = lambda d: "essai.png"
couleurs = [(30, 160, 30), (20, 180, 180), (220, 90, 40)]


def executer(prompt, sorties, annuler, progres=None, morceaux=1):
    for k, c in enumerate(couleurs):
        b = QBuffer()
        b.open(QIODevice.WriteOnly)
        i = QImage(320, 200, QImage.Format_RGB32)
        i.fill(QColor(*c))
        i.save(b, "PNG")
        yield f"Essai {k + 1}", bytes(b.data())


f.moteur.executer = executer
f.ia_nettete = lambda: f._lancer("Essai", False, lambda nom: ({}, ["x"]))
outil("new_image", width=320, height=200, color="#808080")
outil("add_text", text="ROC", x=160, y=100, size=90)
t, e = outil("layer_style", effects=[{"type": "material", "material": "stone", "depth": 8, "wear": 40, "detail_size": 30, "angle": 120}, {"type": "drop_shadow", "distance": 10, "size": 8}])
ok(not e and "matiere" in t, t[:90])
t, e = outil("layer_style", effects=[{"type": "material", "material": "velvet"}])
ok(e and "velvet" in t, "matière inconnue : refusée")
outil("layer", action="flatten")
t, e = outil("mix_proposals", left=1, right=2)
ok(e and "No proposals" in t, "mélange sans fenêtre : message clair")
outil("ai_sharpen")
choix = f.choix_ouvert
t, e = outil("mix_proposals", left=1, right=2, areas=[{"from": 3, "x": 100, "y": 50, "width": 60, "height": 60}])
ok(not e and "proposal 4" in t and len(choix.images) == 4 and choix.vignettes.count() == 4, t[:110])
t, e = outil("mix_proposals", left=1, right=9)
ok(e and "from 1 to 4" in t, "numéro faux : refusé")
t, e = outil("mix_proposals", base=1, areas=[{"from": 2, "x": 900, "y": 0, "width": 9, "height": 9}])
ok(e and "outside" in t, "zone hors de l'image : refusée")

# fenêtre Mélanger… de l'utilisateur
d = melange.DialogueMelange(choix, choix)
d.show()
d.base.setCurrentIndex(0)
d.autre.setCurrentIndex(1)
ok(not d.b_ok.isEnabled(), "rien de pris : bouton éteint")
d.ajouter_zone(200, 20, 80, 100)
app.processEvents()
d.grab().save(str(sortie / "melanger.png"))
ok(d.b_ok.isEnabled() and d.vue.image.pixelColor(240, 70).red() == 20 and d.vue.image.pixelColor(20, 70).red() == 30, "cadre tiré : aperçu juste")
d.ajouter_moitie("left")
ok(d.vue.image.pixelColor(20, 70).red() == 20, "moitié gauche")
d.vider()
ok(not d.b_ok.isEnabled(), "Tout enlever")
d.reject()
choix.grab().save(str(sortie / "choix.png"))

# fichier réécrit pendant que l'assistant travaille : pas de question, et rien n'est bloqué
fichier = sortie / "base.png"
Image.new("RGB", (320, 200), (10, 10, 200)).save(fichier)
t, e = outil("pick_proposal", n=4)
px = [f.doc.image.pixelColor(x, 80).getRgb()[:3] for x in (20, 130, 300)]
ok(not e and px == [(30, 160, 30), (220, 90, 40), (20, 180, 180)], f"mélange appliqué : {px}")
outil("open_image", file=str(fichier))
demandes = []
vraie = QMessageBox.question
QMessageBox.question = staticmethod(lambda *a, **k: (demandes.append(a[2]), QMessageBox.No)[1])
os.utime(fichier, (time.time() + 50, time.time() + 50))
for _ in range(3):
    f._fichiers_changes()
ok(not demandes, "fichier réécrit, assistant au travail : pas de question")
ok("changed_on_disk" in outil("read_state")[0], "l'assistant le voit (changed_on_disk)")
f.assistant._dernier_outil = float("-inf")
f._fichiers_changes()
f._fichiers_changes()
ok(len(demandes) == 1, "assistant parti : la question est posée")

# question déjà à l'écran quand l'assistant arrive : fermée, puis reposée
QMessageBox.question = vraie
os.utime(fichier, (time.time() + 90, time.time() + 90))
f.assistant._dernier_outil = float("-inf")
vu = []
QTimer.singleShot(400, lambda: vu.append((QApplication.activeModalWidget() is not None, outil("adjust", type="luminosite"), QApplication.activeModalWidget() is None)))
f._fichiers_changes()
f._fichiers_changes()
ok(vu and vu[0][0] and vu[0][2] and f.doc in f.documents, "question ouverte : l'outil la ferme et passe")
f.assistant._dernier_outil = float("-inf")
QMessageBox.question = staticmethod(lambda *a, **k: (demandes.append(a[2]), QMessageBox.No)[1])
f._fichiers_changes()
f._fichiers_changes()
ok(len(demandes) == 2, "elle est reposée après")
QMessageBox.question = vraie

# message simple / vraie question
r = []
QTimer.singleShot(300, lambda: r.append(outil("close_message")))
QMessageBox.information(f, "Essai", "Rien à faire ici")
ok(r and not r[0][1] and "Rien à faire ici" in r[0][0], f"close_message : {r}")


def refuse():
    r.append(outil("close_message"))
    QApplication.activeModalWidget().done(int(QMessageBox.No.value))


QTimer.singleShot(300, refuse)
QMessageBox.question(f, "Essai", "Tout effacer ?")
ok(r[1][1] and "Tout effacer" in r[1][0], "vraie question : laissée à l'utilisateur")

# ------------------------------------------------------------ deux fenêtres de Pixane Photo
fc = assistant.fichier_connexion()
mien = json.loads(fc.read_text())
autre = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
vivant = [autre.pid]
fc.write_text(json.dumps({"port": 1, "jeton": "x", "pid": vivant[0]}))
ok(assistant.processus_vivant(vivant[0]) and not assistant.processus_vivant(999999), "processus vivant / absent")
tourner(2.6)
ok(json.loads(fc.read_text())["pid"] == vivant[0], "autre fenêtre ouverte : elle garde la liaison")
fini = {}


def relais():
    p = subprocess.Popen([sys.executable, str(RACINE / "pixane" / "relais_mcp.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(b'{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"read_state","arguments":{}}}\n')
    p.stdin.flush()
    fini["r"] = json.loads(p.stdout.readline())
    p.stdin.close()
    p.wait(10)


autre.kill()
autre.wait()
fc.unlink()                                                  # comme une fenêtre qui se ferme
th = threading.Thread(target=relais)
th.start()
fin = time.time() + 12
while th.is_alive() and time.time() < fin:
    tourner(0.05)
ok(json.loads(fc.read_text())["port"] == mien["port"], "l'autre s'est fermée : liaison reprise")
ok("open_images" in str(fini.get("r", {}).get("result")), "l'assistant n'a rien vu : sa demande a attendu la reprise")
fc.write_text(json.dumps({"port": 1, "jeton": "x", "pid": os.getppid()}))
srv.arreter()
ok(fc.is_file(), "en se fermant, une fenêtre ne coupe pas l'autre")
for d_ in f.documents:
    d_.modifie = False
f.close()
QSettings("Pixane", "Pixane-essais-lot2412").clear()
print("ERREURS :", erreurs or "aucune")
sys.stdout.flush()
from fin_essai import sortir
sortir(1 if erreurs else 0)
