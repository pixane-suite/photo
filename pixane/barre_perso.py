"""Barre d'accès rapide personnalisable (même principe que Pixane Video et Pixane Motion).

Chaque commande des menus a un identifiant stable : son nom d'objet (la clé « a_… » donnée à sa création), sinon
« Menu/Texte » en français (langue.francais), pour que le choix survive à un changement de langue. La liste choisie
est enregistrée dans les réglages ; « | » est un séparateur.
"""
from __future__ import annotations

import re

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QHBoxLayout, QHeaderView, QLabel, QListWidget,
                               QListWidgetItem, QMenu, QMenuBar, QPushButton, QToolBar, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout, QWidget)

from .fenetre_travail import DialogueTravail
from .langue import tr

SEPARATEUR = "|"


def sans_esperluette(t: str) -> str:
    return re.sub(r"&(?!&)", "", t).replace("&&", "&")


def _parcourir(menu: QMenu, chemin: str, f, titre=None):
    """Appelle f(action, chemin) pour chaque commande du menu et de ses sous-menus. titre : texte d'un sous-menu dans
    le chemin (affiché, ou en français pour un identifiant)."""
    for a in menu.actions():
        if a.isSeparator():
            continue
        if a.menu() is not None:
            t = sans_esperluette(a.text())
            _parcourir(a.menu(), chemin + "/" + (titre(t) if titre else t), f, titre)
            continue
        f(a, chemin)


def nommer(menus: QMenuBar, francais) -> None:
    """Donne un identifiant (objectName) aux commandes des menus qui n'en ont pas."""
    from PySide6.QtGui import QAction
    pris = {a.objectName() for a in menus.parentWidget().findChildren(QAction) if a.objectName()}

    def nom(a, chemin):
        if a.objectName() or not a.text():
            return
        ident = base = chemin + "/" + francais(sans_esperluette(a.text()))
        n = 2
        while ident in pris:
            ident = f"{base}#{n}"
            n += 1
        a.setObjectName(ident)
        pris.add(ident)

    for m in menus.actions():
        if m.menu() is not None:
            _parcourir(m.menu(), francais(sans_esperluette(m.text())), nom, francais)


def trouver(fenetre: QWidget, ident: str):
    if not ident or ident == SEPARATEUR:
        return None
    from PySide6.QtGui import QAction
    for a in fenetre.findChildren(QAction):
        if a.objectName() == ident:
            return a
    return None


def remplir(barre: QToolBar, fenetre: QWidget, ids: list[str]) -> None:
    """Vide la barre puis y met les commandes (sans séparateur en tête ni deux de suite)."""
    barre.clear()
    avant = False
    for ident in ids:
        if ident == SEPARATEUR:
            if avant:
                barre.addSeparator()
            avant = False
            continue
        a = trouver(fenetre, ident)
        if a is None:
            continue
        barre.addAction(a)
        avant = True


class DialogueBarre(DialogueTravail):
    def __init__(self, fenetre, actuels: list[str], defaut: list[str]):
        super().__init__(fenetre)
        self.fenetre = fenetre
        self.defaut = list(defaut)
        self.setWindowTitle(tr("Personnaliser la barre d'accès rapide"))
        explication = QLabel(tr("Choisissez les commandes les plus utilisées : elles seront à un clic, dans la barre "
                                "d'accès rapide. Double-clic pour ajouter ou retirer."))
        explication.setWordWrap(True)
        self.disponibles = QTreeWidget()
        self.disponibles.setHeaderLabels([tr("Commandes des menus"), tr("Raccourci")])
        self.disponibles.header().setSectionResizeMode(0, QHeaderView.Stretch)
        self.disponibles.header().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.disponibles.header().setStretchLastSection(False)
        for m in fenetre.menuBar().actions():
            if m.menu() is None:
                continue
            haut = QTreeWidgetItem(self.disponibles, [sans_esperluette(m.text())])
            haut.setFlags(Qt.ItemIsEnabled)

            def ajouter_item(a, chemin, haut=haut):
                if not a.objectName():
                    return
                texte = sans_esperluette(a.text())
                if chemin:
                    texte = chemin[1:] + " › " + texte
                it = QTreeWidgetItem(haut, [texte, a.shortcut().toString(QKeySequence.NativeText)])
                it.setIcon(0, a.icon())
                it.setData(0, Qt.UserRole, a.objectName())
                it.setToolTip(0, a.toolTip())

            _parcourir(m.menu(), "", ajouter_item)
        self.disponibles.expandAll()
        self.barre = QListWidget()

        gauche = QVBoxLayout()
        gauche.addWidget(QLabel(tr("Commandes disponibles")))
        gauche.addWidget(self.disponibles, 1)
        droite = QVBoxLayout()
        droite.addWidget(QLabel(tr("Dans la barre (dans l'ordre)")))
        droite.addWidget(self.barre, 1)
        milieu = QVBoxLayout()
        milieu.addStretch()
        for texte, f in ((tr("Ajouter →"), self.ajouter), (tr("← Retirer"), self.retirer), (None, None),
                         (tr("Monter"), lambda: self.deplacer(-1)), (tr("Descendre"), lambda: self.deplacer(1)),
                         (None, None), (tr("Ajouter un séparateur"), self.ajouter_separateur),
                         (tr("Par défaut"), lambda: self.montrer(self.defaut))):
            if texte is None:
                milieu.addSpacing(12)
                continue
            b = QPushButton(texte)
            b.clicked.connect(lambda *_, f=f: f())
            milieu.addWidget(b)
        milieu.addStretch()
        listes = QHBoxLayout()
        listes.addLayout(gauche, 3)
        listes.addLayout(milieu)
        listes.addLayout(droite, 2)
        boutons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        boutons.button(QDialogButtonBox.Cancel).setText(tr("Annuler"))
        boutons.accepted.connect(self.accept)
        boutons.rejected.connect(self.reject)
        self.disponibles.itemDoubleClicked.connect(lambda *_: self.ajouter())
        self.barre.itemDoubleClicked.connect(lambda *_: self.retirer())
        v = QVBoxLayout(self)
        v.addWidget(explication)
        v.addLayout(listes, 1)
        v.addWidget(boutons)
        em = self.fontMetrics().horizontalAdvance("M")
        self.resize(em * 62, em * 40)
        self.montrer(actuels)

    def _item(self, ident: str):
        if ident == SEPARATEUR:
            it = QListWidgetItem("──────────")
        else:
            a = trouver(self.fenetre, ident)
            if a is None:
                return None
            it = QListWidgetItem(a.icon(), sans_esperluette(a.text()))
        it.setData(Qt.UserRole, ident)
        return it

    def montrer(self, ids):
        self.barre.clear()
        for ident in ids:
            it = self._item(ident)
            if it is not None:
                self.barre.addItem(it)

    def _inserer(self, it):
        r = self.barre.currentRow()
        self.barre.insertItem(self.barre.count() if r < 0 else r + 1, it)
        self.barre.setCurrentItem(it)

    def ajouter(self):
        it = self.disponibles.currentItem()
        ident = it.data(0, Qt.UserRole) if it else None
        if not ident:
            return
        for r in range(self.barre.count()):
            if self.barre.item(r).data(Qt.UserRole) == ident:       # déjà dans la barre : la montrer
                self.barre.setCurrentRow(r)
                return
        n = self._item(ident)
        if n is not None:
            self._inserer(n)

    def ajouter_separateur(self):
        self._inserer(self._item(SEPARATEUR))

    def retirer(self):
        r = self.barre.currentRow()
        if r >= 0:
            self.barre.takeItem(r)

    def deplacer(self, sens: int):
        r = self.barre.currentRow()
        if r < 0 or not 0 <= r + sens < self.barre.count():
            return
        it = self.barre.takeItem(r)
        self.barre.insertItem(r + sens, it)
        self.barre.setCurrentRow(r + sens)

    def choisis(self) -> list[str]:
        return [self.barre.item(r).data(Qt.UserRole) for r in range(self.barre.count())]
