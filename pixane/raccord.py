"""Agrandir (outpaint) : préparation de l'image pour Flux et raccord final, faits par Pixane.

Pourquoi pas l'extension « Crop and Stitch » : son recollage mélangeait l'ajout avec des pixels de bord étirés
(effet fantôme) et laissait apparaître le liseré clair que beaucoup d'images ont sur leurs bords.

Étapes :
1. preparer() : enlève le liseré éventuel des bords à agrandir, réduit l'image agrandie à 1 ou 2 mégapixels
   (taille de travail de Flux), et marque la zone à peindre : l'ajout + une bande de raccord dans l'original.
2. Flux peint toute cette zone (recette « agrandir »).
3. finaliser() : remet le résultat à la taille réelle, accorde les couleurs de l'ajout sur l'original (mesurées
   dans la bande de raccord, appliquées jusqu'au bord), retire les bandes plus claires ou plus foncées que Flux
   laisse dans les grands fonds unis (effet fantôme), puis fond la photo d'origine intacte avec la bande peinte.
"""
from __future__ import annotations

import io
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image

PIXELS_TRAVAIL = 1024 * 1024   # taille de travail de Flux
PIXELS_PLEINS = 1920 * 1088    # « Pleine définition » : dessiné d'emblée jusqu'à 2 millions de pixels (le plus que Flux
                               # sait faire), donc à la taille de la photo ; agrandi après coup, l'ajout perdait son herbe
MEMOIRE_PLEINE = 7.5           # Go de mémoire graphique qu'il faut pour cela (sinon : 1 million de pixels)
BANDE_TRAVAIL = 40             # bande de raccord peinte dans l'original (px de travail)
LISERE_MAX = 8                 # liseré de bord maximal détecté (px)
SEUIL_LISERE = 3.0             # écart de luminosité moyen qui signale un liseré
ECART_MAX = 20.0               # correction de teinte maximale (niveaux sur 255)
LISSAGE = 40                   # lissage de l'écart de couleur le long du bord (px réels)
BANDES_MIN = 0.012             # le grain plus fin que cette part de la taille de l'image est gardé
DETAIL_FOND = 3.0              # au-delà de ce détail (niveaux), ce n'est plus un fond uni : on n'y touche pas
BANDES_ECART = 8.0             # retrait des bandes : complet jusqu'à 8 niveaux d'écart, plus rien à 16
TOURBILLONS_ECHELLE = 0.01     # lissage le long du bord (garde un dégradé) : 1 % du côté de l'image
TOURBILLONS_LONG = 0.08        # lissage en s'éloignant de la photo (retire les tourbillons) : 8 % du côté
TOURBILLONS_MAX = 3.0          # retirés jusqu'à 3 niveaux, gardés à partir de 6 (dessin voulu)
MATIERE_MIN = 0.7              # dessin fin (1,5 à 4 px) à partir duquel une zone a une matière (herbe, tissu, mur…)
MATIERE_GAIN = 1.8             # renforcement maximal de la matière de l'ajout, pour rejoindre celle de la photo
MATIERE_COULEUR = 24.0         # au-delà de cet écart de couleur, ce n'est plus la même matière que la photo
UNI_ECART = 4.0                # « Fond prolongé » : écart au fond lissé en dessous duquel le bord est uni
UNI_PART = 0.97                # part du bord qui doit être unie


@dataclass
class Geometrie:
    coupe: tuple[int, int, int, int]      # liseré enlevé : haut, bas, gauche, droite
    marges: tuple[int, int, int, int]     # ajout en px réels : haut, bas, gauche, droite
    taille: tuple[int, int]               # taille finale (l, h)
    travail: tuple[int, int]              # taille de travail (l, h)
    bande: tuple[float, float]            # largeur réelle de la bande de raccord (x, y)
    garder: np.ndarray | None = None      # texte de l'original (bool, taille de orig) : caché à l'IA, gardé intact


def _lisere(lignes: np.ndarray) -> int:
    """lignes : luminosité moyenne des lignes depuis le bord vers l'intérieur. Renvoie le nombre à enlever."""
    if len(lignes) <= LISERE_MAX + 2:
        return 0
    reference = lignes[LISERE_MAX:LISERE_MAX + 3].mean()
    n = 0
    for i in range(LISERE_MAX):
        if abs(lignes[i] - reference) > SEUIL_LISERE:
            n = i + 1
    return n


def _lumi(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


CADRE_UNI = 7.0               # écart-type de luminosité le long d'une ligne d'un vrai cadre (uni), au plus
BORD_MAX = 0.04               # bord abîmé cherché sur au plus 4 % du côté (au moins 8 px, au plus 48 px)


def _bord_abime(lum: np.ndarray) -> int:
    """lum : (n, l) lignes de luminosité, du bord vers l'intérieur. Largeur du bord abîmé, en px (0 : sain).
    Trois défauts :
    - cadre ou liseré (clair, foncé, de couleur unie) : une marche nette de luminosité à sa limite intérieure, plus
      forte que les variations normales de l'image (un ciel en dégradé n'est pas un cadre) ;
    - bord flou (image réduite, collée, recadrée) : bien moins de détails que juste à l'intérieur ;
    - bord écrasé par la compression (JPEG copié d'Internet) : lignes plates là où l'intérieur a du grain."""
    n, l = lum.shape
    N = int(min(48, max(8, n * BORD_MAX)))
    if n < N + 24 or l < 8:
        return _lisere(lum.mean(axis=1))
    moy = lum.mean(axis=1)
    detail = np.abs(np.diff(lum, axis=1)).mean(axis=1)            # grain / netteté de chaque ligne
    pente = np.abs(np.diff(moy[N:N + 24]))
    normal = float(np.median(pente)) * 4 + 1.0                     # variation normale d'une ligne à l'autre
    k_cadre, meilleur = 0, 0.0
    for k in range(1, N + 1):
        dedans = moy[k:k + 4].mean()
        bord = moy[max(0, k - 4):k].mean()
        marche = abs(dedans - bord)
        # tout le bord (0..k) doit différer de l'intérieur, pas seulement une ligne
        tout = np.abs(moy[:k] - dedans).min()
        if marche > max(SEUIL_LISERE, 3 * normal) and tout > SEUIL_LISERE / 2 and marche > meilleur:
            # un vrai cadre est uni sur toute sa longueur, et la marche aussi : le haut d'un titre ou d'un objet
            # changeait la luminosité moyenne, et l'IA redessinait la bande en coupant les lettres (Madrid City,
            # 12/12/2026)
            cotes = np.abs(lum[k:k + 4].mean(axis=0) - lum[max(0, k - 4):k].mean(axis=0)) > SEUIL_LISERE / 2
            if float(np.median(lum[:k].std(axis=1))) < CADRE_UNI and cotes.mean() > 0.75:
                meilleur, k_cadre = marche, k
    # flou : détail rapporté à la luminosité (une zone sombre a naturellement peu de détail), comparé à une large
    # bande intérieure (un titre très net juste à côté ne doit pas faire croire à un bord flou)
    k_flou = 0
    relatif = detail / (moy + 20)
    large = relatif[N:min(n, 5 * N)]
    interieur = float(np.median(large))
    regulier = float(np.percentile(large, 15))                     # même les parties calmes de l'intérieur
    if float(np.median(detail[N:min(n, 5 * N)])) > 1.5:          # assez de détails pour juger
        for k in range(N, 2, -1):
            if (relatif[:k].mean() < 0.4 * interieur and relatif[:k].max() < 0.7 * regulier
                    and relatif[k:k + 3].mean() > 1.5 * relatif[:k].mean()):
                # un bord flou l'est sur toute sa longueur : une marge unie au-dessus d'un titre n'est pas du flou
                # (rien à y flouter : couleur unie), et un titre ne couvre qu'une partie de la longueur
                blocs = np.array_split(lum[:5 * N], 16, axis=1)
                # médiane : les bords des lettres, rares mais très contrastés, ne comptent pas comme du grain
                grain = lambda b: float(np.median(np.abs(np.diff(b, axis=1))))
                flous = [grain(b[N:]) > 0.8 and grain(b[:k]) < 0.5 * grain(b[N:]) and b[:k].std(axis=1).mean() > 3
                         for b in blocs]
                if np.mean(flous) > 0.7:
                    k_flou = k
                break
    k_fin = _lisere(moy)
    if k_fin:                                                      # un vrai liseré change toute la longueur, dans le même sens
        ecart = lum[:k_fin].mean(axis=0) - lum[k_fin:k_fin + 3].mean(axis=0)
        sens = max((ecart > SEUIL_LISERE / 2).mean(), (ecart < -SEUIL_LISERE / 2).mean())
        if sens < 0.6:
            k_fin = 0
    return max(k_cadre, k_flou, k_fin)


def lisere_auto(original: np.ndarray) -> tuple[int, int, int, int]:
    """Bord abîmé détecté sur chaque côté (haut, bas, gauche, droite), en px : liseré ou cadre, bord flou, bord
    écrasé par la compression. Proposé d'office dans la barre d'Agrandir (modifiable)."""
    lum = _lumi(original.astype(np.float32))
    return (_bord_abime(lum), _bord_abime(lum[::-1]), _bord_abime(lum.T), _bord_abime(lum.T[::-1]))


def preparer(original: np.ndarray, haut: float, bas: float, gauche: float, droite: float,
             enlever_lisere: bool = True, pixels: int | None = None, cacher: np.ndarray | None = None):
    """original : (h, w, 3) uint8. Renvoie (png RGBA pour ComfyUI, géométrie, original sans liseré).
    enlever_lisere=False quand le bord abîmé a déjà été choisi (et retiré) dans Pixane. pixels : taille de travail
    (PIXELS_TRAVAIL sinon). cacher : (h, w) bool, ce que l'IA ne doit pas voir (le texte : elle le prolongeait en faux
    mots dans l'ajout) ; bouché avec les couleurs voisines dans la toile envoyée, l'original reste intact."""
    lum = _lumi(original.astype(np.float32))
    auto = enlever_lisere
    ch = _lisere(lum.mean(axis=1)) if auto and haut > 0 else 0
    cb = _lisere(lum.mean(axis=1)[::-1]) if auto and bas > 0 else 0
    cg = _lisere(lum.mean(axis=0)) if auto and gauche > 0 else 0
    cd = _lisere(lum.mean(axis=0)[::-1]) if auto and droite > 0 else 0
    h0, w0 = original.shape[:2]
    orig = original[ch:h0 - cb, cg:w0 - cd]
    h, w = orig.shape[:2]

    mh, mb = round(h * haut / 100), round(h * bas / 100)
    mg, md = round(w * gauche / 100), round(w * droite / 100)
    W, H = w + mg + md, h + mh + mb
    echelle = min(1.0, math.sqrt((pixels or PIXELS_TRAVAIL) / (W * H)))
    Wt, Ht = max(64, round(W * echelle / 16) * 16), max(64, round(H * echelle / 16) * 16)
    sx, sy = Wt / W, Ht / H

    # l'original réduit, posé sur la toile de travail ; l'ajout est rempli en prolongeant les bords
    x0, y0 = round(mg * sx), round(mh * sy)
    wt, ht = max(1, round((w + mg) * sx) - x0), max(1, round((h + mh) * sy) - y0)
    vu, garder = orig, None
    if cacher is not None and cacher.shape == original.shape[:2]:
        c = cacher[ch:h0 - cb, cg:w0 - cd]
        if c.any():
            vu, garder = _sans_texte(orig, c), c
    petit = np.asarray(Image.fromarray(vu).resize((wt, ht), Image.LANCZOS))
    toile = np.pad(petit, ((y0, Ht - y0 - ht), (x0, Wt - x0 - wt), (0, 0)), mode="edge")

    # zone à peindre : tout sauf l'original rétréci de la bande de raccord, côtés agrandis seulement
    masque = np.ones((Ht, Wt), np.uint8)
    b = BANDE_TRAVAIL
    ya = y0 + (b if mh > 0 else 0)
    yb = y0 + ht - (b if mb > 0 else 0)
    xa = x0 + (b if mg > 0 else 0)
    xb = x0 + wt - (b if md > 0 else 0)
    masque[max(ya, 0):max(yb, ya), max(xa, 0):max(xb, xa)] = 0

    rgba = np.dstack([toile, (1 - masque) * 255]).astype(np.uint8)  # transparent = à peindre
    tampon = io.BytesIO()
    Image.fromarray(rgba, "RGBA").save(tampon, "PNG", compress_level=1)
    geo = Geometrie(coupe=(ch, cb, cg, cd), marges=(mh, mb, mg, md), taille=(W, H), travail=(Wt, Ht),
                    bande=(b / sx, b / sy), garder=garder)
    return tampon.getvalue(), geo, orig


def _sans_texte(orig: np.ndarray, garder: np.ndarray | None) -> np.ndarray:
    """L'original avec son texte bouché par les couleurs voisines (ce que l'IA et « Fond prolongé » regardent)."""
    if garder is None or not garder.any():
        return orig
    from .fond_choix import boucher
    return boucher(orig, garder)


def _lisser(profil: np.ndarray, sigma: float) -> np.ndarray:
    r = int(sigma * 2.5)
    if r < 1 or len(profil) < 3:
        return profil
    x = np.arange(-r, r + 1)
    noyau = np.exp(-(x ** 2) / (2 * sigma ** 2))
    noyau /= noyau.sum()
    bord = np.pad(profil, ((r, r), (0, 0)), mode="edge")
    return np.stack([np.convolve(bord[:, c], noyau, mode="valid") for c in range(profil.shape[1])], axis=1)


def _flou(a: np.ndarray, sigma: float) -> np.ndarray:
    """Flou gaussien séparable sur un tableau (h, w, c)."""
    for axe in (0, 1):
        b = np.moveaxis(a, axe, 0)
        forme = b.shape
        b = _lisser(b.reshape(forme[0], -1), sigma).reshape(forme)
        a = np.moveaxis(b, 0, axe)
    return a


def _champ_correction(ecart: np.ndarray, bande: tuple[int, int], marges, taille) -> np.ndarray:
    """ecart : (h, w, 3) original - Flux sur la zone de l'original. Renvoie la correction (H, W, 3)."""
    W, H = taille
    mh, mb, mg, md = marges
    h, w = ecart.shape[:2]
    k = 8                                                   # calcul en basse résolution
    hp, wp = max(2, h // k), max(2, w // k)
    petit = lambda x: np.dstack([np.asarray(Image.fromarray(x[:, :, c]).resize((wp, hp), Image.BOX))
                                 for c in range(x.shape[2])])
    # poids : 1 dans la bande de raccord des côtés agrandis, 0 ailleurs
    m = np.zeros((h, w), np.float32)
    bx, by = max(2, bande[0]), max(2, bande[1])
    if mh > 0: m[:by] = 1
    if mb > 0: m[-by:] = 1
    if mg > 0: m[:, :bx] = 1
    if md > 0: m[:, -bx:] = 1
    # les pixels où Flux a dessiné autre chose (une feuille décalée…) ne comptent presque pas :
    # on ne cherche qu'un petit écart de teinte, pas les différences de dessin
    ecart = ecart.astype(np.float32)
    m0 = m.copy()
    # « autre chose » se juge contre l'écart médian le long de ce côté, sur l'écart adouci. Contre zéro, pixel par pixel,
    # un vrai écart de ton était pris pour un autre dessin, surtout dans une matière (vagues, herbe) : 80 % en restait
    # (mer plus sombre d'un côté du raccord, « Si seulement », 26/12/2026)
    doux = _flou(petit(ecart), 1.5)
    milieu, combien = np.zeros_like(doux), np.zeros(doux.shape[:2], np.float32)
    px, py = max(1, bx // k), max(1, by // k)
    demi = max(2, int(LISSAGE / k))
    for actif, tranche, axe in ((mh > 0, slice(0, py), 0), (mb > 0, slice(-py, None), 0),
                                (mg > 0, slice(0, px), 1), (md > 0, slice(-px, None), 1)):
        if not actif:
            continue
        cote = doux[tranche] if axe == 0 else doux[:, tranche].transpose(1, 0, 2)          # (épaisseur, long, 3)
        profil = np.stack([np.median(cote[:, max(0, q - demi):q + demi + 1].reshape(-1, 3), axis=0)
                           for q in range(cote.shape[1])]).astype(np.float32)
        ou = (tranche, slice(None)) if axe == 0 else (slice(None), tranche)
        milieu[ou] += profil[None] if axe == 0 else profil[:, None]
        combien[ou] += 1
    milieu /= np.maximum(combien, 1)[:, :, None]
    grand = lambda x: np.asarray(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.BILINEAR))
    accord = 1 / (1 + (grand(np.abs(doux - milieu).mean(axis=2)) / 6) ** 2)
    # un écart médian énorme n'est plus une affaire de ton (papier blanc contre une photo sombre) : jugé comme avant
    credible = np.clip((40 - grand(np.abs(milieu).mean(axis=2))) / 15, 0, 1)
    m = m * (credible * accord + (1 - credible) / (1 + (np.abs(ecart).mean(axis=2) / 6) ** 2))
    e = petit(ecart * m[:, :, None])
    p = petit(m[:, :, None])
    s = LISSAGE / k
    e, p = _flou(e, s), _flou(p, s)
    # plancher : là où toute la bande diffère (Flux a mis du papier blanc contre une photo sombre coupée par le
    # bord), la division rendait tout son poids à cet écart, qui assombrissait l'ajout en une tache floue
    # (« carré flou » d'Agrandir, 22/12/2026) ; il ne compte plus que pour la part de pixels qui s'accordent
    p0 = _flou(petit(m0[:, :, None]), s)
    champ = np.clip(e / np.maximum(p, np.maximum(0.25 * p0, 1e-3)), -ECART_MAX, ECART_MAX)
    # agrandi aux marges (en prolongeant les bords), puis remis à la taille réelle
    ph, pb, pg, pd = (round(v / k) + 2 for v in (mh, mb, mg, md))
    champ = np.pad(champ, ((ph, pb), (pg, pd), (0, 0)), mode="edge")
    champ = _flou(champ, s)
    champ = np.dstack([np.asarray(Image.fromarray(champ[:, :, c].astype(np.float32)).resize(
        (w + pg * k + pd * k, h + ph * k + pb * k), Image.BILINEAR)) for c in range(3)])
    champ = champ[ph * k - mh: ph * k - mh + H, pg * k - mg: pg * k - mg + W]
    # appliquée jusqu'au bord extérieur : éteinte, la teinte de Flux (souvent plus claire) revenait en
    # s'éloignant de l'original (bandes claires sur les côtés, 14/11/2026)
    return champ


def _flou_axe(a: np.ndarray, sigma: float, axe: int) -> np.ndarray:
    """Flou gaussien le long d'un seul axe (calcul en basse résolution si sigma est grand)."""
    if sigma < 0.5:
        return a
    b = np.moveaxis(a, axe, 0)
    forme = b.shape
    b = _lisser(b.reshape(forme[0], -1), sigma).reshape(forme)
    return np.moveaxis(b, 0, axe)


def _petit(a: np.ndarray, k: int) -> np.ndarray:
    h, w = a.shape[:2]
    return np.dstack([np.asarray(Image.fromarray(a[:, :, c]).resize((max(2, w // k), max(2, h // k)), Image.BOX))
                      for c in range(a.shape[2])])


def _grand(a: np.ndarray, w: int, h: int) -> np.ndarray:
    return np.dstack([np.asarray(Image.fromarray(a[:, :, c].astype(np.float32)).resize((w, h), Image.BILINEAR))
                      for c in range(a.shape[2])])


def retirer_bandes(R: np.ndarray, marges, original: tuple[int, int, int, int]) -> np.ndarray:
    """Dans les fonds unis de l'ajout (ciel, mur, dégradé), retire les écarts lents de luminosité et de teinte par
    rapport au bord de l'original (bandes plus claires, « effet fantôme ») : le fond continue celui de l'original.
    Les dessins de Flux (objets, textures) et le grain fin ne sont pas touchés.
    R : (H, W, 3) float32 ; original : (x0, y0, w, h) dans R."""
    H, W = R.shape[:2]
    mh, mb, mg, md = marges
    x0, y0, w, h = original
    k = 4                                                     # calcul en basse résolution
    P = _petit(R, k)
    Hp, Wp = P.shape[:2]
    corr = np.zeros_like(P)
    cote = max(Hp, Wp)
    s1 = max(1.0, cote * BANDES_MIN)
    for axe, avant, apres in ((1, mg, md), (0, mh, mb)):     # côtés gauche/droite : bandes verticales, etc.
        if avant <= 0 and apres <= 0:
            continue
        # bandes : variation le long de l'axe, entre deux échelles (on garde le grain et la pente générale) ;
        # moyennée sur l'autre axe pour ne garder que ce qui est vraiment « en bande »
        autre = 1 - axe
        # fond uni : peu de détail LE LONG des bandes (une bande ou une marche au raccord n'en crée pas ; un objet
        # dessiné par Flux, si) : là, on corrige ; ailleurs, on ne touche à rien
        detail = np.abs(P - _flou_axe(P, 2.0, autre)).mean(axis=2)
        uni = np.clip(1.5 - _flou(detail[:, :, None], 3.0)[:, :, 0] * k / DETAIL_FOND, 0, 1)
        long = _flou_axe(_flou_axe(P, cote * 0.06, autre), s1, axe)
        # niveau du bord de l'original, ligne par ligne (gauche / droite) ou colonne par colonne (haut / bas) :
        # dans un fond uni, l'ajout le prolonge (Flux le rendait plus clair, en bandes : effet fantôme)
        ecart = np.zeros_like(P)
        dans = np.zeros((Hp, Wp), np.float32)                 # seulement dans l'ajout de ces côtés
        e = max(1, round(s1)) + 4                              # niveau pris plus loin que la bande
        if axe == 1:
            if mg > 0:
                c = min(Wp - 1, x0 // k + e)
                ecart[:, :x0 // k + 3] = long[:, :x0 // k + 3] - long[:, c:c + 1]
                dans[:, :x0 // k + 3] = 1
            if md > 0:
                c = max(0, (x0 + w) // k - e - 1)
                ecart[:, (x0 + w) // k - 3:] = long[:, (x0 + w) // k - 3:] - long[:, c:c + 1]
                dans[:, (x0 + w) // k - 3:] = 1
        else:
            if mh > 0:
                c = min(Hp - 1, y0 // k + e)
                ecart[:y0 // k + 3] = long[:y0 // k + 3] - long[c:c + 1]
                dans[:y0 // k + 3] = 1
            if mb > 0:
                c = max(0, (y0 + h) // k - e - 1)
                ecart[(y0 + h) // k - 3:] = long[(y0 + h) // k - 3:] - long[c:c + 1]
                dans[(y0 + h) // k - 3:] = 1
        # un peu dans la bande de raccord (Flux y est encore mélangé à l'original), adouci : pas de marche
        dans = _flou(dans[:, :, None], 1.5)[:, :, 0]
        # seulement les petits écarts (effet fantôme : quelques niveaux) ; un grand écart est voulu par Flux (autre
        # fond, autre couleur peinte) : gardé
        petit_ecart = np.clip((2 * BANDES_ECART - np.abs(ecart).max(axis=2)) / BANDES_ECART, 0, 1)
        corr += ecart * (dans * uni * petit_ecart)[:, :, None]
    return R - _grand(corr, W, H)


def _poids_ajout(H: int, W: int, original: tuple[int, int, int, int], marges, fondu: float) -> np.ndarray:
    """1 dans l'ajout, 0 dans l'original (côtés agrandis seulement), avec un fondu de `fondu` px vers l'ajout."""
    x0, y0, w, h = original
    mh, mb, mg, md = marges
    ys = np.arange(H, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    f = max(1.0, fondu)
    d = np.zeros((H, W), np.float32)                     # distance à l'original, vers l'extérieur
    if mh > 0: d = np.maximum(d, (y0 - ys) / f)
    if mb > 0: d = np.maximum(d, (ys - (y0 + h - 1)) / f)
    if mg > 0: d = np.maximum(d, (x0 - xs) / f)
    if md > 0: d = np.maximum(d, (xs - (x0 + w - 1)) / f)
    t = np.clip(d, 0, 1)
    return t * t * (3 - 2 * t)


TRAME = 16                     # Flux dessine par carrés de 16 px : il en reste une trame de fines lignes


def detramer(rgb: np.ndarray) -> np.ndarray:
    """rgb : image sortie de Flux, à sa taille de travail. Retire la trame de fines lignes répétées tous les 16 px
    (visible dans les fonds et l'herbe lointaine). On cherche, autour de chaque point, ce qui se répète exactement
    tous les 16 px sur plusieurs carrés : un vrai dessin ne s'y répète pas."""
    A = rgb.astype(np.float32)
    H, W = A.shape[:2]
    g = _lumi(A)
    hp = np.clip(g - _flou(g[:, :, None], 5.0)[:, :, 0], -10, 10)
    total = np.zeros_like(g)
    for axe in (0, 1):                                       # lignes verticales (moyenne le long de y), puis horizontales
        m = hp if axe == 0 else hp.T                         # (le long, en travers)
        h, w = m.shape
        # moyenne le long de la ligne, puis sur les carrés voisins (décalages de 16 px)
        l = _flou_axe(m[:, :, None], 40.0, 0)[:, :, 0]
        n = -(-w // TRAME)
        plein = np.pad(l, ((0, 0), (0, n * TRAME - w)), mode="edge").reshape(h, n, TRAME)
        # moyenne glissante sur ±3 carrés
        rep = np.stack([plein[:, np.clip(np.arange(n) + d, 0, n - 1)] for d in range(-3, 4)])
        motif = np.median(rep, axis=0)                       # médiane : un objet isolé ne compte pas
        motif = motif - motif.mean(axis=2, keepdims=True)
        motif = motif.reshape(h, n * TRAME)[:, :w]
        motif = np.clip(motif, -4, 4)
        total += motif if axe == 0 else motif.T
    return np.clip(A - total[:, :, None] + 0.5, 0, 255).astype(np.uint8)


def _garder_matiere(A: np.ndarray, N: np.ndarray) -> np.ndarray:
    """Où RealESRGAN (N) est permis (1) : il efface l'herbe lointaine, le sable, le grain (il les prend pour du
    bruit) ; là, on garde l'agrandissement simple (A). (H, W) 0..1."""
    H, W = A.shape[:2]
    a, n = _matiere(_bandes_detail(A)[1]), _matiere(_bandes_detail(N)[1])
    ok = np.clip((n / np.maximum(a, 0.05) - 0.8) / 0.15, 0, 1)
    ok = np.where(a < 0.15, 1.0, ok)                         # fond vraiment lisse : rien à perdre
    return _grand(_flou(ok[:, :, None].astype(np.float32), 3.0), W, H)[:, :, 0]


def _matiere(fin: np.ndarray, k: int = 4) -> np.ndarray:
    """fin : détail fin (H, W). Force moyenne autour de chaque point, en basse résolution (racine du carré moyen)."""
    m = _flou(_petit((fin * fin)[:, :, None].astype(np.float32), k), 3.0)
    return np.sqrt(np.maximum(m[:, :, 0], 0))


def _bandes_detail(R: np.ndarray) -> list[np.ndarray]:
    """Détail de luminosité en trois finesses : moins de 1,5 px, 1,5 à 4 px, 4 à 10 px."""
    g = _lumi(R)
    a, b, c = (_flou(g[:, :, None], t)[:, :, 0] for t in (1.5, 4.0, 10.0))
    return [g - a, a - b, b - c]


def renforcer_matiere(R: np.ndarray, marges, original: tuple[int, int, int, int], O: np.ndarray,
                      fondu: float) -> np.ndarray:
    """Flux dessine souvent l'herbe, le sable, un tissu… plus plats que la photo : la matière de l'ajout rejoint celle
    de la photo à la même hauteur (gauche / droite) ou dans la même colonne (haut / bas). Jamais affaiblie ; ni les
    fonds unis (rien à renforcer), ni un endroit d'une autre couleur que le bord de la photo."""
    H, W = R.shape[:2]
    x0, y0, w, h = original
    k = 4
    total = np.zeros((H, W), np.float32)
    P = _petit(R, k)
    doux = _flou(P, 4.0)
    ajout = _bandes_detail(R)
    photo = _bandes_detail(O)
    forces = [_matiere(d, k) for d in ajout]
    textures = np.clip((forces[1] - 0.7 * MATIERE_MIN) / (0.6 * MATIERE_MIN), 0, 1)
    coul = _flou(_petit(O, k), 4.0)
    reference = [_matiere(d, k) for d in photo]
    hp, wp = reference[0].shape
    Hp, Wp = forces[0].shape
    poids_total = np.zeros((H, W), np.float32)
    for cote, m in zip(("haut", "bas", "gauche", "droite"), marges):
        if m <= 0:
            continue
        vertical = cote in ("haut", "bas")
        n = max(4, (hp if vertical else wp) // 8)            # bande de la photo, près de ce bord
        tranche = {"haut": np.s_[:n, :], "bas": np.s_[-n:, :], "gauche": np.s_[:, :n], "droite": np.s_[:, -n:]}[cote]
        axe = 0 if vertical else 1
        debut, nb, taille = ((x0, wp, Wp) if vertical else (y0, hp, Hp))
        pos = np.clip(np.arange(taille) - debut / k, 0, nb - 1).round().astype(int)
        etale = lambda v: (v[pos][None, :] if vertical else v[pos][:, None])
        # médiane : un objet de la photo (contour fort) ne compte pas dans la matière du fond
        med = lambda a: _lisser(np.median(a[tranche], axis=axe).reshape(nb, -1).astype(np.float32), 4.0)
        couleur = med(coul)
        ecart = np.abs(doux - etale(couleur)).max(axis=2)
        meme = np.clip((1.5 * MATIERE_COULEUR - ecart) / (0.5 * MATIERE_COULEUR), 0, 1)
        marges_cote = tuple(v if c == cote else 0 for c, v in zip(("haut", "bas", "gauche", "droite"), marges))
        poids = _poids_ajout(H, W, original, marges_cote, fondu)
        for d, f, ref in zip(ajout, forces, reference):
            gain = np.clip(etale(med(ref)[:, 0]) / np.maximum(f, 0.2), 1.0, MATIERE_GAIN)
            gain = _flou(((gain - 1) * textures * meme)[:, :, None].astype(np.float32), 6.0)
            total += d * _grand(gain, W, H)[:, :, 0] * poids
        poids_total += poids
    total /= np.maximum(poids_total, 1.0)                    # coins : moyenne des deux côtés
    # même teinte : le détail ajouté a la couleur de l'endroit (en gris, l'herbe perdait sa couleur)
    teinte = np.minimum(doux / np.maximum(_lumi(doux), 8.0)[:, :, None], 3.0)
    return R + total[:, :, None] * _grand(teinte, W, H)


def lisser_tourbillons(R: np.ndarray, marges, original: tuple[int, int, int, int], fondu: float) -> np.ndarray:
    """Dans les fonds unis de l'ajout, Flux laisse de légers tourbillons (comme des courbes de niveau, 1 à 3
    niveaux) : ils sont retirés. Le grain fin est gardé, et tout ce qui a du contraste (étoiles, objets, nuages
    marqués) aussi, ainsi que toute matière (herbe, tissu, crépi : de l'herbe sombre devenait un aplat, 29/11/2026).
    R : (H, W, 3) float32 ; original : (x0, y0, w, h) dans R."""
    H, W = R.shape[:2]
    mh, mb, mg, md = marges
    k = 4
    P = _petit(R, k)
    cote = max(P.shape[:2])
    fin = _flou(R, 1.5)                                  # tout sauf le grain fin
    matiere = _matiere(_lumi(fin - _flou(R, 4.0)), k)
    lisse = np.clip((MATIERE_MIN - matiere) / (MATIERE_MIN / 2), 0, 1)
    lisse = _grand(_flou(lisse[:, :, None].astype(np.float32), 2.0), W, H)[:, :, 0]
    for axe, m_axe in ((1, (0, 0, mg, md)), (0, (mh, mb, 0, 0))):
        if not any(m_axe):
            continue
        # le fond : très lissé en s'éloignant de la photo (les tourbillons), peu le long du bord (un dégradé de
        # haut en bas, à gauche et à droite, est gardé)
        lent = _grand(_flou_axe(_flou_axe(P, cote * TOURBILLONS_LONG, axe), cote * TOURBILLONS_ECHELLE, 1 - axe),
                      W, H)
        milieu = fin - lent                              # tourbillons (faibles) et dessins (marqués)
        force = _grand(_flou(_petit(np.abs(milieu).max(axis=2)[:, :, None], k), 2.0), W, H)[:, :, 0]
        garder = np.clip((force - TOURBILLONS_MAX) / TOURBILLONS_MAX, 0, 1)
        poids = _poids_ajout(H, W, original, m_axe, fondu) * (1 - garder) * lisse
        R = R - milieu * poids[:, :, None]
        fin = fin - milieu * poids[:, :, None]
    return R


def _uni(O: np.ndarray, marges) -> bool:
    """Les bords de la photo à prolonger sont-ils unis (fond lisse ou dégradé, sans objet qui touche le bord) ?"""
    mh, mb, mg, md = marges
    k = 4
    P = _petit(O, k)
    hp, wp = P.shape[:2]
    lisse = _flou(P, max(2.0, max(hp, wp) * 0.01))
    ecart = np.abs(P - lisse).max(axis=2)
    bandes = []
    by, bx = max(2, round(hp * 0.04)), max(2, round(wp * 0.04))
    if mh > 0: bandes.append(ecart[:by])
    if mb > 0: bandes.append(ecart[-by:])
    if mg > 0: bandes.append(ecart[:, :bx])
    if md > 0: bandes.append(ecart[:, -bx:])
    return bool(bandes) and all((b < UNI_ECART).mean() >= UNI_PART for b in bandes)


SOMBRE_BORD = 45              # luminosité moyenne (0-255) sous laquelle un bord est « sombre »


def bords_sombres(orig: np.ndarray, marges) -> bool:
    """Les bords à prolonger sont-ils sombres (pochette de nuit, fond noir granuleux) ? Flux y invente volontiers des
    objets (épis de maïs, personnage, 21/12/2026) : le bord prolongé sans IA est alors proposé même s'il n'est pas
    uni (de l'eau, un reflet qui touche le bord)."""
    mh, mb, mg, md = marges
    h, w = orig.shape[:2]
    e = max(4, min(h, w) // 20)
    lum = _lumi(orig[..., :3].astype(np.float32))
    bandes = [b for m, b in ((mh, lum[:e]), (mb, lum[-e:]), (mg, lum[:, :e]), (md, lum[:, -e:])) if m > 0]
    return bool(bandes) and all(float(b.mean()) < SOMBRE_BORD for b in bandes)


PRESQUE_ECART = 10.0           # bords_presque_unis() : écart toléré au fond lissé (papier, scan inégal)
PRESQUE_PART = 0.85


def bords_presque_unis(orig: np.ndarray, marges) -> bool:
    """Bords presque unis (papier crème d'une pochette scannée, avec son relief et ses irrégularités) : le Fond
    prolongé reste la proposition la plus sûre ; l'IA y mettait un papier beige ou brun, des motifs en relief et des
    cadres (Curiosity Killed The Cat, 22/12/2026)."""
    mh, mb, mg, md = marges
    O = orig[..., :3].astype(np.float32)
    P = _petit(O, 4)
    hp, wp = P.shape[:2]
    ecart = np.abs(P - _flou(P, max(2.0, max(hp, wp) * 0.01))).max(axis=2)
    by, bx = max(2, round(hp * 0.04)), max(2, round(wp * 0.04))
    bandes = [b for m, b in ((mh, ecart[:by]), (mb, ecart[-by:]), (mg, ecart[:, :bx]), (md, ecart[:, -bx:])) if m > 0]
    return bool(bandes) and all((b < PRESQUE_ECART).mean() >= PRESQUE_PART for b in bandes)


def _bord_scan(O: np.ndarray, vrai: np.ndarray, marges) -> tuple[np.ndarray, np.ndarray]:
    """Bord de la photo assombri ou éclairci (scan, vignettage) : son ton est ramené à celui pris quelques pixels à
    l'intérieur, en fondu sur 40 à 60 px ; le Fond prolongé part alors du vrai ton du fond (22/12/2026)."""
    h, w = O.shape[:2]
    O, V = O.copy(), vrai.astype(np.float32)
    mh, mb, mg, md = marges
    for cote, actif in (("g", mg), ("d", md), ("h", mh), ("b", mb)):
        if actif <= 0:
            continue
        T = O if cote in "gd" else O.transpose(1, 0, 2)
        U = V if cote in "gd" else V.transpose(1, 0, 2)
        if cote in "db":
            T, U = T[:, ::-1], U[:, ::-1]
        L = T.shape[1]
        F = int(min(56, max(24, L // 6)))
        if L < 3 * F:
            continue
        interieur = _lisser(T[:, 16:24].mean(axis=1), 8.0)
        colonnes = np.stack([_lisser(T[:, x], 8.0) for x in range(F)], axis=1)     # ton de chaque colonne du bord
        # un dégradé naturel (vignettage, lumière d'un mur) continue plus loin dans la photo : ce n'est pas un défaut du
        # scan. Seul compte ce qui s'écarte du ton attendu d'après la suite (26/12/2026 : le bord de la photo était changé)
        q = min(L // 3, 2 * F)
        if q >= 36:
            xs = np.arange(20, q, dtype=np.float32) - (19 + q) / 2
            par_ligne = (_flou(T[:, 20:q], 2.0) * xs[None, :, None]).sum(axis=1) / float((xs ** 2).sum())
            pente = np.median(par_ligne, axis=0)              # une seule pour le côté : un objet ne la fausse pas
            attendu = interieur[:, None, :] + pente[None, None, :] * (np.arange(F, dtype=np.float32) - 19.5)[None, :, None]
        else:
            attendu = interieur[:, None, :]
        ecart = attendu - colonnes
        moyen = float(np.abs(ecart[:, :3]).mean())
        if moyen < 2.0 or moyen > 40.0:                      # rien à corriger, ou un objet au bord
            continue
        milieu = np.median(ecart, axis=0, keepdims=True)     # titre ou objet tout près du bord : pas le ton du fond,
        ecarte = np.abs(ecart - milieu).max(axis=2, keepdims=True)    # il faisait une lueur dans l'ajout
        ecart = milieu + (ecart - milieu) * np.clip(2.0 - ecarte / 10.0, 0, 1)
        fondu = np.clip(1.0 - (np.arange(F, dtype=np.float32) - 16) / (F - 16), 0, 1)[None, :, None]
        T[:, :F] += ecart * fondu                            # (T, U sont des vues : O et V sont corrigés)
        U[:, :F] += ecart * fondu
    return O, np.clip(V + 0.5, 0, 255).astype(np.uint8) if vrai.dtype == np.uint8 else V


OBJET_BORD_VARIATION = 14.0  # (0..255) variation en s'enfonçant depuis le bord au-delà de laquelle c'est un objet
TOUCHE_ECART, TOUCHE_PART = 8.0, 0.10     # profil du bord lui-même : écart au ton voisin, part du côté
OBJET_BORD_PART = 0.08       # part d'un côté occupée par un objet à partir de laquelle on ne prolonge pas sans IA


def _objet_au_bord(O: np.ndarray, marges) -> bool:
    """Un objet (bras, photo collée) touche-t-il un côté à prolonger ? Le prolongement continue chaque ligne (colonne)
    du bord : il ne va bien que si l'image, près du bord, change peu dans ce sens (horizon, eau, papier). Ekoh,
    22/12/2026 : le bras coupé par le bas était étiré en traînée dans le Fond prolongé forcé."""
    mh, mb, mg, md = marges
    lum = _lumi(O)
    h, w = lum.shape
    lum = _flou(lum[:, :, None].astype(np.float32), 3.0)[:, :, 0]
    B = int(max(8, min(80, min(h, w) // 8)))
    for actif, bande, axe in ((mh > 0, lum[:B], 0), (mb > 0, lum[::-1][:B], 0), (mg > 0, lum[:, :B], 1),
                              (md > 0, lum[:, ::-1][:, :B], 1)):
        if not actif:
            continue
        variation = bande.std(axis=axe)              # pour chaque ligne du bord : ce qui change en s'enfonçant
        if float((variation > OBJET_BORD_VARIATION).mean()) <= OBJET_BORD_PART:
            continue
        # il est près du bord ; le touche-t-il ? Sinon (disque, cadre, titre posés sur un fond) le fond se prolonge
        # très bien : 13 pochettes sur 37 étaient refusées pour rien (23/12/2026)
        bord = bande.swapaxes(0, 1) if axe == 0 else bande
        n = max(4, min(h, w) // 90)
        profil = bord[:, :n].mean(axis=1)
        L = len(profil)
        voisin = _lisser(profil[:, None], L * 0.08)[:, 0]
        if float((np.abs(profil - voisin) > TOUCHE_ECART).mean()) >= TOUCHE_PART:
            return True
    return False


PENTE_MAX = 0.45             # changement de ton (logarithme) au plus, au bout de l'ajout
PENTE_LIGNES = 0.40          # part des lignes du bord, au moins, où le fond est propre


def _pente(T: np.ndarray) -> np.ndarray:
    """T : (lignes du bord, distance depuis le bord vers l'intérieur, 3). Pente du dégradé, une seule pour tout le côté
    et par couleur, en logarithme par pixel, comptée vers l'extérieur. Calculée ligne par ligne, elle ferait des
    bandes et des taches ; les lignes où un sujet (cheveux, drapé) est près du bord sont laissées de côté."""
    L, n = T.shape[:2]
    if n < 12 or L < 8:
        return np.zeros(3, np.float32)
    x = np.arange(n, dtype=np.float32)
    x -= x.mean()
    lg = np.log(T + 8.0)
    pentes = (lg * x[None, :, None]).sum(axis=1) / float((x ** 2).sum())
    reste = (lg - lg.mean(axis=1, keepdims=True) - pentes[:, None, :] * x[None, :, None]).std(axis=1).max(axis=1)
    propre = reste < max(0.03, float(np.percentile(reste, 25)) * 1.6)
    if propre.mean() < PENTE_LIGNES or float(np.median(reste)) > 0.12:
        return np.zeros(3, np.float32)
    p = pentes[propre]
    m = np.median(p, axis=0)
    # les lignes ne sont pas d'accord entre elles (relief, nuages) : ce n'est pas un dégradé
    dispersion = 1.4826 * np.median(np.abs(p - m), axis=0)
    sure = np.clip(2.0 - 1.5 * dispersion / np.maximum(np.abs(m), 1e-7), 0, 1)
    return (-m * sure).astype(np.float32)


def _degrade(O: np.ndarray, base: np.ndarray, marges) -> np.ndarray:
    """Le dégradé de la photo (vignettage, lumière d'un mur) continue dans l'ajout, puis s'amortit ; sans cela il
    s'arrêtait net au bord et le raccord se devinait (Helena, Le jeu, Loïc Nottet, 26/12/2026)."""
    mh, mb, mg, md = marges
    h, w = O.shape[:2]
    H, W = base.shape[:2]
    P = _flou(O, 2.0)
    G = np.zeros((H, W, 3), np.float32)
    for actif, T, cote in ((mg, P, "g"), (md, P[:, ::-1], "d"), (mh, P.swapaxes(0, 1), "h"), (mb, P[::-1].swapaxes(0, 1), "b")):
        if actif <= 0:
            continue
        s = _pente(T[:, 2:2 + max(16, T.shape[1] // 8)])
        longueur = max(24.0, 0.30 * T.shape[1])                 # distance où la pente s'est amortie
        s = np.clip(s * longueur, -PENTE_MAX, PENTE_MAX)
        d = np.arange(1, actif + 1, dtype=np.float32)
        g = (1 - np.exp(-d / longueur))[:, None] * s[None, :]
        if cote == "g": G[:, :mg] += g[::-1][None]
        elif cote == "d": G[:, W - md:] += g[None]
        elif cote == "h": G[:mh] += g[::-1][:, None]
        else: G[H - mb:] += g[:, None]
    return np.clip((base + 8.0) * np.exp(np.clip(G, -PENTE_MAX, PENTE_MAX)) - 8.0, 0, 255)


def fond_prolonge(orig: np.ndarray, geo: Geometrie, graine: int = 0, forcer: bool = False) -> np.ndarray | None:
    """Proposition « Fond prolongé », sans IA : le fond uni ou en dégradé de la photo est continué au-delà des
    bords (ligne par ligne, colonne par colonne), avec le même grain que la photo. Ni tourbillon ni raccord
    visible. None si les bords à prolonger ne sont pas unis (un objet y touche le bord : il serait étiré)."""
    vrai = orig
    O = _sans_texte(orig, geo.garder).astype(np.float32)   # un titre près du bord n'empêche plus le Fond prolongé
    if not forcer and not _uni(O, geo.marges):
        return None
    if forcer and _objet_au_bord(O, geo.marges):
        return None                                       # un objet net touche le bord : il serait étiré en traînée
    try:
        O, vrai = _bord_scan(O, vrai, geo.marges)
    except Exception:                                      # ne doit jamais empêcher la proposition
        pass
    W, H = geo.taille
    mh, mb, mg, md = geo.marges
    h, w = O.shape[:2]
    k = 4
    P = _petit(O, k)
    s = max(2.0, max(P.shape[:2]) * 0.01)
    lisse = _grand(_flou(P, s), w, h)                     # le fond de la photo, sans grain ni petit détail
    # le bord lui-même : la couleur de la photo ligne par ligne (colonne par colonne), juste lissée du grain ;
    # plus fidèle que le flou en 2D, qui décale un dégradé près des coins
    n = max(4, min(h, w) // 100)
    sp = 12.0 if forcer else 3.0       # bord pas uni (relief du papier, eau) : profil plus lissé, sinon des traînées
    if mg > 0: lisse[:, 0] = _lisser(O[:, :n].mean(axis=1), sp)
    if md > 0: lisse[:, -1] = _lisser(O[:, -n:].mean(axis=1), sp)
    if mh > 0: lisse[0, :] = _lisser(O[:n].mean(axis=0), sp)
    if mb > 0: lisse[-1, :] = _lisser(O[-n:].mean(axis=0), sp)
    base = np.pad(lisse, ((mh, mb), (mg, md), (0, 0)), mode="edge")
    # coins et lignes prolongées adoucis en s'éloignant de la photo
    doux = _grand(_flou(_petit(base, k), s * 0.75), W, H)
    t = _poids_ajout(H, W, (mg, mh, w, h), geo.marges, s * k * 3)[:, :, None]
    base = (1 - t) * base + t * doux
    base = _degrade(O, base, geo.marges)
    # grain : même force que celui de la photo (mesuré près des bords), un peu plus marqué en luminosité
    grain = O - _flou(O, 1.2)
    lum = grain.mean(axis=2)
    bord = np.zeros((h, w), bool)
    e = max(4, min(h, w) // 20)
    if mh > 0: bord[:e] = True
    if mb > 0: bord[-e:] = True
    if mg > 0: bord[:, :e] = True
    if md > 0: bord[:, -e:] = True
    sl = float(lum[bord].std()) if bord.any() else 1.0
    sc = (grain - lum[:, :, None])[bord].std(axis=0) if bord.any() else np.zeros(3)
    r = np.random.default_rng(graine)
    def bruit():                                           # grain un peu doux, écart type 1
        b = _flou(r.standard_normal((H, W, 1)).astype(np.float32), 0.7)[:, :, 0]
        return b / max(1e-3, float(b.std()))
    n = bruit() * sl
    G = np.dstack([n + bruit() * float(sc[c]) for c in range(3)])
    if forcer:
        # bord pas uni : le détail du bord de la photo (relief du papier, grain, rides de l'eau) recopié en miroir ;
        # le grain fabriqué ne rendait pas le relief (22/12/2026)
        detail = O - _flou(O, 10.0)
        B = int(max(8, min(120, min(h, w) // 6)))           # seulement la bande du bord, jamais le milieu
        bande = np.zeros((h, w), bool)
        if mh > 0: bande[:B] = True
        if mb > 0: bande[-B:] = True
        if mg > 0: bande[:, :B] = True
        if md > 0: bande[:, -B:] = True
        # seuil d'objet mesuré sur la bande du bord, de façon robuste (sur toute la photo, une main claire le
        # relevait et le bracelet sombre était recopié en miroir dans l'ajout, Ekoh, 22/12/2026)
        px = detail[bande] if bande.any() else detail.reshape(-1, 3)
        lim = 3 * 1.4826 * np.median(np.abs(px - np.median(px, axis=0)), axis=0) + 2
        # sur le détail un peu adouci : un gros grain isolé (peinture en bombe) n'est pas un objet ; il était retiré
        # et laissait des bandes lisses à côté du grain (Neoni « Giants », 23/12/2026)
        objet = (np.abs(_flou(detail, 1.5)) > lim).any(axis=2)
        objet = _flou(objet[:, :, None].astype(np.float32), 3.0)[:, :, 0] > 0.05      # un peu élargi
        detail = np.where(objet[:, :, None], 0.0, detail)  # un objet : rien
        G = np.zeros((H, W, 3), np.float32)
        base = etaler(base, geo.marges)

        # bandes vues comme un ajout à droite : colonne 0 = contre la photo
        def ajout(bande_: np.ndarray, vu: np.ndarray, n: int) -> np.ndarray:
            # un cadre, un disque près du bord : la bande s'arrête avant lui (sinon des rayures, 23/12/2026)
            libres = np.cumsum(~vu, axis=1).mean(axis=0) / np.arange(1, vu.shape[1] + 1)
            c = max(12, int(np.count_nonzero(np.logical_and.accumulate(libres < 0.04))))
            return grain_sans_motif(bande_[:, :c], vu[:, :c], n, np.random.default_rng(graine + 7))
        ok = ~objet
        if mg > 0: G[mh:mh + h, :mg] = ajout(detail[:, :B], ok[:, :B], mg)[:, ::-1]
        if md > 0: G[mh:mh + h, mg + w:] = ajout(detail[:, ::-1][:, :B], ok[:, ::-1][:, :B], md)
        if mh > 0: G[:mh, mg:mg + w] = ajout(detail[:B].swapaxes(0, 1), ok[:B].T, mh).swapaxes(0, 1)[::-1]
        if mb > 0: G[mh + h:, mg:mg + w] = ajout(detail[::-1][:B].swapaxes(0, 1), ok[::-1][:B].T, mb).swapaxes(0, 1)
    R = base + (G if forcer else G * t)                    # pas de grain ajouté sur la photo elle-même ; le détail
    #                                                        en miroir continue celui de la photo : sans fondu
    R[mh:mh + h, mg:mg + w] = vrai
    return np.clip(R + 0.5, 0, 255).astype(np.uint8)


def etaler(base: np.ndarray, marges) -> np.ndarray:
    """Fond continué ligne par ligne : une ligne plus claire (une mèche au bord) faisait une traînée jusqu'au bout.
    Plus on s'éloigne de la photo, plus le ton est fondu avec celui des lignes voisines (rien au raccord)."""
    H, W = base.shape[:2]
    mh, mb, mg, md = marges
    R = base.astype(np.float32).copy()

    def cote(T: np.ndarray) -> None:                 # T : (longueur du côté, distance à la photo, 3), modifié
        L, n = T.shape[:2]
        sigmas = [0.0, L * 0.015, L * 0.04, L * 0.08]
        S = T.copy()                                 # liseré de scan (blanc, noir) au bout du côté : pas étalé en lueur
        e = max(2, round(L * 0.04))
        for bout, ref in ((S[:e], S[e].copy()), (S[-e:], S[-e - 1].copy())):
            autre = np.abs(bout - ref).max(axis=2) > 25
            bout[autre] = np.broadcast_to(ref, bout.shape)[autre]
        flous = [T.copy()] + [_flou_axe(S, s, 0) for s in sigmas[1:]]
        q = np.clip(np.arange(n) / max(1.0, L * 0.3), 0, 1) * (len(sigmas) - 1)
        for k in range(len(sigmas) - 1):
            ici = (q >= k) & (q <= k + 1)
            f = (q[ici] - k)[None, :, None].astype(np.float32)
            T[:, ici] = flous[k][:, ici] * (1 - f) + flous[k + 1][:, ici] * f
    if mg > 0: cote(R[:, :mg][:, ::-1])
    if md > 0: cote(R[:, W - md:])
    if mh > 0: cote(R[:mh].swapaxes(0, 1)[:, ::-1])
    if mb > 0: cote(R[H - mb:].swapaxes(0, 1))
    return R


def grain_sans_motif(detail: np.ndarray, vu: np.ndarray, n: int, r) -> np.ndarray:
    """Relief et grain d'un ajout de n colonnes à partir de la bande du bord de la photo (h, B, 3 ; colonne 0 = contre
    l'ajout ; vu : faux sur un objet). Tout près de la photo, la bande en miroir (elle continue la photo) ; plus loin,
    des morceaux pris au hasard à la même hauteur et fondus entre eux : le miroir seul se répétait et dessinait un
    motif (assistant de Photo, 23/12/2026)."""
    h, B = detail.shape[:2]
    ph, pl = min(h, 120), min(B, 90)
    fh = np.hanning(ph + 2)[1:-1].astype(np.float32)
    fl = np.hanning(pl + 2)[1:-1].astype(np.float32)
    fen = np.outer(fh, fl)[:, :, None]
    v = vu.astype(np.float32)[:, :, None]
    A = np.zeros((h + 2 * ph, n + 2 * pl, 3), np.float32)
    P = np.zeros((h + 2 * ph, n + 2 * pl, 1), np.float32)
    for y in range(0, h + ph, max(1, ph // 3)):
        for x in range(0, n + pl, max(1, pl // 3)):
            sy = int(np.clip(y - ph + r.integers(-25, 26), 0, h - ph))
            sx = int(r.integers(0, B - pl + 1))
            d, o = detail[sy:sy + ph, sx:sx + pl], v[sy:sy + ph, sx:sx + pl]
            if r.random() < 0.5:
                d, o = d[:, ::-1], o[:, ::-1]
            f = fen * o
            A[y:y + ph, x:x + pl] += d * f
            P[y:y + ph, x:x + pl] += f * f
    tire = (A / np.sqrt(np.maximum(P, 1e-3)))[ph:ph + h, pl:pl + n]        # même force que le grain de la photo
    q = np.arange(n) % (2 * B)
    pres = detail[:, np.where(q < B, q, 2 * B - 1 - q)]
    a = (np.clip(np.arange(n) / max(1.0, B * 0.6), 0, 1) * np.pi / 2).astype(np.float32)[None, :, None]
    return pres * np.cos(a) + tire * np.sin(a)


NET_MINI = 1.15                # ajout calculé au moins 15 % plus petit que la photo : il est agrandi par RealESRGAN


def a_rendre_net(geo: Geometrie) -> float:
    """Facteur d'agrandissement à demander à RealESRGAN pour l'ajout (0 : inutile, l'ajout est déjà à la vraie
    taille). Agrandi par simple étirement, l'ajout était bien plus flou que la photo."""
    k = max(geo.taille[0] / geo.travail[0], geo.taille[1] / geo.travail[1])
    return min(4.0, k) if k >= NET_MINI else 0.0


def doser_net(orig: np.ndarray, doux: np.ndarray, net: np.ndarray, geo: Geometrie) -> float:
    """Part de `net` (0..1) pour que l'ajout ait la netteté de la photo, ni plus ni moins. Mesurée là où Flux a gardé
    la photo : le même dessin y existe dans les trois images."""
    mh, _mb, mg, _md = geo.marges
    h, w = orig.shape[:2]

    def fin(a):
        g = a.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
        d = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
        return float(np.sqrt((d * d).mean()))
    a = doux[mh:mh + h, mg:mg + w]
    b = net[mh:mh + h, mg:mg + w]
    voulu = fin(orig)
    if fin(b) <= voulu:
        return 1.0
    bas, haut = 0.0, 1.0
    for _ in range(7):
        t = (bas + haut) / 2
        if fin((1 - t) * a + t * b) < voulu:
            bas = t
        else:
            haut = t
    return (bas + haut) / 2


def finaliser(orig: np.ndarray, flux: np.ndarray, geo: Geometrie, net: np.ndarray | None = None) -> np.ndarray:
    """orig : original sans liseré (h, w, 3) ; flux : résultat de Flux à la taille de travail ; net : ce résultat
    agrandi par RealESRGAN. -> (H, W, 3) uint8."""
    W, H = geo.taille
    R = np.asarray(Image.fromarray(flux).resize((W, H), Image.LANCZOS)).astype(np.float32)
    if net is not None:
        N = np.asarray(Image.fromarray(net).resize((W, H), Image.LANCZOS)).astype(np.float32)
        t = doser_net(orig, R, N, geo) * _garder_matiere(R, N)[:, :, None]
        R = (1 - t) * R + t * N
    return _assembler(orig, R, geo)


def reaccorder(orig: np.ndarray, image: np.ndarray, geo: Geometrie) -> np.ndarray:
    """Après « Pleine définition » (l'ajout redessiné par morceaux à la vraie taille) : Flux a pu de nouveau éclaircir
    l'ajout ou y laisser des bandes près de la photo ; même accord que finaliser, sur l'image (H, W, 3) finale."""
    return _assembler(orig, image[:, :, :3].astype(np.float32), geo, renforcer=False)     # (déjà fait une fois)


def couture(ecart: np.ndarray, lisse: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """ecart : (n, l) différence photo / ajout dans la bande de raccord, ligne 0 = bord de la photo. -> chemin de
    moindre différence (l,), et demi-largeur du fondu autour de lui (l,) : large si tout se ressemble (fond uni),
    étroite dans une matière (un fondu large y fait une traînée floue). lisse : (n, l) 1 là où il n'y a pas de matière
    (gradins flous, ciel) : fondu large même si les deux images diffèrent (étroit, il y faisait une coupure droite)."""
    n, l = ecart.shape
    if n < 8:
        return np.full(l, n / 2, np.float32), np.full(l, max(1.0, n / 2), np.float32)
    e = _flou(ecart[:, :, None].astype(np.float32), max(1.0, n / 24))[:, :, 0]
    moyen = float(np.median(e)) + 0.5
    place = np.abs(np.arange(n) / (n - 1) - 0.5) * 2           # plutôt vers le milieu : place pour le fondu
    cout = e + (moyen * 0.35 * place ** 4)[:, None] + 0.05
    cout[:max(1, n // 8)] += 1e4
    cout[n - max(1, n // 8):] += 1e4
    total, d_ou = cout[:, 0].copy(), np.zeros((n, l), np.int8)
    for x in range(1, l):
        voisins = np.full((5, n), np.inf, np.float32)
        for k in (-2, -1, 0, 1, 2):                            # au plus 2 px de côté par pixel d'avance
            v = total if k == 0 else np.roll(total, k)
            v = v + 0.15 * abs(k) * moyen
            if k > 0:
                v[:k] = np.inf
            elif k < 0:
                v[k:] = np.inf
            voisins[k + 2] = v
        m = voisins.argmin(axis=0)
        d_ou[:, x] = m - 2
        total = cout[:, x] + voisins[m, np.arange(n)]
    c = np.zeros(l, np.int64)
    c[-1] = int(total.argmin())
    for x in range(l - 1, 0, -1):
        c[x - 1] = c[x] - d_ou[c[x], x]
    large = np.minimum(c, n - 1 - c).astype(np.float32)        # le fondu reste dans la bande
    sur = e[c, np.arange(l)]                                   # différence le long du chemin
    part = np.clip(1.2 - _lisser(sur[:, None].astype(np.float32), max(2.0, n / 4))[:, 0] / 5, 0.12, 1)
    if lisse is not None:
        # fondu large dans un fond sans matière, sauf si les deux images y diffèrent franchement (photo sombre
        # coupée par le bord contre le papier blanc de l'ajout : traînée floue, 22/12/2026)
        proche = np.clip((40.0 - _lisser(sur[:, None].astype(np.float32), max(2.0, n / 4))[:, 0]) / 20.0, 0, 1)
        part = np.maximum(part, np.clip(_lisser(lisse.mean(axis=0)[:, None].astype(np.float32), max(2.0, n / 4))[:, 0],
                                        0, 1) * proche)
    doux = np.maximum(1.5, _lisser((large * part)[:, None].astype(np.float32), max(1.0, n / 8))[:, 0])
    return c.astype(np.float32), np.minimum(doux, np.maximum(1.5, large))


def _assembler(orig: np.ndarray, R: np.ndarray, geo: Geometrie, renforcer: bool = True) -> np.ndarray:
    W, H = geo.taille
    mh, mb, mg, md = geo.marges
    h, w = orig.shape[:2]
    O = orig.astype(np.float32)
    y0, x0 = mh, mg
    zone = R[y0:y0 + h, x0:x0 + w]                       # la version de Flux de la bande de raccord
    bx, by = int(geo.bande[0] * 0.8), int(geo.bande[1] * 0.8)
    mx, my = max(2, min(bx, w // 4)), max(2, min(by, h // 4))

    # 1. accorder les couleurs de l'ajout sur l'original : l'écart (original - Flux) mesuré dans la bande de
    #    raccord devient un champ lisse, prolongé vers l'extérieur et qui s'éteint jusqu'au bord (pas de marche)
    R += _champ_correction(O - zone, (mx, my), geo.marges, (W, H))
    R = retirer_bandes(R, geo.marges, (x0, y0, w, h))
    R = lisser_tourbillons(R, geo.marges, (x0, y0, w, h), max(bx, by))
    if renforcer:
        R = renforcer_matiere(R, geo.marges, (x0, y0, w, h), O, max(bx, by))

    # 2. recoudre l'original intact dans la bande de raccord, le long d'un chemin où les deux images se ressemblent
    #    (une ligne droite se voyait dans l'herbe, 29/11/2026)
    ys = np.arange(h, dtype=np.float32)[:, None]
    xs = np.arange(w, dtype=np.float32)[None, :]
    alpha = np.ones((h, w), np.float32)
    Z = R[y0:y0 + h, x0:x0 + w]
    matiere = _grand(_flou(np.maximum(_matiere(_bandes_detail(O)[1]), _matiere(_bandes_detail(Z)[1]))[:, :, None], 3.0),
                     w, h)[:, :, 0]
    lisse = np.clip((MATIERE_MIN - matiere) / (MATIERE_MIN / 2), 0, 1)
    for actif, n, axe, fin in ((mh > 0, by, 0, False), (mb > 0, by, 0, True), (mg > 0, bx, 1, False),
                               (md > 0, bx, 1, True)):
        if not actif:
            continue
        n = max(1, min(n, (h if axe == 0 else w) // 2))
        e = np.abs(np.take(O, range(n), axe) - np.take(Z, range(n), axe)) if not fin else np.abs(
            np.take(O, range(-1, -n - 1, -1), axe) - np.take(Z, range(-1, -n - 1, -1), axe))
        e = e.mean(axis=2)
        lis = np.take(lisse, range(n) if not fin else range(-1, -n - 1, -1), axe)
        chemin, doux = couture(e if axe == 0 else e.T, lis if axe == 0 else lis.T)         # distance au bord de la photo, tout le long du côté
        d = ys if axe == 0 else xs
        if fin:
            d = ((h if axe == 0 else w) - 1) - d
        c, q = (chemin[None, :], doux[None, :]) if axe == 0 else (chemin[:, None], doux[:, None])
        a = np.clip((d - c) / (2 * q) + 0.5, 0, 1)
        bord = np.clip(d / max(1.0, 0.15 * n), 0, 1)           # tout au bord : toujours l'ajout (pas de marche)
        alpha = np.minimum(alpha, np.minimum(a, bord))
    if geo.garder is not None and geo.garder.shape == (h, w):
        # le texte (caché à l'IA) reste l'original jusqu'au bord : la couture ne passe plus dans les lettres
        g = _flou(geo.garder.astype(np.float32)[:, :, None], 1.5)[:, :, 0]
        alpha = np.maximum(alpha, np.clip(g * 2, 0, 1))
    alpha = (alpha * alpha * (3 - 2 * alpha))[:, :, None]   # transition douce
    R[y0:y0 + h, x0:x0 + w] = alpha * O + (1 - alpha) * R[y0:y0 + h, x0:x0 + w]
    return np.clip(R + 0.5, 0, 255).astype(np.uint8)
