"""Mélanger deux propositions de l'IA (24/12/2026) : la gauche de l'une et la droite de l'autre, ou une zone reprise dans
une autre proposition. Le mélange devient une proposition de plus. Sans IA, sans rien recalculer.

Agrandir : entre les deux côtés il y a la photo d'origine, la même partout : aucun raccord à cacher. Ailleurs, le bord
de la zone est fondu vers l'intérieur : rien ne change en dehors du cadre."""
from __future__ import annotations

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget

from .langue import tr

FONDU = 24                                     # px : largeur du fondu au bord d'une zone
COTES = ("left", "right", "top", "bottom")


def masque_zone(w: int, h: int, x: float, y: float, zw: float, zh: float, fondu: float = FONDU) -> np.ndarray:
    """Poids (H, W) de 0 à 1 d'un rectangle : fondu vers l'intérieur, sauf le long des bords de l'image."""
    x0, y0, x1, y1 = max(0, round(x)), max(0, round(y)), min(w, round(x + zw)), min(h, round(y + zh))
    m = np.zeros((h, w), np.float32)
    if x1 <= x0 or y1 <= y0:
        return m

    def rampe(a: int, b: int, n: int) -> np.ndarray:
        f = max(1.0, min(float(fondu), (b - a) / 2))
        i = np.arange(b - a, dtype=np.float32) + 0.5
        g = np.ones(b - a, np.float32) if a == 0 else np.clip(i / f, 0, 1)
        d = np.ones(b - a, np.float32) if b == n else np.clip((b - a - i) / f, 0, 1)
        r = np.minimum(g, d)
        return r * r * (3 - 2 * r)
    m[y0:y1, x0:x1] = rampe(y0, y1, h)[:, None] * rampe(x0, x1, w)[None]
    return m


def masque_cote(w: int, h: int, cote: str, fondu: float = FONDU) -> np.ndarray:
    """Une moitié de l'image (left, right, top, bottom), avec un fondu centré sur la coupe."""
    horizontal = cote in ("left", "right")
    n = w if horizontal else h
    r = np.clip((np.arange(n, dtype=np.float32) + 0.5 - n / 2) / max(1.0, float(fondu)) + 0.5, 0, 1)
    r = r * r * (3 - 2 * r)
    if cote in ("left", "top"):
        r = 1 - r
    return np.broadcast_to(r[None] if horizontal else r[:, None], (h, w)).astype(np.float32)


def melanger(a: QImage, b: QImage, poids: np.ndarray) -> QImage:
    """a, avec b là où poids vaut 1 (la transparence est respectée). poids à une autre taille : étiré."""
    import cv2
    from .document import FORMAT_IMAGE, qimage_rgba, tableau
    if a.size() != b.size():
        raise ValueError("sizes")
    A, B = tableau(a.convertToFormat(FORMAT_IMAGE)), tableau(b.convertToFormat(FORMAT_IMAGE))
    if poids.shape != A.shape[:2]:
        poids = cv2.resize(poids, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_LINEAR)
    res = A.copy()
    ys, xs = np.flatnonzero(poids.any(axis=1)), np.flatnonzero(poids.any(axis=0))
    if not len(ys):
        return a.copy()
    c = (slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1))
    p, pa, pb = poids[c][..., None], A[c].astype(np.float32), B[c].astype(np.float32)
    alpha = pa[..., 3:] * (1 - p) + pb[..., 3:] * p
    rgb = (pa[..., :3] * pa[..., 3:] * (1 - p) + pb[..., :3] * pb[..., 3:] * p) / np.maximum(alpha, 1e-3)
    res[c] = np.clip(np.dstack([rgb, alpha]) + 0.5, 0, 255).astype(np.uint8)
    return qimage_rgba(np.ascontiguousarray(res)).convertToFormat(a.format())


class _Vue(QWidget):
    """Aperçu du mélange ; un cadre tiré à la souris ajoute une zone."""

    def __init__(self, dialogue):
        super().__init__()
        self.d = dialogue
        self.image = QImage()
        self.a = self.b = None
        self.setMinimumSize(560, 360)
        self.setCursor(Qt.CrossCursor)

    def cadre(self) -> QRectF:
        w, h = max(1, self.image.width()), max(1, self.image.height())
        k = min(self.width() / w, self.height() / h)
        return QRectF((self.width() - w * k) / 2, (self.height() - h * k) / 2, w * k, h * k)

    def vers_image(self, p: QPointF) -> tuple[float, float]:
        r = self.cadre()
        x = (p.x() - r.x()) / r.width() * self.image.width()
        y = (p.y() - r.y()) / r.height() * self.image.height()
        return min(max(x, 0), self.image.width()), min(max(y, 0), self.image.height())

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(40, 40, 40))
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.drawImage(self.cadre(), self.image)
        if self.a is not None and self.b is not None:
            for couleur, style in ((QColor(0, 0, 0), Qt.SolidLine), (QColor(255, 255, 255), Qt.DashLine)):
                p.setPen(QPen(couleur, 1.5, style))
                p.drawRect(QRectF(self.a, self.b).normalized())

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.a = self.b = e.position()

    def mouseMoveEvent(self, e):
        if self.a is not None:
            self.b = e.position()
            self.update()

    def mouseReleaseEvent(self, e):
        if self.a is None:
            return
        (x0, y0), (x1, y1) = self.vers_image(self.a), self.vers_image(e.position())
        self.a = self.b = None
        if abs(x1 - x0) > 3 and abs(y1 - y0) > 3:
            self.d.ajouter_zone(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))
        self.update()


class DialogueMelange(QDialog):
    """Fenêtre des propositions > Mélanger… : partir d'une proposition, prendre des parties dans une autre."""

    def __init__(self, choix, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Mélanger deux propositions"))
        self.resize(1000, 720)
        self.choix = choix
        noms = [f"{i + 1}. {choix.vignettes.item(i).text()}" for i in range(choix.vignettes.count())]
        self.base, self.autre = QComboBox(), QComboBox()
        for c in (self.base, self.autre):
            c.addItems(noms)
        depart = max(0, choix.vignettes.currentRow())
        self.base.setCurrentIndex(depart)
        self.autre.setCurrentIndex(next((i for i in range(len(noms)) if i != depart), 0))
        w, h = choix.images[0].width(), choix.images[0].height()
        self.poids = np.zeros((h, w), np.float32)
        self.vue = _Vue(self)
        aide = QLabel(tr("Tirez un cadre sur l'image : cette partie vient de la deuxième proposition. Ou prenez une moitié entière."))
        aide.setObjectName("discret")
        aide.setWordWrap(True)
        haut = QHBoxLayout()
        for texte, champ in ((tr("Partir de"), self.base), (tr("Prendre dans"), self.autre)):
            haut.addWidget(QLabel(texte))
            haut.addWidget(champ, 1)
        moities = QHBoxLayout()
        for cote, nom in zip(COTES, (tr("Moitié gauche"), tr("Moitié droite"), tr("Moitié haute"), tr("Moitié basse"))):
            b = QPushButton(nom)
            b.setAutoDefault(False)
            b.clicked.connect(lambda _=False, c=cote: self.ajouter_moitie(c))
            moities.addWidget(b)
        effacer = QPushButton(tr("Tout enlever"))
        effacer.setAutoDefault(False)
        effacer.clicked.connect(self.vider)
        moities.addWidget(effacer)
        moities.addStretch(1)
        self.fondu = QSlider(Qt.Horizontal)
        self.fondu.setRange(1, 150)
        self.fondu.setValue(FONDU)
        self.fondu.setFixedWidth(140)
        self.fondu.setToolTip(tr("Largeur du passage d'une proposition à l'autre (pour le prochain cadre)"))
        moities.addWidget(QLabel(tr("Fondu")))
        moities.addWidget(self.fondu)
        bas = QHBoxLayout()
        bas.addStretch(1)
        annuler = QPushButton(tr("Annuler"))
        annuler.setAutoDefault(False)
        annuler.clicked.connect(self.reject)
        self.b_ok = QPushButton(tr("Ajouter ce mélange"))
        self.b_ok.setObjectName("principal")
        self.b_ok.setDefault(True)
        self.b_ok.clicked.connect(self.accept)
        bas.addWidget(annuler)
        bas.addWidget(self.b_ok)
        lay = QVBoxLayout(self)
        lay.addLayout(haut)
        lay.addWidget(aide)
        lay.addWidget(self.vue, 1)
        lay.addLayout(moities)
        lay.addLayout(bas)
        self.base.currentIndexChanged.connect(self._montrer)
        self.autre.currentIndexChanged.connect(self._montrer)
        self._montrer()

    def ajouter_zone(self, x, y, w, h):
        H, W = self.poids.shape
        self.poids = np.maximum(self.poids, masque_zone(W, H, x, y, w, h, self.fondu.value()))
        self._montrer()

    def ajouter_moitie(self, cote: str):
        H, W = self.poids.shape
        self.poids = np.maximum(self.poids, masque_cote(W, H, cote, self.fondu.value()))
        self._montrer()

    def vider(self):
        self.poids = np.zeros_like(self.poids)
        self._montrer()

    def _montrer(self):
        i, j = self.base.currentIndex(), self.autre.currentIndex()
        img = melanger(self.choix.images[i], self.choix.images[j], self.poids)
        self.vue.image = self.choix.vue(img) if self.choix.vue is not None else img
        self.vue.update()
        self.b_ok.setEnabled(i != j and bool(self.poids.any()))
