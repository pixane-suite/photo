"""Nouvelles options après une mise à jour : une option qui installe quelque chose (un modèle d'IA, des polices…)
est proposée dans l'installateur (installation neuve) et dans Pixane (Préférences, Installer / Compléter le moteur
IA). Une mise à jour sans questions (« Télécharger et installer ») saute les pages de l'installateur : au démarrage
suivant, Pixane montre donc une fois les options qu'il ne connaissait pas encore, avec leur taille et leur licence.

Pour une NOUVELLE option : l'ajouter à OPTIONS (et à options_installees si elle n'est pas un modèle du moteur)."""
from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QLabel, QVBoxLayout

from .fenetre_travail import DialogueTravail
from .langue import tr

REGLAGE = "options_connues"          # clés des options déjà vues (proposées, installées, ou là avant)


@dataclass(frozen=True)
class Option:
    cle: str
    nom: str             # en français, traduit à l'affichage
    quoi: str
    taille: str
    licence: str
    moteur: bool = True  # modèle du moteur IA (installé par Installer / Compléter le moteur IA)
    cochee: bool = True  # cochée d'office dans la fenêtre


OPTIONS = [
    Option("schnell", "Flux Schnell", "« Upscale net » : détails redessinés en agrandissant", "environ 12 Go",
           "Apache-2.0", cochee=False),
    Option("kontext", "Flux Kontext", "« Modifier avec une consigne », « Restaurer une vieille photo », retouche du "
           "visage, vêtements", "environ 12 Go", "FLUX.1 [dev] non commerciale", cochee=False),
    Option("profondeur", "Depth Anything 3", "« Flou selon la profondeur »", "137 Mo", "Apache-2.0"),
    Option("visages", "GFPGAN v1.4", "« Restaurer les visages flous »", "349 Mo", "Apache-2.0"),
    Option("description", "Qwen3.5 2B", "« Décrire (IA) » dans Agrandir l'image", "4,2 Go", "Apache-2.0",
           cochee=False),
    Option("fond", "Qwen-Image-Edit-2511", "« Récupérer le fond » : enlever un objet ou une personne et retrouver ce "
           "qu'il cachait", "environ 26 Go (32 Go de mémoire vive conseillés)", "Apache-2.0", cochee=False),
    Option("polices_google", "Polices gratuites Google Fonts", "« Trouver une police semblable » compare aussi "
           "environ 1 960 polices gratuites", "environ 200 Mo", "OFL (presque toutes)", moteur=False, cochee=False),
]


def a_proposer(connues: set[str] | None, installees: set[str], moteur_pret: bool) -> tuple[list[Option], set[str]]:
    """-> (options à montrer, nouvelles clés connues).
    connues None (premier démarrage avec cette fonction) : tout ce qui existe est noté comme connu, rien n'est
    proposé (l'installateur, ou la version d'avant, a déjà posé la question). Une option du moteur n'est évaluée
    que si le moteur est prêt (sinon on ne sait pas si elle est installée) : elle attend le démarrage suivant."""
    evaluables = {o.cle for o in OPTIONS if moteur_pret or not o.moteur}
    if connues is None:
        return [], evaluables
    montrer = [o for o in OPTIONS if o.cle in evaluables and o.cle not in connues and o.cle not in installees]
    return montrer, set(connues) | evaluables


def lire_connues(reglages) -> set[str] | None:
    v = reglages.value(REGLAGE, None)
    if v is None:
        return None
    if isinstance(v, (list, tuple)):
        return {str(x) for x in v if x}
    return {x for x in str(v).split(",") if x}


def ecrire_connues(reglages, cles: set[str]) -> None:
    reglages.setValue(REGLAGE, ",".join(sorted(cles)))


class DialogueNouvellesOptions(DialogueTravail):
    """Les options apparues avec la mise à jour : une case par option (ce qu'elle fait, taille, licence)."""

    def __init__(self, options: list[Option], parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Nouvelles options disponibles"))
        self.setMinimumWidth(560)
        lay = QVBoxLayout(self)
        intro = QLabel(tr("Cette version de Pixane Photo propose de nouvelles options. Elles ont besoin d'un "
                          "téléchargement : coche celles que tu veux. Tu pourras toujours les ajouter plus tard "
                          "(Préférences, ou menu IA > Installer le moteur IA)."))
        intro.setWordWrap(True)
        lay.addWidget(intro)
        self.cases: dict[str, QCheckBox] = {}
        for o in options:
            c = QCheckBox(tr("{nom} — {quoi}", nom=tr(o.nom), quoi=tr(o.quoi)))
            c.setChecked(o.cochee)
            lay.addWidget(c)
            detail = QLabel(tr("Téléchargement : {taille} · licence {licence}", taille=tr(o.taille),
                               licence=tr(o.licence)))
            detail.setObjectName("discret")
            detail.setContentsMargins(26, 0, 0, 6)
            lay.addWidget(detail)
            self.cases[o.cle] = c
        boutons = QDialogButtonBox()
        b = boutons.addButton(tr("Installer"), QDialogButtonBox.AcceptRole)
        b.setDefault(True)
        boutons.addButton(tr("Pas maintenant"), QDialogButtonBox.RejectRole)
        boutons.accepted.connect(self.accept)
        boutons.rejected.connect(self.reject)
        lay.addWidget(boutons)

    def choisies(self) -> set[str]:
        return {k for k, c in self.cases.items() if c.isChecked()}
