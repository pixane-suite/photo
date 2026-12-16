"""Langues de Pixane.

Le texte français écrit dans le code sert de clé : tr("Ouvrir…") renvoie « Open… » en anglais.
Les traductions sont dans pixane/langues/<code>.json ({"texte français": "traduction"}).
Un même mot français avec deux sens se distingue par « |précision » : tr("Annuler|édition") affiche « Annuler »
en français et « Undo » en anglais, alors que tr("Annuler") donne « Cancel ».

Autres langues, traduites par les utilisateurs (comme TwinPanel et Pixane Video) : la liste se remplit avec les fichiers
présents ; une langue incomplète est proposée quand même (« Nederlands — 87 % ») ; un texte qu'elle n'a pas s'affiche en
anglais, puis en français. Une traduction n'est gardée que si elle a les mêmes repères {nom} que le français et des
accolades bien formées (sinon le texte s'affiche en anglais). Un traducteur peut charger son fichier pour l'essayer :
il est rangé dans %LOCALAPPDATA%\\Pixane\\traductions\\<réglages>, sur ce PC seulement. Le français et l'anglais restent
complets (tests/essai_langues.py).
"""
from __future__ import annotations

import json
import os
import re
import string
from pathlib import Path

from PySide6.QtCore import QLocale

AUTO = "auto"
DOSSIER = Path(__file__).parent / "langues"
_CODE = re.compile(r"^[a-z]{2,3}(-[A-Z]{2})?$")

_langue = "fr"
_textes: dict[str, str] = {}
_anglais_secours: dict[str, str] = {}    # textes absents de la langue choisie : en anglais
_sources: dict[str, str] = {}      # texte affiché (sans « & ») -> texte français d'origine (francais())
_anglais: dict[str, str] | None = None


def _lire(fichier: Path) -> dict[str, str]:
    try:
        if not fichier.is_file() or fichier.stat().st_size > 64 * 1024 * 1024:
            return {}
        d = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in d.items() if isinstance(k, str) and isinstance(v, str)} if isinstance(d, dict) else {}


def anglais() -> dict[str, str]:
    """Toutes les traductions anglaises (référence : clé = texte français)."""
    global _anglais
    if _anglais is None:
        _anglais = _lire(DOSSIER / "en.json")
    return _anglais


def _locale(code: str) -> QLocale:
    return QLocale(code.replace("-", "_"))


def code_valable(code: str | None) -> bool:
    """Code de langue réel : « nl », « pt-BR » (rien qui ressemble à un chemin)."""
    if not code or not _CODE.match(code):
        return False
    loc = _locale(code)
    if loc.language() in (QLocale.Language.C, QLocale.Language.AnyLanguage):
        return False
    base = code.split("-")[0]
    if base not in (QLocale.languageToCode(loc.language(), QLocale.LanguageCodeType.ISO639Part1),
                    QLocale.languageToCode(loc.language(), QLocale.LanguageCodeType.ISO639Part2)):
        return False
    region = code.split("-")[1] if "-" in code else ""
    return not region or QLocale.territoryToCode(loc.territory()) == region


def nom(code: str) -> str:
    """Nom de la langue dans cette langue même (« Nederlands »), pour qu'on retrouve toujours la sienne."""
    if code == "fr":
        return "Français"
    if code == "en":
        return "English"
    loc = _locale(code)
    n = loc.nativeLanguageName()
    if not n:
        return code
    n = n[:1].upper() + n[1:]
    if "-" in code and loc.nativeTerritoryName():
        n += f" ({loc.nativeTerritoryName()})"
    return n


def dossier_essais() -> Path:
    """Traductions chargées pour essai (« traductions » à côté des réglages ; les essais automatiques ont le leur)."""
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home())
    return base / "Pixane" / "traductions" / (os.environ.get("PIXANE_REGLAGES") or "Pixane Photo")


def fichier_essai(code: str) -> Path:
    return dossier_essais() / f"{code}.json"


_FORMAT = string.Formatter()


def _reperes(texte: str) -> set[str] | None:
    """Noms entre accolades ({n}, {x:.1f}) ; None si les accolades sont mal formées."""
    try:
        return {champ.split(".")[0].split("[")[0] for _, champ, _, _ in _FORMAT.parse(texte) if champ is not None}
    except ValueError:
        return None


def memes_reperes(francais: str, traduit: str) -> bool:
    """Mêmes repères {nom} des deux côtés, accolades bien formées (str.format les accepte)."""
    a, b = _reperes(francais.split("|")[0]), _reperes(traduit)
    if a is None or b is None or a != b:
        return False
    if not b:
        return True
    try:
        traduit.format(**{n: 1 for n in b if n})
    except (ValueError, KeyError, IndexError, AttributeError, TypeError):
        return False
    return True


def nettoyer(textes: dict[str, str]) -> dict[str, str]:
    """Ne garde que les traductions utilisables : texte connu, non vide, mêmes repères que le français ; les espaces
    du début et de la fin du français sont remis (les traducteurs les oublient)."""
    en = anglais()
    r = {}
    for cle, valeur in textes.items():
        if cle not in en or not isinstance(valeur, str) or not valeur.strip() or not memes_reperes(cle, valeur):
            continue
        fr = cle.split("|")[0]
        debut = fr[:len(fr) - len(fr.lstrip())]
        fin = fr[len(fr.rstrip()):]
        r[cle] = debut + valeur.strip() + fin
    return r


def pourcent(textes: dict[str, str]) -> int:
    en = anglais()
    return 100 * sum(1 for k in en if k in textes) // len(en) if en else 0


def _codes_livres() -> list[str]:
    return sorted(f.stem for f in DOSSIER.glob("*.json"))


def _codes_essais() -> list[str]:
    try:
        return sorted(f.stem for f in dossier_essais().glob("*.json")
                      if code_valable(f.stem) and f.stem not in ("fr", "en"))
    except OSError:
        return []


def _charger_livre(code: str) -> dict[str, str]:
    return nettoyer(_lire(DOSSIER / f"{code}.json"))


def _charger_essai(code: str) -> dict[str, str]:
    if code in ("fr", "en") or not code_valable(code):
        return {}
    return nettoyer(_lire(fichier_essai(code)))


def charger(code: str) -> dict[str, str]:
    """Traductions d'une langue : celle chargée pour essai si elle existe, sinon celle livrée (nettoyées)."""
    if code == "en":
        return anglais()
    return _charger_essai(code) or _charger_livre(code)


def disponibles() -> list[dict]:
    """Langues proposées : français, anglais, celles livrées, puis celles chargées pour essai.
    Chaque langue : {"code", "nom", "pourcent", "essai"}."""
    r = [dict(code="fr", nom=nom("fr"), pourcent=100, essai=False),
         dict(code="en", nom=nom("en"), pourcent=100, essai=False)]
    essais = _codes_essais()
    for code in sorted(set(_codes_livres()) | set(essais)):
        if code in ("fr", "en") or not code_valable(code):
            continue
        essai = code in essais
        textes = _charger_essai(code) if essai else _charger_livre(code)
        if textes:
            r.append(dict(code=code, nom=nom(code), pourcent=pourcent(textes), essai=essai))
    return r


def libelle(l: dict) -> str:
    """« Nederlands — 87 % (traduction en essai) »"""
    t = l["nom"]
    if l["pourcent"] < 100:
        t += f" — {l['pourcent']} %"
    if l["essai"]:
        t += tr(" (traduction en essai)")
    return t


def langues_a_traduire() -> list[dict]:
    """Toutes les langues qu'on peut traduire (sauf le français et l'anglais), triées par leur nom."""
    vus, r = set(), []
    codes_ = []
    for v in range(QLocale.Language.Abkhazian.value, QLocale.Language.LastLanguage.value + 1):
        try:
            codes_.append(QLocale.languageToCode(QLocale.Language(v), QLocale.LanguageCodeType.ISO639Part1))
        except ValueError:
            pass
    for code in codes_ + ["pt-BR", "zh-CN", "zh-TW", "es-MX", "fr-CA"]:
        if code in ("fr", "en") or code in vus or not code_valable(code):
            continue
        n = nom(code)
        if n == code:
            continue
        vus.add(code)
        r.append(dict(code=code, nom=n, pourcent=0, essai=False))
    return sorted(r, key=lambda l: l["nom"].casefold())


def codes() -> list[str]:
    return [l["code"] for l in disponibles()]


def langue_systeme() -> str:
    """Langue de Windows si Pixane la connaît (« fr-BE » donne « fr »), sinon l'anglais."""
    dispo = codes()
    complet = QLocale.system().name().replace("_", "-")
    if complet in dispo:
        return complet
    code = complet.split("-")[0].lower()
    return code if code in dispo else "en"


def choisir(reglage: str | None) -> str:
    """reglage : « auto » (langue de Windows) ou un code. Renvoie la langue retenue."""
    global _langue, _textes, _anglais_secours
    dispo = codes()
    code = langue_systeme() if reglage in (None, "", AUTO) or reglage not in dispo else reglage
    _langue = code
    _textes = {} if code == "fr" else charger(code)
    _anglais_secours = anglais() if code not in ("fr", "en") else {}
    return code


def langue() -> str:
    return _langue


def tr(texte: str, **valeurs) -> str:
    """Traduit un texte écrit en français (sinon en anglais, sinon le français) ; {nom} est remplacé par les valeurs."""
    t = _textes.get(texte)
    if t is None:
        t = _anglais_secours.get(texte)
    if t is None:
        t = texte.split("|")[0]          # français (sans la précision éventuelle)
    elif not valeurs:
        _sources[_sans_esperluette(t)] = _sans_esperluette(texte.split("|")[0])
    return t.format(**valeurs) if valeurs else t


def _sans_esperluette(t: str) -> str:
    return re.sub(r"&(?!&)", "", t).replace("&&", "&")


def francais(affiche: str) -> str:
    """Texte français d'un texte affiché dans la langue de l'interface (sans « & ») ; le texte lui-même s'il est
    inconnu. Sert aux identifiants qui ne changent pas avec la langue (barre d'accès rapide)."""
    return affiche if _langue == "fr" else _sources.get(affiche, affiche)
