"""Rechercher une nouvelle version de Pixane sur GitHub (seulement quand l'utilisateur le demande, ou au démarrage
s'il a coché « Vérifier au démarrage »). Rien n'est envoyé à part la demande elle-même."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import ESSAI, __version__
from . import signature_maj
from .langue import tr

API = "https://api.github.com/repos/pixane-suite/photo/releases/latest"
PAGE = "https://github.com/pixane-suite/photo/releases/latest"


def _numeros(v: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", v)[:3]) or (0,)


def version_affichee() -> str:
    """« 0.29.0 », ou « 0.29.0 essai » pour un installateur fabriqué avant la publication."""
    return f"{__version__} {tr('essai')}" if ESSAI else __version__


def plus_recente(distante: str, locale: str = __version__, essai: bool = ESSAI) -> bool:
    """essai : la version locale n'est qu'un essai, la version publiée du même numéro est donc plus récente."""
    d, l = _numeros(distante), _numeros(locale)
    return d > l or (essai and d == l)


def derniere_version(delai: float = 10) -> dict:
    """-> {version, page, notes}. Lève OSError avec un message clair si la recherche échoue."""
    req = urllib.request.Request(API, headers={"User-Agent": f"Pixane/{__version__}",
                                               "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=delai) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise OSError(tr("Aucune version publiée trouvée sur GitHub (la page n'est peut-être pas encore "
                             "publique).")) from e
        raise OSError(tr("GitHub ne répond pas correctement (erreur {code}).", code=e.code)) from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise OSError(tr("Pas de connexion à Internet, ou GitHub est injoignable.")) from e
    return {"version": str(d.get("tag_name", "")).lstrip("vV"), "page": d.get("html_url") or PAGE,
            "notes": (d.get("body") or "").strip()}


API_LISTE = "https://api.github.com/repos/pixane-suite/photo/releases?per_page=50"


def nouveautes(delai: float = 10, locale: str = __version__) -> dict:
    """Toutes les versions publiées plus récentes que celle-ci, de la plus récente à la plus ancienne :
    -> {version, page, versions: [(version, notes), ...]} (version = la plus récente, ou "" s'il n'y en a pas)."""
    req = urllib.request.Request(API_LISTE, headers={"User-Agent": f"Pixane/{__version__}",
                                                     "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=delai) as r:
            liste = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise OSError(tr("Aucune version publiée trouvée sur GitHub (la page n'est peut-être pas encore "
                             "publique).")) from e
        raise OSError(tr("GitHub ne répond pas correctement (erreur {code}).", code=e.code)) from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise OSError(tr("Pas de connexion à Internet, ou GitHub est injoignable.")) from e
    return trier_nouveautes(liste, locale)


def trier_nouveautes(liste: list, locale: str = __version__, essai: bool = ESSAI) -> dict:
    versions = []
    for d in liste:
        if d.get("draft"):
            continue
        v = str(d.get("tag_name", "")).lstrip("vV")
        if v and plus_recente(v, locale, essai):
            versions.append((v, (d.get("body") or "").strip(), d.get("html_url") or PAGE, d.get("assets") or []))
    versions.sort(key=lambda x: _numeros(x[0]), reverse=True)
    if not versions:
        return {"version": "", "page": PAGE, "versions": [], "installateur": None}
    return {"version": versions[0][0], "page": versions[0][2], "versions": [(v, n) for v, n, _p, _a in versions],
            "installateur": installateur_de(versions[0][3])}


def installateur_de(fichiers: list) -> dict | None:
    """Le fichier Pixane-Photo-Setup-x.y.z-64bits.exe d'une version publiée, avec son empreinte sha256 (donnée par
    GitHub) : {url, nom, taille, sha256}, ou None (pas d'installateur, ou pas d'empreinte pour le vérifier).
    Avec la clé de la Suite dans Pixane (signature_maj), seulement une version signée par l'auteur : en plus
    {manifeste, signature} (adresses de pixane-maj.json et de sa signature)."""
    signes = {str(f.get("name", "")): f.get("browser_download_url") for f in fichiers
              if f.get("name") in (signature_maj.MANIFESTE, signature_maj.MANIFESTE + ".sig")}
    for f in fichiers:
        nom = str(f.get("name", ""))
        empreinte = str(f.get("digest") or "")
        if (re.fullmatch(r"Pixane-Photo-Setup-[\d.]+-64bits\.exe", nom) and empreinte.startswith("sha256:")
                and f.get("browser_download_url") and f.get("size")):
            inst = {"url": f["browser_download_url"], "nom": nom, "taille": int(f["size"]),
                    "sha256": empreinte.split(":", 1)[1].lower()}
            if signature_maj.cle_publique():
                manifeste = signes.get(signature_maj.MANIFESTE)
                sig = signes.get(signature_maj.MANIFESTE + ".sig")
                if not (manifeste and sig):
                    return None                         # pas signée : pas d'installation automatique
                inst.update(manifeste=manifeste, signature=sig)
            return inst
    return None


def _petit_fichier(url: str, delai: float = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"Pixane/{__version__}"})
    with urllib.request.urlopen(req, timeout=delai) as r:
        return r.read(1 << 20)


def verifier_signature(inst: dict) -> dict:
    """Avec la clé de la Suite : la taille et l'empreinte de l'installateur viennent du manifeste signé par l'auteur,
    pas de GitHub. Lève OSError si la signature manque ou n'est pas celle de l'auteur."""
    cle = signature_maj.cle_publique()
    if not cle:
        return inst
    if not inst.get("manifeste") or not inst.get("signature"):
        raise OSError(tr("Cette version n'est pas signée par l'auteur de Pixane : par sécurité, rien n'a été installé."))
    try:
        manifeste = _petit_fichier(inst["manifeste"])
        sig = _petit_fichier(inst["signature"])
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        raise OSError(tr("La signature de cette version n'a pas pu être téléchargée (connexion à Internet ?). "
                         "Rien n'a été installé. Réessaie plus tard.")) from e
    m = re.fullmatch(r"Pixane-Photo-Setup-([\d.]+)-64bits\.exe", inst["nom"])
    fichier = signature_maj.fichier_du_manifeste(manifeste, "Pixane Photo", m.group(1) if m else "", inst["nom"]) \
        if signature_maj.verifier(manifeste, sig, cle) else None
    if not fichier:
        raise OSError(tr("La signature de cette version n'est pas celle de l'auteur de Pixane : par sécurité, rien "
                         "n'a été installé."))
    return dict(inst, **fichier)


# ------------------------------------------------------------------ télécharger et installer
APP_ID = "{89EBA9CC-CDC6-468F-A638-3F71B48EE9A3}"      # AppId de l'installateur (installateur\Pixane.iss)


def dossier_installe() -> Path | None:
    """Dossier de Pixane Photo installé par l'installateur (…\python\Pixane.exe, unins000.exe à côté de python),
    ou None quand Pixane tourne autrement (dossier de développement) : la mise à jour automatique n'a alors pas de
    sens."""
    exe = Path(sys.executable)
    dossier = exe.resolve().parent.parent
    if exe.name.lower() == "pixane.exe" and (dossier / "unins000.exe").exists():
        return dossier
    return None


def portee_installation() -> str:
    """« /CURRENTUSER » ou « /ALLUSERS » : la même portée que l'installation actuelle (sinon l'installateur
    demanderait, ou ferait une deuxième inscription)."""
    import winreg
    cle = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_ID}_is1"
    for racine, option in ((winreg.HKEY_CURRENT_USER, "/CURRENTUSER"), (winreg.HKEY_LOCAL_MACHINE, "/ALLUSERS")):
        try:
            winreg.CloseKey(winreg.OpenKey(racine, cle))
            return option
        except OSError:
            continue
    return "/CURRENTUSER"


def dossier_telechargement() -> Path:
    return Path(tempfile.gettempdir()) / "Pixane-mise-a-jour"


def _empreinte(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for morceau in iter(lambda: f.read(1 << 20), b""):
            h.update(morceau)
    return h.hexdigest()


def telecharger_installateur(inst: dict, progres=None, annule=None, delai: float = 30) -> Path:
    """Télécharge l'installateur dans %TEMP%\Pixane-mise-a-jour et vérifie sa taille et son empreinte sha256.
    progres(dict) : {etape, fraction, secondes, restant} ; annule() -> vrai pour arrêter (lève InterruptedError).
    Lève OSError avec un message clair si le téléchargement échoue ou si le fichier n'est pas le bon."""
    inst = verifier_signature(inst)
    dossier = dossier_telechargement()
    dossier.mkdir(parents=True, exist_ok=True)
    final = dossier / inst["nom"]
    if final.exists() and final.stat().st_size == inst["taille"] and _empreinte(final) == inst["sha256"]:
        return final                                    # déjà téléchargé (essai précédent)
    partiel = final.with_suffix(".part")
    req = urllib.request.Request(inst["url"], headers={"User-Agent": f"Pixane/{__version__}"})
    debut = time.monotonic()
    recu = 0
    h = hashlib.sha256()
    try:
        with urllib.request.urlopen(req, timeout=delai) as r, open(partiel, "wb") as f:
            while True:
                if annule and annule():
                    raise InterruptedError
                morceau = r.read(1 << 18)
                if not morceau:
                    break
                f.write(morceau)
                h.update(morceau)
                recu += len(morceau)
                if progres:
                    ecoule = time.monotonic() - debut
                    fraction = min(1.0, recu / inst["taille"])
                    progres({"etape": tr("Téléchargement : {recu} sur {total} Mo", recu=recu // 1_000_000,
                                         total=inst["taille"] // 1_000_000),
                             "fraction": fraction, "secondes": ecoule,
                             "restant": ecoule * (1 - fraction) / fraction if fraction > 0.02 else None})
    except InterruptedError:
        partiel.unlink(missing_ok=True)
        raise
    except urllib.error.HTTPError as e:
        partiel.unlink(missing_ok=True)
        raise OSError(tr("GitHub ne répond pas correctement (erreur {code}).", code=e.code)) from e
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        partiel.unlink(missing_ok=True)
        raise OSError(tr("Le téléchargement a été coupé (connexion à Internet ?). Réessaie plus tard.")) from e
    if recu != inst["taille"] or h.hexdigest() != inst["sha256"]:
        partiel.unlink(missing_ok=True)
        raise OSError(tr("Le fichier téléchargé n'est pas complet ou pas le bon (vérification de l'empreinte) : "
                         "rien n'a été installé. Réessaie plus tard."))
    final.unlink(missing_ok=True)
    partiel.rename(final)
    return final


def arguments_installateur(dossier: Path, langue: str) -> list[str]:
    """Installation sans questions, dans le dossier actuel, à la même portée ; /MISEAJOUR : l'installateur ne
    touche pas aux réglages et rouvre Pixane à la fin."""
    return ["/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/MISEAJOUR", f'/DIR="{dossier}"',
            portee_installation(), "/LANG=" + ("english" if langue == "en" else "french")]


def lancer_installateur(chemin: Path, dossier: Path, langue: str) -> None:
    """Lance l'installateur dès que ce Pixane est fermé (PowerShell attend la fin de ce processus : l'installateur
    peut alors remplacer tous les fichiers)."""
    def q(t) -> str:
        return "'" + str(t).replace("'", "''") + "'"
    args = " ".join(arguments_installateur(dossier, langue))
    commande = (f"Wait-Process -Id {os.getpid()} -Timeout 120 -ErrorAction SilentlyContinue; "
                f"Start-Process -FilePath {q(chemin)} -ArgumentList {q(args)}")
    subprocess.Popen(["powershell.exe", "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden",
                      "-Command", commande],
                     creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP,
                     close_fds=True)


def texte_nouveautes(versions: list) -> str:
    """Notes de plusieurs versions en un seul texte Markdown (titres des notes descendus d'un cran)."""
    morceaux = []
    for v, notes in versions:
        notes = re.sub(r"^(#+)", r"#\1", notes, flags=re.M) if notes else tr("(pas de notes pour cette version)")
        morceaux.append(f"## Pixane Photo {v}\n\n{notes}")
    return "\n\n".join(morceaux)
