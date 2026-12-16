"""Fenêtre des préférences à la façon de TwinPanel (comme Pixane Video et Pixane Motion) : les rubriques en liste à
gauche, la page choisie à droite (titre, libellés au-dessus des champs, largeur fixe, défilement), et des parties qui
se déplient (« Traduire dans une autre langue »)."""
from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QEvent, Qt
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import (QBoxLayout, QFormLayout, QFrame, QHBoxLayout, QLabel, QListWidget, QScrollArea,
                               QTabWidget, QToolButton, QVBoxLayout, QWidget)


def largeur_page(w: QWidget) -> int:
    """Largeur des pages (comme le MaxWidth de TwinPanel), en largeur de « M » de la police."""
    return w.fontMetrics().horizontalAdvance("M") * 52


def rubriques(parent: QWidget, dans: QBoxLayout) -> QTabWidget:
    """Rubriques à gauche + pages, placées dans « dans ». Le QTabWidget renvoyé garde les pages (sa barre d'onglets est
    cachée, la liste de gauche la remplace) : currentIndex / setCurrentIndex marchent comme avant."""
    em = parent.fontMetrics().horizontalAdvance("M")
    ligne = QHBoxLayout()
    liste = QListWidget(parent)
    liste.setObjectName("rubriques")
    liste.setFrameShape(QFrame.NoFrame)
    liste.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    liste.setFixedWidth(em * 8)
    pages = QTabWidget(parent)
    pages.setObjectName("pages_options")
    pages.tabBar().hide()
    pages.setDocumentMode(True)
    pages._liste = liste
    liste.currentRowChanged.connect(lambda i: i >= 0 and pages.setCurrentIndex(i))
    pages.currentChanged.connect(lambda i: liste.currentRow() != i and liste.setCurrentRow(i))
    ligne.addWidget(liste)
    ligne.addSpacing(em)
    ligne.addWidget(pages, 1)
    dans.addLayout(ligne, 1)
    return pages


def formulaire() -> QFormLayout:
    """Formulaire d'une page : libellé au-dessus de chaque champ."""
    f = QFormLayout()
    f.setContentsMargins(0, 0, 0, 0)
    f.setRowWrapPolicy(QFormLayout.WrapAllRows)
    f.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
    f.setLabelAlignment(Qt.AlignLeft)
    return f


def ajouter(pages: QTabWidget, contenu: QWidget, titre: str):
    """Ajoute une page : son titre, le contenu à largeur fixe à gauche, le tout dans une zone qui défile."""
    em = pages.fontMetrics().horizontalAdvance("M")
    w = QWidget()
    w.setObjectName("page_options")
    l = QVBoxLayout(w)
    l.setContentsMargins(0, 0, em, 0)
    t = QLabel(titre, w)
    t.setObjectName("titre_page")
    l.addWidget(t)
    contenu.setParent(w)
    contenu.setFixedWidth(largeur_page(pages))   # largeur fixe (comme TwinPanel) : la hauteur des textes est juste
    ligne = QHBoxLayout()
    ligne.setContentsMargins(0, 0, 0, 0)
    ligne.addWidget(contenu, 1)
    ligne.addStretch(0)
    l.addLayout(ligne)
    l.addStretch(1)
    zone = QScrollArea(pages)
    zone.setFrameShape(QFrame.NoFrame)
    zone.setWidgetResizable(True)
    zone.setObjectName("zone_options")          # trop étroite (grand texte) : défile aussi de côté
    zone.setWidget(w)
    pages.addTab(zone, titre)
    liste: QListWidget = pages._liste
    liste.addItem(titre)
    # assez large pour la plus longue rubrique (en gras quand elle est choisie), quelle que soit la police
    gras = QFont(liste.font())
    gras.setBold(True)
    fm = QFontMetrics(gras)
    liste.setFixedWidth(max(liste.width(), fm.horizontalAdvance(titre) + fm.horizontalAdvance("M") * 4))
    if liste.count() == 1:
        liste.setCurrentRow(0)


def depliable(titre: str, contenu: QWidget, parent: QWidget | None = None) -> QWidget:
    """Partie qui se déplie : un titre avec une flèche, le contenu caché au départ."""
    w = QWidget(parent)
    l = QVBoxLayout(w)
    l.setContentsMargins(0, 0, 0, 0)
    b = QToolButton(w)
    b.setObjectName("depliable")
    b.setText(titre)
    b.setCheckable(True)
    b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
    b.setArrowType(Qt.RightArrow)
    b.setAutoRaise(True)
    l.addWidget(b)
    contenu.setParent(w)
    contenu.setVisible(False)
    l.addWidget(contenu)

    def basculer(ouvert: bool):
        b.setArrowType(Qt.DownArrow if ouvert else Qt.RightArrow)
        contenu.setVisible(ouvert)
        # la hauteur change : faire recalculer toute la page ; la zone qui défile ne suit pas d'elle-même (sans cela,
        # la page dépliée garde son ancienne hauteur et ses éléments se chevauchent)
        p = contenu
        while p is not None:
            p.updateGeometry()
            if p.layout() is not None:
                p.layout().invalidate()
            if isinstance(p, QScrollArea):
                QCoreApplication.postEvent(p, QEvent(QEvent.LayoutRequest))
            p = p.parentWidget()

    b.toggled.connect(basculer)
    return w


def ajuster_largeur(fenetre: QWidget, pages: QTabWidget):
    """À la fin de la fenêtre : assez large pour la liste des rubriques et une page entière (selon la police), sans
    dépasser l'écran."""
    em = fenetre.fontMetrics().horizontalAdvance("M")
    large = largeur_page(pages) + em * 8 + pages._liste.width()
    ecran = fenetre.screen()
    if ecran is not None:
        large = min(large, ecran.availableGeometry().width())
    fenetre.setMinimumWidth(max(fenetre.minimumWidth(), large))
    if fenetre.width() < large:
        fenetre.resize(large, fenetre.height())


def note(texte: str, parent: QWidget | None = None) -> QLabel:
    """Texte d'aide discret, sur plusieurs lignes."""
    n = QLabel(texte, parent)
    n.setObjectName("discret")
    n.setWordWrap(True)
    return n
