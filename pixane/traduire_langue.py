"""Préférences > Affichage > Traduire dans une autre langue (comme TwinPanel et Pixane Video) : créer le classeur de
traduction, le charger pour l'essayer, retirer les traductions en essai. Une traduction chargée reste sur ce PC (dossier
« traductions ») ; elle n'est ajoutée au logiciel que par son auteur (la licence interdit de diffuser une version
modifiée)."""
from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import QLocale, QStandardPaths
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QMessageBox,
                               QPushButton, QVBoxLayout, QWidget)

from . import classeur_traduction as classeur, journal_bord, langue
from .langue import tr

LOGICIEL = "Pixane Photo"


def _a_des_essais() -> bool:
    return any(l["essai"] for l in langue.disponibles())


def _documents() -> str:
    return QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)


def panneau(parent, change) -> QWidget:
    """Le contenu, à placer dans une partie qui se déplie (Préférences > Affichage, comme TwinPanel) : change(code) est
    appelé quand une traduction en essai est chargée (son code) ou retirée (None)."""
    d = QWidget(parent)
    v = QVBoxLayout(d)
    v.setContentsMargins(0, 0, 0, 0)
    aide = QLabel(tr(
        "1. Choisissez la langue et créez le fichier de traduction (un classeur Excel, qui s'ouvre aussi dans "
        "LibreOffice ou Google Sheets).\n"
        "2. Remplissez la colonne « Traduction » ; le français et l'anglais servent de modèle. Gardez tels quels les "
        "repères entre accolades, comme {{n}} ou {{nom}}, et le « & » qui souligne la lettre d'un menu.\n"
        "3. Chargez le fichier pour voir le résultat dans {logiciel}, sur ce PC seulement.\n"
        "4. Envoyez-le en pièce jointe d'une « Issue » sur la page GitHub de {logiciel} : il sera ajouté dans une "
        "prochaine version, et vous figurerez d'office parmi les aidants (« À propos » et page GitHub).\n"
        "Un fichier à moitié rempli est utile aussi : les textes manquants s'affichent en anglais.",
        logiciel=LOGICIEL))
    aide.setObjectName("discret")
    aide.setWordWrap(True)
    v.addWidget(aide)
    choix = QComboBox()
    choix.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    choix.setMinimumContentsLength(12)
    for l in langue.langues_a_traduire():
        choix.addItem(f"{l['nom']} ({l['code']})", l["code"])
    # proposée d'avance : la langue de Windows si le logiciel ne l'a pas encore, sinon le néerlandais
    systeme = QLocale.system().name().replace("_", "-")
    i = choix.findData(systeme)
    if i < 0:
        i = choix.findData(systeme.split("-")[0])
    if i < 0:
        i = choix.findData("nl")
    choix.setCurrentIndex(max(0, i))
    creer = QPushButton(tr("Créer le fichier de traduction…"))
    charger = QPushButton(tr("Charger une traduction pour l'essayer…"))
    retirer = QPushButton(tr("Retirer les traductions en essai"))
    retirer.setVisible(_a_des_essais())
    # comme TwinPanel : la langue et « Créer… » sur une ligne, « Charger… » et « Retirer… » sur la suivante
    l1 = QHBoxLayout()
    l1.addWidget(choix, 1)
    l1.addWidget(creer)
    v.addLayout(l1)
    l2 = QHBoxLayout()
    l2.addWidget(charger)
    l2.addWidget(retirer)
    l2.addStretch(1)
    v.addLayout(l2)
    message = QLabel()
    message.setObjectName("message_accent")
    message.setWordWrap(True)
    v.addWidget(message)

    def faire_creer():
        code = choix.currentData()
        chemin, _ = QFileDialog.getSaveFileName(d, tr("Créer le fichier de traduction"),
                                                str(Path(_documents()) / classeur.nom_propose(LOGICIEL, code)),
                                                tr("Classeur Excel (*.xlsx)"))
        if not chemin:
            return
        try:
            # une traduction déjà commencée (livrée ou en essai) est reprise : on la complète au lieu de repartir de zéro
            classeur.ecrire(Path(chemin), code, LOGICIEL, langue.anglais(), langue.charger(code))
        except OSError as e:
            QMessageBox.warning(d, tr("Traduction"), str(e))
            return
        message.setText(tr("Fichier créé : {f}. Remplissez la colonne « Traduction », puis « Charger une traduction "
                           "pour l'essayer… ».", f=Path(chemin).name))
        journal_bord.info(f"Fichier de traduction créé ({code})")

    def faire_charger():
        chemin, _ = QFileDialog.getOpenFileName(d, tr("Charger une traduction (.xlsx ou .json)"), _documents(),
                                                tr("Traduction (*.xlsx *.json)"))
        if not chemin:
            return
        try:
            code, brut = classeur.lire(Path(chemin))
        except classeur.ErreurClasseur as e:
            QMessageBox.warning(d, tr("Traduction"), tr("Ce fichier n'a pas pu être lu : {e}", e=str(e)))
            return
        if not code or code in ("fr", "en"):
            QMessageBox.warning(d, tr("Traduction"), tr(
                "La langue de ce fichier est introuvable. Dans un classeur créé par {logiciel}, l'en-tête de la "
                "troisième colonne doit garder son code entre parenthèses, par exemple « (nl — Nederlands) ».",
                logiciel=LOGICIEL))
            return
        textes = langue.nettoyer(brut)
        en = langue.anglais()
        ecartes = sum(1 for k, t in brut.items() if t.strip() and k in en) - len(textes)
        if not textes:
            QMessageBox.warning(d, tr("Traduction"), tr("Ce fichier ne contient encore aucune traduction utilisable : "
                                                        "remplissez la colonne « Traduction »."))
            return
        try:
            langue.dossier_essais().mkdir(parents=True, exist_ok=True)
            langue.fichier_essai(code).write_text(json.dumps(textes, ensure_ascii=False, indent=1), encoding="utf-8")
        except OSError as e:
            QMessageBox.warning(d, tr("Traduction"), str(e))
            return
        retirer.setVisible(True)
        change(code)
        pc = langue.pourcent(textes)
        if ecartes > 0:
            message.setText(tr("Traduction « {langue} » chargée : {pc} % des textes. {n} texte(s) écarté(s), car leurs "
                               "repères entre accolades ne correspondent pas au français. Fermez cette fenêtre, "
                               "cliquez sur OK, puis redémarrez {logiciel} pour la voir.",
                               langue=langue.nom(code), pc=pc, n=ecartes, logiciel=LOGICIEL))
        else:
            message.setText(tr("Traduction « {langue} » chargée : {pc} % des textes. Fermez cette fenêtre, cliquez sur "
                               "OK, puis redémarrez {logiciel} pour la voir.",
                               langue=langue.nom(code), pc=pc, logiciel=LOGICIEL))
        journal_bord.info(f"Traduction en essai chargée ({code}, {pc} %, {ecartes} écarté(s))")

    def faire_retirer():
        if QMessageBox.question(d, tr("Traduction"), tr(
                "Retirer de ce PC les traductions chargées pour essai ? Les langues livrées avec {logiciel} "
                "restent.", logiciel=LOGICIEL)) != QMessageBox.Yes:
            return
        for l in langue.disponibles():
            if l["essai"]:
                langue.fichier_essai(l["code"]).unlink(missing_ok=True)
        retirer.setVisible(_a_des_essais())
        change(None)
        message.setText(tr("Traductions en essai retirées."))

    creer.clicked.connect(faire_creer)
    charger.clicked.connect(faire_charger)
    retirer.clicked.connect(faire_retirer)
    return d


def ouvrir(parent) -> tuple[bool, str | None]:
    """Le même contenu dans une petite fenêtre à part. Renvoie (changé, code) : changé si une traduction en essai a été
    chargée ou retirée (redémarrage à proposer) ; code : la langue chargée (None si on a seulement retiré)."""
    etat = {"change": False, "code": None}

    def change(code):
        etat["change"] = True
        if code:
            etat["code"] = code
    d = QDialog(parent)
    d.setWindowTitle(tr("Traduire dans une autre langue"))
    d.setMinimumWidth(d.fontMetrics().horizontalAdvance("M") * 44)
    v = QVBoxLayout(d)
    v.addWidget(panneau(d, change))
    fermer = QDialogButtonBox(QDialogButtonBox.Close)
    fermer.button(QDialogButtonBox.Close).setText(tr("Fermer"))
    fermer.rejected.connect(d.reject)
    v.addWidget(fermer)
    d.exec()
    return etat["change"], etat["code"]
