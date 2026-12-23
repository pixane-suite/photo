"""Fichiers SVG (dessin vectoriel).

- Ouvrir : le dessin est rendu en pixels, net, à la taille choisie.
- Enregistrer : les calques de texte et de forme restent vectoriels (nets à toute taille ; le texte devient des
  tracés : la police n'est pas nécessaire pour l'afficher) ; les photos et tout ce qu'un SVG ne sait pas faire comme
  Pixane (modes de fusion, masques, réglages, styles, groupes, transparence du calque…) y sont mis en images PNG."""
from __future__ import annotations

import re
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, QSize, Qt
from PySide6.QtGui import QImage, QPainter

from .langue import tr

EXTENSIONS_SVG = (".svg", ".svgz")
COTE_MINI = 1024             # un petit dessin (icône de 24 px) est proposé au moins à cette taille
COTE_MAXI = 16000
PIXELS_MAXI = 120_000_000


def lire_donnees(chemin) -> bytes:
    """Le texte SVG (un .svgz est décompressé)."""
    d = Path(chemin).read_bytes()
    if d[:2] == b"\x1f\x8b":
        import gzip
        d = gzip.decompress(d)
    return d


def est_svg(chemin) -> bool:
    return Path(chemin).suffix.lower() in EXTENSIONS_SVG


def rendeur(donnees: bytes):
    """QSvgRenderer sans la limite de Qt sur la longueur d'un tracé : au-delà d'environ 10 000 points, il était jeté
    sans message (« path truncated ») et le dessin restait vide (22/12/2026)."""
    from PySide6.QtSvg import QSvgRenderer, QtSvg
    r = QSvgRenderer()
    r.setOptions(QtSvg.Option.AssumeTrustedSource)
    r.load(QByteArray(donnees))
    return r


def _rendeur(chemin):
    r = rendeur(Path(chemin).read_bytes())
    if not r.isValid():
        raise ValueError(tr("Ce fichier SVG n'est pas lisible."))
    return r


def _bornee(w: float, h: float) -> tuple[int, int]:
    k = min(1.0, COTE_MAXI / max(w, h), (PIXELS_MAXI / (w * h)) ** 0.5)
    return max(1, round(w * k)), max(1, round(h * k))


def _naturelle(r) -> tuple[float, float]:
    s = r.defaultSize()
    w, h = float(s.width()), float(s.height())
    if w <= 0 or h <= 0:
        b = r.viewBoxF()
        w, h = b.width(), b.height()
    return (w, h) if w > 0 and h > 0 else (float(COTE_MINI), float(COTE_MINI))


def taille_svg(chemin) -> tuple[int, int]:
    """Taille proposée : celle écrite dans le fichier, agrandie si le dessin est tout petit."""
    w, h = _naturelle(_rendeur(chemin))
    k = max(1.0, COTE_MINI / max(w, h))
    return _bornee(w * k, h * k)


def lire_svg(chemin, taille: tuple[int, int] | None = None) -> QImage:
    r = _rendeur(chemin)
    w, h = _bornee(*(taille or taille_svg(chemin)))
    img = QImage(w, h, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    r.render(p, QRectF(0, 0, w, h))
    p.end()
    return img


def taille_dans(chemin, cote: int) -> tuple[int, int]:
    """Taille du dessin pour que son plus grand côté fasse `cote` px (SVG glissé sur une photo)."""
    w, h = _naturelle(_rendeur(chemin))
    k = cote / max(w, h)
    return _bornee(max(1, w * k), max(1, h * k))


def demander_taille(parent, chemin) -> tuple[int, int] | None:
    """Fenêtre « Ouvrir un SVG » : taille en pixels, proportions gardées. None : annulé."""
    from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QLabel, QSpinBox, QVBoxLayout
    w0, h0 = taille_svg(chemin)
    d = QDialog(parent)
    d.setWindowTitle(tr("Ouvrir un SVG"))
    lay = QVBoxLayout(d)
    aide = QLabel(tr("Ce dessin est vectoriel : il est net à toutes les tailles. Pixane Photo l'ouvre en pixels, "
                     "choisissez à quelle taille."))
    aide.setWordWrap(True)
    lay.addWidget(aide)
    f = QFormLayout()
    largeur, hauteur = QSpinBox(), QSpinBox()
    for s, v in ((largeur, w0), (hauteur, h0)):
        s.setRange(1, COTE_MAXI)
        s.setSuffix(" px")
        s.setValue(v)
    f.addRow(tr("Largeur"), largeur)
    f.addRow(tr("Hauteur"), hauteur)
    lay.addLayout(f)

    def suivre(source, autre, rapport):
        autre.blockSignals(True)
        autre.setValue(max(1, round(source.value() * rapport)))
        autre.blockSignals(False)
    largeur.valueChanged.connect(lambda _v: suivre(largeur, hauteur, h0 / w0))
    hauteur.valueChanged.connect(lambda _v: suivre(hauteur, largeur, w0 / h0))
    boutons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    boutons.accepted.connect(d.accept)
    boutons.rejected.connect(d.reject)
    lay.addWidget(boutons)
    if not d.exec():
        return None
    return largeur.value(), hauteur.value()


# ---------------------------------------------------------------- enregistrer
def _compose(c) -> bool:
    """Le calque se mêle à ceux du dessous d'une façon que Pixane seul sait faire : à mettre en image avec eux."""
    return (c.groupe or c.dans is not None or c.reglage is not None or c.mode != "normal" or c.ecretage
            or (c.style is not None and not c.style.vide()))


def _vectoriel(c):
    """Texte ou forme à écrire en tracés : fonction de dessin, sinon None."""
    from . import calque_forme, texte
    if c.opacite < 1 or (c.masque is not None and c.masque_actif):
        return None
    if c.texte is not None and c.texte.lissage:
        return lambda p, w, h: texte.dessiner(p, c.texte, w, h)
    f = calque_forme.valide(c)
    if f is not None:
        return lambda p, w, h: calque_forme.dessiner(p, f)
    return None


def _poser_image(p: QPainter, img: QImage) -> None:
    """L'image, rognée à ce qui n'est pas transparent."""
    import numpy as np
    from .document import FORMAT_IMAGE, tableau
    img = img.convertToFormat(FORMAT_IMAGE)
    a = tableau(img)[:, :, 3] > 0
    if not a.any():
        return
    ys, xs = np.nonzero(a.any(axis=1))[0], np.nonzero(a.any(axis=0))[0]
    x, y, x2, y2 = int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1
    p.drawImage(QRectF(x, y, x2 - x, y2 - y), img.copy(x, y, x2 - x, y2 - y))


def contenu_svg(doc, image: QImage | None = None) -> bytes:
    """image : écrite seule, à plat, à la place des calques (export avec filigrane)."""
    from PySide6.QtSvg import QSvgGenerator
    from .document import fusionner
    w, h = doc.taille()
    calques = list(doc.calques)
    visibles = [i for i, c in enumerate(calques) if c.visible or c.groupe]
    if image is not None or doc.mode == "gris":                       # niveaux de gris : tout en image (les couleurs y sont enlevées)
        depart = len(calques)
    else:                                        # jusqu'au dernier calque « composé », tout en une image
        depart = max((i + 1 for i in visibles if _compose(calques[i])), default=0)
        while depart < len(calques) and calques[depart].ecretage:
            depart += 1
    tampon = QBuffer()
    tampon.open(QIODevice.WriteOnly)
    g = QSvgGenerator()
    g.setOutputDevice(tampon)
    g.setResolution(96)
    g.setSize(QSize(w, h))
    g.setViewBox(QRectF(0, 0, w, h))
    g.setTitle(doc.nom or (doc.chemin.stem if doc.chemin else "Pixane Photo"))
    p = QPainter(g)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    if depart >= len(calques):
        _poser_image(p, doc.image if image is None else image)
    else:
        if depart:
            _poser_image(p, fusionner(calques[:depart], w, h))
        for c in calques[depart:]:
            if not c.visible:
                continue
            dessin = _vectoriel(c)
            p.save()
            if dessin is not None:
                dessin(p, w, h)
            else:
                _poser_image(p, fusionner([c], w, h))
            p.restore()
    p.end()
    s = bytes(tampon.data()).decode("utf-8")
    # taille en pixels (Qt l'écrit en millimètres, arrondie)
    s = re.sub(r'<svg width="[^"]*" height="[^"]*"', f'<svg width="{w}" height="{h}"', s, count=1)
    return s.encode("utf-8")


def ecrire_svg(chemin, doc, image: QImage | None = None) -> None:
    import gzip
    b = contenu_svg(doc, image)
    Path(chemin).write_bytes(gzip.compress(b) if Path(chemin).suffix.lower() == ".svgz" else b)
