"""Récupérer le fond SANS sélection : un clic, et ce qui gêne est enlevé (passants, poubelles, voitures, panneaux…),
et le texte posé sur l'image si on le demande. Calculs sans moteur ici ; ia_photo enchaîne les étapes du moteur :

1. texte (si demandé) : PP-OCRv4 trouve les mots, la Sélection de texte découpe les lettres exactes, Effacer (LaMa +
   Flux Fill) les enlève, Qwen-Image-Edit repeint les traces floues ; mot par mot, si Qwen a redessiné les lettres,
   l'Effacer seul est gardé ;
2. ce qui gêne : Qwen-Image-Edit sur toute l'image (consigne « enlève tout ce qui gêne ») ; la zone refaite = ce
   qu'il a vraiment enlevé, gardée seulement si SAM 3.1 y voit un objet ou une personne (pas l'eau, pas une matière
   redessinée) ; le sujet (grande personne) et les personnes que Qwen a gardées sont protégés ; le texte aussi,
   s'il n'est pas à enlever ; puis le recollage habituel (fond.recoller : recalage, ombres, lumière, grain).
Essayé sur 15 images (photos de voyage, pochettes) le 07/12/2026."""
from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from . import fond

# Repérage du texte : PP-OCRv4 (détection seule, Apache-2.0, 4,7 Mo), le même fichier que Pixane Video
MODELE_TEXTE = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Pixane" / "modeles" / "pp-ocrv4-det.onnx"
URL_TEXTE = "https://huggingface.co/SWHL/RapidOCR/resolve/main/PP-OCRv4/ch_PP-OCRv4_det_infer.onnx"
SHA_TEXTE = "d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9"
TAILLE_TEXTE = 4745517

# objets que SAM 3.1 cherche pour confirmer ce que Qwen a enlevé
OBJETS = ["person", "car", "van", "truck", "bus", "motorcycle", "bicycle", "trash can", "sign", "pole", "crane",
          "scaffolding", "traffic cone", "construction barrier"]
_reseau: dict = {}


# ---------------------------------------------------------------------------------------------- texte
def modele_texte_present() -> bool:
    return MODELE_TEXTE.is_file() and MODELE_TEXTE.stat().st_size == TAILLE_TEXTE


def telecharger_modele_texte() -> None:
    """Télécharge PP-OCRv4 (4,7 Mo) dans %LOCALAPPDATA%\\Pixane\\modeles, empreinte vérifiée. OSError si échec."""
    MODELE_TEXTE.parent.mkdir(parents=True, exist_ok=True)
    part = MODELE_TEXTE.with_suffix(".part")
    req = urllib.request.Request(URL_TEXTE, headers={"User-Agent": "Pixane"})
    with urllib.request.urlopen(req, timeout=60) as r:
        donnees = r.read()
    if hashlib.sha256(donnees).hexdigest() != SHA_TEXTE:
        raise OSError("empreinte du modèle de repérage du texte incorrecte")
    part.write_bytes(donnees)
    os.replace(part, MODELE_TEXTE)


def _carte(rgb: np.ndarray, cote: int) -> np.ndarray:
    """Probabilité « texte » de chaque pixel (PP-OCRv4 par OpenCV, sans carte graphique)."""
    if "net" not in _reseau:
        _reseau["net"] = cv2.dnn.readNetFromONNX(str(MODELE_TEXTE))
    h, w = rgb.shape[:2]
    f = cote / max(h, w)
    tw, th = max(32, int(round(w * f / 32)) * 32), max(32, int(round(h * f / 32)) * 32)
    x = cv2.resize(rgb, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    _reseau["net"].setInput(np.ascontiguousarray(x.transpose(2, 0, 1)[None]))
    return cv2.resize(_reseau["net"].forward()[0, 0], (w, h))


def mots(rgb: np.ndarray) -> list[np.ndarray]:
    """Lignes / mots de texte (masques bool), cherchés à deux tailles (petits et très grands textes)."""
    m = np.zeros(rgb.shape[:2], np.uint8)
    for cote in (640, 1536):
        m |= (_carte(rgb, cote) > 0.3).astype(np.uint8)
    out = []
    nb, lab, st, _ = cv2.connectedComponentsWithStats(m)
    for i in range(1, nb):
        aire = st[i, cv2.CC_STAT_AREA]
        if aire < 30:
            continue
        c = (lab == i).astype(np.uint8)
        per = cv2.arcLength(cv2.findContours(c, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0], True)
        r = int(max(2, aire * 1.5 / max(per, 1)) * 1.2)            # noyau élargi comme le fait PP-OCR (« unclip »)
        out.append(cv2.dilate(c, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0)
    return out


def lettres(rgb: np.ndarray, liste: list[np.ndarray]) -> np.ndarray:
    """Les lettres exactes (bool, avec un petit bord) : la Sélection de texte dans le cadre de chaque mot."""
    from .selection_texte import Analyse
    H, W = rgb.shape[:2]
    out = np.zeros((H, W), np.float32)
    for m in liste:
        x, y, w, h = cv2.boundingRect(m.astype(np.uint8))
        trouve = None
        for fx, fy in ((0.08, 0.15), (0.03, 0.08)):     # deux marges : la Sélection de texte peut se tromper de fond
            mx, my = int(w * fx) + 6, int(h * fy) + 4
            x0, y0, x1, y1 = max(0, x - mx), max(0, y - my), min(W, x + w + mx), min(H, y + h + my)
            a = Analyse(np.ascontiguousarray(rgb[y0:y1, x0:x1])).calculer().astype(np.float32)
            a /= 255.0 if a.max() > 1 else 1.0
            if (a > 0.15).mean() >= 0.04:
                trouve = a
                break
        if trouve is None:                               # lettres pas séparées du fond : tout le cadre du mot
            out[m] = 1.0
            continue
        out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], trouve)
    m = (out > 0.15).astype(np.uint8)
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0


def melanger(rgb: np.ndarray, res: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Résultat d'Effacer posé sur les lettres seules (bord adouci)."""
    if res.shape[:2] != rgb.shape[:2]:
        res = cv2.resize(res, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LANCZOS4)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]
    return (rgb * (1 - a) + res * a).astype(np.uint8)


def _contours(rgb: np.ndarray) -> np.ndarray:
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
    return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))


def finir_texte(rgb: np.ndarray, eff: np.ndarray, res: np.ndarray, m: np.ndarray,
                liste: list[np.ndarray]) -> np.ndarray:
    """Traces repeintes par Qwen (res) recollées sur les lettres ; mot par mot, si Qwen a redessiné les lettres
    (ses contours ressemblent à ceux d'origine), l'Effacer seul (eff) est gardé pour ce mot."""
    H, W = rgb.shape[:2]
    if res.shape[:2] != (H, W):
        res = cv2.resize(res, (W, H), interpolation=cv2.INTER_LANCZOS4)
    zone = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    out = fond.recoller(rgb, res, zone, (0, 0, W, H), fondu=6, avec_ombres=False)
    co, cr = _contours(rgb), _contours(out)
    a = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2)
    for b in liste:
        b = cv2.dilate(b.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
        lm = b & m
        if lm.sum() < 50:
            continue
        if np.corrcoef(co[lm], cr[lm])[0, 1] > 0.25:
            w = (a * b)[..., None]
            out = (out * (1 - w) + eff * w).astype(np.uint8)
    return out


# ---------------------------------------------------------------------------------------------- ce qui gêne
def caler_tout(org: np.ndarray, res: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Résultat de Qwen recalé sur l'image (il décale parfois d'un ou deux pixels) et pixels valides après recalage."""
    g = lambda i: cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
    w = np.eye(2, 3, dtype=np.float32)
    try:
        _, w = cv2.findTransformECC(g(org), g(res), w, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    except cv2.error:
        pass
    taille = (org.shape[1], org.shape[0])
    out = cv2.warpAffine(res, w, taille, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    valide = cv2.warpAffine(np.full(res.shape[:2], 255, np.uint8), w, taille,
                            flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=0)
    return out, cv2.erode(valide, np.ones((9, 9), np.uint8)) > 0


def zone_enlevee(org: np.ndarray, res: np.ndarray, valide: np.ndarray, fort: float = 40.0, seuil: float = 18.0,
                 croissance: int = 6) -> np.ndarray:
    """Ce que Qwen a vraiment enlevé (bool) : germes là où la couleur moyenne a franchement changé (un objet parti ;
    une matière redessinée, elle, garde sa couleur moyenne), étendus là où le changement est moyen."""
    a = cv2.cvtColor(org, cv2.COLOR_RGB2LAB).astype(np.float32)
    b = cv2.cvtColor(res, cv2.COLOR_RGB2LAB).astype(np.float32)
    for k in range(3):                     # Qwen change un peu les couleurs partout : ramené sur l'original
        b[..., k] = (b[..., k] - b[..., k].mean()) / (b[..., k].std() + 1e-3) * a[..., k].std() + a[..., k].mean()

    def ecart(s):
        return cv2.GaussianBlur(np.sqrt(((cv2.GaussianBlur(a, (0, 0), s) - cv2.GaussianBlur(b, (0, 0), s)) ** 2)
                                        .sum(2)), (0, 0), 1)
    m = ((ecart(5) > fort) & valide).astype(np.uint8)
    moyen = ((ecart(2) > seuil) & valide).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    for _ in range(croissance):
        m = cv2.dilate(m, k) & moyen
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    nb, lab, st, _ = cv2.connectedComponentsWithStats(m)
    out = np.zeros(m.shape, bool)
    for i in range(1, nb):
        aire, l, h = st[i, cv2.CC_STAT_AREA], st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]
        if aire < 0.0004 * m.size or aire > 0.08 * m.size:   # trop grand : un morceau du décor, pas une gêne
            continue
        if l > 4 * h and h < 0.04 * m.shape[0]:              # bande plate et fine : reflets, vagues
            continue
        out |= lab == i
    return out


def zones(img: np.ndarray, res: np.ndarray, trouves: list[tuple[str, np.ndarray]],
          proteger: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """img : image de départ (RGB, pleine taille) ; res : résultat de Qwen (même taille) ; trouves : [(mot, masque
    bool pleine taille)] de SAM ; proteger : à ne pas toucher (texte gardé). -> (zone à refaire élargie, gardé)."""
    H, W = img.shape[:2]
    f = min(1.0, 1024 / max(H, W))                 # comparaison à environ 1 Mpx (taille de travail de Qwen)
    tw, th = max(16, int(W * f)), max(16, int(H * f))
    small = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
    cal, valide = caler_tout(small, cv2.resize(res, (tw, th), interpolation=cv2.INTER_AREA))
    z = cv2.resize(zone_enlevee(small, cal, valide).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
    # objet très grand (plus de 8 % de l'image) : SAM s'est trompé, pas une gêne ; une personne, elle, est toujours
    # regardée (un grand sujet doit être protégé)
    trouves = [(mot, m) for mot, m in trouves if (mot == "person" or m.mean() < 0.08)
               and (m & proteger).sum() <= 0.5 * m.sum()]
    pers = [m for mot, m in trouves if mot == "person"]
    garde = proteger.copy()
    if pers:                                       # grande personne (3 % de l'image ou plus) : le sujet, gardée
        grand = max(pers, key=lambda m: m.sum())
        if grand.mean() >= 0.03:
            garde |= grand
    objets = np.zeros((H, W), bool)
    for mot, m in trouves:
        couvert = z[m].mean()
        if mot == "person" and couvert < 0.7:
            garde |= m                             # personne que Qwen a gardée : on n'y touche pas
        elif couvert >= 0.35:
            objets |= m                            # objet que Qwen a enlevé : pris en entier
    nb, lab, st, _ = cv2.connectedComponentsWithStats(z.astype(np.uint8))
    ok = np.zeros((H, W), bool)
    for i in range(1, nb):                         # zone gardée seulement si SAM y voit un objet ou une personne
        c = lab == i
        if (c & objets).sum() >= 0.3 * st[i, cv2.CC_STAT_AREA]:
            ok |= c
    garde = cv2.dilate(garde.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    z = (ok | objets) & ~garde
    if not z.any():
        return z, garde
    return fond.zone_elargie(z.astype(np.uint8) * 255) & ~garde, garde
