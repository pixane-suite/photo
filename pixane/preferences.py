"""Édition > Préférences… (Ctrl+,) : tous les réglages durables de Pixane Photo au même endroit, en onglets.
Rien n'est appliqué avant OK : la fenêtre rend les valeurs choisies (valeurs()) et la fenêtre principale les applique
avec les mêmes fonctions que les menus, qui restent (Affichage, IA, Aide). Mêmes clés de réglage que les menus.
Même fenêtre que TwinPanel, Pixane Video et Pixane Motion (rubriques à gauche, libellés au-dessus des champs,
petite note grise en bas de chaque page)."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QCompleter, QDialog, QDialogButtonBox, QFileDialog,
                               QFontComboBox, QFormLayout, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                               QPushButton,
                               QSpinBox, QVBoxLayout, QWidget)

from .fenetre_travail import DialogueTravail
from . import astuces, langue, pages_options, theme
from .langue import tr

ANNULATIONS = 100                    # étapes d'annulation par image, au départ

MINUTES_RECUPERATION = (1, 3, 5, 10, 0)          # 0 : jamais
TAILLES_ICONES = (18, 22, 28, 36)


def texte_echelle(pc: int) -> str:
    """Même libellé que le menu Affichage > Taille de l'interface."""
    return {75: tr("{n} % (très compacte)", n=pc), 85: tr("{n} % (compacte, petits écrans)", n=pc),
            100: tr("{n} % (normale)", n=pc)}.get(pc, f"{pc} %")


def textes_icones() -> dict[int, str]:
    return {18: tr("Petites"), 22: tr("Normales"), 28: tr("Grandes"), 36: tr("Très grandes")}


def _liste(choix, actuel) -> QComboBox:
    """Liste déroulante de (valeur, texte), avec la valeur actuelle choisie."""
    b = QComboBox()
    for v, t in choix:
        b.addItem(t, v)
    i = b.findData(actuel)
    b.setCurrentIndex(max(0, i))
    return b


def _note(texte: str) -> QLabel:
    n = QLabel(texte)
    n.setObjectName("discret")
    n.setWordWrap(True)
    return n


def _onglet(note: str) -> tuple[QWidget, QFormLayout]:
    """Contenu d'une page (à la façon de TwinPanel : libellé au-dessus de chaque champ), avec sa note grise en bas."""
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    form = pages_options.formulaire()
    lay.addLayout(form)
    lay.addWidget(_note(note))
    return w, form


def dossier_moteur() -> str | None:
    """Dossier de ComfyUI utilisé par Pixane Photo (None : pas trouvé)."""
    try:
        from .moteur import trouver_comfyui
        d = trouver_comfyui()
    except Exception:
        return None
    return str(d["dir"]) if d else None


class DialoguePreferences(DialogueTravail):
    def __init__(self, fenetre):
        super().__init__(fenetre)
        self.f = fenetre
        r = fenetre.reglages
        self.setWindowTitle(tr("Préférences"))
        lay = QVBoxLayout(self)
        # comme TwinPanel : les rubriques en liste à gauche, la page à droite
        self.onglets = pages_options.rubriques(self, lay)

        # ---- Affichage
        from .__main__ import ECHELLES
        w, form = _onglet(tr("La langue et la taille de l'interface changent au prochain démarrage ; le reste, police "
                             "et taille du texte comprises, tout de suite. Ces réglages sont aussi dans le menu "
                             "Affichage."))
        self.langue = QComboBox()
        self.traduction_chargee = False      # traduction en essai chargée ou retirée : redémarrage à proposer
        self._remplir_langues(r.value("langue", langue.AUTO))
        form.addRow(tr("Langue"), self.langue)
        from . import traduire_langue
        form.addRow(pages_options.depliable(
            tr("Traduire {logiciel} dans une autre langue", logiciel="Pixane Photo"),
            traduire_langue.panneau(self, self._traduction_changee), self))
        self.theme = _liste(((theme.AUTO, tr("Comme Windows")), (theme.CLAIR, tr("Clair")),
                             (theme.SOMBRE, tr("Sombre"))), fenetre.mode_theme)
        form.addRow(tr("Thème"), self.theme)
        # police et taille du texte, côte à côte (comme TwinPanel), appliquées tout de suite
        self.police = QFontComboBox()
        self.police.setEditable(True)
        self.police.setCurrentIndex(-1)
        self.police.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.police.setMinimumContentsLength(12)
        self.police.lineEdit().setPlaceholderText(tr("Segoe UI, celle de Pixane"))
        self.police.setEditText(theme.police())
        self.police.completer().setFilterMode(Qt.MatchContains)
        self.police.completer().setCompletionMode(QCompleter.PopupCompletion)
        self.taille_texte = QSpinBox()
        self.taille_texte.setRange(9, 28)
        self.taille_texte.setValue(theme.taille_texte())
        grille_texte = QGridLayout()
        lp = QLabel(tr("Police (vide : Segoe UI, celle de Pixane)"))
        lp.setWordWrap(True)      # grand texte : passe à la ligne plutôt que de toucher « Taille »
        grille_texte.addWidget(lp, 0, 0, Qt.AlignBottom)
        grille_texte.addWidget(QLabel(tr("Taille")), 0, 1, Qt.AlignBottom)
        grille_texte.addWidget(self.police, 1, 0)
        grille_texte.addWidget(self.taille_texte, 1, 1)
        grille_texte.setColumnStretch(0, 1)
        grille_texte.setColumnMinimumWidth(1, self.fontMetrics().horizontalAdvance("M") * 8)
        form.addRow(grille_texte)
        self.echelle = _liste([(pc, texte_echelle(pc)) for pc in ECHELLES], fenetre._echelle_reglee())
        form.addRow(tr("Taille de l'interface (en plus de celle de Windows)"), self.echelle)
        self.icones = _liste(list(textes_icones().items()), fenetre._taille_icones())
        form.addRow(tr("Taille des icônes des outils"), self.icones)
        self.barre_rapide = QCheckBox(tr("Barre d'accès rapide"))
        self.barre_rapide.setChecked(fenetre.a_barre_rapide.isChecked())
        form.addRow(self.barre_rapide)
        self.grille = QSpinBox()
        self.grille.setRange(2, 5000)
        self.grille.setSuffix(" px")
        self.grille.setValue(fenetre.canevas.pas_grille)
        form.addRow(tr("Écart de la grille"), self.grille)
        pages_options.ajouter(self.onglets, w, tr("Affichage"))

        # ---- Fonctions installées (options de l'installateur, modifiables ici)
        w, form = _onglet(tr("Fonctions choisies à l'installation. Décochée, une fonction ne prend plus de place ni "
                             "de temps. Aussi dans le menu Affichage."))
        self.polices = QCheckBox(tr("Recherche de police semblable"))
        self.polices.setChecked(fenetre.a_option_polices.isChecked())
        self.polices.setToolTip(fenetre.a_option_polices.toolTip())
        form.addRow(self.polices)
        self.google = QCheckBox(tr("Polices gratuites Google Fonts (police semblable)"))
        self.google.setChecked(fenetre.a_option_google.isChecked())
        self.google.setToolTip(fenetre.a_option_google.toolTip())
        self.google.setEnabled(self.polices.isChecked())
        self.polices.toggled.connect(self.google.setEnabled)
        form.addRow(self.google)
        self.b_maj_google = QPushButton(tr("Mettre à jour les polices Google maintenant"))
        self.b_maj_google.setToolTip(tr("Sinon, c'est fait tout seul tous les 30 jours : nouvelles polices et polices "
                                        "modifiées téléchargées, polices retirées de Google Fonts effacées."))
        self.b_maj_google.clicked.connect(fenetre.maj_polices_google)
        self.b_maj_google.setEnabled(fenetre.a_option_google.isChecked())
        self.google.toggled.connect(lambda v: self.b_maj_google.setEnabled(v and fenetre.a_option_google.isChecked()))
        form.addRow(self.b_maj_google)
        self.orthographe = QCheckBox(tr("Orthographe et césure"))
        self.orthographe.setChecked(fenetre.a_option_orthographe.isChecked())
        self.orthographe.setToolTip(fenetre.a_option_orthographe.toolTip())
        form.addRow(self.orthographe)
        b = QPushButton(tr("Langues de l'orthographe…"))
        b.clicked.connect(fenetre.langues_orthographe)
        self.orthographe.toggled.connect(b.setEnabled)
        b.setEnabled(self.orthographe.isChecked())
        self.b_langues = b
        form.addRow(b)
        pages_options.ajouter(self.onglets, w, tr("Fonctions installées"))

        # ---- Intelligence artificielle
        w, form = _onglet(tr("Le moteur IA (ComfyUI) fait tous les calculs de l'IA sur ce PC. Ces réglages sont "
                             "aussi dans le menu IA."))
        self.nouveau_calque = QCheckBox(tr("Mettre les résultats dans un nouveau calque"))
        self.nouveau_calque.setChecked(fenetre.a_ia_nouveau_calque.isChecked())
        self.nouveau_calque.setToolTip(fenetre.a_ia_nouveau_calque.toolTip())
        form.addRow(self.nouveau_calque)
        self.pleine = QCheckBox(tr("Agrandir l'image : en pleine définition"))
        self.pleine.setChecked(fenetre.barre_agrandir.pleine.isChecked())
        form.addRow(self.pleine)
        self.analyse = QCheckBox(tr("Effacer : analyser d'abord la zone (ombre, bord oublié)"))
        self.analyse.setChecked(fenetre.reglages.value("analyse_effacer", True, type=bool))
        self.analyse.setToolTip(tr("Avant Effacer, Pixane Photo cherche l'ombre de l'objet et un bord de l'objet "
                                   "resté hors de la zone peinte, les montre en couleur et propose de les ajouter."))
        form.addRow(self.analyse)
        self.astuces = QCheckBox(tr("Astuces pendant les calculs"))
        self.astuces.setChecked(fenetre.reglages.value(astuces.CLE, True, type=bool))
        self.astuces.setToolTip(tr("Montre des conseils dans la fenêtre de calcul de l'IA, l'un après l'autre."))
        form.addRow(self.astuces)
        # puissance : un seul choix pour toute la Suite (12/12/2026)
        from . import puissance
        noms = {"minimum": tr("Minimum"), "normal": tr("Normal"), "maximum": tr("Maximum")}
        self.puissance = QComboBox()
        self.puissance.addItem(tr("Automatique (ce PC → {niveau})", niveau=noms[puissance.conseille()]), "auto")
        for cle, nom in noms.items():
            self.puissance.addItem(nom, cle)
        self.puissance.setCurrentIndex(max(0, self.puissance.findData(puissance.lire())))
        self.puissance_note = QLabel()
        self.puissance_note.setObjectName("discret")
        self.puissance_note.setWordWrap(True)
        explications = {
            "minimum": tr("⚠ Les calculs prennent environ deux fois plus de temps, parfois plus. Le processeur et la carte "
                          "graphique sont limités : le PC reste utilisable, chauffe moins et fait moins de bruit."),
            "normal": tr("Les calculs vont à pleine vitesse, mais laissent passer les autres logiciels d'abord."),
            "maximum": tr("⚠ Le plus rapide, mais les autres logiciels peuvent ramer pendant un calcul. Le PC chauffe et "
                          "ses ventilateurs s'entendent."),
        }

        def expliquer():
            n = self.puissance.currentData()
            self.puissance_note.setText(explications[puissance.conseille() if n == "auto" else n])
        self.puissance.currentIndexChanged.connect(expliquer)
        expliquer()
        self.puissance.setToolTip(tr("Le même choix vaut pour Pixane Photo et Pixane Video, qui partagent le moteur IA. "
                                     "Il change tout de suite, même pendant un calcul. La mémoire vive utilisée reste "
                                     "presque la même."))
        form.addRow(tr("Puissance de l'IA"), self.puissance)
        form.addRow(self.puissance_note)
        # mémoire vive : PC avec 16 Go (09/12/2026)
        from . import memoire
        ram = memoire.ram_go()
        peu = memoire.peu_de_memoire()
        self.memoire = QComboBox()
        self.memoire.addItem(tr("Automatique (ce PC : {ram} Go → {mode})", ram=round(ram) if ram else "?",
                                mode=tr("réduite") if peu else tr("normale")), "auto")
        self.memoire.addItem(tr("Normale (les modèles restent chargés : plus rapide)"), "normale")
        self.memoire.addItem(tr("Réduite (pour les PC avec 16 Go de mémoire vive)"), "reduite")
        self.memoire.setCurrentIndex(max(0, self.memoire.findData(fenetre.reglages.value(memoire.CLE_MODE, "auto"))))
        self.memoire.setToolTip(tr("En mode réduit, le moteur IA ne garde pas les modèles en mémoire entre deux "
                                   "calculs : un peu plus lent, mais il ne remplit pas la mémoire vive. Change au "
                                   "prochain démarrage du moteur IA."))
        form.addRow(tr("Mémoire du moteur IA"), self.memoire)
        self.fond_version = QComboBox()
        self.fond_version.addItem(tr("Automatique (légère sous 24 Go de mémoire vive)"), "auto")
        from .installation_moteur import ELEMENTS_FOND, FOND_LEGER, go
        self.fond_version.addItem(tr("Normale ({taille}, la plus précise)", taille=go(ELEMENTS_FOND[0][4])), "normale")
        self.fond_version.addItem(tr("Légère ({taille}, pour les PC avec 16 Go)", taille=go(FOND_LEGER[4])), "legere")
        if memoire.carte_go() >= memoire.CARTE_MAXIMALE:     # seulement avec une grosse carte graphique
            from .installation_moteur import FOND_MAXIMAL
            self.fond_version.addItem(tr("Qualité maximale ({taille}, cartes graphiques de 16 Go et plus)",
                                         taille=go(FOND_MAXIMAL[4])), "maximale")
        self.fond_version.setCurrentIndex(max(0, self.fond_version.findData(
            fenetre.reglages.value(memoire.CLE_FOND, "auto"))))
        self.fond_version.setToolTip(tr("Version de Qwen-Image-Edit utilisée par « Récupérer le fond » et « Supprimer "
                                        "les personnes ». Si elle n'est pas encore installée, « Installer ou compléter "
                                        "le moteur IA » la propose."))
        form.addRow(tr("Récupérer le fond"), self.fond_version)
        self.prevenir = QCheckBox(tr("Prévenir quand ce PC a peu de mémoire vive"))
        self.prevenir.setChecked(fenetre.reglages.value(memoire.CLE_PREVENIR, True, type=bool))
        form.addRow(self.prevenir)
        # pilote par un assistant IA (comme Pixane Video, 16/12/2026)
        from . import assistant
        self.assistant = QCheckBox(tr("Laisser un assistant IA piloter Pixane Photo"))
        self.assistant.setChecked(fenetre.reglages.value(assistant.CLE, False, type=bool))
        self.assistant.setToolTip(tr("Un assistant IA installé sur ce PC (Claude, Codex, Gemini CLI, LM Studio…) peut lire l'image "
                                     "et faire des retouches à votre demande. Seulement depuis cet ordinateur, avec une "
                                     "clé tirée au hasard ; chaque changement peut être annulé ou refusé."))
        form.addRow(self.assistant)
        self.dossier_claude = QLineEdit(str(assistant.dossier_claude_code(r)))
        self.dossier_claude.setToolTip(tr("Claude Code s'ouvre toujours dans ce dossier, quelle que soit l'image ouverte : il "
                                          "y retrouve sa mémoire, ses consignes et ses conversations"))
        b_dossier = QPushButton(tr("Parcourir…"))
        b_dossier.clicked.connect(self._choisir_dossier_claude)
        ligne = QHBoxLayout()
        ligne.addWidget(self.dossier_claude, 1)
        ligne.addWidget(b_dossier)
        form.addRow(tr("Dossier de Claude Code"), ligne)
        b_copier = QPushButton(tr("Copier le texte d'installation"))
        b_copier.setToolTip(tr("Texte à suivre pour brancher vous-même un assistant (Claude, Codex, Gemini CLI, LM Studio, autre)"))

        def copier():
            QApplication.clipboard().setText(assistant.texte_installation())
            b_copier.setText(tr("Copié !"))
        b_copier.clicked.connect(copier)

        def brancher(titre, faire):
            QApplication.setOverrideCursor(Qt.WaitCursor)        # « claude » répond en quelques secondes
            try:
                ok, message = faire()
            finally:
                QApplication.restoreOverrideCursor()
            if ok and not self.assistant.isChecked():
                self.assistant.setChecked(True)
                message += "\n\n" + tr("La case « Laisser un assistant IA piloter Pixane Photo » vient d'être cochée : "
                                       "validez les Préférences avec OK.")
            (QMessageBox.information if ok else QMessageBox.warning)(self, titre, message)
        b_code = QPushButton(tr("Brancher à Claude Code"))
        b_code.setToolTip(tr("Inscrit Pixane Photo dans Claude Code, pour tous les dossiers (remplace un ancien "
                             "branchement)"))
        b_code.clicked.connect(lambda: brancher(tr("Brancher à Claude Code"), assistant.brancher_claude_code))
        b_bureau = QPushButton(tr("Brancher à Claude Desktop"))
        b_bureau.setToolTip(tr("Ajoute Pixane Photo dans la configuration de Claude Desktop (le reste est gardé)"))
        b_bureau.clicked.connect(lambda: brancher(tr("Brancher à Claude Desktop"), assistant.brancher_claude_desktop))
        ligne = QHBoxLayout()
        ligne.addWidget(b_code)
        ligne.addWidget(b_bureau)
        ligne.addStretch(1)
        form.addRow(ligne)
        ligne = QHBoxLayout()
        for nom, titre, faire in (("Codex", tr("Brancher à Codex"), assistant.brancher_codex),
                                  ("Gemini CLI", tr("Brancher à Gemini CLI"), assistant.brancher_gemini),
                                  ("LM Studio", tr("Brancher à LM Studio"), assistant.brancher_lm_studio)):
            b_autre = QPushButton(titre)
            b_autre.setToolTip(tr("Ajoute Pixane Photo dans la configuration de {assistant} (le reste est gardé)",
                                  assistant=nom))
            b_autre.clicked.connect(lambda _=False, t=titre, f=faire: brancher(t, f))
            ligne.addWidget(b_autre)
        ligne.addStretch(1)
        form.addRow(ligne)
        form.addRow(b_copier)
        d = dossier_moteur()
        moteur = QLabel(d or tr("pas trouvé"))
        moteur.setWordWrap(True)
        moteur.setTextInteractionFlags(Qt.TextSelectableByMouse)
        form.addRow(tr("Moteur IA"), moteur)
        b = QPushButton(tr("Installer ou compléter le moteur IA…"))
        b.clicked.connect(fenetre.installer_moteur)
        form.addRow(b)
        pages_options.ajouter(self.onglets, w, tr("Intelligence artificielle"))

        # ---- Enregistrement
        w, form = _onglet(tr("Copie de récupération : si Pixane Photo se ferme mal (panne, plantage), les photos "
                             "modifiées sont proposées au démarrage suivant."))
        try:
            minutes = int(float(r.value("recuperation_minutes", 3)))
        except (TypeError, ValueError):
            minutes = 3
        self.recuperation = _liste([(m, tr("Toutes les {n} min", n=m)) for m in MINUTES_RECUPERATION if m]
                                   + [(0, tr("Jamais"))], minutes)
        form.addRow(tr("Copie de récupération"), self.recuperation)
        self.annulations = QSpinBox()
        self.annulations.setRange(10, 1000)
        self.annulations.setSingleStep(10)
        try:
            self.annulations.setValue(int(float(r.value("annulations", ANNULATIONS))))
        except (TypeError, ValueError):
            self.annulations.setValue(ANNULATIONS)
        self.annulations.setSuffix(" " + tr("étapes"))
        form.addRow(tr("Annuler (Ctrl+Z)"), self.annulations)
        form.addRow(_note(tr("Nombre d'étapes que l'on peut annuler, par image (100 au départ). Plus il est grand, "
                                 "plus Pixane garde de mémoire. Compte pour les images ouvertes ensuite, et pour "
                                 "celles qui n'ont encore rien à annuler.")))
        ligne = QHBoxLayout()
        self.dossier = QLineEdit(str(r.value("dossier", str(Path.home() / "Pictures"))))
        b = QPushButton(tr("Parcourir…"))
        b.clicked.connect(self._choisir_dossier)
        ligne.addWidget(self.dossier, 1)
        ligne.addWidget(b)
        form.addRow(tr("Dossier des images"), ligne)
        form.addRow(_note(tr("Proposé pour ouvrir et enregistrer une nouvelle image ; il suit le dernier dossier "
                                 "utilisé.")))
        pages_options.ajouter(self.onglets, w, tr("Enregistrement"))

        # ---- Mises à jour
        w, form = _onglet(tr("Pixane Photo regarde sur GitHub s'il existe une version plus récente ; il ne "
                             "télécharge rien sans te demander. Aussi dans le menu Aide."))
        self.maj = QCheckBox(tr("Vérifier les mises à jour au démarrage"))
        self.maj.setChecked(fenetre.a_maj_auto.isChecked())
        form.addRow(self.maj)
        b = QPushButton(tr("Rechercher une mise à jour…"))
        b.clicked.connect(lambda: fenetre.verifier_maj(False))
        form.addRow(b)
        pages_options.ajouter(self.onglets, w, tr("Mises à jour"))

        try:
            self.onglets.setCurrentIndex(int(r.value("preferences/onglet", 0)))
        except (TypeError, ValueError):
            pass
        self.onglets.currentChanged.connect(lambda i: r.setValue("preferences/onglet", i))
        boutons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        boutons.accepted.connect(self.accept)
        boutons.rejected.connect(self.reject)
        lay.addWidget(boutons)
        # taille de TwinPanel (1060 × 720 en points de texte), sans dépasser l'écran ; les pages défilent
        fm = self.fontMetrics()
        ecran = (fenetre.screen() if fenetre is not None else QGuiApplication.primaryScreen()).availableGeometry()
        self.setMinimumSize(min(fm.horizontalAdvance("M") * 64, ecran.width()), min(fm.height() * 30, ecran.height()))
        self.resize(min(fm.horizontalAdvance("M") * 84, ecran.width() - fm.height() * 2),
                    min(fm.height() * 44, ecran.height() - fm.height() * 3))
        pages_options.ajuster_largeur(self, self.onglets)

    def _choisir_dossier(self):
        d = QFileDialog.getExistingDirectory(self, tr("Dossier des images"), self.dossier.text())
        if d:
            self.dossier.setText(str(Path(d)))

    def _choisir_dossier_claude(self):
        d = QFileDialog.getExistingDirectory(self, tr("Dossier de Claude Code"), self.dossier_claude.text())
        if d:
            self.dossier_claude.setText(str(Path(d)))

    def _remplir_langues(self, choix: str):
        self.langue.clear()
        self.langue.addItem(tr("Comme Windows"), langue.AUTO)
        for l in langue.disponibles():
            self.langue.addItem(langue.libelle(l), l["code"])
        self.langue.setCurrentIndex(max(0, self.langue.findData(choix)))

    def _traduction_changee(self, code):
        """Traduction en essai chargée (son code) ou retirée (None) : redémarrage à proposer."""
        self.traduction_chargee = True
        self._remplir_langues(code or self.langue.currentData())

    def valeurs(self) -> dict:
        return {"theme": self.theme.currentData(), "langue": self.langue.currentData(),
                "police": self.police.currentText().strip(), "taille_texte": self.taille_texte.value(),
                "traduction_chargee": self.traduction_chargee,
                "echelle": self.echelle.currentData(), "icones": self.icones.currentData(),
                "barre_rapide": self.barre_rapide.isChecked(), "grille": self.grille.value(),
                "polices": self.polices.isChecked(), "orthographe": self.orthographe.isChecked(),
                "google": self.google.isChecked(),
                "nouveau_calque": self.nouveau_calque.isChecked(), "pleine": self.pleine.isChecked(),
                "analyse": self.analyse.isChecked(), "astuces": self.astuces.isChecked(),
                "memoire": self.memoire.currentData(), "puissance": self.puissance.currentData(), "fond_version": self.fond_version.currentData(),
                "prevenir": self.prevenir.isChecked(), "assistant": self.assistant.isChecked(),
                "dossier_claude": self.dossier_claude.text().strip(),
                "recuperation": self.recuperation.currentData(), "dossier": self.dossier.text().strip(),
                "annulations": self.annulations.value(),
                "maj": self.maj.isChecked()}
