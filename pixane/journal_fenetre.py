"""Aide > Journal de fonctionnement… : les lignes des 60 derniers jours (la plus récente en haut), des cases pour choisir
ce qu'on voit, le mode dépannage et « Signaler un bug… » (fiche préparée, page « New issue » de GitHub ouverte ; rien
n'est envoyé par le logiciel). Même fenêtre que dans Pixane Video et Pixane Motion (src/journal_bord_qt.cpp)."""
import os
import re
import threading
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from PySide6.QtCore import QDateTime, QLocale, QObject, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QFont, QGuiApplication, QKeySequence, QPalette, QShortcut
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QGridLayout, QHBoxLayout, QLabel,
                               QLineEdit, QMessageBox, QPlainTextEdit, QPushButton, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout)

from . import journal_bord
from .langue import tr

MAX_LIGNES = 300
MAX_ADRESSE = 6000
_JOUR = re.compile(r"^(.+)-\d{4}-\d{2}-\d{2}\.log$")


def nom_partie(p: str) -> str:
    return {"Program": tr("Programme"), "Project": tr("Images"), "Export": tr("Exportation"), "AI": tr("IA"),
            "Assistant": tr("Assistant IA"), "Update": tr("Mises à jour"),
            "Media": tr("Lecture et médias")}.get(p, p)


def lire(ligne: str):
    """(heure, partie, niveau, texte) d'une ligne du journal, ou None si elle n'a pas la bonne forme."""
    p = ligne.split("\t", 3)
    if len(p) != 4 or p[1] not in journal_bord.PARTIES or p[2] not in journal_bord.NIVEAUX:
        return None
    try:
        t = datetime.strptime(p[0], "%Y-%m-%d %H:%M:%S.%f")
    except ValueError:
        return None
    return t, p[1], p[2], p[3].strip()


def format_ligne(l) -> str:
    return f"{l[0]:%Y-%m-%d %H:%M:%S}.{l[0].microsecond // 1000:03d}\t{l[1]}\t{l[2]}\t{l[3]}"


def du_logiciel(nom: str, debuts) -> bool:
    m = _JOUR.match(nom)
    return bool(m) and m[1].lower() in (d.lower() for d in debuts)


# ---------------------------------------------------------------- fiche de bug
def _cellule(t: str) -> str:
    return str(t).replace("|", "/").replace("\r", " ").replace("\n", " ")


def titre(logiciel: dict) -> str:
    return tr("[Bug] {nom} {version} : ", nom=logiciel["nom"], version=logiciel["version"])


def corps(logiciel: dict, environnement, reglages, lignes, total: int, note: str = "") -> str:
    b = []

    def section(t, aide=None):
        b.append(f"### {t}\n")
        if aide:
            b.append(f"<!-- {aide} -->\n")
    section(tr("Résumé"), tr("En une ou deux phrases : quel est le problème ?"))
    b.append("\n\n")
    section(tr("Étapes pour reproduire"), tr("Ce que vous avez fait, dans l'ordre, pour que le problème arrive."))
    b.append("1. \n2. \n3. \n\n")
    section(tr("Résultat obtenu"), tr("Ce qui s'est passé (message affiché, fenêtre figée, fichier manquant…)."))
    b.append("\n\n")
    section(tr("Résultat attendu"), tr("Ce qui aurait dû se passer."))
    b.append("\n\n")
    section(tr("Fréquence"), tr("Cochez une case en mettant un x entre les crochets : [x]"))
    for case in (tr("À chaque fois"), tr("Parfois"), tr("Une seule fois pour l'instant")):
        b.append(f"- [ ] {case}\n")
    b.append("\n")
    section(tr("Environnement"))
    b.append(f"| {tr('Élément')} | {tr('Valeur')} |\n|---|---|\n")
    b.append(f"| {tr('Version')} | {_cellule(logiciel['nom'] + ' ' + logiciel['version'])} |\n")
    b.append(f"| {tr('Système')} | {_cellule(journal_bord.texte_systeme())} |\n")
    for nom, valeur in environnement:
        b.append(f"| {_cellule(nom)} | {_cellule(valeur)} |\n")
    b.append("\n")
    section(tr("Réglages modifiés"))
    if not reglages:
        b.append(tr("Aucun : réglages d'origine.") + "\n")
    else:
        b.append(f"<details><summary>{tr('{n} réglage(s) enregistré(s)', n=len(reglages))}</summary>\n\n```\n"
                 + "\n".join(reglages) + "\n```\n</details>\n")
    b.append("\n")
    section(tr("Journal de fonctionnement"))
    if note:
        b.append(f"> {note}\n\n")
    if not lignes:
        b.append(tr("Aucune ligne.") + "\n")
    else:
        erreurs = sum(1 for l in lignes if l[2] == "Error")
        b.append("<details><summary>" + tr("{n} ligne(s), dont {e} erreur(s)", n=len(lignes), e=erreurs))
        if total > len(lignes):
            b.append(tr(" (les {n} plus récentes sur {t})", n=len(lignes), t=total))
        b.append("</summary>\n\n```\n" + "".join(format_ligne(l) + "\n" for l in lignes) + "```\n</details>\n")
    b.append("\n")
    section(tr("Vérification"))
    b.append("- [ ] " + tr("J'ai relu cette fiche : elle ne contient rien que je ne veux pas rendre public (une Issue "
                           "est visible par tous).") + "\n\n<sub>"
             + tr("Fiche préparée par {nom} (Aide > Journal de fonctionnement). Aucun chemin, nom de fichier, adresse "
                  "ni nom de PC n'est écrit dans le journal.", nom=logiciel["nom"]) + "</sub>\n")
    return "".join(b)


def adresse(logiciel: dict, texte: str) -> str:
    return (f"https://github.com/{logiciel['depot']}/issues/new?title={quote(titre(logiciel), safe='')}"
            f"&body={quote(texte, safe='')}")


def adresse_courte(logiciel, environnement, reglages, lignes, total):
    """(adresse, entière) : si la fiche est trop longue pour l'adresse, seules les dernières lignes du journal y sont."""
    complete = corps(logiciel, environnement, reglages, lignes, total)
    url = adresse(logiciel, complete)
    if len(url) <= MAX_ADRESSE:
        return url, True
    note = tr("Journal raccourci : seules les dernières lignes sont ici. La fiche complète est dans le presse-papiers : "
              "remplacez toute cette fiche en la collant avec Ctrl+V, avant de la remplir.")
    bas, haut = 0, len(lignes)
    while bas < haut:
        milieu = (bas + haut + 1) // 2
        if len(adresse(logiciel, corps(logiciel, environnement, reglages, lignes[len(lignes) - milieu:], total,
                                       note))) <= MAX_ADRESSE:
            bas = milieu
        else:
            haut = milieu - 1
    return adresse(logiciel, corps(logiciel, environnement, reglages, lignes[len(lignes) - bas:], total, note)), False


def environnement_complet(logiciel: dict) -> list:
    e = [(tr("Installation"), tr("installé (installateur Windows)") if journal_bord.installation() == "installé"
          else tr("autre (compilé ou copié)"))]
    from PySide6 import __version__ as pyside
    e.append((tr("Interface"), f"Qt {pyside}"))
    if logiciel.get("environnement"):
        e += logiciel["environnement"]()
    ecran = QGuiApplication.primaryScreen()
    if ecran:
        e.append((tr("Mise à l'échelle"), tr("écran {p} %", p=round(ecran.devicePixelRatio() * 100))))
    e.append((tr("Carte graphique"), journal_bord.cartes_graphiques()))
    e.append((tr("Mémoire du PC"), f"{journal_bord.memoire_go():.1f} Go"))
    e.append((tr("Mémoire utilisée"), journal_bord.memoire_utilisee()))
    e.append((tr("Mode dépannage"), tr("activé") if journal_bord.detail_actif() else tr("arrêté")))
    return e


# ---------------------------------------------------------------- fenêtre
class _Lecture(QObject):
    fini = Signal(list, dict)


class FenetreJournal(QDialog):
    def __init__(self, parent, logiciel: dict):
        """logiciel : nom, version, depot (« pixane-suite/photo »), fichiers (débuts des noms de journaux),
        parties (montrées), environnement (fonction), reglages (fonction)."""
        super().__init__(parent)
        self.lg = logiciel
        self.setWindowTitle(tr("Journal de fonctionnement"))
        self.setAttribute(Qt.WA_DeleteOnClose)
        em = self.fontMetrics().horizontalAdvance("M")
        self.resize(em * 80, self.fontMetrics().height() * 42)
        self.toutes = []
        self.positions = {}

        self.recherche = QLineEdit()
        self.recherche.setPlaceholderText(tr("Rechercher dans le journal…"))
        self.recherche.setClearButtonEnabled(True)
        self.recherche.setMinimumWidth(em * 20)
        self.periode = QComboBox()
        for texte, jours in ((tr("Aujourd'hui"), 0), (tr("7 derniers jours"), 7), (tr("30 derniers jours"), 30),
                             (tr("60 derniers jours (tout)"), 60)):
            self.periode.addItem(texte, jours)
        self.periode.setCurrentIndex(1)
        self.compte = QLabel()
        haut = QHBoxLayout()
        haut.addWidget(self.recherche)
        haut.addWidget(self.periode)
        haut.addWidget(self.compte, 1)

        filtres = QGridLayout()
        filtres.addWidget(QLabel(tr("Afficher :")), 0, 0)
        self.parties = {}
        for i, p in enumerate(logiciel.get("parties", journal_bord.PARTIES)):
            c = QCheckBox(nom_partie(p))
            c.setChecked(True)
            c.toggled.connect(self.remplir)
            self.parties[p] = c
            filtres.addWidget(c, i // 4, 1 + i % 4)
        self.detail = QCheckBox(tr("Détail technique"))
        self.erreurs = QCheckBox(tr("Erreurs seulement"))
        filtres.addWidget(self.detail, 0, 5)
        filtres.addWidget(self.erreurs, 1, 5)
        filtres.setColumnStretch(6, 1)

        self.liste = QTreeWidget()
        self.liste.setHeaderLabels([tr("Date"), tr("Partie"), tr("Ce qui s'est passé")])
        self.liste.setRootIsDecorated(False)
        self.liste.setUniformRowHeights(True)
        self.liste.setAlternatingRowColors(True)
        self.liste.setColumnWidth(0, em * 11)
        self.liste.setColumnWidth(1, em * 10)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setFixedHeight(self.fontMetrics().height() * 6)

        self.depannage = QCheckBox(tr("Mode dépannage : noter aussi le détail technique (jusqu'à la fermeture de "
                                      "{nom})", nom=logiciel["nom"]))
        self.depannage.setChecked(journal_bord.detail_actif())
        note = QLabel(tr("Gardé {j} jours, {m} Mo au plus. Aucun chemin, nom de fichier, adresse, nom d'utilisateur ni "
                         "nom de PC n'y est écrit : un rapport peut être envoyé tel quel.",
                         j=journal_bord.JOURS_GARDES, m=journal_bord.TAILLE_MAX // (1024 * 1024)))
        note.setWordWrap(True)
        note.setEnabled(False)

        signaler = QPushButton(tr("Signaler un bug…"))
        signaler.setDefault(True)
        copier = QPushButton(tr("Copier les lignes affichées"))
        dossier = QPushButton(tr("Ouvrir le dossier"))
        fermer = QPushButton(tr("Fermer"))
        boutons = QHBoxLayout()
        for b in (signaler, copier, dossier):
            boutons.addWidget(b)
        boutons.addStretch()
        boutons.addWidget(fermer)

        v = QVBoxLayout(self)
        v.addLayout(haut)
        v.addLayout(filtres)
        v.addWidget(self.liste, 1)
        v.addWidget(self.details)
        v.addWidget(self.depannage)
        v.addWidget(note)
        v.addLayout(boutons)

        self.recherche.textChanged.connect(self.remplir)
        self.periode.currentIndexChanged.connect(self.remplir)
        self.detail.toggled.connect(self.remplir)
        self.erreurs.toggled.connect(self.remplir)
        self.liste.currentItemChanged.connect(self.montrer)
        self.depannage.toggled.connect(self.changer_depannage)
        signaler.clicked.connect(self.signaler_bug)
        copier.clicked.connect(lambda: QApplication.clipboard().setText(
            "\r\n".join(format_ligne(l) for l in self.visibles())))
        dossier.clicked.connect(journal_bord.ouvrir_dossier)
        fermer.clicked.connect(self.close)
        QShortcut(QKeySequence.Find, self, lambda: (self.recherche.setFocus(), self.recherche.selectAll()))

        self.suivi = QTimer(self)
        self.suivi.timeout.connect(self.suivre)
        self.montrer()
        self.compte.setText(tr("Lecture du journal…"))
        # lecture de tous les jours gardés hors de la fenêtre (elle ne se fige pas)
        self._lecture = _Lecture(self)
        self._lecture.fini.connect(self._lu)
        threading.Thread(target=self._tout_lire, name="lecture du journal", daemon=True).start()

    # -------- lecture
    def _fichiers(self):
        d = journal_bord.dossier()
        if d is None or not d.exists():
            return []
        return sorted(f for f in d.glob("*.log") if du_logiciel(f.name, self.lg["fichiers"]))

    def _lire_depuis(self, f: Path, deja: int):
        try:
            with open(f, "rb") as h:
                h.seek(0, 2)
                taille = h.tell()            # taille lue sur le fichier ouvert (celle du dossier peut être en retard)
                if taille <= deja:
                    return [], deja
                h.seek(deja)
                suite = h.read()
        except OSError:
            return [], deja
        fin = suite.rfind(b"\n") + 1
        lignes = [l for b in suite[:fin].split(b"\n")
                  if (l := lire(b.decode("utf-8", "replace").strip())) is not None]
        return lignes, deja + fin

    def _tout_lire(self):
        toutes, positions = [], {}
        for f in self._fichiers():
            lignes, positions[str(f)] = self._lire_depuis(f, 0)
            toutes += lignes
        toutes.sort(key=lambda l: l[0])
        try:
            self._lecture.fini.emit(toutes, positions)
        except RuntimeError:
            pass                                   # fenêtre déjà fermée

    def _lu(self, toutes, positions):
        self.toutes, self.positions = toutes, positions
        self.remplir()
        self.suivi.start(500)

    def suivre(self):
        """Nouvelles lignes écrites par le logiciel, par paquets (le mode dépannage peut en écrire beaucoup)."""
        nouvelles = []
        for f in self._fichiers():
            lignes, self.positions[str(f)] = self._lire_depuis(f, self.positions.get(str(f), 0))
            nouvelles += lignes
        if nouvelles:
            nouvelles.sort(key=lambda l: l[0])
            self.toutes += nouvelles
            self.remplir()

    # -------- affichage
    def visibles(self):
        jours = self.periode.currentData() or 0
        depuis = datetime.combine(datetime.now().date(), datetime.min.time()) if jours == 0 else \
            datetime.now() - timedelta(days=jours)
        cherche = self.recherche.text().strip().lower()
        r = []
        for l in self.toutes:
            c = self.parties.get(l[1])
            if l[0] < depuis or c is None or not c.isChecked() or (l[2] == "Detail" and not self.detail.isChecked()) \
                    or (self.erreurs.isChecked() and l[2] != "Error"):
                continue
            if cherche and cherche not in l[3].lower() and cherche not in nom_partie(l[1]).lower():
                continue
            r.append(l)
        return r

    def remplir(self, *_):
        v = self.visibles()
        choisie = self.liste.currentItem().data(0, Qt.UserRole) if self.liste.currentItem() else None
        self.liste.setUpdatesEnabled(False)
        self.liste.clear()
        rouge = QColor(205, 92, 92)
        gris = self.palette().color(QPalette.PlaceholderText)
        elements, erreurs, retrouve = [], 0, None
        for i, l in enumerate(reversed(v)):
            if i >= 5000:
                break
            quand = QLocale().toString(QDateTime(l[0]), QLocale.ShortFormat) + l[0].strftime(":%S")
            e = QTreeWidgetItem([quand, nom_partie(l[1]), l[3]])
            e.setData(0, Qt.UserRole, format_ligne(l))
            if l[2] == "Error":
                erreurs += 1
                for c in range(3):
                    e.setForeground(c, rouge)
                    f = QFont(e.font(c))
                    f.setBold(True)
                    e.setFont(c, f)
            elif l[2] == "Detail":
                e.setForeground(2, gris)
            if retrouve is None and choisie == format_ligne(l):
                retrouve = e
            elements.append(e)
        self.liste.addTopLevelItems(elements)
        if retrouve is not None:
            self.liste.setCurrentItem(retrouve)
        self.liste.setUpdatesEnabled(True)
        self.compte.setText(tr("{n} ligne(s), dont {e} erreur(s)", n=len(elements), e=erreurs))
        self.montrer()

    def montrer(self, *_):
        e = self.liste.currentItem()
        if e is None:
            self.details.setPlainText(tr("Choisissez une ligne pour la voir en entier."))
            return
        l = lire(e.data(0, Qt.UserRole))
        texte = l[3].replace(" ⏎ ", "\n")
        self.details.setPlainText(QLocale().toString(QDateTime(l[0]), QLocale.LongFormat) + " — " + e.text(1)
                                  + (" — " + tr("erreur") if l[2] == "Error" else "") + "\n" + texte)

    # -------- mode dépannage et fiche de bug
    def changer_depannage(self, oui: bool):
        if oui == journal_bord.detail_actif():
            return
        journal_bord.detail(oui)
        journal_bord.info("Mode dépannage activé" if oui else "Mode dépannage arrêté")
        if oui:
            journal_bord.detail_(f"Système : {journal_bord.texte_systeme()}")
            for nom, valeur in environnement_complet(self.lg):
                journal_bord.detail_(f"{nom} : {valeur}")
            r = self.lg["reglages"]() if self.lg.get("reglages") else []
            journal_bord.detail_("Réglages enregistrés : " + " ; ".join(r) if r else "Réglages : ceux d'origine")
            self.detail.setChecked(True)

    def signaler_bug(self):
        """Copie la fiche (lignes affichées, sinon les 30 dernières minutes) et ouvre la page « New issue » de GitHub.
        Rien n'est envoyé par le logiciel."""
        lignes = self.visibles()
        if not lignes:
            depuis = datetime.now() - timedelta(minutes=30)
            lignes = [l for l in self.toutes if l[0] >= depuis]
        total = len(lignes)
        lignes = lignes[-MAX_LIGNES:]
        env = environnement_complet(self.lg)
        reglages = self.lg["reglages"]() if self.lg.get("reglages") else []
        complete = corps(self.lg, env, reglages, lignes, total)
        url, entiere = adresse_courte(self.lg, env, reglages, lignes, total)
        # essais : PIXANE_ESSAI_FICHE=<fichier> (avec PIXANE_REGLAGES) écrit la fiche et l'adresse, sans rien ouvrir
        essai = os.environ.get("PIXANE_ESSAI_FICHE")
        if essai and os.environ.get("PIXANE_REGLAGES"):
            Path(essai).write_text(complete, encoding="utf-8")
            Path(essai + ".url").write_text(url + ("\nentiere\n" if entiere else "\nraccourcie\n"), encoding="utf-8")
            return
        texte = tr("{nom} va ouvrir la page « New issue » de GitHub avec une fiche de bug déjà préparée : "
                   "l'environnement (version, système, installation…), les réglages enregistrés et {n} ligne(s) du "
                   "journal. Elle est aussi copiée dans le presse-papiers.\n\nSur cette page : complétez le résumé, les "
                   "étapes pour reproduire, le résultat obtenu et le résultat attendu, cochez la fréquence, relisez la "
                   "fiche, puis cliquez sur « Create ». Il faut un compte GitHub (gratuit), et une Issue est visible "
                   "par tous.\n\nRien n'est envoyé sans vous : vous voyez tout ce que vous envoyez.",
                   nom=self.lg["nom"], n=len(lignes))
        if not entiere:
            texte += "\n\n" + tr("La fiche est trop longue pour l'adresse de GitHub : seules les dernières lignes du "
                                 "journal seront dans la page. Pour envoyer la fiche complète, remplacez tout le texte "
                                 "de la page en collant avec Ctrl+V, avant de la remplir.")
        if QMessageBox.question(self, tr("Signaler un bug"), texte, QMessageBox.Ok | QMessageBox.Cancel,
                                QMessageBox.Ok) != QMessageBox.Ok:
            return
        QApplication.clipboard().setText(complete)
        journal_bord.info("Rapport de bug copié, page GitHub ouverte")
        if not QDesktopServices.openUrl(QUrl.fromEncoded(url.encode("ascii"))):
            QMessageBox.information(self, tr("Signaler un bug"), tr(
                "Le navigateur ne s'est pas ouvert. La fiche est copiée : allez sur {adresse}",
                adresse=f"https://github.com/{self.lg['depot']}/issues"))


_fenetre = None


def ouvrir(parent, logiciel: dict) -> FenetreJournal:
    """Une seule fenêtre du journal à la fois."""
    global _fenetre
    try:
        if _fenetre is not None and _fenetre.isVisible():
            _fenetre.raise_()
            _fenetre.activateWindow()
            return _fenetre
    except RuntimeError:
        pass
    _fenetre = FenetreJournal(parent, logiciel)
    _fenetre.show()
    return _fenetre
