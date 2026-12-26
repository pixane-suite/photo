"""Garde-fou des aplats pour l'Upscale net : Flux redessine les détails sans consigne ; sur un aplat (couleur unie, ciel
lisse, fond de pochette), il n'a rien à redessiner et invente (taches, gribouillis, ombres). On ne garde son travail
que là où l'image d'origine a vraiment du détail ; ailleurs, l'origine simplement agrandie (rien d'inventé).
Là où il est gardé, on garde sa netteté mais les couleurs de l'origine (Flux teinte parfois un dessin)."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter
from PySide6.QtGui import QImage

from .document import FORMAT_IMAGE, qimage_rgba, tableau

RAYON = 3            # px de l'origine : fenêtre où l'on mesure le détail
SEUIL_BAS = 4.0      # écart de luminosité en dessous duquel c'est un aplat (bruit de JPEG compris)
SEUIL_HAUT = 14.0    # au-dessus : vrai détail, le travail de Flux est gardé en entier


def _moyenne(a: np.ndarray, rayon: int) -> np.ndarray:
    """Moyenne sur un carré de (2 rayon + 1) px (calcul exact, sans dépassement)."""
    k = 2 * rayon + 1
    p = np.pad(a.astype(np.float64), rayon + 1, mode="edge")
    c = p.cumsum(0).cumsum(1)
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    return (s / (k * k))[: a.shape[0], : a.shape[1]].astype(np.float32)


def part_aplats(rgb: np.ndarray) -> float:
    """Part de l'image faite d'aplats (0..1), mesurée sur une version réduite : beaucoup d'aplats = image graphique
    (pochette, logo, affiche), où une force douce est conseillée."""
    h, w = rgb.shape[:2]
    k = max(1, round(max(h, w) / 800))
    petit = rgb[::k, ::k]
    return float((poids_detail(petit) < 0.5).mean())


def _flou(a: np.ndarray, rayon: float) -> np.ndarray:
    """Flou presque gaussien (3 moyennes successives) d'un tableau (h, w, 3) float32."""
    r = max(1, round(rayon))
    sortie = np.empty_like(a)
    for c in range(a.shape[2]):
        b = a[..., c]
        for _ in range(3):
            b = _moyenne(b, r)
        sortie[..., c] = b
    return sortie


def poids_detail(rgb: np.ndarray) -> np.ndarray:
    """(h, w) 0..1 : 1 là où l'origine a du détail (traits, texte, matière), 0 sur les aplats ; bord doux."""
    lum = rgb[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    m = _moyenne(lum, RAYON)
    ecart = np.sqrt(np.maximum(_moyenne(lum * lum, RAYON) - m * m, 0))
    p = np.clip((ecart - SEUIL_BAS) / (SEUIL_HAUT - SEUIL_BAS), 0, 1)
    im = Image.fromarray((p * 255 + 0.5).astype(np.uint8), "L")
    im = im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))   # un peu autour des traits
    return np.asarray(im).astype(np.float32) / 255


def garder_aplats(origine: np.ndarray, resultat: QImage) -> QImage:
    """origine : (h, w, 3) RGB envoyée à l'IA ; resultat : l'Upscale net (plus grand). Renvoie le résultat où les
    aplats de l'origine sont repris de l'origine agrandie (Lanczos), et le détail de Flux gardé ailleurs."""
    W, H = resultat.width(), resultat.height()
    r = tableau(resultat.convertToFormat(FORMAT_IMAGE)).astype(np.float32)
    o = np.ascontiguousarray(origine[..., :3]).astype(np.uint8)
    agrandie = np.asarray(Image.fromarray(o, "RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
    p = poids_detail(o)
    p = np.asarray(Image.fromarray((p * 255 + 0.5).astype(np.uint8), "L").resize((W, H), Image.BILINEAR))
    p = p.astype(np.float32)[..., None] / 255
    # couleurs de l'origine, netteté de Flux : ses écarts de couleur « en grand » sont retirés
    echelle = W / max(1, o.shape[1])
    r3 = r[..., :3] + _flou(agrandie - r[..., :3], max(2.0, 3.0 * echelle))
    rgb = agrandie + p * (r3 - agrandie)
    sortie = np.empty((H, W, 4), np.uint8)
    sortie[..., :3] = np.clip(rgb + 0.5, 0, 255).astype(np.uint8)
    sortie[..., 3] = r[..., 3].astype(np.uint8)
    return qimage_rgba(sortie)


def fidele_rgb(origine: np.ndarray, r: np.ndarray, part: float = 0) -> np.ndarray:
    """Upscale : taches de couleur inventées retirées (miettes roses au bord d'une lèvre, 23/12/2026), et part (0..100)
    de l'origine simplement agrandie mêlée au résultat. Réduit à la taille de l'origine, le résultat doit en avoir les
    couleurs ; là où la teinte s'en écarte vraiment, la différence est rendue. La netteté ne change pas."""
    import cv2
    o = np.ascontiguousarray(origine[..., :3]).astype(np.float32)
    h, w = o.shape[:2]
    H, W = r.shape[:2]
    out = r.astype(np.float32)
    d = cv2.GaussianBlur(o - cv2.resize(out, (w, h), interpolation=cv2.INTER_AREA), (0, 0), 1.0)
    teinte = d - d.mean(axis=2, keepdims=True)
    ecart = cv2.GaussianBlur(np.abs(teinte).max(axis=2), (0, 0), 1.0)
    poids = np.clip((ecart - 6) / 6, 0, 1)
    if poids.any():
        out += cv2.resize(d * poids[..., None], (W, H), interpolation=cv2.INTER_LINEAR)
    p = min(1.0, max(0.0, part / 100))
    if p > 0:
        out = out * (1 - p) + cv2.resize(o, (W, H), interpolation=cv2.INTER_CUBIC) * p
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def fidele(origine: np.ndarray, resultat: QImage, part: float = 0) -> QImage:
    try:
        t = tableau(resultat.convertToFormat(FORMAT_IMAGE)).copy()
        t[..., :3] = fidele_rgb(origine, t[..., :3], part)
        return qimage_rgba(t).convertToFormat(resultat.format())
    except Exception:                       # ne doit jamais empêcher l'Upscale
        return resultat


VISAGE_PETIT, VISAGE_GRAND = 90, 240      # hauteur (px de l'origine) : protégé presque en entier, plus protégé du tout
PART_VISAGE = 0.9


def trouver_visages(moteur, rgb: np.ndarray, annuler=None, progres=lambda i: None) -> list[np.ndarray]:
    """Upscale : les visages assez petits pour être protégés (masques bool), par SAM 3.1. Liste vide s'il n'est pas
    installé ou si le moteur ne répond pas ; l'annulation est transmise."""
    import io
    import threading
    from . import recettes
    from .moteur import Annule
    if not recettes.sam_disponible():
        return []
    try:
        h, w = rgb.shape[:2]
        k = min(1.0, 1536 / max(h, w))                    # très grande photo : cherchés dans une copie réduite
        im = Image.fromarray(np.ascontiguousarray(rgb[..., :3]).astype(np.uint8))
        if k < 1:
            im = im.resize((max(8, round(w * k)), max(8, round(h * k))), Image.LANCZOS)
        t = io.BytesIO()
        im.save(t, "PNG", compress_level=1)
        prompt, sorties = recettes.visages(moteur.envoyer_image(t.getvalue()))
        res = []
        for _l, donnees in moteur.executer(prompt, sorties, annuler or threading.Event(), progres):
            im_m = Image.open(io.BytesIO(donnees)).convert("L")
            m = np.asarray(im_m) > 127
            if im_m.size == im.size and m.any() and 8 <= _hauteur(m) / k < VISAGE_GRAND:
                res.append(m if k == 1 else np.asarray(im_m.resize((w, h), Image.BILINEAR)) > 127)
        return res
    except Annule:
        raise
    except Exception:                       # ne doit jamais empêcher l'Upscale
        return []


def _hauteur(m: np.ndarray) -> int:
    ys = np.flatnonzero(m.any(axis=1))
    return int(ys[-1] - ys[0] + 1)


def proteger_visages_rgb(origine: np.ndarray, r: np.ndarray, visages: list[np.ndarray]) -> np.ndarray:
    """Upscale : dans les petits visages, l'origine simplement agrandie remplace l'essentiel du dessin de l'IA (bouches
    modifiées, lèvres rougies sur des visages de 70 px, 25/12/2026), d'autant plus que le visage est petit ; la couleur
    y est toujours celle de l'origine. Bord doux ; rien ne change ailleurs. r : (H, W, 3) uint8, plus grand."""
    import cv2
    if not visages:
        return r
    o = np.ascontiguousarray(origine[..., :3]).astype(np.uint8)
    h, w = o.shape[:2]
    H, W = r.shape[:2]
    poids, couleur = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for m in visages:
        haut = _hauteur(m)
        n = max(1, round(0.06 * haut))                       # le contour du visage compris
        g = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2))
        g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), max(1.0, 0.04 * haut))
        part = PART_VISAGE * float(np.clip((VISAGE_GRAND - haut) / (VISAGE_GRAND - VISAGE_PETIT), 0, 1))
        poids, couleur = np.maximum(poids, g * part), np.maximum(couleur, g * min(1.0, 3 * part))
    poids, couleur = (cv2.resize(p, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] for p in (poids, couleur))
    r3 = r.astype(np.float32)
    ag = cv2.resize(o, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    lum = np.array([0.299, 0.587, 0.114], np.float32)
    teinte = (ag - (ag @ lum)[..., None]) - (r3 - (r3 @ lum)[..., None])
    r3 = r3 + teinte * couleur
    neuf = np.clip(r3 * (1 - poids) + ag * poids + 0.5, 0, 255).astype(np.uint8)
    return np.where(couleur > 0, neuf, r)


def proteger_visages(origine: np.ndarray, resultat: QImage, visages: list[np.ndarray]) -> QImage:
    if not visages:
        return resultat
    try:
        t = tableau(resultat.convertToFormat(FORMAT_IMAGE)).copy()
        t[..., :3] = proteger_visages_rgb(origine, t[..., :3], visages)
        return qimage_rgba(t).convertToFormat(resultat.format())
    except Exception:                       # ne doit jamais empêcher l'Upscale
        return resultat


def garder_petit_texte(origine: np.ndarray, resultat: QImage, hauteur_max: int = 28) -> QImage:
    """Upscale : les petites lignes de texte de l'origine (moins de hauteur_max px de haut, ex. « FEAT VICTORIA MONET »
    en 13 px) sont reprises de l'origine agrandie (Lanczos, nette) au lieu du dessin de l'IA, qui les rendait
    illisibles (21/12/2026). Repérage par le modèle de texte (PP-OCRv4) ; sans lui, rien ne change."""
    import cv2
    from . import fond_auto
    try:
        if not fond_auto.modele_texte_present():
            return resultat
        o = np.ascontiguousarray(origine[..., :3]).astype(np.uint8)
        h, w = o.shape[:2]
        petits = np.zeros((h, w), np.uint8)
        for m in fond_auto.mots(o):
            ys, xs = np.nonzero(m)
            if ys.size and np.ptp(ys) + 1 <= hauteur_max:
                petits[ys.min():ys.max() + 1, xs.min():xs.max() + 1] = 255
        if not petits.any():
            return resultat
        W, H = resultat.width(), resultat.height()
        f = W / max(1, w)
        petits = cv2.dilate(petits, np.ones((7, 7), np.uint8))           # le bord adouci des lettres compris
        p = cv2.resize(petits, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        p = cv2.GaussianBlur(p, (0, 0), max(1.0, 1.5 * f))[..., None] / 255
        r = tableau(resultat.convertToFormat(FORMAT_IMAGE)).astype(np.float32)
        agrandie = cv2.resize(o, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        r[..., :3] = r[..., :3] * (1 - p) + agrandie * p
        out = np.clip(r + 0.5, 0, 255).astype(np.uint8)
        return QImage(np.ascontiguousarray(out).data, W, H, W * 4, FORMAT_IMAGE).copy().convertToFormat(
            resultat.format())
    except Exception:                       # le repérage ne doit jamais empêcher l'Upscale
        return resultat


# ------------------------------------------------------------------ grain : débruité avant l'IA, remis après
GRAIN_FORT = 5.0          # écart type du grain (niveaux sur 255) à partir duquel on débruite avant d'agrandir


def mesurer_grain(rgb: np.ndarray) -> float:
    """Écart type du grain (bruit fin) mesuré dans les endroits sans contour (0 : image propre)."""
    import cv2
    g = cv2.cvtColor(np.ascontiguousarray(rgb[..., :3]).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    if max(g.shape) > 1600:
        k = 1600 / max(g.shape)
        g = cv2.resize(g, (max(8, int(g.shape[1] * k)), max(8, int(g.shape[0] * k))), interpolation=cv2.INTER_AREA)
    fin = g - cv2.GaussianBlur(g, (0, 0), 1.0)
    pente = cv2.GaussianBlur(np.abs(cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 2.0), cv2.CV_32F, 1, 1)), (0, 0), 3)
    calme = pente < np.percentile(pente, 40)
    if calme.sum() < 500:
        return 0.0
    return float(1.4826 * np.median(np.abs(fin[calme])) * 2.07)  # (le flou de 1 px ne garde qu'une part du grain)


def debruiter_avant(rgb: np.ndarray, sigma: float) -> np.ndarray:
    """Débruitage léger, sans IA (moyennes non locales), avant l'agrandissement : l'IA ne grossit plus le grain en
    taches ni n'invente de formes dedans."""
    import cv2
    o = np.ascontiguousarray(rgb[..., :3]).astype(np.uint8)
    h = float(np.clip(sigma * 0.9, 3, 20))
    return cv2.fastNlMeansDenoisingColored(o, None, h, h, 5, 15)


def png_sans_grain(rgb: np.ndarray) -> tuple[bytes | None, float]:
    """Image granuleuse : (PNG débruité à envoyer à l'IA, force du grain) ; sinon (None, grain). Pour l'Upscale de
    toute l'image (menu, Actions, assistant, lot), comme celui d'un calque (22/12/2026)."""
    import io
    from PIL import Image
    grain = mesurer_grain(rgb)
    if grain < GRAIN_FORT:
        return None, grain
    tampon = io.BytesIO()
    Image.fromarray(np.ascontiguousarray(debruiter_avant(rgb, grain)), "RGB").save(tampon, "PNG", compress_level=1)
    return tampon.getvalue(), grain


def remettre_grain(resultat: QImage, sigma: float, facteur: float, graine: int = 7) -> QImage:
    """Grain de même force remis sur le résultat agrandi (grains agrandis comme l'image : même aspect)."""
    import cv2
    W, H = resultat.width(), resultat.height()
    r = tableau(resultat.convertToFormat(FORMAT_IMAGE)).astype(np.float32)
    rng = np.random.default_rng(graine)
    b = rng.normal(0, 1, (H, W)).astype(np.float32)
    if facteur > 1.2:
        b = cv2.GaussianBlur(b, (0, 0), 0.45 * facteur)
    b *= sigma / max(1e-3, float(b.std()))
    lum = r[..., :3].mean(2, keepdims=True) / 255
    tons = 0.4 + 0.6 * np.clip(4 * lum * (1 - lum), 0, 1)       # moins dans les clairs et les sombres
    r[..., :3] += b[..., None] * tons
    out = np.clip(r + 0.5, 0, 255).astype(np.uint8)
    return QImage(np.ascontiguousarray(out).data, W, H, W * 4, FORMAT_IMAGE).copy().convertToFormat(resultat.format())
