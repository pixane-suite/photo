"""Loupe pour les aperçus d'image des fenêtres (QLabel avec une image) : roulette = zoom à l'endroit de la souris,
glisser (clic gauche une fois zoomé, ou clic du milieu) = déplacer, double-clic = image entière ; « 250 % » dans un
coin. Un simple clic n'est pas pris par la loupe : les aperçus cliquables (Récupérer le fond : cocher un élément)
gardent leurs clics ; seul un glisser de plus de quelques pixels déplace l'image.

rendre_zoomable(label) suffit ; l'image peut être plus grande que l'aperçu (plus de détails au zoom) : elle est
alors montrée entière, réduite (vers_image donne le point de l'image sous la souris, de 0 à 1)."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QLabel

from .langue import tr

ZOOM_MAX = 16.0


class Loupe(QObject):
    def __init__(self, label: QLabel):
        super().__init__(label)
        self.label = label
        self.facteur = 1.0                    # 1 = image entière
        self.centre = QPointF(0.5, 0.5)       # point de l'image au centre de l'aperçu (0..1)
        self._appui = None                    # position du clic gauche (glisser possible)
        self._glisse = None
        label.installEventFilter(self)
        label.setMouseTracking(True)
        astuce = tr("Roulette : zoom ; glisser : déplacer ; double-clic : image entière")
        label.setToolTip(label.toolTip() + ("\n" if label.toolTip() else "") + astuce)

    # ------------------------------------------------------------------ géométrie
    def _pm(self):
        pm = self.label.pixmap()
        return None if pm is None or pm.isNull() else pm

    def _base(self, pm) -> float:
        """Échelle de l'image entière : taille réelle si elle tient, sinon réduite pour tenir."""
        r = pm.devicePixelRatio() or 1.0
        w, h = pm.width() / r, pm.height() / r
        return min(1.0, self.label.width() / max(w, 1), self.label.height() / max(h, 1)) / r

    def _dessinee(self) -> bool:
        """La loupe dessine elle-même (zoom, ou image plus grande que l'aperçu) ; sinon QLabel, comme avant."""
        pm = self._pm()
        return pm is not None and (self.facteur > 1.0 or self._base(pm) * (pm.devicePixelRatio() or 1.0) < 1.0)

    def _rect(self, pm) -> QRectF:
        s = self._base(pm) * self.facteur
        w, h = pm.width() * s, pm.height() * s
        return QRectF(self.label.width() / 2 - self.centre.x() * w, self.label.height() / 2 - self.centre.y() * h, w, h)

    def vers_image(self, pos: QPointF) -> tuple[float, float] | None:
        """Point de l'image (0..1) sous pos, ou None hors de l'image."""
        pm = self._pm()
        if pm is None:
            return None
        if self._dessinee():
            r = self._rect(pm)
        else:                                  # QLabel : image à sa taille, placée selon l'alignement
            k = 1 / (pm.devicePixelRatio() or 1.0)
            w, h = pm.width() * k, pm.height() * k
            a = self.label.alignment()
            x = 0 if a & Qt.AlignLeft else self.label.width() - w if a & Qt.AlignRight else (self.label.width() - w) / 2
            y = 0 if a & Qt.AlignTop else self.label.height() - h if a & Qt.AlignBottom else (self.label.height() - h) / 2
            r = QRectF(x, y, w, h)
        u, v = (pos.x() - r.x()) / r.width(), (pos.y() - r.y()) / r.height()
        return (u, v) if 0 <= u <= 1 and 0 <= v <= 1 else None

    def _borner(self):
        m = 0.5 / self.facteur
        self.centre = QPointF(min(1 - m, max(m, self.centre.x())), min(1 - m, max(m, self.centre.y())))

    def zoomer(self, facteur: float, pos: QPointF | None = None):
        pm = self._pm()
        if pm is None:
            return
        if pos is None:
            pos = QPointF(self.label.width() / 2, self.label.height() / 2)
        if self.facteur == 1.0 and not self._dessinee():
            self.centre = QPointF(0.5, 0.5)
        avant = self._rect(pm)
        n = QPointF((pos.x() - avant.x()) / avant.width(), (pos.y() - avant.y()) / avant.height())
        self.facteur = min(ZOOM_MAX, max(1.0, facteur))
        s = self._base(pm) * self.facteur
        w, h = pm.width() * s, pm.height() * s
        self.centre = QPointF(n.x() - (pos.x() - self.label.width() / 2) / w,
                              n.y() - (pos.y() - self.label.height() / 2) / h)
        self._borner()
        self._curseur()
        self.label.update()

    def _curseur(self):
        if self._glisse is not None:
            self.label.setCursor(Qt.ClosedHandCursor)
        elif self.facteur > 1.0:
            self.label.setCursor(Qt.OpenHandCursor)
        else:
            self.label.unsetCursor()

    # ------------------------------------------------------------------ événements
    def eventFilter(self, obj, e):
        t = e.type()
        if t == QEvent.Paint and self._dessinee():
            self._peindre()
            return True
        if self._pm() is None:
            return False
        if t == QEvent.Wheel:
            crans = e.angleDelta().y() / 120
            if crans:
                self.zoomer(self.facteur * 1.25 ** crans, e.position())
            return True
        if t == QEvent.MouseButtonDblClick and e.button() == Qt.LeftButton:
            self.zoomer(1.0 if self.facteur > 1.0 else 2.5, e.position())
            return True
        if t == QEvent.MouseButtonPress:
            if e.button() == Qt.MiddleButton and self.facteur > 1.0:
                self._glisse = e.position()
                self._curseur()
                return True
            if e.button() == Qt.LeftButton and self.facteur > 1.0:
                self._appui = e.position()
            return False
        if t == QEvent.MouseMove:
            if self._appui is not None and self._glisse is None:
                d = e.position() - self._appui
                if abs(d.x()) + abs(d.y()) > 5:                 # un glisser, pas un clic
                    self._glisse = self._appui
            if self._glisse is not None:
                pm = self._pm()
                d = e.position() - self._glisse
                self._glisse = e.position()
                r = self._rect(pm)
                self.centre = QPointF(self.centre.x() - d.x() / r.width(), self.centre.y() - d.y() / r.height())
                self._borner()
                self._curseur()
                self.label.update()
                return True
            return False
        if t == QEvent.MouseButtonRelease:
            glissait = self._glisse is not None
            self._appui = self._glisse = None
            self._curseur()
            return glissait                                      # fin d'un glisser : pas un clic
        return False

    def _peindre(self):
        pm = self._pm()
        p = QPainter(self.label)
        s = self._base(pm) * self.facteur
        p.setRenderHint(QPainter.SmoothPixmapTransform, s * (pm.devicePixelRatio() or 1.0) < 2.0)
        p.drawPixmap(self._rect(pm), pm, QRectF(pm.rect()))
        if self.facteur > 1.0:
            texte = f"{round(self.facteur * 100)} %"
            m = p.fontMetrics()
            cadre = QRectF(6, self.label.height() - m.height() - 10, m.horizontalAdvance(texte) + 12, m.height() + 4)
            p.fillRect(cadre, QColor(0, 0, 0, 140))
            p.setPen(QColor("#f0f0f0"))
            p.drawText(cadre, Qt.AlignCenter, texte)
        p.end()


def rendre_zoomable(label: QLabel) -> Loupe:
    loupe = getattr(label, "_loupe", None)
    if loupe is None:
        loupe = Loupe(label)
        label._loupe = loupe
    return loupe
