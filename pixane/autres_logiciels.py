"""Fichiers d'autres logiciels que Pixane Photo n'ouvre pas (.xcf, .ai, .psb…) : dire pourquoi et quoi faire à la place
(chrypox, 26/12/2026). Même liste que le guide, chapitre Astuces, « Fichiers d'autres logiciels »."""
from __future__ import annotations

from pathlib import Path

from .langue import tr


def _liste() -> list[tuple[str, str]]:
    return [
        ("psb",
         tr("Grand document Photoshop (.psb) : enregistrez-le en .psd dans Photoshop, puis ouvrez le .psd.")),
        ("ai eps cdr",
         tr("Dessin vectoriel d'Illustrator ou de CorelDRAW : enregistrez-le en SVG dans ce logiciel, puis ouvrez le SVG.")),
        ("xcf kra afphoto afdesign af clip procreate pspimage sai sai2",
         tr("Fichier de travail d'un autre logiciel de dessin. Enregistrez-le dans ce logiciel en .psd ou en .ora pour garder les calques, ou en PNG pour une seule image.")),
        ("abr gbr gih bundle",
         tr("Pinceaux : ajoutez-les par le bouton « Ajouter des fichiers… » de la bibliothèque de pinceaux (outil Pinceau).")),
        ("pat",
         tr("Motifs : ajoutez-les par le bouton « Ajouter des fichiers… » de la bibliothèque de motifs (par exemple avec le Pot de peinture).")),
        ("aco gpl",
         tr("Nuancier : ouvrez-le par le bouton « … » du panneau Nuancier, Importer un nuancier.")),
        ("atn asl grd csh",
         tr("Actions, styles, dégradés ou formes de Photoshop : ce format n'est pas pris en charge. Pixane Photo a les siens.")),
        ("8bf jsx jsxbin zxp",
         tr("Plugin ou script d'un logiciel d'Adobe : il ne marche que dans ce logiciel.")),
        ("xmp lrtemplate cube",
         tr("Préréglage ou table de couleurs (LUT) : ce format n'est pas pris en charge. Les réglages se trouvent dans le menu Image.")),
        ("ttf otf ttc",
         tr("Police : ajoutez-la par Fichier > Ajouter une police…")),
        ("mp4 mov mkv avi webm pixvid",
         tr("C'est une vidéo ou un montage : ouvrez-le dans Pixane Video, l'autre logiciel gratuit de la Suite Pixane.")),
    ]


def conseil(chemin) -> str:
    """Explication pour ce fichier ; vide : sorte de fichier inconnue ici (le message d'erreur habituel suffit)."""
    ext = Path(str(chemin)).suffix.lower().lstrip(".")
    return next((texte for extensions, texte in _liste() if ext in extensions.split()), "")


def expliquer(parent, chemin) -> bool:
    """Montre l'explication à la place de l'erreur technique ; False s'il n'y en a pas pour ce fichier."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMessageBox
    texte = conseil(chemin)
    if not texte:
        return False
    b = QMessageBox(QMessageBox.Information, tr("Fichier d'un autre logiciel"), f"{Path(str(chemin)).name}\n{texte}",
                    QMessageBox.Ok, parent)
    b.setTextFormat(Qt.PlainText)              # un nom de fichier n'est jamais lu comme du HTML
    b.setInformativeText(tr("Liste complète : Aide > Astuces, « Fichiers d'autres logiciels »."))
    b.exec()
    return True
