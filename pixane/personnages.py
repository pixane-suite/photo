"""Agrandir : pas de personnage inventé. L'IA en ajoute parfois dans l'ajout ; Pixane les cherche (SAM 3.1) dans chaque
proposition et fait redessiner l'endroit (un grand cadre, puis tout l'ajout si quelqu'un revient). Gardés :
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

FOULE = 5                # à partir de ce nombre de personnes dans la photo : une foule
GROUPE = 0.33            # gens plus grands que ce tiers de l'image : un groupe qui pose, pas une foule à continuer
PLUS_GRAND = 1.6         # dans une foule : au plus 1,6 fois la taille habituelle de ses personnes
PART_PHOTO = 0.05        # part du personnage dans la photo à partir de laquelle il vient de la photo
HAUTEUR_MINI = 0.02      # plus petit que 2 % de l'image : pas un personnage (silhouette floue, tache)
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
              texte: str = "", decor: bool = False):
    """rgb : proposition (H, W, 3) ; png : image envoyée à Flux (opaque : photo gardée) ; texte : description (anglais).
    -> (proposition sans personnage inventé, True), ou (la moins mauvaise, False) si l'IA en redessine toujours."""
    photo = np.asarray(Image.open(io.BytesIO(png)))[:, :, 3] > 127
    zone = a_retirer(chercher(moteur, rgb, annuler, progres), photo, decor)
    if zone is None:
        return rgb, True
    meilleur, reste = rgb, int(zone.sum())

    def essai(donnees: bytes):
        prompt, sorties = recettes.agrandir(moteur.envoyer_image(donnees), nb=1, texte=texte)
        return np.asarray(Image.open(io.BytesIO(moteur.executer(prompt, sorties, annuler, progres)[0][1]))
                          .convert("RGB"))

    def juger(e):
        nonlocal meilleur, reste
        z = a_retirer(chercher(moteur, e, annuler, progres), photo, decor)
        n = 0 if z is None else int(z.sum())
        if n < reste:
            meilleur, reste = np.ascontiguousarray(e), n
        return n == 0
    c = cadres(zone, photo)
    e = essai(_png(rgb, c))                                  # 1. seulement autour du personnage
    if e.shape == rgb.shape:
        doux = np.asarray(Image.fromarray(c.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(4)), np.float32)
        doux = np.where(photo, 0, doux / 255)[:, :, None]
        if juger(np.clip(doux * e + (1 - doux) * rgb + 0.5, 0, 255).astype(np.uint8)):
            return meilleur, True
    e = essai(png)                                           # 2. tout l'ajout, autrement
    if e.shape == rgb.shape and juger(e):
        return meilleur, True
    # 3. petit personnage qui revient toujours : effacé par LaMa, qui n'invente personne (grand : ce serait flou)
    from . import inventions
    z = a_retirer(chercher(moteur, meilleur, annuler, progres), photo, decor)
    if z is not None:
        r = max(4, round(0.01 * max(z.shape)))
        z = (cv2.dilate(z.astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) > 0) & ~photo
        if not inventions.trop_grand(z):
            e = inventions._lama(moteur, meilleur, z, annuler, progres)
            if e is not None and juger(e):
                return meilleur, True
    return meilleur, False
