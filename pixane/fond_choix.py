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
import numpy as np

from .langue import tr

# ce que SAM 3.1 cherche : (mot anglais pour SAM et pour la consigne de Qwen, seuil, genre). SAM rend souvent la chose
# principale de l'image quel que soit le mot (« boat » ou « animal » sur une voiture, 08/12/2026) : l'ordre compte, le
# premier mot qui trouve un objet lui donne son nom (les doublons sont écartés). Genres : « gene » = ce qui gêne,
# coché au départ ; « decor » = meubles et objets d'une pièce, proposés NON cochés (une table, une lampe font partie
# du fond) ; « texte » = objets qui ne sont souvent qu'un titre (un titre pris pour un panneau) : écartés s'ils sont
# surtout faits de texte ; « attache » = ombre et reflet, jamais proposés seuls : ajoutés à l'objet qu'ils touchent (l'ombre
# d'une voiture restait sur la route, défaut 7). Animaux : seuil haut (les clous d'un mur capitonné pris pour des oiseaux, Culture Beat).
LISTE = [
    ("person", 0.35, "gene"),
    ("car", 0.6, "gene"), ("van", 0.6, "gene"), ("truck", 0.6, "gene"), ("bus", 0.6, "gene"),
    ("motorcycle", 0.6, "gene"), ("bicycle", 0.6, "gene"), ("scooter", 0.6, "gene"), ("tractor", 0.6, "gene"),
    ("boat", 0.6, "gene"), ("airplane", 0.6, "gene"), ("helicopter", 0.6, "gene"), ("drone", 0.6, "gene"),
    ("train", 0.6, "gene"), ("tram", 0.6, "gene"), ("hot air balloon", 0.6, "gene"), ("trailer", 0.6, "gene"),
    ("camper van", 0.6, "gene"), ("forklift", 0.6, "gene"), ("excavator", 0.6, "gene"), ("skateboard", 0.6, "gene"),
    ("jet ski", 0.6, "gene"), ("kayak", 0.6, "gene"), ("surfboard", 0.6, "gene"), ("buoy", 0.6, "gene"),
    ("lifebuoy", 0.6, "gene"),
    ("dog", 0.75, "gene"), ("cat", 0.75, "gene"), ("horse", 0.75, "gene"), ("cow", 0.75, "gene"),
    ("sheep", 0.75, "gene"), ("swan", 0.75, "gene"), ("duck", 0.75, "gene"), ("goose", 0.75, "gene"),
    ("deer", 0.75, "gene"), ("rabbit", 0.75, "gene"), ("squirrel", 0.75, "gene"), ("bird", 0.8, "gene"),
    ("trash can", 0.6, "gene"), ("traffic cone", 0.6, "gene"), ("construction barrier", 0.6, "gene"),
    ("scaffolding", 0.6, "gene"), ("crane", 0.6, "gene"), ("ladder", 0.6, "gene"), ("pole", 0.6, "gene"),
    ("street light", 0.6, "gene"), ("traffic light", 0.6, "gene"), ("power line", 0.6, "gene"),
    ("umbrella", 0.6, "gene"), ("shopping cart", 0.6, "gene"), ("stroller", 0.6, "gene"),
    ("wheelchair", 0.6, "gene"), ("suitcase", 0.6, "gene"), ("backpack", 0.6, "gene"), ("handbag", 0.6, "gene"),
    ("kite", 0.6, "gene"), ("balloon", 0.6, "gene"), ("tent", 0.6, "gene"), ("christmas tree", 0.6, "gene"),
    ("christmas decoration", 0.6, "gene"), ("gift box", 0.6, "gene"), ("fire hydrant", 0.6, "gene"),
    ("mailbox", 0.6, "gene"), ("parking meter", 0.6, "gene"), ("bicycle rack", 0.6, "gene"),
    ("garbage bag", 0.6, "gene"), ("cardboard box", 0.6, "gene"), ("barrel", 0.6, "gene"), ("pallet", 0.6, "gene"),
    ("wheelbarrow", 0.6, "gene"), ("bucket", 0.6, "gene"), ("garden hose", 0.6, "gene"),
    ("lawn mower", 0.6, "gene"), ("satellite dish", 0.6, "gene"), ("antenna", 0.6, "gene"),
    ("air conditioner", 0.6, "gene"), ("security camera", 0.6, "gene"), ("deck chair", 0.6, "gene"),
    ("beach towel", 0.6, "gene"), ("shopping bag", 0.6, "gene"), ("selfie stick", 0.6, "gene"),
    ("tripod", 0.6, "gene"), ("microphone", 0.6, "gene"),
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


def coche_au_depart(mot: str) -> bool:
    """Coché quand la fenêtre s'ouvre : tout sauf les objets du décor d'une pièce."""
    return GENRE.get(mot) != "decor"


def elements(rgb: np.ndarray, trouves: list[tuple[str, np.ndarray]], mots: list[np.ndarray],
             sujet_principal: np.ndarray | None = None, possibles: list | None = None,
             ombres: list | None = None) -> list[tuple[str, np.ndarray]]:
    """[(mot, masque bool)] montrés dans la fenêtre : les textes (un par mot repéré, lettres exactes), le sujet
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
    from . import fond_auto
    H, W = rgb.shape[:2]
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
    texte = np.zeros((H, W), bool)
    for b in mots:
        lt = fond_auto.lettres(rgb, [b], sujet)
        if lt.mean() > 0.0002:
            textes.append(lt)
            texte |= lt
    rang = {m: i for i, m in enumerate(OBJETS)}
    gardes: list[np.ndarray] = []
    objets: list[tuple[str, np.ndarray]] = []
    noms: list[list[str]] = []
    ajouts: list = []
    attaches = [m for mot, m in trouves if GENRE.get(mot) == "attache"]
    for mot, m in sorted(trouves, key=lambda t: (t[0] != "person", rang.get(t[0], 999), -t[1].sum())):
        a = m.sum()
        genre = GENRE.get(mot, "gene")
        if genre == "attache":
            continue
        if a < (0.0002 if mot == "person" else MINI) * H * W or a > (MAXI_DECOR if genre == "decor" else 0.5) * H * W:
            continue
        if genre != "gene" and (m & texte).sum() > 0.5 * a:
            continue
        if mot != "person" and (m & sujet).sum() > 0.6 * a:
            continue
        meme = [i for i, g in enumerate(gardes) if (m & g).sum() > 0.7 * max(a, g.sum())]
        if meme:
            if mot not in noms[meme[0]]:
                noms[meme[0]].append(mot)
            continue
        gardes.append(m)
        objets.append((mot, m))
        noms.append([mot])
        ajouts.append(None)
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
    # texte lu sur un véhicule, un animal, un bateau… (sa silhouette) : pas du texte
    concrets = np.zeros((H, W), bool)
    for mot, m in objets:
        if mot != "person" and GENRE.get(mot, "gene") == "gene":
            concrets |= m
    textes = [lt for lt in textes if (lt & concrets).sum() <= 0.5 * lt.sum()]
    out: list[tuple[str, np.ndarray]] = [(TEXTE, lt) for lt in textes]
    poss: list[list[str]] = [[TEXTE] for _ in textes]
    if sujet_principal is not None and sujet_principal.shape == (H, W):
        sp = sujet_principal
        a = sp.sum()
        deja = any((sp & g).sum() > 0.6 * a for g in gardes + textes)
        if (0.005 * H * W <= a <= 0.6 * H * W and not deja and (sp & zone_texte).sum() <= 0.5 * a):
            out.append((SUJET, sp))
            poss.append([SUJET])
    if possibles is not None:
        possibles[:] = poss + noms
    if ombres is not None:
        ombres[:] = [None] * len(poss) + ajouts
    return out + objets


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


def consigne(mots: list[str], masques: list[np.ndarray], taches: bool = False) -> str:
    """Consigne de Qwen-Image-Edit pour ce qui est coché : une phrase par personne ou objet, placé dans l'image (tout
    en une phrase, Qwen gardait la personne). Le texte, lui, est bouché avant l'envoi (voir boucher) : Qwen repeint
    seulement les taches. Lui demander d'enlever le texte ne marchait pas toujours : il gardait le titre d'une pochette
    (pris pour un logo) ou effaçait aussi le disque rouge derrière (essais du 08/12/2026)."""
    phrases = []
    for mot, m in zip(mots, masques):
        if mot == "person":
            phrases.append(f"Remove the person {_place(m)} the picture.")
    for mot, m in zip(mots, masques):
        if mot == SUJET:
            phrases.append(f"Remove the main subject {_place(m)} the picture.")
        elif mot not in ("person", TEXTE):
            phrases.append(f"Remove the {mot} {_place(m)} the picture.")
    phrases = list(dict.fromkeys(phrases))
    if TEXTE in mots or taches:
        phrases.append("Some areas are blurry smudges where text or shadows were erased: repaint them so they look exactly like "
                       "the rest of the picture (same textures, details, colours and light), without any letters.")
    if any(m != TEXTE for m in mots):
        phrases.append("Show the empty background where the removed "
                       "things were: the surroundings continue naturally.")
    return " ".join(phrases + ["Keep everything else exactly the same."])


def boucher(rgb: np.ndarray, zone: np.ndarray) -> np.ndarray:
    """Lettres bouchées avec les couleurs qui les entourent (membrane, fond._pousser_tirer), avant l'envoi à Qwen :
    il ne peut plus garder un texte qu'il ne voit plus ; il repeint seulement la matière."""
    from . import fond
    if not zone.any():
        return rgb
    v = fond._pousser_tirer(rgb.astype(np.float32), (~zone).astype(np.float32))
    return np.where(zone[..., None], np.clip(v + 0.5, 0, 255), rgb).astype(np.uint8)
