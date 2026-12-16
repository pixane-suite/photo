"""IA > Récupérer le fond SANS sélection : le programme trouve, l'utilisateur choisit (08/12/2026).

Avant, l'IA décidait seule de « ce qui gêne » (fond_auto : Qwen sur toute l'image, sujet gardé) : elle se trompait
(un panneau lumineux pris pour un échafaudage) et ne pouvait pas savoir, dans un paysage, ce qu'il fallait enlever.
Maintenant : le texte (PP-OCRv4 + lettres exactes, voir fond_auto) et les personnes et objets (SAM 3.1) sont repérés,
montrés dans une fenêtre où l'on coche ce qu'il faut enlever (choix_personnes.ChoixElements) ; « Garder seulement le
fond » coche tout, personne principale comprise. Le sujet principal (détourage) est proposé aussi, même sans nom
dans la liste (une voiture de salon, un voilier). Ce qui est coché devient la sélection, puis Récupérer le fond avec
sélection (Qwen-Image-Edit, consigne nommant ce qui est coché) ; ce qui n'est pas coché est protégé.
"""
from __future__ import annotations

import cv2
import os
import re

import numpy as np

from .langue import tr

# ce que SAM 3.1 cherche : (mot anglais pour SAM et pour la consigne de Qwen, seuil, genre). SAM rend souvent la chose
# principale de l'image quel que soit le mot (« boat » ou « animal » sur une voiture, 08/12/2026) : l'ordre compte, le
# premier mot qui trouve un objet lui donne son nom (les doublons sont écartés). Genres : « gene » = ce qui gêne
# (personnes, véhicules, animaux, chantier), coché au départ ; « objet » = le reste (poteaux, lampadaires, valises,
# sapin…), proposé NON coché : SAM en invente quand on lui demande 120 mots (une montgolfière, un cadeau, une échelle
# dans un salon, défaut 6), et un lampadaire fait souvent partie du décor ; « decor » = meubles et objets d'une pièce, proposés NON cochés (une table, une lampe font partie
# du fond) ; « texte » = objets qui ne sont souvent qu'un titre (un titre pris pour un panneau) : écartés s'ils sont
# surtout faits de texte ; « attache » = ombre et reflet, jamais proposés seuls : ajoutés à l'objet qu'ils touchent (l'ombre
# d'une voiture restait sur la route, défaut 7). Animaux : seuil haut (les clous d'un mur capitonné pris pour des oiseaux, Culture Beat).
LISTE = [
    ("person", 0.35, "gene"),
    ("car", 0.6, "gene"), ("van", 0.6, "gene"), ("truck", 0.6, "gene"), ("bus", 0.6, "gene"),
    ("motorcycle", 0.6, "gene"), ("bicycle", 0.6, "gene"), ("scooter", 0.6, "gene"), ("tractor", 0.6, "gene"),
    ("boat", 0.6, "gene"), ("airplane", 0.6, "gene"), ("helicopter", 0.6, "gene"), ("drone", 0.6, "gene"),
    ("train", 0.6, "gene"), ("tram", 0.6, "gene"), ("hot air balloon", 0.6, "objet"), ("trailer", 0.6, "gene"),
    ("camper van", 0.6, "gene"), ("forklift", 0.6, "gene"), ("excavator", 0.6, "gene"), ("skateboard", 0.6, "objet"),
    ("jet ski", 0.6, "gene"), ("kayak", 0.6, "gene"), ("surfboard", 0.6, "objet"), ("buoy", 0.6, "objet"),
    ("lifebuoy", 0.6, "objet"),
    ("dog", 0.75, "gene"), ("cat", 0.75, "gene"), ("horse", 0.75, "gene"), ("cow", 0.75, "gene"),
    ("sheep", 0.75, "gene"), ("swan", 0.75, "gene"), ("duck", 0.75, "gene"), ("goose", 0.75, "gene"),
    ("deer", 0.75, "gene"), ("rabbit", 0.75, "gene"), ("squirrel", 0.75, "gene"), ("bird", 0.8, "gene"),
    ("trash can", 0.6, "gene"), ("traffic cone", 0.6, "gene"), ("construction barrier", 0.6, "gene"),
    ("scaffolding", 0.6, "gene"), ("crane", 0.6, "gene"), ("ladder", 0.6, "objet"), ("pole", 0.6, "objet"),
    ("street light", 0.6, "objet"), ("traffic light", 0.6, "objet"), ("power line", 0.6, "objet"),
    ("umbrella", 0.6, "objet"), ("shopping cart", 0.6, "gene"), ("stroller", 0.6, "gene"),
    ("wheelchair", 0.6, "objet"), ("suitcase", 0.6, "objet"), ("backpack", 0.6, "objet"), ("handbag", 0.6, "objet"),
    ("kite", 0.6, "objet"), ("balloon", 0.6, "objet"), ("tent", 0.6, "objet"), ("christmas tree", 0.6, "objet"),
    ("christmas decoration", 0.6, "objet"), ("gift box", 0.6, "objet"), ("fire hydrant", 0.6, "objet"),
    ("mailbox", 0.6, "objet"), ("parking meter", 0.6, "objet"), ("bicycle rack", 0.6, "objet"),
    ("garbage bag", 0.6, "gene"), ("cardboard box", 0.6, "objet"), ("barrel", 0.6, "objet"), ("pallet", 0.6, "objet"),
    ("wheelbarrow", 0.6, "objet"), ("bucket", 0.6, "objet"), ("garden hose", 0.6, "objet"),
    ("lawn mower", 0.6, "objet"), ("satellite dish", 0.6, "objet"), ("antenna", 0.6, "objet"),
    ("air conditioner", 0.6, "objet"), ("security camera", 0.6, "objet"), ("deck chair", 0.6, "objet"),
    ("beach towel", 0.6, "objet"), ("shopping bag", 0.6, "objet"), ("selfie stick", 0.6, "gene"),
    ("tripod", 0.6, "gene"), ("microphone", 0.6, "objet"),
    ("sign", 0.6, "texte"), ("flag", 0.6, "texte"), ("logo", 0.6, "texte"), ("watermark", 0.6, "texte"),
    ("sticker", 0.6, "texte"), ("graffiti", 0.6, "texte"), ("poster", 0.6, "texte"),
    ("billboard", 0.6, "texte"), ("license plate", 0.6, "texte"),
    ("chair", 0.6, "decor"), ("table", 0.6, "decor"), ("sofa", 0.6, "decor"), ("bench", 0.6, "decor"),
    ("bed", 0.6, "decor"), ("lamp", 0.6, "decor"), ("potted plant", 0.6, "decor"), ("vase", 0.6, "decor"),
    ("bottle", 0.6, "decor"), ("glass", 0.6, "decor"), ("cup", 0.6, "decor"), ("television", 0.6, "decor"),
    ("computer", 0.6, "decor"), ("phone", 0.6, "decor"), ("guitar", 0.6, "decor"),
    ("picture frame", 0.6, "decor"), ("mirror", 0.6, "decor"), ("clock", 0.6, "decor"), ("book", 0.6, "decor"),
    ("toy", 0.6, "decor"), ("ball", 0.6, "decor"), ("candle", 0.6, "decor"), ("cushion", 0.6, "decor"),
    ("rug", 0.6, "decor"), ("statue", 0.6, "decor"), ("flower pot", 0.6, "decor"),
    ("shadow", 0.5, "attache"), ("reflection", 0.5, "attache"),
]
OBJETS = [m for m, _, _ in LISTE]
SEUILS = [s for _, s, _ in LISTE]
GENRE = {m: g for m, _, g in LISTE}
MINI = 0.001         # objet de moins de 0,1 % de l'image : ignoré (bout de décor)
MAXI_DECOR = 0.35    # un « meuble » plus grand : SAM s'est trompé (la mer d'un coucher de soleil prise pour une table)
TEXTE = "text"
SUJET = "subject"    # le sujet principal (détourage), même s'il n'a pas de nom dans la liste


def nom_affiche(mot: str) -> str:
    return {TEXTE: tr("Texte"), SUJET: tr("Sujet principal"), "person": tr("Personne"), "car": tr("Voiture"),
            "van": tr("Camionnette"), "truck": tr("Camion"), "bus": tr("Bus"), "motorcycle": tr("Moto"),
            "bicycle": tr("Vélo"), "scooter": tr("Trottinette"), "tractor": tr("Tracteur"), "boat": tr("Bateau"),
            "airplane": tr("Avion"), "helicopter": tr("Hélicoptère"), "drone": tr("Drone"), "train": tr("Train"),
            "tram": tr("Tram"), "hot air balloon": tr("Montgolfière"), "dog": tr("Chien"), "cat": tr("Chat"),
            "horse": tr("Cheval"), "cow": tr("Vache"), "sheep": tr("Mouton"), "bird": tr("Oiseau"),
            "trash can": tr("Poubelle"), "traffic cone": tr("Cône de chantier"),
            "construction barrier": tr("Barrière de chantier"), "scaffolding": tr("Échafaudage"),
            "crane": tr("Grue"), "ladder": tr("Échelle"), "pole": tr("Poteau"), "street light": tr("Lampadaire"),
            "traffic light": tr("Feu de circulation"), "power line": tr("Câble électrique"),
            "umbrella": tr("Parapluie"), "shopping cart": tr("Caddie"), "stroller": tr("Poussette"),
            "wheelchair": tr("Fauteuil roulant"), "suitcase": tr("Valise"), "backpack": tr("Sac à dos"),
            "handbag": tr("Sac à main"), "kite": tr("Cerf-volant"), "balloon": tr("Ballon de baudruche"),
            "tent": tr("Tente"), "sign": tr("Panneau"), "flag": tr("Drapeau"), "logo": tr("Logo"),
            "watermark": tr("Filigrane"), "sticker": tr("Autocollant"), "graffiti": tr("Graffiti"),
            "poster": tr("Affiche"), "chair": tr("Chaise"), "table": tr("Table"), "sofa": tr("Canapé"),
            "bench": tr("Banc"), "bed": tr("Lit"), "lamp": tr("Lampe"), "potted plant": tr("Plante"),
            "vase": tr("Vase"), "bottle": tr("Bouteille"), "glass": tr("Verre"), "cup": tr("Tasse"),
            "television": tr("Télévision"), "computer": tr("Ordinateur"), "phone": tr("Téléphone"),
            "guitar": tr("Guitare"), "picture frame": tr("Cadre"), "mirror": tr("Miroir"), "clock": tr("Horloge"),
            "book": tr("Livre"), "toy": tr("Jouet"), "ball": tr("Ballon"),
            "trailer": tr("Remorque"),
            "camper van": tr("Camping-car"),
            "forklift": tr("Chariot élévateur"),
            "excavator": tr("Pelleteuse"),
            "skateboard": tr("Skateboard"),
            "jet ski": tr("Jet-ski"),
            "kayak": tr("Kayak"),
            "surfboard": tr("Planche de surf"),
            "buoy": tr("Bouée"),
            "lifebuoy": tr("Bouée de sauvetage"),
            "swan": tr("Cygne"),
            "duck": tr("Canard"),
            "goose": tr("Oie"),
            "deer": tr("Cerf"),
            "rabbit": tr("Lapin"),
            "squirrel": tr("Écureuil"),
            "christmas tree": tr("Sapin de Noël"),
            "christmas decoration": tr("Décoration de Noël"),
            "gift box": tr("Cadeau"),
            "fire hydrant": tr("Bouche d'incendie"),
            "mailbox": tr("Boîte aux lettres"),
            "parking meter": tr("Parcmètre"),
            "bicycle rack": tr("Range-vélos"),
            "garbage bag": tr("Sac poubelle"),
            "cardboard box": tr("Carton"),
            "barrel": tr("Tonneau"),
            "pallet": tr("Palette"),
            "wheelbarrow": tr("Brouette"),
            "bucket": tr("Seau"),
            "garden hose": tr("Tuyau d'arrosage"),
            "lawn mower": tr("Tondeuse"),
            "satellite dish": tr("Antenne parabolique"),
            "antenna": tr("Antenne"),
            "air conditioner": tr("Climatiseur"),
            "security camera": tr("Caméra de surveillance"),
            "deck chair": tr("Transat"),
            "beach towel": tr("Serviette de plage"),
            "shopping bag": tr("Sac de courses"),
            "selfie stick": tr("Perche à selfie"),
            "tripod": tr("Trépied"),
            "microphone": tr("Micro"),
            "billboard": tr("Panneau publicitaire"),
            "license plate": tr("Plaque d'immatriculation"),
            "candle": tr("Bougie"),
            "cushion": tr("Coussin"),
            "rug": tr("Tapis"),
            "statue": tr("Statue"),
            "flower pot": tr("Pot de fleurs")}.get(mot, mot)


# ce qu'une personne tient ou porte : enlevé avec elle quand il la touche (sinon il flottait seul, défaut 6) ; les
# meubles, la télévision, les plantes, le tapis restent
# objets plats posés ou accrochés : gardés tels quels à côté de ce qu'on enlève (le coin d'une affiche redessiné en
# canapé, défaut 6). Pas les coussins ni les bouteilles : protégés, ils découpaient la zone refaite
PLATS = {"poster", "picture frame", "painting", "mirror", "clock", "television", "sign"}

PORTES = {"guitar", "phone", "bottle", "glass", "cup", "book", "toy", "ball", "computer", "suitcase", "backpack",
          "handbag", "umbrella", "selfie stick", "tripod", "microphone", "shopping bag", "skateboard", "surfboard"}


# Note de confiance de SAM (13/12/2026, 20 photos enregistrées) : une vraie voiture 0,93, un vrai vélo 0,70 à 0,97, un
# faux avion 0,60, une fausse chaise 0,65. Sous NOTE_VUE, l'objet n'est pas proposé ; sous NOTE_COCHE, il est proposé
# sans être coché. Personnes à part : une foule sombre descend à 0,35, et une personne oubliée reste dans le décor.
NOTE_VUE = {"gene": 0.7, "objet": 0.75, "texte": 0.75, "decor": 0.8}
NOTE_COCHE = 0.82
NOTE_PERSONNE = 0.5
NOTE_RESTE = 0.5     # contrôle du résultat : sous cette note, la forme vue à la place de la personne enlevée est une
                     # fausse alerte (0,36 à 0,49 sur du sable ou un ciel vides ; une vraie personne : 0,93 et plus)
TROP_DE_NOMS = 8     # la même forme trouvée par tant de mots, sans qu'aucun soit sûr (NOTE_SURE) : SAM ne sait pas ce
NOTE_SURE = 0.9      # que c'est (le mot « Pop » d'un titre : camionnette, boîte aux lettres, banc… 25 noms)


def coche_au_depart(mot: str, note: float = 1.0) -> bool:
    """Coché quand la fenêtre s'ouvre : le texte, le sujet principal et ce qui gêne vraiment (personnes, véhicules,
    animaux, chantier), plus un filigrane, si SAM en est sûr (note) ; le reste est proposé non coché."""
    if mot in (TEXTE, SUJET):
        return True
    if mot == "person":
        return note >= NOTE_PERSONNE
    return (mot == "watermark" or GENRE.get(mot) == "gene") and note >= NOTE_COCHE


def coches_au_depart(mots: list[str], notes: list[float]) -> list[bool]:
    """coche_au_depart pour toute la liste, par famille : quand une vache est sûre, les autres vaches proposées sont
    cochées aussi (quatre vaches sur huit restaient dans le pré, la moitié d'une foule sur la photo, 13/12/2026)."""
    seuls = [coche_au_depart(m, n) for m, n in zip(mots, notes)]
    familles = {m for m, c in zip(mots, seuls) if c}
    return [c or m in familles for m, c in zip(mots, seuls)]


def note_de(texte: str) -> list[float]:
    """Notes lues dans la sortie « bboxes » de SAM3_Detect (une par objet, dans l'ordre des masques)."""
    return [float(x) for x in re.findall(r"""['"]score['"]: *([0-9.eE+-]+)""", texte)]


def trier(trouves: list, mini: float = 0.7) -> list[tuple[str, np.ndarray, float, list[str]]]:
    """[(mot, masque, note)] -> une entrée par forme : (mot le mieux noté, masque, note, autres noms presque aussi bien
    notés). Avant, le premier mot de la liste l'emportait : une affiche (0,96) s'appelait « tram » (0,81). Écartées :
    les notes trop basses et les formes que SAM nomme de toutes les façons."""
    formes: list[list] = []
    for mot, m, note in sorted(trouves, key=lambda t: -t[2]):
        a = m.sum()
        # « person » et « attache » (ombres) ne se mélangent pas aux objets : jugés à part par elements()
        if mot == "person" or GENRE.get(mot) == "attache":
            formes.append([mot, m, note, [(mot, note)]])
            continue
        f = next((f for f in formes if f[0] != "person" and GENRE.get(f[0]) != "attache"
                  and (m & f[1]).sum() > mini * max(a, f[1].sum())), None)
        if f is None:
            formes.append([mot, m, note, [(mot, note)]])
        elif mot not in [n for n, _ in f[3]]:
            f[3].append((mot, note))
    out = []
    for mot, m, note, noms in formes:
        genre = GENRE.get(mot, "gene")
        if mot != "person" and genre != "attache":
            if note < NOTE_VUE.get(genre, 0.7) or len(noms) >= TROP_DE_NOMS and note < NOTE_SURE:
                continue
        out.append((mot, m, note, [n for n, v in noms if v >= note - 0.06]))
    return out


def rectangle(m: np.ndarray) -> bool:
    """Grande forme qui remplit presque tout son cadre : une photo ou une affiche, pas une personne (une pochette
    entière prise pour une personne, 13/12/2026)."""
    ys, xs = np.nonzero(m)
    return m.mean() > 0.1 and m.sum() > 0.9 * (np.ptp(ys) + 1) * (np.ptp(xs) + 1)


DECOR_MINI = 0.25    # part de l'image qui doit rester pour deviner le fond


def trop_peu_de_decor(masques: list[np.ndarray]) -> bool:
    """Ce qui est coché couvre presque toute l'image : plus assez de décor pour que l'IA devine le fond (11 personnes
    d'une fête enlevées : image noire après 11 minutes, 13/12/2026)."""
    return bool(masques) and 1.0 - float(np.logical_or.reduce(masques).mean()) < DECOR_MINI


def elements(rgb: np.ndarray, trouves: list[tuple[str, np.ndarray]], mots: list[np.ndarray],
             sujet_principal: np.ndarray | None = None, possibles: list | None = None,
             ombres: list | None = None, notes: list | None = None) -> list[tuple[str, np.ndarray]]:
    """trouves : (mot, masque) ou (mot, masque, note de SAM) ; avec les notes, trier() garde le nom le mieux noté et
    écarte les objets douteux. notes (liste remplie, une entrée par élément) : la note (1.0 sans note).
    [(mot, masque bool)] montrés dans la fenêtre : les textes (un par mot repéré, lettres exactes), le sujet
    principal (détourage) s'il n'est pas déjà proposé, puis les personnes et objets de SAM.
    Écartés : un masque de plus de la moitié de l'image (SAM « sign » sur toute une pochette), un meuble de plus de
    35 %, un « panneau » surtout fait de texte (un titre), un objet surtout dans une personne (une chanteuse prise pour
    un vélo), un doublon. Une « personne » surtout dans une zone de texte est un titre (défaut 5). Un « texte » surtout
    dans un véhicule, un animal… n'en est pas un (la silhouette d'un voilier lue comme du texte, défaut 8).
    possibles (liste remplie, une entrée par élément rendu) : les mots qui ont tous trouvé cet élément ; plusieurs =
    nom douteux (un voilier trouvé par « truck », « train » et « boat », défaut 8) : à faire choisir par l'IA de
    description (voir choisir_nom), sinon Qwen reçoit « enlève le camion » et garde le bateau.
    ombres (liste remplie, une entrée par élément) : l'ombre ou le reflet ajouté à l'élément (ou None), à boucher
    avant l'envoi : Qwen recopie une ombre qu'il voit, même quand on lui demande de l'enlever (défaut 7)."""
    from . import fond_auto, fond_uni
    H, W = rgb.shape[:2]
    if trouves and len(trouves[0]) > 2:
        tries = trier([(mot, m, n) for mot, m, n in trouves if mot != "person" or not rectangle(m)])
    else:
        tries = [(mot, m, 1.0, [mot]) for mot, m in trouves]
    note_m = {(mot, id(m)): n for mot, m, n, _a in tries}        # (le masque garde son identité jusqu'au tri plus bas)
    autres = {(mot, id(m)): a for mot, m, _n, a in tries}
    trouves = [(mot, m) for mot, m, _n, _a in tries]
    # SAM prend parfois un titre pour une personne (lettres fantaisie, défaut 5 du 08/12/2026) : les lettres, jamais
    # découpées dans une personne, n'étaient alors pas bouchées et Qwen gardait le titre. Ce qui tombe surtout dans
    # une zone de texte repérée par PP-OCRv4 n'est pas une personne.
    zone_texte = np.zeros((H, W), bool)
    for b in mots:
        zone_texte |= b
    trouves = [(mot, m) for mot, m in trouves
               if mot != "person" or (m & zone_texte).sum() <= 0.5 * max(1, m.sum())]
    pers = [m for mot, m in trouves if mot == "person" and m.mean() >= 0.03]
    sujet = np.zeros((H, W), bool)
    for m in pers:
        sujet |= m
    sujet = cv2.dilate(sujet.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    textes: list[np.ndarray] = []
    noyaux: list[np.ndarray] = []           # les mêmes avant élargissement
    texte = np.zeros((H, W), bool)
    for n_mot, b in enumerate(mots):
        # mot sur un panneau de couleur unie : ses lettres exactes, sans le bord des halos, qui prenait le cadre
        plaque = fond_uni.lettres_plaque(
            rgb, b, np.logical_or.reduce([x for i, x in enumerate(mots) if i != n_mot]) if len(mots) > 1 else None) if not (b & sujet).any() else None
        if plaque is not None:
            if plaque.mean() > 0.00006:
                double = next((i for i, t in enumerate(textes) if (t & plaque).sum() > 0.5 * min(t.sum(), plaque.sum())),
                              None)
                if double is None:
                    textes.append(plaque)
                    noyaux.append(plaque)
                else:
                    textes[double], noyaux[double] = textes[double] | plaque, noyaux[double] | plaque
                texte |= plaque
            continue
        lt = fond_auto.lettres(rgb, [b], sujet)
        if (b & sujet).any():               # mot posé sur une personne (« VOL. 01 » sur un passant, défaut 3) : les
            lt |= fond_auto.lettres(rgb, [b]) & b     # lettres prises aussi sur elle, dans le cadre du mot seulement
        soeur = soeurs(rgb, lt, sujet | texte)  # lettres très espacées que le repérage a sautées (bord ajouté plus bas,
        noyau = lt | soeur                      # à la mesure du mot : elles sont sur d'autres lignes)
        lt = lt | halo(rgb, lt) | lueur_autour(rgb, lt)                 # les lettres seules (la lueur d'une silhouette au soleil couchant
        if lt.any():                            # couvrait tout le bateau, défaut 8) ; bord : le bouchage prenait ses
            ys = np.nonzero(lt.any(axis=1))[0]  # couleurs dans le liseré sombre du logo et redessinait un cadre
            n = max(3, int(0.08 * (ys.max() - ys.min() + 1)))     # (défaut 6) ; petits trous fermés
            kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
            lt = cv2.dilate(cv2.morphologyEx(lt.astype(np.uint8), cv2.MORPH_CLOSE, kk), kk) > 0
            if soeur.any():
                lt |= cv2.dilate(soeur.astype(np.uint8), kk) > 0
        if lt.mean() > 0.0002:
            double = next((i for i, t in enumerate(textes) if (t & lt).sum() > 0.5 * min(t.sum(), lt.sum())), None)
            if double is not None:              # même mot repéré deux fois (« Paper Walls », défaut 2) : réunis
                textes[double] = textes[double] | lt
                noyaux[double] = noyaux[double] | noyau
            else:
                textes.append(lt)
                noyaux.append(noyau)
            texte |= lt
    rang = {m: i for i, m in enumerate(OBJETS)}
    gardes: list[np.ndarray] = []
    objets: list[tuple[str, np.ndarray]] = []
    noms: list[list[str]] = []
    ajouts: list = []
    notes_o: list[float] = []
    attaches = [m for mot, m in trouves if GENRE.get(mot) == "attache"]
    for mot, m in sorted(trouves, key=lambda t: (t[0] != "person", -round(note_m[(t[0], id(t[1]))], 2),
                                                        rang.get(t[0], 999), -t[1].sum())):
        a = m.sum()
        genre = GENRE.get(mot, "gene")
        if genre == "attache":
            continue
        if a < (0.0002 if mot == "person" else MINI) * H * W or a > (MAXI_DECOR if genre in ("decor", "texte") else 0.5) * H * W:
            continue
        if genre != "gene" and (m & texte).sum() > 0.5 * a:
            continue
        if mot != "person" and (m & sujet).sum() > 0.6 * a:
            continue
        meme = [i for i, g in enumerate(gardes) if (m & g).sum() > 0.7 * max(a, g.sum())]
        if meme:
            if mot not in noms[meme[0]] and note_m.get((mot, id(m)), 1.0) >= notes_o[meme[0]] - 0.06:
                noms[meme[0]].append(mot)
            continue
        gardes.append(m)
        objets.append((mot, m))
        noms.append(list(autres.get((mot, id(m)), [mot])))
        ajouts.append(None)
        notes_o.append(note_m.get((mot, id(m)), 1.0))
    # ombres et reflets : ajoutés à l'objet (pas au texte) qu'ils touchent, s'ils ne sont pas démesurés
    for o in attaches:
        if o.sum() > 0.3 * H * W:
            continue
        e = max(3, int(0.004 * max(H, W))) | 1
        tour = (cv2.dilate(o.astype(np.uint8), np.ones((e, e), np.uint8)) > 0) & ~o
        for i, (mot, m) in enumerate(objets):
            # l'ombre doit border l'objet sur une bonne part de son tour : l'ombre d'une colline qui touche juste un
            # coin de la voiture n'est pas la sienne
            if ((tour & m).sum() > 0.1 * tour.sum() and o.sum() <= 3 * m.sum()
                    and (o & ~m).sum() > 0.3 * o.sum()):
                objets[i] = (mot, m | o)
                ajouts[i] = (o & ~m) if ajouts[i] is None else ajouts[i] | (o & ~m)
                break
    # reflet ou ombre que SAM n'a pas vu, sous un véhicule, un bateau, un animal (pas une personne : un canapé ou
    # des meubles sous elle seraient pris)
    for i, (mot, m) in enumerate(objets):
        if mot != "person" and GENRE.get(mot, "gene") == "gene" and ajouts[i] is None:
            r = reflet_sous(rgb, m)
            if r.any() and r.sum() <= 3 * m.sum():   # dans la zone, mais pas bouché : une grande tache lisse
                objets[i] = (mot, m | r)             # dans la mer était recopiée telle quelle par Qwen (défaut 8) ;
                                                     # la consigne lui demande d'enlever l'ombre et le reflet
    # texte lu sur un véhicule, un animal, un bateau… (sa silhouette) : pas du texte ; mais un « objet » fait surtout
    # de lettres (lettres rayées prises pour une barrière de chantier, défaut 5) est un faux objet : c'est lui qui part
    lettres_seules = np.zeros((H, W), bool)
    for nl in noyaux:
        lettres_seules |= nl
    if lettres_seules.any():
        e = max(3, int(0.01 * max(H, W))) | 1
        autour_l = cv2.dilate(lettres_seules.astype(np.uint8), np.ones((e, e), np.uint8)) > 0
        # … des traits de lettres avec du fond entre eux ; une silhouette pleine lue comme des lettres (bateau à
        # contre-jour) reste l'objet
        def morceaux(m):                            # lettres séparées dans l'objet (une silhouette : 1 ou 2)
            n, _l, st, _c = cv2.connectedComponentsWithStats((m & lettres_seules).astype(np.uint8))
            return int((st[1:, cv2.CC_STAT_AREA] >= max(20, 0.005 * m.sum())).sum())
        # (ou bien beaucoup de lettres séparées, même avec un morceau de décor : « BRUNO » et le haut d'un rideau pris
        # pour un tram ; refait, le bord du cadre de la photo ondulait, essais du 08/12/2026)
        faux = [i for i, (mot, m) in enumerate(objets)
                if mot != "person" and ((m & autour_l).sum() > 0.35 * m.sum()
                                        and (m & lettres_seules).sum() > 0.2 * m.sum() and morceaux(m) >= 4
                                        or (m & autour_l).sum() > 0.2 * m.sum()
                                        and (m & lettres_seules).sum() > 0.12 * m.sum() and morceaux(m) >= 5)]
        if os.environ.get("PIXANE_TRACE_FOND"):
            print("objets sur les lettres :", [(mot, round(float((m & autour_l).sum() / max(1, m.sum())), 2),
                                                round(float((m & lettres_seules).sum() / max(1, m.sum())), 2),
                                                morceaux(m)) for mot, m in objets], flush=True)
        for i in reversed(faux):
            del objets[i], noms[i], ajouts[i], gardes[i], notes_o[i]
    # le texte n'est écarté que si ses « lettres » remplissent l'objet (la silhouette elle-même) ; un texte écrit sur
    # un objet ou par-dessus reste du texte
    concrets = [i for i, (mot, m) in enumerate(objets) if mot != "person" and GENRE.get(mot, "gene") == "gene"]
    gardes_t = []
    for lt, nl in zip(textes, noyaux):
        silhouette = next((i for i in concrets if (nl & objets[i][1]).sum() > 0.5 * nl.sum()
                           and (nl & objets[i][1]).sum() > 0.5 * objets[i][1].sum()), None)
        if silhouette is None:
            gardes_t.append(lt)
        else:
            # l'objet garde ces « lettres » : elles sont bouchées avec lui s'il est coché (un titre rouge « Bryan »
            # pris pour un véhicule restait tel quel, Qwen ne l'enlevait pas ; essais du 08/12/2026). Pour une vraie
            # silhouette (bateau à contre-jour), la boucher aide aussi Qwen à l'enlever.
            ajouts[silhouette] = lt if ajouts[silhouette] is None else ajouts[silhouette] | lt
    textes = gardes_t
    out: list[tuple[str, np.ndarray]] = [(TEXTE, lt) for lt in textes]
    poss: list[list[str]] = [[TEXTE] for _ in textes]
    if sujet_principal is not None and sujet_principal.shape == (H, W):
        sp = sujet_principal
        a = sp.sum()
        deja = any((sp & g).sum() > 0.6 * a for g in gardes + textes)
        # l'objet est le sujet principal lui-même : le détourage confirme SAM (un vrai vélo noté 0,75)
        for i, (_mot, m) in enumerate(objets):
            if (sp & m).sum() > 0.6 * max(a, m.sum()):
                notes_o[i] = 1.0
        # le sujet détouré est surtout une personne déjà proposée : ce qu'il a en plus (ailes, flèches qui la
        # traversent, instrument) lui est ajouté, sinon ces morceaux restaient flotter (essais du 09/12/2026)
        for i, (mot, m) in enumerate(objets):
            if mot == "person" and (sp & m).sum() > 0.6 * a and (sp & ~m).sum() <= 1.0 * m.sum():
                objets[i] = (mot, m | sp)
                break
        nb, lab, st, _ = cv2.connectedComponentsWithStats(sp.astype(np.uint8))
        groupe = nb > 1 and st[1:, cv2.CC_STAT_AREA].max() >= 0.8 * a     # pas une dentelle de morceaux (défaut 6)
        if (0.005 * H * W <= a <= 0.6 * H * W and groupe and not deja and (sp & zone_texte).sum() <= 0.5 * a):
            out.append((SUJET, sp))
            poss.append([SUJET])
    if possibles is not None:
        possibles[:] = poss + noms
    if ombres is not None:
        ombres[:] = [None] * len(poss) + ajouts
    if notes is not None:
        notes[:] = [1.0] * len(poss) + notes_o
    return out + objets


def soeurs(rgb: np.ndarray, lt: np.ndarray, interdit: np.ndarray) -> np.ndarray:
    """Lettres sœurs d'un mot : taches de la couleur de ses lettres, de leur taille, sur le même fond, tout près, que
    le repérage a sautées (texte aux lettres très espacées : « y o u » de C+C Music Factory, 11/12/2026). Sans elles,
    l'IA reçoit un panneau à moitié masqué avec des lettres qui dépassent, et rend une bouillie."""
    vide = np.zeros_like(lt)
    if lt.sum() < 30:
        return vide
    H, W = lt.shape
    x, y, w, h = cv2.boundingRect(lt.astype(np.uint8))
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    m = max(4, h // 2)
    x0, y0, x1, y1 = max(0, x - 3 * h), max(0, y - 3 * h), min(W, x + w + 3 * h), min(H, y + h + 3 * h)
    boite = np.ascontiguousarray(rgb[y0:y1, x0:x1])
    lab = cv2.cvtColor(boite, cv2.COLOR_RGB2LAB).astype(np.float32)
    l8 = lt[y0:y1, x0:x1].astype(np.uint8)
    tour = (cv2.dilate(l8, k(m)) > 0) & ~(cv2.dilate(l8, k(max(2, m // 2))) > 0)
    if tour.sum() < 30:
        return vide
    cf = np.median(lab[tour], axis=0)
    dist_f = np.linalg.norm(lab - cf, axis=2)
    lettres = (l8 > 0) & (dist_f > 25)
    if lettres.sum() < 20 or float(np.std(lab[tour], axis=0).mean()) > 12:     # fond pas uni : rien à deviner
        return vide
    cl = np.median(lab[lettres], axis=0)
    ecart = float(np.linalg.norm(cl - cf))
    if ecart < 30:
        return vide
    nb, et, st, _ = cv2.connectedComponentsWithStats(lettres.astype(np.uint8), connectivity=8)
    grandes = st[1:][st[1:, cv2.CC_STAT_AREA] >= 10]
    if not len(grandes):
        return vide
    hl, al = float(np.median(grandes[:, cv2.CC_STAT_HEIGHT])), float(np.median(grandes[:, cv2.CC_STAT_AREA]))
    meme = (np.linalg.norm(lab - cl, axis=2) < 0.45 * ecart) & ~(cv2.dilate(l8, k(2)) > 0) & ~interdit[y0:y1, x0:x1]
    proche = cv2.dilate(l8, k(int(2.5 * hl) + 1)) > 0
    nb, et, st, _ = cv2.connectedComponentsWithStats(meme.astype(np.uint8), connectivity=8)
    out = np.zeros(meme.shape, np.uint8)
    for i in range(1, nb):
        l, t, ww, hh, aire = st[i]
        if not (0.4 * hl <= hh <= 1.6 * hl and 0.2 * al <= aire <= 3 * al):
            continue
        c = et == i
        if not (c & proche).any():
            continue
        autour = (cv2.dilate(c.astype(np.uint8), k(max(3, int(hl // 3)))) > 0) & ~c & ~meme
        if autour.sum() and float(np.median(np.linalg.norm(lab[autour] - cf, axis=1))) > 20:
            continue                                    # pas sur le même fond (autre décor)
        out[c] = 1
    if not out.any():
        return vide
    r = max(4, int(0.03 * min(hl, 400)))
    res = np.zeros_like(lt)
    res[y0:y1, x0:x1] = cv2.dilate(out, k(r)) > 0
    return res


def lueur_autour(rgb: np.ndarray, sel: np.ndarray, visible: np.ndarray | None = None, voulue: bool = False) -> np.ndarray:
    """Voir _lueur : cherchée d'abord près des lettres, puis plus loin seulement si elle continue au-delà (« MADRID
    City » agrandi : 75 px, la recherche s'arrêtait à 57, 12/12/2026). visible : pixels de la photo (pas les zones
    transparentes, dont le fond uni fausserait la mesure). voulue : l'utilisateur dit qu'il y a une lueur (case « Avec
    la lueur ») : recherche moins sévère si la première ne trouve rien."""
    for souple in ((False, True) if voulue else (False,)):
        for portee in (0.035, 0.075, 0.13):
            lueur, continue_ = _lueur(rgb, sel, visible, portee, souple)
            if not continue_:
                break
        if lueur.any():
            break
    return lueur


def lueur_choisie(image, sel: np.ndarray, voulue: bool = False) -> np.ndarray:
    """La même, pour une image du document (QImage, transparence comprise) et une sélection 0..255."""
    from .document import FORMAT_IMAGE, a_plat, tableau
    rgba = tableau(image.convertToFormat(FORMAT_IMAGE))
    return lueur_autour(np.ascontiguousarray(a_plat(rgba)), sel > 127, rgba[:, :, 3] > 127, voulue)


def _lueur(rgb: np.ndarray, sel: np.ndarray, visible: np.ndarray | None, portee: float,
           souple: bool = False) -> tuple[np.ndarray, bool]:
    """Lueur (néon, lueur externe) autour de lettres ou d'un dessin choisis à la main : sa largeur est mesurée sur la
    photo (écart avec le décor selon la distance aux lettres), sans lire le texte (les titres stylisés ne sont pas
    reconnus). -> (H, W) bool à ajouter à la sélection, vide s'il n'y a pas de lueur ; puis True si elle continue
    plus loin que la portée (part du grand côté). Les lettres voisines pas
    choisies gardent la leur. Sans elle, Effacer laissait le mot dessiné par sa lueur (David Max, 12/12/2026)."""
    H, W = sel.shape
    vide = np.zeros((H, W), bool)
    maxi = max(24, int(portee * max(H, W)))
    if sel.sum() < 50:
        return vide, False
    ys, xs = np.nonzero(sel)
    m = 2 * maxi + 4
    y0, y1, x0, x1 = max(0, ys.min() - m), min(H, ys.max() + m + 1), max(0, xs.min() - m), min(W, xs.max() + m + 1)
    z = sel[y0:y1, x0:x1]
    lab = cv2.cvtColor(np.ascontiguousarray(rgb[y0:y1, x0:x1]), cv2.COLOR_RGB2LAB).astype(np.float32)
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    dz = cv2.distanceTransform(1 - z.astype(np.uint8), cv2.DIST_L2, 5)
    vu = np.ones(z.shape, bool) if visible is None else visible[y0:y1, x0:x1]
    loin = (dz > maxi) & (dz <= 2 * maxi) & vu
    if loin.sum() < 100:
        return vide, False
    # les lettres elles-mêmes : la couleur de la sélection la plus éloignée du décor (la sélection prend parfois aussi
    # un morceau de décor)
    fond = np.median(lab[loin], axis=0)
    pts = lab[z]
    ech = pts[np.linspace(0, len(pts) - 1, min(len(pts), 20000)).astype(int)]
    _c, etq, centres = cv2.kmeans(ech, 2, None, (3, 20, 0.5), 2, cv2.KMEANS_PP_CENTERS)
    i = int(np.abs(centres - fond).sum(axis=1).argmax())
    if np.abs(centres[0] - centres[1]).max() < 30:             # lettres d'une seule couleur : pas deux groupes
        etq[:] = i
    elif (etq == i).mean() < 0.08:                             # quelques pixels (reflet, bord) : les lettres sont l'autre groupe
        i = 1 - i
    coul = np.median(ech[etq[:, 0] == i], axis=0)
    v = coul - fond
    n2 = float((v * v).sum())
    if n2 < 40 ** 2 or (etq == i).mean() < 0.08:
        return vide, False
    proches = np.abs(lab - coul).max(axis=2) < 30              # couleur des lettres, choisies ou non
    lettres = cv2.morphologyEx((proches & z).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
    if lettres.sum() < 50:
        return vide, False
    d = cv2.distanceTransform(1 - lettres.astype(np.uint8), cv2.DIST_L2, 5)
    # lettres d'à côté, pas choisies : leur lueur reste
    autres = cv2.morphologyEx((proches & (dz > 3)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    da = cv2.distanceTransform(1 - autres, cv2.DIST_L2, 5) if autres.any() else np.full(d.shape, 1e6, np.float32)
    libre = ~proches & (da > d) & vu
    t = ((lab - fond) @ v) / n2
    profil = []
    for e in range(1, maxi + 1):
        q = libre & (d > e - 1) & (d <= e)
        profil.append(float(np.median(t[q])) if q.sum() >= 20 else np.nan)
    p = np.array(profil, np.float32)
    if np.isnan(p).all():
        return vide, False
    p = np.interp(np.arange(maxi), np.nonzero(~np.isnan(p))[0], p[~np.isnan(p)])
    p = p - float(np.median(p[int(0.75 * maxi):]))            # 0 = le décor, hors de la lueur
    depart = int(min(5, maxi - 1))                             # les 4 premiers px : bord adouci normal des lettres
    # une lueur décroît depuis les lettres, puis plus rien ne change ; un décor qui varie ne fait pas ce dessin
    haut = float(p[depart - 1])
    if haut < (0.035 if souple else 0.07):
        return vide, False
    # (un liseré sombre ou un reflet au ras des lettres fait remonter un peu la mesure : permis en proportion)
    if not souple and np.diff(p[1:depart + 4]).max() > max(0.04, (0.3 if haut > 0.25 else 0.12) * haut):
        return vide, False
    sous = np.nonzero(p[depart:] < (0.1 * haut if souple else max(0.012, 0.04 * haut)))[0]
    if not len(sous):
        return vide, True
    large = depart + int(sous[0]) + 2
    if large > 0.7 * maxi:                                     # (le « décor » mesuré était encore dans la lueur)
        return vide, True
    if not souple and np.abs(p[large:]).max() > 0.3 * haut:
        return vide, False
    out = vide.copy()
    prise = (d <= large) & (da > d) & ~z
    # point d'un i, étincelle : morceau pas choisi, mais entouré par la lueur de tous côtés : il part avec elle
    nb, trous, st, _c = cv2.connectedComponentsWithStats((~(prise | z)).astype(np.uint8), connectivity=4)
    hz, lz = z.shape
    for t in range(1, nb):
        x, y, w, h, aire = st[t]
        if x > 0 and y > 0 and x + w < lz and y + h < hz and aire < 4 * large * large and autres[trous == t].any():
            prise |= trous == t
    out[y0:y1, x0:x1] = prise
    return out, False


def _decor_continue(img: np.ndarray, connu: np.ndarray) -> np.ndarray:
    """img (float, h, w, 3) : les pixels pas connus reçoivent la couleur des connus voisins, en douceur (moyennes de plus
    en plus petites, puis retour)."""
    poids = connu.astype(np.float32)
    somme = img * poids[..., None]
    niveaux = [(somme, poids)]
    while min(poids.shape) > 2 and (poids < 0.01).any():
        h, w = poids.shape
        t = (max(1, (w + 1) // 2), max(1, (h + 1) // 2))
        somme, poids = cv2.resize(somme, t, interpolation=cv2.INTER_AREA), cv2.resize(poids, t, interpolation=cv2.INTER_AREA)
        niveaux.append((somme, poids))
    res = None
    for somme, poids in reversed(niveaux):
        ici = somme / np.maximum(poids, 1e-4)[..., None]
        if res is None:
            res = ici
        else:
            res = cv2.resize(res, (poids.shape[1], poids.shape[0]), interpolation=cv2.INTER_LINEAR)
            k = np.clip(poids * 4, 0, 1)[..., None]
            res = ici * k + res * (1 - k)
    return res


def lueur_douce(rgb: np.ndarray, sel: np.ndarray, zone: np.ndarray):
    """La lueur trouvée (zone, voir lueur_autour) avec sa transparence : (force 0..255 (H, W), cadre (x0, y0, x1, y1),
    pixels RGBA du cadre, sans le décor mélangé). Une seule couleur de lueur, sa force mesurée à chaque point et tenue
    près de la force moyenne à cette distance des lettres : un visage derrière la lueur ne s'y voit presque pas."""
    H, W = zone.shape
    dur = sel > 127
    ys, xs = np.nonzero(zone | dur)
    m = 12 + int(0.02 * max(H, W))
    y0, y1, x0, x1 = max(0, ys.min() - m), min(H, ys.max() + m + 1), max(0, xs.min() - m), min(W, xs.max() + m + 1)
    z, l = zone[y0:y1, x0:x1], dur[y0:y1, x0:x1]
    img = rgb[y0:y1, x0:x1].astype(np.float32)
    decor = _decor_continue(img, ~(cv2.dilate((z | l).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0))
    d = cv2.distanceTransform(1 - l.astype(np.uint8), cv2.DIST_L2, 5)
    large = max(3.0, float(d[z].max()))
    # couleur de la lueur : celle du bord des lettres, poussée à fond (blanc, rouge vif…) ; sa force fait le reste
    anneau = z & (d >= 2) & (d <= max(5.0, 0.12 * large))
    if not anneau.any():
        anneau = z
    fond, pres = np.median(decor[anneau], axis=0), np.median(img[anneau], axis=0)
    u = pres - fond
    marge = np.where(u > 0, 255 - fond, fond) / np.maximum(np.abs(u), 1e-3)
    couleur = np.clip(fond + u * float(marge[np.abs(u) >= 0.2 * np.abs(u).max()].min()), 0, 255)
    v = couleur - decor
    force = (((img - decor) * v).sum(axis=2) / np.maximum((v * v).sum(axis=2), 400.0)).clip(0, 1)
    n = int(np.ceil(large)) + 1
    cran = np.minimum(d.astype(int), n)
    moyenne = np.array([np.median(force[q]) if (q := z & (cran == e)).sum() >= 8 else np.nan for e in range(n + 1)], np.float32)
    ok = ~np.isnan(moyenne)
    moyenne = np.minimum.accumulate(np.interp(np.arange(n + 1), np.nonzero(ok)[0], moyenne[ok]))
    moyenne = np.interp(d, np.arange(n + 1), cv2.GaussianBlur(moyenne[None].astype(np.float32), (5, 1), 0)[0])
    eclat = np.abs(img - couleur).max(axis=2) < 60                 # étincelle, rayon : aussi fort qu'on le voit
    # ailleurs, adoucie d'autant plus qu'on est loin des lettres : cheveux et traits du décor n'y laissent pas de dessin
    net = np.clip(force, 0.6 * moyenne, 1.35 * moyenne)
    compte = (z & ~eclat).astype(np.float32)
    sigma = max(1.0, 0.1 * large)
    flou = cv2.GaussianBlur(net.astype(np.float32) * compte, (0, 0), sigma) / np.maximum(cv2.GaussianBlur(compte, (0, 0), sigma), 1e-3)
    k = np.clip((d - 3) / max(2.0, 0.15 * large), 0, 1)
    force = np.where(eclat, force, net * (1 - k) + flou * k)
    bord = cv2.distanceTransform(np.pad((z | l).astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    force = force * np.clip(bord / max(2.0, 0.2 * large), 0, 1) * z
    # bord adouci des lettres : un peu de lettre, le reste de lueur
    part = sel[y0:y1, x0:x1].astype(np.float32) / 255 * z
    lettre = np.median(img[l], axis=0)
    total = part + (1 - part) * force
    teinte = (part[..., None] * lettre + ((1 - part) * force)[..., None] * couleur) / np.maximum(total, 1e-3)[..., None]
    propre = np.dstack([np.clip(teinte + 0.5, 0, 255), np.clip(total * 255 + 0.5, 0, 255) * z]).astype(np.uint8)
    out = np.zeros((H, W), np.uint8)
    out[y0:y1, x0:x1] = propre[..., 3]
    return out, (x0, y0, x1, y1), propre


def halo(rgb: np.ndarray, lt: np.ndarray) -> np.ndarray:
    """Lueur autour des lettres (néon, ombre portée colorée) : les pixels proches des lettres qui tirent vers leur
    couleur plutôt que vers celle du fond tout autour. Sans elle, une lueur rouge restait autour du titre effacé
    (défaut 3 du 08/12/2026)."""
    if not lt.any():
        return lt
    ys = np.nonzero(lt.any(axis=1))[0]
    r = max(2, int(0.15 * (ys.max() - ys.min() + 1)))
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    l8 = lt.astype(np.uint8)
    pres = (cv2.dilate(l8, k(r)) > 0) & ~lt
    loin = (cv2.dilate(l8, k(3 * r)) > 0) & ~(cv2.dilate(l8, k(2 * r)) > 0)
    if not pres.any() or loin.sum() < 20:
        return np.zeros_like(lt)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    cl, cf = np.median(lab[lt], axis=0), np.median(lab[loin], axis=0)
    v = cl - cf
    n2 = float((v * v).sum())
    if n2 < 15 ** 2:                        # lettres de la couleur du fond : pas de lueur à chercher
        return np.zeros_like(lt)
    t = ((lab - cf) @ v) / n2
    lueur = pres & (t > 0.12)
    nb, lab_cc = cv2.connectedComponents(lueur.astype(np.uint8) | l8)
    touche = np.unique(lab_cc[lt])          # seulement la lueur reliée aux lettres
    return np.isin(lab_cc, touche[touche > 0]) & lueur


def reflet_sous(rgb: np.ndarray, m: np.ndarray, ecart: float = 25.0) -> np.ndarray:
    """Reflet (ou ombre) sous un objet que la recherche n'a pas trouvé : sous lui, des formes sombres et étroites
    (plus sombres que leur entourage immédiat), reliées à lui de proche en proche, remplies ligne par ligne entre
    les vagues. Sans lui, le reflet du bateau restait dans l'eau (défaut 8)."""
    ys, xs = np.nonzero(m)
    if not len(xs):
        return np.zeros_like(m)
    H, W = m.shape
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x1 - x0 + 1, y1 - y0 + 1
    bx0, bx1 = max(0, int(x0 - 0.4 * w)), min(W, int(x1 + 0.4 * w) + 1)
    by0, by1 = max(0, int(y1 - 0.1 * h)), min(H, int(y1 + 1.5 * h) + 1)
    if by1 - by0 < 5:
        return np.zeros_like(m)
    L = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32), (0, 0), 2)
    r = max(5, int(0.12 * w)) | 1
    fond_l = cv2.morphologyEx(L, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    sombre = np.zeros_like(m)
    sombre[by0:by1, bx0:bx1] = (fond_l - L)[by0:by1, bx0:bx1] > ecart
    sombre &= ~m
    k = max(3, int(0.02 * max(w, h))) | 1
    sombre = cv2.morphologyEx(sombre.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8)) > 0
    n, et = cv2.connectedComponents((sombre | m).astype(np.uint8))
    lies = np.setdiff1d(np.unique(et[m]), [0])
    out = np.isin(et, lies) & sombre
    # composantes proches mais pas collées (reflet en vagues) : celles qui touchent l'ensemble agrandi, de proche en proche
    for _ in range(50):
        grand = cv2.dilate((out | m).astype(np.uint8), np.ones((k * 5, k * 5), np.uint8)) > 0
        n2, et2 = cv2.connectedComponents(sombre.astype(np.uint8))
        ajout = np.isin(et2, np.setdiff1d(np.unique(et2[grand & sombre]), [0])) & sombre
        if (ajout & ~out).sum() == 0:
            break
        out |= ajout
    if out.sum() <= 0.03 * m.sum():
        return np.zeros_like(m)
    # enveloppe des morceaux trouvés : la partie large et sombre au milieu du reflet comprise
    env = out.copy()
    for yy in np.nonzero(out.any(axis=1))[0]:            # ligne par ligne, entre le premier et le dernier morceau
        xx = np.nonzero(out[yy])[0]
        env[yy, xx.min():xx.max() + 1] = True
    env = cv2.morphologyEx(env.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3 * k, 1), np.uint8)) > 0
    return env & ~m


MAXI_GROUPES = 6      # au-delà, les groupes les plus proches sont réunis (chaque groupe : environ 1 min 20 par proposition)


def grouper(zones: list[np.ndarray], maxi: int = MAXI_GROUPES) -> list[list[int]]:
    """Éléments à refaire ensemble : ceux dont les cadres (agrandis d'un quart) se touchent. Chaque groupe part dans
    son propre morceau, à meilleure définition qu'un seul morceau pour toute l'image (gros flocons de neige refaits à la
    taille du morceau, personne oubliée parmi six : défauts 2 et 6 du 08/12/2026)."""
    boites = []
    for z in zones:
        ys, xs = np.nonzero(z)
        if not len(xs):
            boites.append(None)
            continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        mx, my = 0.25 * (x1 - x0 + 1), 0.25 * (y1 - y0 + 1)
        boites.append([x0 - mx, y0 - my, x1 + mx, y1 + my])
    groupes = [[i] for i, b in enumerate(boites) if b is not None]
    bg = [list(boites[g[0]]) for g in groupes]

    def unir(i, j):
        groupes[i] += groupes.pop(j)
        b = bg.pop(j)
        bg[i] = [min(bg[i][0], b[0]), min(bg[i][1], b[1]), max(bg[i][2], b[2]), max(bg[i][3], b[3])]

    change = True
    while change:
        change = False
        for i in range(len(groupes)):
            for j in range(i + 1, len(groupes)):
                a, b = bg[i], bg[j]
                if a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]:
                    unir(i, j)
                    change = True
                    break
            if change:
                break
    while len(groupes) > maxi:                 # les deux groupes dont la réunion est la plus petite
        aire = lambda a, b: ((max(a[2], b[2]) - min(a[0], b[0])) * (max(a[3], b[3]) - min(a[1], b[1])))
        i, j = min(((i, j) for i in range(len(bg)) for j in range(i + 1, len(bg))), key=lambda t: aire(bg[t[0]], bg[t[1]]))
        unir(i, j)
    return groupes


def choisir_nom(reponse: str, mots: list[str]) -> str:
    """Réponse de l'IA de description (« boat », « The boat. »…) -> le mot de la liste qu'elle cite (le premier de la
    liste si elle n'en cite aucun)."""
    r = " " + "".join(c if c.isalnum() else " " for c in reponse.lower()) + " "
    for m in sorted(mots, key=len, reverse=True):         # « hot air balloon » avant « balloon »
        if f" {m} " in r or f" {m}s " in r:
            return m
    return mots[0]


def _place(m: np.ndarray) -> str:
    """Où est l'élément dans l'image : « at the top left of », « on the right of », « in the middle of »…"""
    ys, xs = np.nonzero(m)
    if not len(xs):
        return "in the middle of"
    cx, cy = (xs.min() + xs.max()) / 2 / m.shape[1], (ys.min() + ys.max()) / 2 / m.shape[0]
    v = "top" if cy < 0.33 else "bottom" if cy > 0.66 else ""
    h = "left" if cx < 0.33 else "right" if cx > 0.66 else ""
    if v:
        return f"at the {v} {h} of".replace("  ", " ")
    return f"on the {h} of" if h else "in the middle of"


def sujet_devant(gens: list[np.ndarray]) -> int | None:
    """Rang de la personne au premier plan, nettement plus grande que les autres (essais du 13/12/2026) ; sinon None."""
    if len(gens) < 2:
        return None
    tailles = [int(m.sum()) for m in gens]
    i = int(np.argmax(tailles))
    autres = max(t for j, t in enumerate(tailles) if j != i)
    return i if tailles[i] > 0.05 * gens[i].size and tailles[i] > 3 * autres else None


def combler_trous(zone: np.ndarray) -> np.ndarray:
    """Petits trous de la zone à refaire, entourés de tous côtés, comblés (moins de 3 % de l'image et de 10 % de la
    zone). Un bout de passant jamais repéré restait dans un trou et, pris pour repère au recollage, il tordait la barre
    refaite tout à côté (essais du 13/12/2026)."""
    import cv2
    H, W = zone.shape
    n, e, s, _ = cv2.connectedComponentsWithStats((~zone).astype(np.uint8), connectivity=4)
    out = zone.copy()
    maxi = min(0.03 * zone.size, 0.1 * zone.sum())
    for i in range(1, n):
        x, y, w, h, aire = s[i]
        if x > 0 and y > 0 and x + w < W and y + h < H and aire < maxi:
            out |= e == i
    return out


MEME_DESSIN = 0.3    # ressemblance des contours au-delà de laquelle un petit objet est encore là (gardé : 0,6 à 1 ; enlevé : 0)


def meme_dessin(avant: np.ndarray, apres: np.ndarray, m: np.ndarray) -> float:
    """Ressemblance des contours dans la zone m, -1 à 1, au meilleur décalage de quelques pixels. Un sac noir enlevé
    devant un mur noir change à peine de couleur : pris pour un sac resté (essais du 13/12/2026)."""
    import cv2
    ys, xs = np.nonzero(m)
    if not len(xs):
        return 0.0
    b = 12
    y0, y1, x0, x1 = max(0, ys.min() - b), ys.max() + 1 + b, max(0, xs.min() - b), xs.max() + 1 + b
    k = cv2.dilate(m[y0:y1, x0:x1].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0

    def contours(a):
        g = cv2.GaussianBlur(cv2.cvtColor(np.ascontiguousarray(a[y0:y1, x0:x1]), cv2.COLOR_RGB2GRAY).astype(np.float32),
                             (0, 0), 1.5)
        return np.stack([cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)], 2)

    ga, gb, mieux = contours(avant), contours(apres), -1.0
    va = ga[k]
    for dy in range(-6, 7, 2):
        for dx in range(-6, 7, 2):
            vb = np.roll(gb, (dy, dx), (0, 1))[k]
            mieux = max(mieux, float((va * vb).sum() / max(1e-6, np.sqrt((va ** 2).sum() * (vb ** 2).sum()))))
    return mieux


DEVANT = {"tree", "christmas tree", "palm tree", "pole", "street light", "traffic light"}
TEMOINS = {"sign", "traffic light", "street light", "clock", "painting", "picture frame", "poster", "television"}


def temoins(mots: list[str], masques: list[np.ndarray], coches: list[bool]) -> list[np.ndarray]:
    """Objets fixes non cochés, à côté ou devant ce qu'on enlève : ils doivent se retrouver dans le résultat (le panneau
    rond devant une voiture, à moitié effacé dans une proposition sur deux, 13/12/2026). Pas un panneau dont le texte
    est coché : il change, c'est voulu."""
    enleves = np.zeros(masques[0].shape, bool) if masques else None
    objets = enleves.copy() if masques else None              # sans le texte
    for mot, m, c in zip(mots, masques, coches):
        if c:
            enleves |= m
            if mot != TEXTE:
                objets |= m
    # un arbre, un poteau devant des enseignes : le texte coché est derrière lui, il reste tel quel (arbre redessiné
    # flou et sombre par l'IA, façade d'enseignes, 16/12/2026)
    return [m for mot, m, c in zip(mots, masques, coches)
            if not c and (mot in TEMOINS or mot in DEVANT) and 0.0005 * m.size < m.sum() <= 0.1 * m.size
            and (m & (objets if mot in DEVANT else enleves)).sum() <= 0.02 * m.sum()]


def temoin_abime(avant: np.ndarray, apres: np.ndarray, gardes: list[np.ndarray], zone: np.ndarray) -> bool:
    """Un objet à garder, pris pour moitié au moins dans la zone refaite, n'a plus son dessin."""
    return any((m & zone).sum() > 0.5 * m.sum() and meme_dessin(avant, apres, m) < 0.5 for m in gardes)


def trace_collage(vue: np.ndarray, origine: np.ndarray, zones: list[np.ndarray]) -> bool:
    """La forme vue par SAM dans le résultat est celle du collage (le bord de la zone refaite), pas la personne : sur du
    sable bien refait, SAM voyait une « personne » à 0,84 qui avait la forme exacte de la zone (0,96 contre 0,59)."""
    iou = lambda a, b: (a & b).sum() / max(1, (a | b).sum())
    propre = iou(vue, origine)
    return any(iou(vue, z) > max(0.8, propre + 0.15) for z in zones)


TROP_TEXTE = 0.4     # part de l'image couverte par le texte coché au-delà de laquelle les lettres ne sont plus bouchées


def trop_de_texte(mots: list[str], masques: list[np.ndarray]) -> bool:
    """Façade couverte d'enseignes (66 % de texte, essai du 13/12/2026) : lettres bouchées, l'IA ne voyait plus qu'un
    grand flou gris et le rendait tel quel. Les autres images essayées ont moins de 24 % de texte."""
    t = [m > 0 for mot, m in zip(mots, masques) if mot == TEXTE]
    return bool(t) and float(np.logical_or.reduce(t).mean()) > TROP_TEXTE


def consigne(mots: list[str], masques: list[np.ndarray], taches: bool = False, lisible: bool = False) -> str:
    """Consigne de Qwen-Image-Edit pour ce qui est coché : une phrase par personne ou objet, placé dans l'image (tout
    en une phrase, Qwen gardait la personne). Le texte, lui, est bouché avant l'envoi (voir boucher) : Qwen repeint
    seulement les taches. Lui demander d'enlever le texte ne marchait pas toujours : il gardait le titre d'une pochette
    (pris pour un logo) ou effaçait aussi le disque rouge derrière (essais du 08/12/2026).
    lisible : le texte n'est pas bouché (trop_de_texte), l'IA doit vider les enseignes."""
    phrases = []
    gens = [m for mot, m in zip(mots, masques) if mot == "person"]
    devant = sujet_devant(gens)
    if devant is not None:          # « Remove all 5 people » : Qwen enlevait les passants et gardait la personne devant
        phrases.append("Remove the person in the foreground, who is the main subject of the picture: they must not "
                       "appear any more. Also remove every other person in the background.")
    elif len(gens) >= 2:            # une phrase par personne : avec cinq phrases, Qwen n'en enlevait qu'une (défaut 6)
        places = list(dict.fromkeys(_place(m).replace(" of", "").replace("at the ", "").replace("in the ", "")
                                    .replace("on the ", "") for m in gens))
        phrases.append(f"Remove all {len(gens)} people from the picture (" + ", ".join(places) + "), "
                       "every one of them, completely.")
    for mot, m in zip(mots, masques):
        if mot == "person" and len(gens) == 1:
            phrases.append(f"Remove the person {_place(m)} the picture.")
    for mot, m in zip(mots, masques):
        if mot == SUJET:
            phrases.append(f"Remove the main subject {_place(m)} the picture.")
        elif mot not in ("person", TEXTE):
            avec = ", with its shadow and its reflection" if GENRE.get(mot, "gene") == "gene" else ""
            phrases.append(f"Remove the {mot} {_place(m)} the picture{avec}.")
    phrases = list(dict.fromkeys(phrases))
    if lisible and TEXTE in mots:
        phrases.append("Remove all the writing, letters, numbers and logos from every sign, banner and poster: the signs "
                       "stay in place, blank, with their own plain colours, without any letters.")
    elif TEXTE in mots or taches:
        phrases.append("Some areas are blurry smudges where text or shadows were erased: repaint them so they look exactly like "
                       "the rest of the picture (same textures, details, colours and light), without any letters.")
    if any(m != TEXTE for m in mots):
        phrases.append("Show the empty background where the removed "
                       "things were: the surroundings continue naturally.")
    return " ".join(phrases + ["Keep everything else exactly the same."])


def a_boucher(bouche: np.ndarray, fini: np.ndarray, restants: list[np.ndarray]) -> np.ndarray:
    """Ce qu'il reste à boucher quand une partie du texte est déjà remplie sans IA (fini : zones élargies de ces
    textes). Un texte voisin pas encore rempli (restants) que cette zone élargie recouvre est bouché quand même :
    « 2026 », sur fond uni, protégeait le bas de « Internacional » et l'IA voyait encore « cional » (13/12/2026)."""
    reste = bouche & ~fini
    if restants:
        r = np.logical_or.reduce(restants)
        n = max(3, round(0.008 * max(r.shape))) | 1           # le bord ajouté autour des lettres
        reste |= bouche & (cv2.dilate(r.astype(np.uint8), np.ones((n, n), np.uint8)) > 0)
    return reste


def boucher(rgb: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Lettres bouchées avec les couleurs qui les entourent (membrane, fond._pousser_tirer), avant l'envoi à Qwen :
    il ne peut plus garder un texte qu'il ne voit plus ; il repeint seulement la matière."""
    from . import fond
    if not zone.any():
        return rgb
    v = fond._pousser_tirer(rgb.astype(np.float32), (~zone).astype(np.float32))
    return np.where(zone[..., None], np.clip(v + 0.5, 0, 255), rgb).astype(np.uint8)
