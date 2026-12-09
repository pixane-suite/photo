"""Objet dynamique (comme les objets dynamiques de Photoshop) : le calque garde ses pixels d'origine et la liste des
réglages et filtres posés dessus ; chacun reste modifiable (rouvrir ses réglages), peut être caché, supprimé ou
déplacé dans la liste. L'image du calque est recalculée depuis l'origine à chaque changement.

- Calque > Objet dynamique > Convertir en objet dynamique : le calque choisi le devient (rien ne change à l'écran) ;
- ensuite, Image > Réglages et Filtres sur ce calque, sans sélection, s'ajoutent à sa liste au lieu de changer ses
  pixels ;
- déplacé, redimensionné, tourné, retourné : c'est l'origine qui suit (sans perte, avec sa meilleure version), puis
  les filtres sont recalculés ;
- pinceau, gomme, IA, filtre dans une sélection… : le calque devient une image ordinaire (comme un calque de forme),
  Ctrl+Z pour revenir ; Calque > Objet dynamique > Convertir en image aussi.

Comme les calques de forme : le calque n'est un objet dynamique que tant que son image est celle calculée ici (même
objet, `rendu`).
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from PySide6.QtGui import QImage, QTransform


@dataclass(frozen=True, eq=False)
class Dynamique:
    base: QImage                   # pixels d'origine (calque entier, même ce qui dépasse de la feuille)
    x: int = 0                     # place de `base` dans la feuille
    y: int = 0
    etapes: tuple = ()             # ({"genre": "reglage" | "filtre", "type", "params", "visible"}, …) dans l'ordre
    origine: object = None         # meilleure version de `base` (document.Origine), pour réagrandir sans perte
    rendu: QImage | None = None    # image du calque calculée d'après cet objet (même objet que Calque.image)

    def vers_dict(self) -> dict:
        return {"x": self.x, "y": self.y, "etapes": [dict(e) for e in self.etapes]}


def valide(c) -> Dynamique | None:
    d = getattr(c, "dynamique", None)
    return d if d is not None and d.rendu is not None and d.rendu is c.image else None


def nom_etape(e: dict) -> str:
    from .actions_auto import nom_etape as nom
    return nom(e)


def calcul(e: dict):
    """Fonction tableau RGBA -> tableau RGBA de l'étape, et sa façon de passer en 16 bits (voir filtres)."""
    from . import ajustements, filtres
    if e["genre"] == "reglage":
        return (lambda a: ajustements.appliquer_rgba(a, e["type"], e["params"])), "entier"
    fonction = filtres.FONCTIONS[e["type"]]
    return (lambda a: fonction(a, e["params"])), "flottant"


def appliquer_etapes(img: QImage, etapes) -> QImage:
    from . import filtres
    for e in etapes:
        if e.get("visible", True):
            f, seize = calcul(e)
            img = filtres.appliquer_calque(img, f, None, seize)
    return img


def calque(c, d: Dynamique, W: int, H: int):
    """Le calque c devenu (ou resté) objet dynamique d : son image recalculée (origine + étapes visibles)."""
    from .document import avec_image_entiere
    img = appliquer_etapes(d.base, d.etapes)
    n = avec_image_entiere(c, img, d.x, d.y, W, H, texte=None, origine=None, pinceau=None, forme=None,
                           remplissage=None)
    return replace(n, dynamique=replace(d, rendu=n.image))


def convertir(c):
    """Le calque devient un objet dynamique, sans étape : ses pixels ne changent pas."""
    from .document import image_entiere, origine_valide
    img, x, y = image_entiere(c)
    d = Dynamique(img.copy(), x, y, (), origine_valide(c), c.image)
    return replace(c, dynamique=d)


def transforme(c, d: Dynamique, t: QTransform, W: int, H: int):
    """Objet dynamique passé par t (déplacé, redimensionné, tourné…) : l'origine suit, sans perte (avec sa meilleure
    version), puis les étapes sont recalculées."""
    from .document import (Calque, _transforme_entier, attacher_origine, avec_image_entiere, image_entiere,
                           image_vide, origine_ou_actuelle, origine_valide)
    base = avec_image_entiere(Calque("", image_vide(W, H)), d.base, d.x, d.y, W, H)
    # meilleure version de l'origine (sinon l'origine elle-même) : agrandie en Lanczos, sans perte au retour
    base = attacher_origine(base, d.origine if d.origine is not None else origine_ou_actuelle(base))
    base = _transforme_entier(base, t, W, H, True)
    img, x, y = image_entiere(base)
    return calque(c, replace(d, base=img.copy(), x=x, y=y, origine=origine_valide(base)), W, H)
