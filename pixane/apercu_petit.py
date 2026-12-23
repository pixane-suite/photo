"""Panneau « Aperçu en petit » (menu Fenêtre) : l'image à la taille où elle sera vraiment vue (vignette d'Emby ou de Plex,
liste de vidéos, pochette), pixel pour pixel. Un nom d'artiste trop petit s'y voit tout de suite (23/12/2026)."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout, QWidget

from .langue import tr

CLE = "apercu_petit_largeur"
DEPART = 318


def tailles() -> list[tuple[str, int]]:
    """(nom, plus grand côté en pixels) ; 0 : largeur au choix."""
    return [(tr("Médiathèque (Emby, Plex…)"), 318), (tr("Liste de vidéos"), 168), (tr("Pochette d'album"), 160),
            (tr("Petite pochette"), 64), (tr("Autre taille"), 0)]


def reduite(img: QImage, cote: int) -> QImage:
    """L'image entière, son plus grand côté à `cote` pixels (jamais agrandie)."""
    if max(img.width(), img.height()) <= cote:
        return img
    # par moitiés, comme le font les logiciels qui fabriquent des vignettes propres
    while max(img.width(), img.height()) >= cote * 4:
        img = img.scaled(max(1, img.width() // 2), max(1, img.height() // 2), Qt.IgnoreAspectRatio,
                         Qt.SmoothTransformation)
    return img.scaled(cote, cote, Qt.KeepAspectRatio, Qt.SmoothTransformation)


class PanneauApercuPetit(QWidget):
    def __init__(self, fenetre):
        super().__init__()
        self.f = fenetre
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        ligne = QHBoxLayout()
        self.liste = QComboBox()
        for nom, cote in tailles():
            self.liste.addItem(f"{nom}  ·  {cote} px" if cote else nom, cote)
        self.cote = QSpinBox()
        self.cote.setRange(16, 1000)
        self.cote.setSuffix(" px")
        self.cote.setToolTip(tr("Plus grand côté de l'aperçu, en pixels de l'écran"))
        ligne.addWidget(self.liste, 1)
        ligne.addWidget(self.cote)
        lay.addLayout(ligne)
        self.image = QLabel()
        self.image.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.image, 1)
        self.info = QLabel()
        self.info.setObjectName("discret")
        self.info.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.info)
        try:
            v = int(float(fenetre.reglages.value(CLE, DEPART)))
        except (TypeError, ValueError):
            v = DEPART
        self.cote.setValue(v)
        self._accorder_liste()
        self.liste.activated.connect(self._choisi)
        self.cote.valueChanged.connect(self._change)
        self._cle = None
        self.minuteur = QTimer(self)
        self.minuteur.setInterval(250)
        self.minuteur.timeout.connect(self.rafraichir)
        self.minuteur.start()

    def _accorder_liste(self):
        k = self.liste.findData(self.cote.value())
        self.liste.setCurrentIndex(k if k >= 0 else self.liste.count() - 1)

    def _choisi(self, k: int):
        if self.liste.itemData(k):
            self.cote.setValue(self.liste.itemData(k))
        else:
            self.cote.setFocus()
            self.cote.selectAll()

    def _change(self, v: int):
        self.f.reglages.setValue(CLE, v)
        self._accorder_liste()
        self.rafraichir()

    def rafraichir(self):
        if not self.isVisible():
            return
        doc = self.f.doc
        img = doc.image if doc is not None else None
        r = self.devicePixelRatioF()
        cle = (None if img is None else img.cacheKey(), self.cote.value(), r)
        if cle == self._cle:
            return
        self._cle = cle
        if img is None:
            self.image.setPixmap(QPixmap())
            self.info.setText(tr("Aucune image"))
            return
        pm = QPixmap.fromImage(reduite(img, self.cote.value()))
        pm.setDevicePixelRatio(r)                       # un pixel de la vignette = un pixel de l'écran
        self.image.setPixmap(pm)
        self.info.setText(tr("{l} × {h} px, taille réelle", l=pm.width(), h=pm.height()))
