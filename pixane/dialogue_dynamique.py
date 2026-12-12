"""Calque > Objet dynamique : convertir le calque choisi, montrer et modifier ses réglages et filtres (voir
calque_dynamique.py). Mélangé à la fenêtre principale (Fenetre), comme ActionsCalques."""
from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMessageBox, QPushButton,
                               QVBoxLayout)

from .fenetre_travail import DialogueTravail
from . import calque_dynamique
from .langue import tr


class DialogueDynamique(DialogueTravail):
    """Liste des réglages et filtres de l'objet dynamique choisi, du premier posé au dernier. Chaque changement est
    une étape d'Annuler, visible tout de suite sur la photo."""

    def __init__(self, fenetre):
        super().__init__(fenetre)
        self.f = fenetre
        self.setWindowTitle(tr("Filtres modifiables"))
        lay = QVBoxLayout(self)
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.info.setObjectName("discret")
        lay.addWidget(self.info)
        self.liste = QListWidget()
        self.liste.itemChanged.connect(self._coche)
        self.liste.itemDoubleClicked.connect(lambda _i: self.modifier())
        self.liste.currentRowChanged.connect(lambda _r: self._boutons())
        lay.addWidget(self.liste, 1)
        ligne = QHBoxLayout()
        self.b_modifier = QPushButton(tr("Modifier…"))
        self.b_modifier.clicked.connect(self.modifier)
        self.b_monter = QPushButton(tr("Monter"))
        self.b_monter.clicked.connect(lambda: self.deplacer(-1))
        self.b_descendre = QPushButton(tr("Descendre"))
        self.b_descendre.clicked.connect(lambda: self.deplacer(1))
        self.b_supprimer = QPushButton(tr("Supprimer"))
        self.b_supprimer.clicked.connect(self.supprimer)
        for b in (self.b_modifier, self.b_monter, self.b_descendre, self.b_supprimer):
            ligne.addWidget(b)
        ligne.addStretch(1)
        fermer = QPushButton(tr("Fermer"))
        fermer.clicked.connect(self.accept)
        ligne.addWidget(fermer)
        lay.addLayout(ligne)
        self.setMinimumWidth(460)
        self.remplir()

    # ------------------------------------------------------------------
    def _dyn(self):
        doc = self.f.doc
        return (doc, doc.actif, calque_dynamique.valide(doc.calque_actif)) if doc else (None, 0, None)

    def remplir(self, choisi: int | None = None):
        doc, _i, d = self._dyn()
        self.liste.blockSignals(True)
        self.liste.clear()
        if d is not None:
            for e in d.etapes:
                it = QListWidgetItem(calque_dynamique.nom_etape(e))
                it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
                it.setCheckState(Qt.Checked if e.get("visible", True) else Qt.Unchecked)
                self.liste.addItem(it)
            self.info.setText(tr("Objet dynamique « {nom} » : décochez pour cacher un filtre, double-clic pour le "
                                 "modifier. Ils s'appliquent dans l'ordre, de haut en bas. Image > Réglages et Filtres "
                                 "en ajoutent.", nom=doc.calque_actif.nom) if d.etapes else
                              tr("Objet dynamique « {nom} » : aucun filtre pour l'instant. Image > Réglages et Filtres "
                                 "sur ce calque s'ajoutent ici et restent modifiables.", nom=doc.calque_actif.nom))
        else:
            self.info.setText(tr("Le calque choisi n'est pas un objet dynamique."))
        self.liste.blockSignals(False)
        if choisi is not None and 0 <= choisi < self.liste.count():
            self.liste.setCurrentRow(choisi)
        elif self.liste.count():
            self.liste.setCurrentRow(self.liste.count() - 1)
        self._boutons()

    def _boutons(self):
        k, n = self.liste.currentRow(), self.liste.count()
        self.b_modifier.setEnabled(0 <= k < n)
        self.b_supprimer.setEnabled(0 <= k < n)
        self.b_monter.setEnabled(0 < k < n)
        self.b_descendre.setEnabled(0 <= k < n - 1)

    def _changer(self, etapes: list, titre: str, choisi: int | None):
        from .fenetre import CommandeEtat
        doc, i, d = self._dyn()
        if d is None:
            return
        avant = doc.etat()
        self.f.historique.push(CommandeEtat(doc, avant, doc.etat_dynamique(i, replace(d, etapes=tuple(etapes))),
                                            titre))
        self.remplir(choisi)

    # ------------------------------------------------------------------
    def _coche(self, it: QListWidgetItem):
        _doc, _i, d = self._dyn()
        k = self.liste.row(it)
        if d is None or not 0 <= k < len(d.etapes):
            return
        etapes = [dict(e) for e in d.etapes]
        etapes[k]["visible"] = it.checkState() == Qt.Checked
        self._changer(etapes, tr("Montrer le filtre") if etapes[k]["visible"] else tr("Cacher le filtre"), k)

    def deplacer(self, sens: int):
        _doc, _i, d = self._dyn()
        k = self.liste.currentRow()
        if d is None or not (0 <= k < len(d.etapes) and 0 <= k + sens < len(d.etapes)):
            return
        etapes = list(d.etapes)
        etapes[k], etapes[k + sens] = etapes[k + sens], etapes[k]
        self._changer(etapes, tr("Ordre des filtres"), k + sens)

    def supprimer(self):
        _doc, _i, d = self._dyn()
        k = self.liste.currentRow()
        if d is None or not 0 <= k < len(d.etapes):
            return
        etapes = list(d.etapes)
        del etapes[k]
        self._changer(etapes, tr("Supprimer le filtre"), min(k, len(etapes) - 1))

    def modifier(self):
        """Rouvre les réglages du filtre choisi, avec un aperçu de tout l'objet recalculé."""
        doc, index, d = self._dyn()
        k = self.liste.currentRow()
        if d is None or not 0 <= k < len(d.etapes):
            return
        if self.f.modifier_etape_dynamique(k):
            self.remplir(k)


class ActionsDynamique:
    """Commandes du menu Calque > Objet dynamique (mélangées à la fenêtre principale)."""

    def convertir_dynamique(self):
        from .document import vectoriel
        titre = tr("Convertir en objet dynamique")
        if not self.doc or not self._verifier_verrou(titre):
            return
        c = self.doc.calque_actif
        if calque_dynamique.valide(c) is not None:
            self.filtres_dynamiques()
            return
        if c.special or c.texte is not None or vectoriel(c):
            QMessageBox.information(self, titre, tr(
                "Choisissez un calque d'image. Un texte, une forme, un pinceau modifiable ou un remplissage le sont "
                "déjà à leur façon (Calque > clic droit > Convertir en image d'abord, si vous voulez des filtres "
                "modifiables dessus)."))
            return
        self._commande_calques(self.doc.etat_convertir_dynamique(self.doc.actif), titre)
        self.statusBar().showMessage(tr("« {nom} » est un objet dynamique : Image > Réglages et Filtres restent "
                                        "modifiables (Calque > Objet dynamique > Filtres modifiables…).",
                                        nom=self.doc.calque_actif.nom), 8000)

    def filtres_dynamiques(self):
        if not self.doc:
            return
        if calque_dynamique.valide(self.doc.calque_actif) is None:
            QMessageBox.information(self, tr("Filtres modifiables"), tr(
                "Le calque choisi n'est pas un objet dynamique : Calque > Objet dynamique > Convertir en objet "
                "dynamique d'abord."))
            return
        DialogueDynamique(self).exec()

    def dynamique_en_image(self):
        if self.doc and calque_dynamique.valide(self.doc.calque_actif) is not None \
                and self._verifier_verrou(tr("Convertir en image")):
            self._commande_calques(self.doc.etat_en_pixels(self.doc.actif), tr("Convertir en image"))

    def modifier_etape_dynamique(self, k: int) -> bool:
        """Les réglages de l'étape k de l'objet dynamique choisi, rouverts avec leurs valeurs ; aperçu en direct de
        tout l'objet recalculé. True si changé."""
        from . import ajustements, filtres
        from .dialogues_reglage import PANNEAUX, DialogueReglage, PanneauFiltre
        from .fenetre import CommandeEtat, Tache
        doc = self.doc
        index, c = doc.actif, doc.calque_actif
        d = calque_dynamique.valide(c)
        if d is None or not 0 <= k < len(d.etapes):
            return False
        e = d.etapes[k]
        if e["genre"] == "reglage":
            titre = ajustements.nom(e["type"])
            neutres = ajustements.defaut(e["type"])
            panneau = PANNEAUX[e["type"]](dict(e["params"]), self._histo_calque())
        else:
            titre = filtres.noms().get(e["type"], e["type"])
            neutres = filtres.defauts(e["type"])
            panneau = PanneauFiltre(e["type"], dict(e["params"]), {})
        avant, modifie = doc.etat(), doc.modifie
        dlg = DialogueReglage(self, titre, tr("Filtre de l'objet dynamique « {nom} » : la photo montre tout l'objet "
                                              "recalculé.", nom=c.nom), panneau, neutres)
        dlg.adjustSize()
        coin = self.mapToGlobal(self.rect().topRight())
        dlg.move(coin.x() - dlg.width() - 20, coin.y() + 110)
        suivi = {"occupe": False, "attente": None, "ouvert": True}
        W, H = doc.taille()

        def avec(p):
            etapes = [dict(x) for x in d.etapes]
            etapes[k] = dict(etapes[k], params=p)
            return replace(d, etapes=tuple(etapes))

        def calculer(p):
            if suivi["occupe"]:
                suivi["attente"] = p
                return
            if p is None:
                if suivi["ouvert"]:
                    doc.apercu_calque(index, c.image)
                return
            suivi["occupe"] = True
            t = Tache(lambda _progres: calque_dynamique.calque(c, avec(p), W, H).image)
            t.fini.connect(lambda img: fini(img))
            t.echec.connect(lambda _m: fini(None))
            suivi["tache"] = t
            t.lancer()

        def fini(img):
            suivi["occupe"] = False
            if suivi["ouvert"] and img is not None:
                doc.apercu_calque(index, img)
            if suivi["attente"] is not None:
                p2, suivi["attente"] = suivi["attente"], None
                calculer(p2)

        dlg.change.connect(calculer)
        ok = dlg.exec() == QDialog.Accepted
        suivi["ouvert"] = False
        p = dlg.valeurs()
        dlg.fermer()
        doc.appliquer_etat(avant)
        doc.modifie = modifie
        if not ok or p == e["params"]:
            return False
        self.historique.push(CommandeEtat(doc, avant, doc.etat_dynamique(index, avec(p)),
                                          tr("Modifier : {filtre}", filtre=titre)))
        return True
