"""IA > Récupérer le fond SANS sélection (fond_choix.py, fond_auto.py) et mémoire du moteur (Moteur._avant).
1. Sans moteur : gros modèles déchargés au bon moment, texte repéré et lettres découpées, éléments proposés à cocher
   (texte, personne, objets ; erreurs de SAM écartées), consigne de Qwen, finition d'Effacer sur du texte.
2. Avec le vrai moteur (si une photo est donnée) : la vraie fenêtre, aucune sélection, fenêtre de choix acceptée
   (tout coché : garder seulement le fond), propositions capturées, la première posée.
Usage : essai_fond_auto.py dossier_sortie [photo [texte]]   (texte : seulement le texte coché)"""
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais")
import cv2
import numpy as np

from pixane import fond_auto, recettes
from pixane.moteur import Moteur

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


# ---------------------------------------------------------------- 1. sans moteur
# mémoire : Flux puis Qwen -> tout déchargé avant Qwen ; Qwen deux fois -> rien ; SAM (petit) -> rien
from pixane import memoire as _memoire
_vraie_mesure = _memoire.disponible_go
_memoire.disponible_go = lambda: 64.0      # PC avec assez de place (le manque de place : essai_memoire_place)
m = Moteur()
vide = []
m.liberer = lambda: (vide.append(1), m._gros.clear())
flux = {"1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "flux1-fill-dev-Q8_0.gguf"}},
        "2": {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "clip_l.safetensors", "clip_name2": "t5.safetensors"}}}
qwen = recettes.recuperer_fond("x.png", "", (64, 64), nb=1)[0]
sam = recettes.objets("x.png", ["person"], (64, 64))[0]
m._avant(flux)
verifier(not vide, "premier modèle : rien à décharger")
m._avant(qwen)
verifier(len(vide) == 1, "Flux puis Qwen : modèles déchargés avant Qwen")
m._avant(qwen)
m._avant(sam)
verifier(len(vide) == 1, "Qwen encore, puis SAM (petit) : rien de déchargé")
verifier(recettes.CONSIGNE_TRACES in str(recettes.recuperer_fond("x.png", "", (64, 64), consigne=recettes.CONSIGNE_TRACES)[0]),
         "consigne « traces » passée à Qwen-Image-Edit")
p, s = recettes.objets("x.png", ["person", "trash can"], (64, 64))
verifier(len(s) == 2 and sum(n["class_type"] == "BatchMasksNode" for n in p.values()) == 2,
         "SAM : un masque vide en tête de chaque liste (pas de plantage quand rien n'est trouvé)")

# texte : un titre écrit sur une image
H, W = 600, 900
rng = np.random.default_rng(3)
img = np.clip(cv2.GaussianBlur(rng.normal(110, 40, (H, W, 3)), (0, 0), 6) + 30, 0, 255).astype(np.uint8)
titre = img.copy()
cv2.putText(titre, "PIXANE", (120, 200), cv2.FONT_HERSHEY_DUPLEX, 4.0, (250, 250, 250), 12, cv2.LINE_AA)
encre = np.any(titre != img, axis=2)
if not fond_auto.modele_texte_present():
    try:
        fond_auto.telecharger_modele_texte()
    except OSError as e:
        print("(repérage du texte pas téléchargé :", e, ")")
if fond_auto.modele_texte_present():
    liste = fond_auto.mots(titre)
    verifier(len(liste) >= 1, f"texte repéré ({len(liste)} morceau(x))")
    lt = fond_auto.lettres(titre, liste)
    verifier(lt[encre].mean() > 0.9 and lt.mean() < 0.15,
             f"lettres découpées ({lt[encre].mean():.0%} des lettres, {lt.mean():.1%} de l'image)")
    verifier(not fond_auto.mots(img), "image sans texte : rien de repéré")
    # lettres sombres avec un halo clair (seul le halo ressort) : l'intérieur des lettres est pris aussi
    sombre = img.copy()
    cv2.putText(sombre, "BEAT", (150, 330), cv2.FONT_HERSHEY_DUPLEX, 5.0, (250, 250, 250), 40, cv2.LINE_AA)
    cv2.putText(sombre, "BEAT", (150, 330), cv2.FONT_HERSHEY_DUPLEX, 5.0, (10, 10, 10), 16, cv2.LINE_AA)
    corps = np.all(sombre < 30, axis=2)
    ls = fond_auto.lettres(sombre, fond_auto.mots(sombre))
    verifier(ls[corps].mean() > 0.9, f"lettres sombres à halo clair prises en entier ({ls[corps].mean():.0%})")
    # vraie pochette (Culture Beat) : le halo clair des grandes lettres sombres a de petites coupures ; l'intérieur
    # « fuyait » vers le fond et restait (le noir de BEAT, entre les lettres compris : 36 % pris avant, 53 % après)
    cb = Path(__file__).resolve().parents[1] / "image de test" / "defaut" / "récupérer le fond" / "avant1.jpg"
    if cb.exists():
        rc = cv2.cvtColor(cv2.imdecode(np.fromfile(str(cb), np.uint8), 1), cv2.COLOR_BGR2RGB)
        lc = fond_auto.lettres(rc, fond_auto.mots(rc))
        noir = np.zeros(lc.shape, bool)
        noir[40:420, 1280:1820] = cv2.cvtColor(rc, cv2.COLOR_RGB2GRAY)[40:420, 1280:1820] < 25
        verifier(lc[noir].mean() > 0.45, f"halo clair coupé par endroits : intérieur des lettres pris ({lc[noir].mean():.0%})")
    # un vêtement blanc loin sous le titre : pas pris ; le sujet protégé : jamais pris
    habit = titre.copy()
    habit[330:560, 300:480] = (250, 250, 250)
    lh = fond_auto.lettres(habit, fond_auto.mots(habit))
    verifier(lh[380:560, 300:480].mean() < 0.05, f"vêtement de la couleur du texte, plus loin : pas pris "
                                                 f"({lh[380:560, 300:480].mean():.0%})")
    suj = np.zeros((H, W), bool)
    suj[100:600, 250:420] = True
    verifier(not fond_auto.lettres(titre, liste, suj)[suj].any(), "sujet protégé : jamais pris pour du texte")
    # Qwen a redessiné les lettres : l'Effacer seul est gardé pour ce mot
    eff = img.copy()
    res = fond_auto.finir_texte(titre, eff, titre.copy(), lt, liste)
    verifier(np.abs(res[encre].astype(int) - img[encre]).mean() < 25, "mot redessiné par Qwen : Effacer seul gardé")
    res = fond_auto.finir_texte(titre, eff, img.copy(), lt, liste)
    verifier(np.abs(res[encre].astype(int) - img[encre]).mean() < 25, "traces bien repeintes : gardées")
    # fantôme rose pâle d'un titre rouge sur fond blanc (Flux et Qwen gardent une légère teinte) : enlevé
    blanc = np.clip(rng.normal(235, 4, (H, W, 3)), 0, 255).astype(np.uint8)
    rouge = blanc.copy()
    cv2.putText(rouge, "Church", (120, 300), cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 4.0, (210, 40, 50), 9, cv2.LINE_AA)
    lr = np.any(rouge != blanc, axis=2)
    fantome = blanc.copy()
    fantome[lr] = np.clip(fantome[lr].astype(int) + (6, -8, -6), 0, 255)
    a_lab = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2LAB)[..., 1][lr].mean()
    res = fond_auto.finir_texte(rouge, fantome, fantome.copy(), cv2.dilate(lr.astype(np.uint8), np.ones((5, 5))) > 0,
                                fond_auto.mots(rouge))
    verifier(abs(a_lab(res) - a_lab(blanc)) < 1.5, f"fantôme rose des lettres enlevé (écart de teinte "
                                                    f"{a_lab(fantome) - a_lab(blanc):.1f} -> {a_lab(res) - a_lab(blanc):.1f})")
    mz = cv2.dilate(lr.astype(np.uint8), np.ones((5, 5))) > 0
    cf = fond_auto.couleur_du_fond(rouge, fantome, mz)
    verifier(np.array_equal(cf[~mz], fantome[~mz]), "couleur corrigée sur les lettres seulement (pas de liseré autour)")
else:
    verifier(False, "modèle de repérage du texte présent")

# éléments à cocher (fond_choix) : texte, personne, poubelle ; écartés : SAM « sign » sur toute l'image, un
# « panneau » qui n'est que le titre, un « vélo » dans la personne, un doublon
from pixane import fond_choix
scene = img.copy()
cv2.putText(scene, "PIXANE", (120, 200), cv2.FONT_HERSHEY_DUPLEX, 4.0, (250, 250, 250), 12, cv2.LINE_AA)
pers = np.zeros((H, W), bool); pers[250:590, 250:400] = True
poub = np.zeros((H, W), bool); poub[420:540, 600:690] = True
scene[pers] = (200, 120, 90)
scene[poub] = (40, 160, 60)
tout_img = np.ones((H, W), bool)
titre_sign = cv2.dilate(np.any(scene != img, axis=2).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
titre_sign[230:, :] = False
velo = np.zeros((H, W), bool); velo[400:500, 280:380] = True
poub2 = poub.copy(); poub2[420:430, :] = False
trouves = [("person", pers), ("trash can", poub), ("trash can", poub2), ("sign", tout_img), ("sign", titre_sign),
           ("bicycle", velo)]
els = fond_choix.elements(scene, trouves, fond_auto.mots(scene) if fond_auto.modele_texte_present() else [])
mots_els = [m for m, _ in els]
verifier(mots_els.count("person") == 1 and mots_els.count("trash can") == 1, f"personne et poubelle proposées ({mots_els})")
verifier("sign" not in mots_els and "bicycle" not in mots_els,
         "écartés : objet sur toute l'image, titre pris pour un panneau, vélo dans la personne, doublon")
if fond_auto.modele_texte_present():
    verifier(mots_els.count("text") >= 1, "texte proposé")
    lt = [k for m, k in els if m == "text"]
    verifier(not any((k & pers).any() for k in lt), "le texte ne déborde pas sur la personne")
# défauts du 08/12/2026 : voiture gardée malgré une « personne » (reflet) dedans ; titre pris pour une personne
# écarté ; silhouette de bateau lue comme du texte : pas du texte ; sujet principal proposé s'il est nouveau
voiture = np.zeros((H, W), bool); voiture[300:560, 450:780] = True
reflet = np.zeros((H, W), bool); reflet[320:360, 500:600] = True
els = fond_choix.elements(img, [("person", reflet), ("car", voiture)], [])
verifier([m for m, _ in els] == ["person", "car"], f"voiture gardée malgré un reflet pris pour une personne ({[m for m, _ in els]})")
zt = np.zeros((H, W), bool); zt[150:230, 80:760] = True
faux = zt.copy(); faux[:, 600:] = False
els = fond_choix.elements(img, [("person", faux)], [zt])
verifier("person" not in [m for m, _ in els], "titre pris pour une personne : écarté")
bateau_img = img.copy(); bat = np.zeros((H, W), bool); bat[200:420, 300:420] = True; bateau_img[bat] = (20, 15, 10)
zb = cv2.dilate(bat.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
els = fond_choix.elements(bateau_img, [("boat", bat)], [zb])
verifier([m for m, _ in els] == ["boat"], f"silhouette de bateau lue comme du texte : pas du texte ({[m for m, _ in els]})")
# lettres à traits fins prises pour une barrière de chantier (défaut 5) : le texte reste, le faux objet part
raye = img.copy()
for k in range(8):                       # lettres séparées (traits) : plusieurs morceaux, pas une silhouette
    raye[180:300, 150 + 60 * k:162 + 60 * k] = (250, 250, 250)
barr = np.zeros((H, W), bool); barr[175:305, 145:640] = True
zr = np.zeros((H, W), bool); zr[170:310, 140:650] = True
els = fond_choix.elements(raye, [("construction barrier", barr)], [zr])
verifier([m for m, _ in els] == ["text"], f"lettres rayées prises pour une barrière : texte gardé ({[m for m, _ in els]})")
els = fond_choix.elements(img, [], [], voiture)
els2 = fond_choix.elements(img, [("car", voiture)], [], voiture)
verifier([m for m, _ in els] == ["subject"] and [m for m, _ in els2] == ["car"]
         and "main subject" in fond_choix.consigne(["subject"], [voiture]),
         "sujet principal proposé (sauf s'il est déjà là sous un nom)")
verifier(not fond_choix.coche_au_depart("table") and fond_choix.coche_au_depart("car")
         and len(fond_choix.OBJETS) == len(set(fond_choix.OBJETS)) >= 60,
         f"dictionnaire de {len(fond_choix.OBJETS)} mots ; meubles non cochés au départ")
# petit panneau routier : filet blanc tout près des lettres ; lettres remplies avec le bleu du panneau, filet intact
from pixane import fond_uni
route = img.copy(); cv2.rectangle(route, (200, 200), (520, 262), (10, 60, 140), -1)
cv2.rectangle(route, (204, 204), (516, 258), (235, 235, 235), 2); nu = route.copy()
cv2.putText(route, "SARSINA", (240, 246), cv2.FONT_HERSHEY_DUPLEX, 1.3, (230, 230, 230), 3, cv2.LINE_AA)
cadre_mot = np.zeros((H, W), bool); cadre_mot[206:257, 226:470] = True
pl = fond_uni.lettres_plaque(route, cadre_mot)
enc = np.any(route != nu, axis=2)
verifier(pl is not None and pl[enc].mean() > 0.97 and not pl[200:206, 200:520].any(), "panneau : lettres exactes, sans le filet")
rp, fp = fond_uni.aplats(route, [pl])
verifier(fp == [True] and np.abs(rp.astype(int) - nu).max(axis=2)[enc].mean() < 14
         and (rp[200:206, 200:520] == route[200:206, 200:520]).all(), "panneau : lettres effacées sans IA, forme intacte")
ens = np.full((H, W, 3), 12, np.uint8); cv2.rectangle(ens, (300, 230), (420, 290), (120, 180, 210), -1)
boite = np.zeros((H, W), bool); boite[210:310, 270:450] = True
verifier(fond_uni.lettres_plaque(ens, boite) is None, "enseigne allumée sur un mur noir : pas une lettre")
haut = np.zeros((H, W), bool); haut[100:140, 200:700] = True            # un titre, et un mot sur fond uni juste dessous
bas = np.zeros((H, W), bool); bas[150:190, 400:700] = True
bas_large = np.zeros((H, W), bool); bas_large[110:230, 360:740] = True   # sa zone élargie recouvre la moitié du titre
r_ = fond_choix.a_boucher(haut | bas, bas_large, [haut])
verifier(r_[haut].all() and not r_[155:190, 400:700].any(), "titre à côté d'un texte déjà rempli : bouché en entier")
# notes de confiance de SAM (13/12/2026) : le nom le mieux noté l'emporte, les objets douteux ne sont plus proposés
nt = []
els = fond_choix.elements(img, [("tram", voiture, 0.81), ("car", voiture.copy(), 0.96)], [], None, None, None, nt)
verifier([m for m, _ in els] == ["car"] and nt == [0.96], "même forme : le nom le mieux noté (car 0,96, pas tram 0,81)")
verifier(not fond_choix.elements(img, [("airplane", voiture, 0.62)], []), "avion noté 0,62 : pas proposé")
verifier(not fond_choix.elements(img, [(m, voiture.copy(), 0.8 - 0.01 * i) for i, m in enumerate(
    ["van", "mailbox", "scooter", "bench", "boat", "drone", "kite", "toy", "chair"])], []),
    "forme nommée de neuf façons, jamais sûre : pas proposée")
verifier(fond_choix.coche_au_depart("car", 0.93) and not fond_choix.coche_au_depart("tram", 0.75)
         and fond_choix.coche_au_depart("person", 0.55) and not fond_choix.coche_au_depart("person", 0.4),
         "coché au départ seulement si SAM en est sûr")
verifier(fond_choix.coches_au_depart(["cow", "cow", "person", "tram"], [0.93, 0.76, 0.4, 0.75])
         == [True, True, False, False], "une vache sûre : tout le troupeau proposé est coché")
verifier(not fond_choix.elements(img, [("person", (np.indices((H, W))[1] < W * 0.4), 0.98)], []),
         "« personne » parfaitement rectangulaire (une photo entière) : écartée")
verifier(fond_choix.note_de("[[{'x': 1.0, 'score': 0.93}, {'x': 2, 'score': 6e-1}]]") == [0.93, 0.6],
         "notes lues dans la sortie de SAM")
verifier(fond_choix.trop_peu_de_decor([np.ones((H, W), bool)]) and not fond_choix.trop_peu_de_decor([voiture]),
         "presque tout coché : trop peu de décor")
ombre = np.zeros((H, W), bool); ombre[560:600, 430:770] = True
colline = np.zeros((H, W), bool); colline[550:600, 779:W] = True        # ombre d'une colline : un coin de la voiture
poss, omb = [], []
els = fond_choix.elements(img, [("truck", voiture), ("boat", voiture), ("shadow", ombre), ("shadow", colline)],
                          [], None, poss, omb)
verifier(not els[0][1][colline & ~voiture & ~ombre].any(), "ombre qui touche juste un coin de l'objet : pas la sienne")
verifier(len(els) == 1 and els[0][1][ombre].all() and poss == [["truck", "boat"]]
         and omb[0] is not None and omb[0][ombre & ~voiture].all() and not omb[0][voiture].any()
         and "shadows were erased" in fond_choix.consigne(["car"], [voiture], True)
         and fond_choix.choisir_nom("The boat.", ["truck", "boat"]) == "boat"
         and fond_choix.choisir_nom("hot air balloons", ["balloon", "hot air balloon"]) == "hot air balloon",
         "ombre ajoutée à l'objet qu'elle touche ; nom douteux noté puis choisi par l'IA de description")
# groupes : deux éléments proches ensemble, un loin à part ; au plus MAXI_GROUPES ; recette par groupes cohérente
za = np.zeros((H, W), bool); za[100:200, 100:200] = True
zb = np.zeros((H, W), bool); zb[180:260, 210:300] = True
zc = np.zeros((H, W), bool); zc[450:550, 700:850] = True
gr = fond_choix.grouper([za, zb, zc])
petits = []
for i in range(9):
    z = np.zeros((H, W), bool); z[20 + 60 * i:40 + 60 * i, 20 + 90 * i:40 + 90 * i] = True
    petits.append(z)
rp, so, nbm = recettes.recuperer_fond_groupes("c.png", [("a.png", "ma.png", (0, 0, 64, 64), True, "x"),
                                                        ("b.png", "mb.png", (10, 20, 64, 48), False, "y")], nb=2)
refs_ok = all(v[0] in rp for n in rp.values() for v in n["inputs"].values() if isinstance(v, list) and len(v) == 2
              and isinstance(v[0], str))
verifier(sorted(map(sorted, gr)) == [[0, 1], [2]] and len(fond_choix.grouper(petits)) == fond_choix.MAXI_GROUPES
         and refs_ok and len(so) == 2 and nbm == 2,
         f"groupes d'éléments proches ({gr}) ; au plus {fond_choix.MAXI_GROUPES} ; recette par groupes cohérente")
# reflet non trouvé par SAM, sous un bateau : pris (formes sombres en vagues sous lui), pas la mer autour
mer = np.zeros((H, W, 3), np.uint8); mer[:] = (230, 160, 60)
coque = np.zeros((H, W), bool); coque[200:260, 380:520] = True
mer[coque] = (20, 10, 5)
for k in range(10):
    yy = 262 + 12 * k; dx = int(25 * np.sin(k))
    mer[yy:yy + 6, 400 + dx:500 + dx] = (60, 35, 15)
rf = fond_choix.reflet_sous(mer, coque)
verifier(rf[265:340, 430:470].mean() > 0.9 and not rf[:, :300].any() and not rf[:190].any(),
         f"reflet sous le bateau trouvé ({rf.sum()} px), pas la mer autour")
verifier("guitar" in fond_choix.PORTES and "sofa" not in fond_choix.PORTES and "rug" not in fond_choix.PORTES,
         "objets portés (guitare…) enlevés avec la personne qui les tient ; pas les meubles")
milieu = np.zeros((H, W), bool); milieu[100:500, 400:500] = True
gauche = np.zeros((H, W), bool); gauche[100:500, 20:120] = True
_f = np.zeros((200, 300), bool); _g = _f.copy(); _f[40:200, 100:200] = True; _g[80:110, 10:25] = True
_h = _f.copy(); _h[30:200, 80:220] = True
verifier("foreground" in fond_choix.consigne(["person", "person"], [_g, _f])
         and "Remove all 2 people" in fond_choix.consigne(["person", "person"], [_f, np.roll(_f, 90, 1)])
         and "foreground" not in fond_choix.consigne(["person"], [_f]),
         "la personne au premier plan est nommée ; deux personnes de même taille : « toutes »")
verifier(fond_choix.trace_collage(_h, _f, [_h]) and not fond_choix.trace_collage(_f, _f, [_h]),
         "bord du collage : pas une personne restée ; la vraie personne restée est vue")
_n = np.random.default_rng(3).normal(22, 3, (200, 300, 3)).clip(0, 255).astype(np.uint8)      # mur sombre
_s = _n.copy(); cv2.rectangle(_s, (120, 80), (170, 150), (34, 34, 36), -1); cv2.line(_s, (125, 100), (165, 100), (52, 52, 52), 3)
_m = np.zeros((200, 300), bool); _m[78:153, 118:173] = True
verifier(fond_choix.meme_dessin(_s, np.roll(_s, 3, 1), _m) > 0.6 > fond_choix.MEME_DESSIN > fond_choix.meme_dessin(_s, _n, _m),
         "sac sombre devant un mur sombre : reconnu comme enlevé ; gardé et un peu décalé : reconnu comme resté")
_t = np.zeros((200, 300), bool); _t[40:180, 60:240] = True; _t[90:110, 130:150] = False; _t[60:120, 160:230] = False
_c = fond_choix.combler_trous(_t)
verifier(_c[100, 140] and not _c[90, 200] and not _c[10, 10], "petit trou de la zone comblé ; grand trou et dehors laissés")
from pixane import fond as _fond
_o = np.full((400, 600, 3), 90, np.uint8)
_o[150:230, 200:290] = (40, 45, 40)                       # bout de table resté entre deux personnes
_zi = np.ones((400, 600), bool)
_zi[:90] = False
_zi[150:230, 200:290] = False
_zi[90:150, 240:246] = False                              # relié au reste par un mince couloir
_ri = np.full((400, 600, 3), 200, np.uint8)
_ri[:90] = 90
_i1 = _fond.ilots(_o, _ri, _zi)
_i2 = _fond.ilots(_o, _o, _zi)
_g = np.zeros((400, 600), bool)
_g[150:230, 200:290] = True
verifier(_i1[160:220, 210:280].all() and not _i1[:85].any(), "îlot de décor entre les personnes enlevées : refait aussi")
verifier(not _i2.any() and not _fond.ilots(_o, _ri, _zi, _g)[160:220, 210:280].any(),
         "îlot gardé tel quel par l'IA, ou objet non coché : laissé")
_p = np.full((200, 300, 3), 90, np.uint8); cv2.circle(_p, (150, 100), 30, (20, 60, 200), -1); cv2.line(_p, (130, 100), (170, 100), (240, 240, 240), 6)
_r = np.zeros((200, 300), np.uint8); cv2.circle(_r, (150, 100), 32, 1, -1); _r = _r > 0
_q = _p.copy(); _q[95:] = 90; _z = np.ones((200, 300), bool); _v = np.zeros((200, 300), bool); _v[150:190, 50:250] = True
verifier(len(fond_choix.temoins(["sign", "car"], [_r, _v], [False, True])) == 1 and not fond_choix.temoins(["sign", "text"], [_r, _r], [False, True])
         and fond_choix.temoin_abime(_p, _q, [_r], _z) and not fond_choix.temoin_abime(_p, np.roll(_p, 2, 0), [_r], _z),
         "panneau gardé à moitié effacé : vu ; intact ou un peu décalé : accepté")
from pixane import fond_uni as _fu
_o = np.full((120, 300, 3), (50, 42, 36), np.uint8); cv2.rectangle(_o, (4, 4), (295, 115), (220, 190, 110), 3)
cv2.putText(_o, "Roma", (30, 78), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (230, 200, 120), 5)
cv2.rectangle(_o, (200, 30), (260, 90), (235, 235, 235), -1); cv2.rectangle(_o, (212, 55), (248, 80), (20, 20, 20), -1)
_w = np.zeros((120, 300), bool); _w[30:95, 25:180] = True; _y = np.zeros((120, 300), bool); _y[22:98, 192:268] = True
_l = _fu.lettres_plaque(_o, _w)
_e, _ok = _fu.aplats(_o, [_l, _y])
verifier(_ok == [True, True] and np.abs(_e[10:110, 190:280].astype(int) - (50, 42, 36)).max() < 12
         and np.array_equal(_e[:8], _o[:8]), "symbole à côté d'un mot du même panneau : effacé sans IA, cadre intact")
c1 = fond_choix.consigne(["text", "person"], [milieu, milieu])
_plein = np.ones(milieu.shape, bool); _peu = np.zeros(milieu.shape, bool); _peu[: milieu.shape[0] // 4] = True
verifier(fond_choix.trop_de_texte(["text"], [_plein]) and not fond_choix.trop_de_texte(["text"], [_peu])
         and not fond_choix.trop_de_texte(["person"], [_plein])
         and "smudges" not in fond_choix.consigne(["text"], [_plein], lisible=True)
         and "every sign" in fond_choix.consigne(["text"], [_plein], lisible=True),
         "texte presque partout (enseignes) : image envoyée lisible, pas un grand flou")
c2 = fond_choix.consigne(["car", "person", "car"], [milieu, gauche, milieu])
verifier(c1.startswith("Remove the person in the middle of the picture. Some areas are blurry smudges")
         and c2.startswith("Remove the person on the left of the picture. Remove the car in the middle of the picture, with its shadow and its reflection. Show")
         and "Show" not in fond_choix.consigne(["text"], [milieu]) and "smudges" not in c2,
         "consigne de Qwen : une phrase par personne ou objet, placé ; taches à repeindre pour le texte")
bz = np.zeros((H, W), bool); bz[150:210, 100:700] = True
bo = fond_choix.boucher(titre, bz)
verifier(np.array_equal(bo[~bz], titre[~bz]) and np.abs(bo[bz].astype(int) - img[bz].astype(int)).mean() < 30,
         "texte coché bouché avec les couleurs voisines avant l'envoi (le reste intact)")

# texte sur un petit panneau de couleur, pochette blanche (C+C Music Factory, 12/12/2026) : rempli sans IA
from pixane import fond_uni
pan = np.full((400, 700, 3), 255, np.uint8); pan[220:380, 480:680] = (40, 5, 10)
nu = pan.copy()
cv2.putText(pan, "make", (500, 310), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (200, 30, 70), 4)
lp = cv2.dilate(np.any(pan != nu, axis=2).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
rp, op = fond_uni.aplats(pan, [lp])
verifier(op == [True] and np.abs(rp.astype(int) - nu).max() <= 4, "texte sur un petit panneau uni : rempli sans IA, panneau intact")
photo_b = np.random.default_rng(1).integers(0, 255, (400, 700, 3), dtype=np.uint8)
rb, ob = fond_uni.aplats(photo_b, [lp])
verifier(ob == [False] and np.array_equal(rb, photo_b), "texte sur un décor : laissé à l'IA")

# personne enlevée d'un fond blanc : ombre pâle enlevée, panneau voisin intact, bout mal découpé jamais remis
sc = np.full((400, 700, 3), 255, np.uint8)
om = np.zeros((400, 700), np.float32); om[330:350, 150:420] = 1
sc = np.clip(sc - cv2.GaussianBlur(om, (0, 0), 5)[..., None] * 45, 0, 255).astype(np.uint8)
sc[100:340, 200:300] = (20, 20, 30); sc[90:350, 330:450] = (40, 5, 10)
mp = np.zeros((400, 700), bool); mp[100:340, 200:296] = True                 # 4 px de la personne oubliés à droite
ia = sc.copy(); ia[60:380, 160:340] = 251                                    # l'IA a débordé sur le panneau
fp = fond_uni.analyser(sc, mp)
rp = fp.finir(fp.corriger(ia), sc, np.zeros(mp.shape, bool)) if fp is not None else ia
verifier(fp is not None and np.array_equal(rp[100:320, 332:338], sc[100:320, 332:338]), "fond uni : panneau voisin remis tel quel")
verifier(rp[110:320, 190:315].min() > 235, "fond uni : bout de la personne mal découpé pas remis")

# faux mot dessiné par l'IA à la place d'un texte enlevé : refait ; un mot ailleurs (pas coché) : jamais touché
from pixane import inventions
_fm = np.full((400, 800, 3), (200, 190, 60), np.uint8)
cv2.putText(_fm, "CRDGSERO", (60, 120), cv2.FONT_HERSHEY_DUPLEX, 2.6, (20, 20, 90), 8)
cv2.putText(_fm, "MUSIQUE", (60, 330), cv2.FONT_HERSHEY_DUPLEX, 2.6, (20, 20, 90), 8)
_zt = np.zeros((400, 800), bool); _zt[30:170, 30:700] = True
_lama0, inventions._lama = inventions._lama, lambda *a: None          # sans moteur : couleur unie seulement
_rf = inventions.nettoyer_texte(None, _fm, _zt, np.ones((400, 800), bool), __import__("threading").Event())
inventions._lama = _lama0
verifier(np.abs(_rf[40:160, 40:690].astype(int) - (200, 190, 60)).max() < 40 and np.array_equal(_rf[200:], _fm[200:]),
         "faux mot à la place du texte enlevé : refait ; l'autre mot intact")

# ---------------------------------------------------------------- 2. avec le vrai moteur
if len(sys.argv) >= 3:
    _memoire.disponible_go = _vraie_mesure       # vrai moteur : vraie mémoire libre (sinon la protection est coupée)
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
    from pixane.choix_personnes import ChoixPersonnes
    from pixane.dialogues import ChoixResultat
    from pixane.document import FORMAT_IMAGE, tableau
    from pixane.fenetre import Fenetre
    app = QApplication(sys.argv)
    f = Fenetre()
    f.resize(1500, 950)
    f.show()
    f.charger(sys.argv[2])
    verifier(f.doc.selection_vide(), "aucune sélection")
    debut = time.time()
    etat = {"choix": False, "dialogue": False}
    original = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()
    _recuperer = f.ia_recuperer_fond

    def _garder_coches(*a, **k):                       # éléments cochés, effacés de la fenêtre au lancement
        etat["coches"] = getattr(f, "_fond_elements", None)
        return _recuperer(*a, **k)
    f.ia_recuperer_fond = _garder_coches

    def surveiller():
        if not etat.get("lance"):
            if f.moteur.etat == "prêt":
                print(f"moteur prêt en {time.time() - debut:.0f} s", flush=True)
                etat["lance"] = time.time()
                etat["hist"] = f.historique.count()
                QTimer.singleShot(500, surveiller)
                f.ia_recuperer_fond()                    # ouvre la petite fenêtre (modale)
                return
            if time.time() - debut > 600:
                verifier(False, "moteur prêt en moins de 10 min")
                app.quit()
                return
        for d in app.topLevelWidgets():
            if isinstance(d, QMessageBox) and d.isVisible():     # erreur : recopiée, l'essai s'arrête
                verifier(False, "pas de message d'erreur (" + d.text() + ")")
                d.accept()
                f.doc.modifie = False
                f.moteur.arreter()
                app.quit()
                return
            if isinstance(d, ChoixPersonnes) and d.isVisible() and not etat["dialogue"]:
                etat["dialogue"] = True
                app.processEvents()
                d.grab().save(str(sortie / "fenetre_choix.png"))
                print("éléments proposés :", [d.liste.item(i).text() for i in range(d.liste.count())], flush=True)
                if len(sys.argv) >= 4 and sys.argv[3] == "texte":   # seulement le texte coché
                    from PySide6.QtCore import Qt
                    for i in range(d.liste.count()):
                        it = d.liste.item(i)
                        it.setCheckState(Qt.Checked if it.text().startswith(fond_choix.nom_affiche("text"))
                                         else Qt.Unchecked)
                    if not any(d.liste.item(i).checkState() == Qt.Checked for i in range(d.liste.count())):
                        print("aucun texte repéré : rien à enlever", flush=True)   # sinon l'essai attendait 80 min
                        d.reject()
                        f.doc.modifie = False
                        f.moteur.arreter()
                        app.quit()
                        return
                QTimer.singleShot(300, d.accept)
            n = len(getattr(d, "images", [])) if isinstance(d, ChoixResultat) and d.isVisible() else 0
            if n and etat.get("vu") != n:                  # une proposition peut être écartée (grand reste flou) :
                etat["vu"], etat["vu_t"] = n, time.time()  # moins de NB_FOND, stable 20 s = fini
            if n and (n >= recettes.NB_FOND or time.time() - etat["vu_t"] > 20) and not etat["choix"]:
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
        # (la sélection posée avant l'envoi à l'IA compte aussi dans l'historique : c'est l'image qui doit avoir changé)
        if (etat["dialogue"] and not etat["choix"] and f.historique.count() > etat.get("hist", 0)
                and np.any(tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)) != original)):
            etat["choix"] = True                       # texte sur une couleur unie : posé tout de suite, sans propositions
            print("posé sans IA, sans fenêtre de propositions", flush=True)
            QTimer.singleShot(1500, fin)
            return
        if time.time() - debut > 4800:
            verifier(False, "propositions en moins de 40 min")
            app.quit()
            return
        QTimer.singleShot(500, surveiller)

    def fin():
        app.processEvents()
        apres = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
        change = np.any(apres != original, axis=2).mean()
        verifier(etat["dialogue"], "fenêtre de choix montrée (tout coché : garder seulement le fond)")
        # limite : 80 %, ou la part des éléments cochés + 30 % quand ils couvrent presque toute l'image (façade
        # couverte d'enseignes, essais du 15/12/2026 : 61 % de texte, 83,5 % changé avec les bords fondus)
        coches = [np.asarray(k) > 0 for _m, k, _o in (etat.get("coches") or [])]
        part = np.logical_or.reduce(coches).mean() if coches and coches[0].shape == apres.shape[:2] else 0.0
        limite = max(0.8, min(0.95, part + 0.3))
        verifier(0.001 < change < limite, f"image retouchée par endroits seulement ({change:.1%} changé, "
                                          f"{part:.0%} coché, limite {limite:.0%})")
        f.grab().save(str(sortie / "fenetre_apres.png"))
        cv2.imwrite(str(sortie / "resultat.png"), cv2.cvtColor(apres, cv2.COLOR_RGBA2BGR))
        f.doc.modifie = False
        f.moteur.arreter()
        app.quit()

    QTimer.singleShot(1000, surveiller)
    app.exec()

print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)))
sys.exit(1 if erreurs else 0)
