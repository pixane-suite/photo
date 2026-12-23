"""Calque > Récupérer un lettrage… : fenêtre et pose du calque SVG (calcul : lettrage.py)."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap
from PySide6.QtWidgets import (QApplication, QColorDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel,
                               QPushButton, QSlider, QVBoxLayout)

from . import lettrage
from .fenetre_travail import DialogueTravail
from .langue import tr
from .loupe import rendre_zoomable

MARGE = 0.08                   # fond gardé autour de la sélection : il sert à connaître la couleur derrière les lettres


def zone_de(doc, rect=None):
    """(rgb, dedans, x, y) : la partie de l'image à relever. rect (x, y, l, h), sinon la sélection ; None : vide."""
    from .document import FORMAT_IMAGE, masque, tableau
    W, H = doc.taille()
    if rect is not None:
        x, y, l, h = rect
        m = np.zeros((H, W), bool)
        m[max(0, y):max(0, y + h), max(0, x):max(0, x + l)] = True
    else:
        m = masque(doc.selection) > 127
    ys, xs = np.nonzero(m)
    if not ys.size:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    b = max(4, round(min(x1 - x0, y1 - y0) * MARGE))
    x0, y0, x1, y1 = int(max(0, x0 - b)), int(max(0, y0 - b)), int(min(W, x1 + b)), int(min(H, y1 + b))
    t = tableau(doc.image.convertToFormat(FORMAT_IMAGE))[y0:y1, x0:x1]
    a = t[..., 3:].astype(np.float32) / 255                    # image détourée : posée sur du blanc
    rgb = np.clip(t[..., :3] * a + 255 * (1 - a) + 0.5, 0, 255).astype(np.uint8)
    return np.ascontiguousarray(rgb), m[y0:y1, x0:x1].copy(), x0, y0


def etat_pose(doc, r: dict, x: int, y: int, nom: str, exact: bool = False):
    """Nouvel état du document : le lettrage en calque SVG, exactement à sa place (exact : ce nom, sans numéro)."""
    from . import calque_forme
    h, w = r["masque"].shape
    etat = doc.etat_nouvelle_forme(calque_forme.depuis_svg(r["svg"].encode("utf-8"), x, y, w, h), nom)
    if exact and nom not in {c.nom for c in doc.calques}:
        calques, actif = list(etat[0]), etat[1]
        calques[actif] = replace(calques[actif], nom=nom)
        etat = (tuple(calques), actif, *etat[2:])
    return etat


class DialogueLettrage(DialogueTravail):
    def __init__(self, rgb: np.ndarray, dedans: np.ndarray, parent):
        super().__init__(parent)
        self.setWindowTitle(tr("Récupérer un lettrage"))
        self.rgb, self.dedans = rgb, dedans
        self.encre = lettrage.trouver_encre(rgb, dedans)
        self.trouvee = self.encre.copy()
        self.resultat = None
        lay = QVBoxLayout(self)
        self.vues = []
        for titre in (tr("Dans l'image"), tr("Lettrage récupéré")):
            lay.addWidget(QLabel(titre))
            v = QLabel()
            v.setAlignment(Qt.AlignCenter)
            v.setMinimumSize(560, 170)
            rendre_zoomable(v)
            lay.addWidget(v, 1)
            self.vues.append(v)
        form = QFormLayout()
        ligne = QHBoxLayout()
        self.b_encre = QPushButton()
        self.b_encre.setToolTip(tr("Couleur des lettres dans l'image ; le calque prend cette couleur"))
        self.b_encre.clicked.connect(self._choisir_encre)
        b_auto = QPushButton(tr("Trouver"))
        b_auto.setToolTip(tr("Reprendre la couleur trouvée automatiquement"))
        b_auto.clicked.connect(lambda: self._encre(self.trouvee))
        ligne.addWidget(self.b_encre)
        ligne.addWidget(b_auto)
        ligne.addStretch(1)
        form.addRow(tr("Couleur des lettres"), ligne)

        def glissiere(nom, mini, maxi, valeur, aide):
            s = QSlider(Qt.Horizontal)
            s.setRange(mini, maxi)
            s.setValue(valeur)
            s.setToolTip(aide)
            s.valueChanged.connect(lambda *_: self._minuteur.start())
            form.addRow(nom, s)
            return s
        self._minuteur = QTimer(self)
        self._minuteur.setSingleShot(True)
        self._minuteur.setInterval(250)
        self._minuteur.timeout.connect(self.calculer)
        self.tolerance = glissiere(tr("Teintes acceptées"), 0, 100, 50, tr(
            "Plus haut : des teintes plus éloignées de la couleur des lettres comptent (lettres en dégradé, usées)"))
        self.graisse = glissiere(tr("Épaisseur"), -30, 30, 0, tr("Lettres plus fines ou plus grasses"))
        self.lissage = glissiere(tr("Lissage"), 0, 100, 30, tr(
            "Plus haut : bords plus doux (image très compressée) ; plus bas : coins plus vifs"))
        self.poussieres = glissiere(tr("Enlever les taches"), 0, 100, 20, tr(
            "Plus haut : de plus grands morceaux isolés sont enlevés (attention aux points et aux accents)"))
        lay.addLayout(form)
        aide = QLabel(tr("Les lettres de l'image deviennent un calque vectoriel, net à toutes les tailles et posé à la même "
                         "place. Rien n'est inventé. L'image dessous ne change pas : pour enlever l'ancien titre, "
                         "utilisez ensuite Effacer."))
        aide.setWordWrap(True)
        aide.setObjectName("discret")
        lay.addWidget(aide)
        self.boutons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.boutons.button(QDialogButtonBox.Ok).setText(tr("Créer le calque"))
        self.boutons.button(QDialogButtonBox.Cancel).setText(tr("Annuler"))
        self.boutons.accepted.connect(self._valider)
        self.boutons.rejected.connect(self.reject)
        lay.addWidget(self.boutons)
        self._encre(self.encre)
        self.calculer()

    def _encre(self, c):
        self.encre = np.asarray(c, np.uint8)
        nom = "#%02x%02x%02x" % tuple(int(v) for v in self.encre)
        self.b_encre.setText(nom)
        clair = float(self.encre @ np.array([0.3, 0.59, 0.11])) > 140
        self.b_encre.setStyleSheet(f"background:{nom}; color:{'#000' if clair else '#fff'};")
        self._minuteur.start()

    def _choisir_encre(self):
        c = QColorDialog.getColor(QColor(*(int(v) for v in self.encre)), self, tr("Couleur des lettres"))
        if c.isValid():
            self._encre((c.red(), c.green(), c.blue()))

    def calculer(self):
        self._minuteur.stop()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.resultat = lettrage.relever(self.rgb, self.dedans, self.encre, self.tolerance.value(),
                                             self.lissage.value(), self.graisse.value() / 10, self.poussieres.value())
        finally:
            QApplication.restoreOverrideCursor()
        self.boutons.button(QDialogButtonBox.Ok).setEnabled(self.resultat is not None)
        self._montrer()

    def _montrer(self):
        h, w = self.rgb.shape[:2]
        k = min(4.0, 1100 / w, 500 / h)
        W, H = max(1, round(w * k)), max(1, round(h * k))
        im = QImage(self.rgb.data, w, h, w * 3, QImage.Format_RGB888).scaled(W, H, Qt.IgnoreAspectRatio,
                                                                            Qt.SmoothTransformation)
        self._poser(self.vues[0], im)
        clair = float(self.encre @ np.array([0.3, 0.59, 0.11])) > 140
        fond = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
        fond.fill(QColor("#2b2f38") if clair else QColor("#f4f4f4"))       # un fond qui montre bien les lettres
        if self.resultat is not None:
            from PySide6.QtCore import QRectF
            from .svg import rendeur
            p = QPainter(fond)
            p.setRenderHint(QPainter.Antialiasing)
            rendeur(self.resultat["svg"].encode("utf-8")).render(p, QRectF(0, 0, W, H))
            p.end()
        self._poser(self.vues[1], fond)

    @staticmethod
    def _poser(vue: QLabel, img: QImage):
        vue.setPixmap(QPixmap.fromImage(img).scaled(vue.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, "boutons") and self.resultat is not None:
            QTimer.singleShot(0, self._montrer)

    def _valider(self):
        if self._minuteur.isActive():                # glissière bougée à l'instant : calculé avec le dernier réglage
            self.calculer()
        if self.resultat is not None:
            self.accept()
