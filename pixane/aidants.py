"""Aidants (comme TwinPanel et Pixane Video) : chaque personne dont la traduction est ajoutée à Pixane Photo y figure
d'office, dans « À propos » et dans le README (partie « Aidants » / « Helpers »).
À l'ajout d'une traduction reçue : pixane/langues/<code>.json, une ligne ici, et le README français et anglais ;
tests/essai_langues.py vérifie que chaque aidant a bien sa langue livrée.
Nom : celui ou le pseudo choisi par l'aidant (sinon son nom GitHub), jamais une adresse e-mail."""
from __future__ import annotations

from . import langue
from .langue import tr

# Une ligne par aidant, par exemple : dict(nom="pseudo", langue="nl"),  (autre aide : dict(nom=…, quoi="…"))
AIDANTS: list[dict] = [
]


def decrire(a: dict) -> str:
    """« pseudo (traduction : Nederlands) »"""
    if a.get("langue"):
        return tr("{nom} (traduction : {langue})", nom=a["nom"], langue=langue.nom(a["langue"]))
    if a.get("quoi"):
        return f"{a['nom']} ({tr(a['quoi'])})"
    return a["nom"]


def texte_a_propos(aidants: list[dict] | None = None) -> str:
    """Les remerciements, ou une invitation à aider tant qu'il n'y a personne."""
    aidants = AIDANTS if aidants is None else aidants
    if not aidants:
        return tr("Aidants : aucun pour l'instant. Envie d'aider à traduire {logiciel} dans votre langue ? "
                  "Préférences > Affichage > Traduire dans une autre langue.", logiciel="Pixane Photo")
    return tr("Aidants : merci à {noms}.", noms=", ".join(decrire(a) for a in aidants))
