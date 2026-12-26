"""Agrandir : pas de personnage inventé. L'IA en ajoute parfois dans l'ajout ; Pixane les cherche (SAM 3.1) dans chaque
proposition et fait redessiner l'endroit (un grand cadre, puis ce qui reste, ou tout l'ajout si
presque tout le monde revient). À côté d'une foule, l'IA en redessine toujours une : elle ne voit alors plus les gens de
la photo, peint le décor, puis finit seulement ceux que le bord coupe (Kingslayer, 25/12/2026). Gardés :
- les personnages de la photo, et ceux que le bord de la photo coupait (l'ajout les continue) ;
- une foule que la photo contient déjà (l'ajout la continue), sans personnage nettement plus grand que les siens ; pas
  si la description écrite ne parle que du décor, ni si ces gens sont grands (un groupe de musiciens) ;
- tout, si la description demande des personnages.

Les fonctions d'analyse sont pures (numpy) ; controler() fait travailler le moteur."""
from __future__ import annotations

import io
import re
import threading

import cv2
import numpy as np
from PIL import Image, ImageFilter

from . import recettes
from .limite import Assez

FOULE = 5                # à partir de ce nombre de personnes dans la photo : une foule
GROUPE = 0.33            # gens plus grands que ce tiers de l'image : un groupe qui pose, pas une foule à continuer
PLUS_GRAND = 1.6         # dans une foule : au plus 1,6 fois la taille habituelle de ses personnes
PART_PHOTO = 0.05        # part du personnage dans la photo à partir de laquelle il vient de la photo
HAUTEUR_MINI = 0.02      # plus petit que 2 % de l'image : pas un personnage (silhouette floue, tache)
PETIT = 0.10             # LaMa : au plus 10 % de la hauteur de l'image ; plus grand, il laisse une bouillie floue
BEAUCOUP_MOINS = 0.5     # la reprise en a enlevé au moins la moitié : on continue sur elle, là où il en reste
ELARGIR = 28             # marge du cadre redessiné autour du personnage (px de travail)

# un personnage demandé dans la description (français ou anglais)
_MOTS = re.compile(
    r"\b(personnes?|personnages?|gens|foules?|publics?|spectat(?:eurs?|rices?)|hommes?|femmes?|enfants?|filles?|"
    r"gar[cç]ons?|b[eé]b[eé]s?|joueurs?|joueuses?|danseu(?:rs?|ses?)|chanteu(?:rs?|ses?)|musiciens?|soldats?|"
    r"policiers?|passants?|touristes?|couples?|amis?|famille|silhouettes?|figurants?|acteurs?|actrices?|visages?|"
    r"humains?|persons?|people|crowds?|audience|spectators?|m[ae]n|wom[ae]n|child(?:ren)?|kids?|girls?|boys?|"
    r"bab(?:y|ies)|players?|dancers?|singers?|musicians?|soldiers?|characters?|figures?|family|friends?|faces?|"
    r"humans?|monstres?|monsters?|robots?|grenouilles?|frogs?|fans|supporters?|fant[oô]mes?|anges?|angels?)\b", re.I)


def demandes(texte: str, auto: str | None = "") -> bool:
    """La description demande-t-elle des personnages ? Les mots écrits par « Décrire » (auto) ne comptent pas : ils
    décrivent la photo. « sans personnage », « no people » : pas une demande (la vérification s'arrêtait, 24/12/2026)."""
    texte = recettes.sans_negations(texte or "")
    deja = {m.lower() for m in _MOTS.findall(auto or "")}
    return any(m.lower() not in deja for m in _MOTS.findall(texte or ""))


def a_retirer(masques: list[np.ndarray], photo: np.ndarray, decor: bool = False) -> np.ndarray | None:
    """masques : un par personnage (H, W bool) ; photo : pixels gardés de la photo (H, W bool). decor : la description
    ne demande que du décor (même une foule de la photo ne continue pas).
    -> zone des personnages inventés, ou None."""
    H = photo.shape[0]
    dedans, inventes = [], []
    for m in masques:
        n = int(m.sum())
        if n == 0:
            continue
        lignes = np.flatnonzero(m.any(axis=1))
        haut = int(lignes[-1] - lignes[0] + 1)
        part = float((m & photo).sum()) / n
        if part >= PART_PHOTO:
            dedans.append((haut, part))
        elif haut >= HAUTEUR_MINI * H:
            inventes.append((haut, m))
    foule = [h for h, part in dedans if part > 0.5]
    if len(foule) >= FOULE and not decor and float(np.median(foule)) < GROUPE * H:
        limite = PLUS_GRAND * float(np.percentile(foule, 75))
        inventes = [(h, m) for h, m in inventes if h > limite]
    if not inventes:
        return None
    return np.logical_or.reduce([m for _h, m in inventes])


def cadres(zone: np.ndarray, photo: np.ndarray, n: int = ELARGIR) -> np.ndarray:
    """Zone à redessiner : un grand cadre autour de chaque personnage (de la forme du personnage, Flux en redessinait
    un), jamais dans la photo."""
    k = 8
    H, W = zone.shape
    p = np.zeros((-(-H // k), -(-W // k)), bool)
    ys, xs = np.nonzero(zone)
    p[ys // k, xs // k] = True
    res = np.zeros_like(zone)
    while p.any():                                          # morceaux séparés, un par un
        bloc = np.zeros_like(p)
        y, x = np.argwhere(p)[0]
        bloc[y, x] = True
        while True:
            g = np.asarray(Image.fromarray(bloc.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
            g &= p
            if (g == bloc).all():
                break
            bloc = g
        p &= ~bloc
        yy, xx = np.nonzero(bloc)
        res[max(0, yy.min() * k - n):(yy.max() + 1) * k + n, max(0, xx.min() * k - n):(xx.max() + 1) * k + n] = True
    return res & ~photo


def bande_bord(vrais: list[np.ndarray], photo: np.ndarray) -> np.ndarray:
    """Ajout à redessiner pour finir les personnes (masques, dans la photo) que son bord coupe : une bande à côté
    d'elles, trop étroite pour quelqu'un de plus."""
    H = photo.shape[0]
    n = max(4, round(0.018 * H))
    bord = cv2.dilate((~photo).astype(np.uint8), np.ones((2 * n + 1,) * 2, np.uint8)) > 0
    res = np.zeros_like(photo)
    for m in vrais:
        b = m & bord
        if b.any():
            lignes = np.flatnonzero(m.any(axis=1))
            r = round(max(0.10 * H, 0.2 * (lignes[-1] - lignes[0] + 1)))
            res |= cv2.dilate(b.astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) > 0
    return res & ~photo


def petits(zone: np.ndarray) -> bool:
    """Chaque endroit est assez petit pour LaMa (deux personnages qui se touchent comptent pour un seul)."""
    n, _e, st, _c = cv2.connectedComponentsWithStats(cv2.dilate(zone.astype(np.uint8), np.ones((9, 9), np.uint8)))
    return n > 1 and int(st[1:, 2:4].max()) - 8 <= PETIT * zone.shape[0]


def _png(rgb: np.ndarray, zone: np.ndarray | None = None) -> bytes:
    t = io.BytesIO()
    a = rgb if zone is None else np.dstack([rgb, np.where(zone, 0, 255).astype(np.uint8)])
    Image.fromarray(np.ascontiguousarray(a)).save(t, "PNG", compress_level=1)
    return t.getvalue()


def chercher(moteur, rgb: np.ndarray, annuler: threading.Event, progres) -> list[np.ndarray]:
    """Les personnages de l'image, un masque chacun."""
    prompt, sorties = recettes.personnages(moteur.envoyer_image(_png(rgb)))
    res = []
    for _l, donnees in moteur.executer(prompt, sorties, annuler, progres):
        m = np.asarray(Image.open(io.BytesIO(donnees)).convert("L"))
        if m.shape == rgb.shape[:2]:
            res.append(m > 127)
    return res


def controler(moteur, rgb: np.ndarray, png: bytes, annuler: threading.Event, progres=lambda i: None,
              texte: str = "", decor: bool = False, gens: list | None = None, limite=None):
    """rgb : proposition (H, W, 3) ; png : image envoyée à Flux (opaque : photo gardée) ; texte : description (anglais) ;
    gens : liste remplie avec les masques des personnes de la photo, dans la proposition rendue ; limite : durée maximale
    des reprises (limite.Limite).
    -> (proposition sans personnage inventé, True), ou (la moins mauvaise, False) si l'IA en redessine toujours."""
    photo = np.asarray(Image.open(io.BytesIO(png)))[:, :, 3] > 127

    def de_la_photo(masques):
        return [m for m in masques if (m & photo).sum() >= PART_PHOTO * max(1, m.sum())]

    def noter(masques):
        if gens is not None:
            gens[:] = de_la_photo(masques)
    masques = chercher(moteur, rgb, annuler, progres)
    noter(masques)
    zone = a_retirer(masques, photo, decor)
    if zone is None:
        return rgb, True
    if limite is not None and limite.verifier:               # premier tour : reprise plus tard
        return rgb, False
    meilleur, reste, zone_reste = rgb, int(zone.sum()), zone

    def essai(donnees: bytes):
        if limite is not None:
            limite.avant_reprise()
        prompt, sorties = recettes.agrandir(moteur.envoyer_image(donnees), nb=1, texte=texte)
        return np.asarray(Image.open(io.BytesIO(moteur.executer(prompt, sorties, annuler, progres)[0][1]))
                          .convert("RGB"))

    def juger(e):
        nonlocal meilleur, reste, zone_reste
        masques = chercher(moteur, e, annuler, progres)
        z = a_retirer(masques, photo, decor)
        n = 0 if z is None else int(z.sum())
        if n < reste:
            meilleur, reste, zone_reste = np.ascontiguousarray(e), n, z
            noter(masques)
        return n == 0

    def fondre(neuf, vieux, c):
        """neuf dans la zone c, vieux ailleurs, bord adouci (pas du côté de la photo : un fantôme du décor y restait dans la
        personne finie) ; la photo ne change pas."""
        doux = np.asarray(Image.fromarray((c | photo).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(4)), np.float32)
        doux = np.where(photo, 0, doux / 255)[:, :, None]
        return np.clip(doux * neuf + (1 - doux) * vieux + 0.5, 0, 255).astype(np.uint8)

    def autour(z):
        """Seulement un cadre autour des personnages de la meilleure image ; le reste ne change pas."""
        c, base = cadres(z, photo), meilleur
        e = essai(_png(base, c))
        if e.shape != rgb.shape:
            return False
        return juger(fondre(e, base, c))

    def decor_puis_bord():
        """Flux ne voit pas les gens de la photo (il dessinait une foule à côté d'eux) et peint le décor ; la photo est
        remise, puis seule une bande est refaite au bord, pour finir ceux qu'il coupe."""
        envoyee = np.asarray(Image.open(io.BytesIO(png)))[:, :, :3]
        r = max(4, round(0.013 * rgb.shape[0]))
        caches = cv2.dilate(np.any(vrais, axis=0).astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) > 0
        fond = essai(_png(envoyee, ~photo | caches))
        if fond.shape != rgb.shape:
            return False
        fond = np.where(photo[:, :, None], envoyee, fond)
        bande = bande_bord(vrais, photo)
        if bande.any():
            e = essai(_png(fond, bande))
            if e.shape != rgb.shape:
                return False
            fond = fondre(e, fond, bande)
        return juger(np.ascontiguousarray(fond))

    debut = reste
    vrais = [m & photo for m in de_la_photo(masques)]

    def reprises() -> bool:
        if len(vrais) >= FOULE:                              # à côté d'une foule, l'IA en redessine toujours une
            return decor_puis_bord() or (reste <= BEAUCOUP_MOINS * debut and autour(zone_reste))
        if autour(zone):                                     # 1. seulement autour des personnages
            return True
        if reste <= BEAUCOUP_MOINS * debut:                  # 2. presque fini : seulement là où il en reste
            return autour(zone_reste)
        if vrais:                                            #    sinon tout l'ajout, autrement
            return decor_puis_bord()
        e = essai(png)
        return e.shape == rgb.shape and juger(e)
    try:
        if reprises():
            return meilleur, True
    except Assez:                                            # durée maximale : la meilleure image jusqu'ici
        pass
    # 3. petit personnage qui revient toujours : effacé par LaMa, qui n'invente personne. Pas un grand : LaMa laissait une
    #    bouillie floue, et la proposition passait pour bonne (Kingslayer, 25/12/2026)
    if petits(zone_reste):
        from . import inventions
        n = max(4, round(0.01 * max(zone_reste.shape)))
        z = (cv2.dilate(zone_reste.astype(np.uint8), np.ones((2 * n + 1,) * 2, np.uint8)) > 0) & ~photo
        e = inventions._lama(moteur, meilleur, z, annuler, progres)
        if e is not None and juger(e):
            return meilleur, True
    return meilleur, False
