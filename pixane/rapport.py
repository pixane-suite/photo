"""Rapport pour l'auteur (Aide > Préparer un rapport pour l'auteur…), le même dans les trois logiciels de la Suite.

Un fichier .zip sur le Bureau : journaux de bord des 7 derniers jours (Suite Pixane), journaux de l'installation et du
moteur IA, description du PC (Windows, processeur, mémoire, cartes graphiques et pilotes, écrans), avis de la
personne. Rien n'est envoyé : c'est elle qui l'envoie, si elle le veut, après l'avoir regardé.
Ni photo, ni vidéo, ni projet ; le nom du compte Windows et le nom du PC sont remplacés partout (<utilisateur>, <pc>).
Les fichiers .dmp (copie de la mémoire lors d'un plantage) ne sont jamais pris : ils peuvent contenir des images."""
from __future__ import annotations

import glob
import os
import platform
import re
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

JOURS = 7                    # journaux de bord pris
TAILLE_MAX = 1_500_000       # par fichier : la fin seulement au-delà (le plus récent)


def _local() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Pixane"


def anonymiser(texte: str) -> str:
    """Remplace le dossier de l'utilisateur, son nom de compte, le nom du PC et les adresses de courriel."""
    remplacements = []
    maison = str(Path.home())
    for m in {maison, maison.replace("\\", "/"), maison.replace("\\", "\\\\")}:
        remplacements.append((re.escape(m), "<dossier de l'utilisateur>"))
    for variable, mot in (("USERNAME", "<utilisateur>"), ("COMPUTERNAME", "<pc>"), ("USERDOMAIN", "<pc>")):
        v = os.environ.get(variable, "").strip()
        if len(v) >= 2:
            remplacements.append((r"(?<![A-Za-z0-9])" + re.escape(v) + r"(?![A-Za-z0-9])", mot))
    for motif, mot in remplacements:
        texte = re.sub(motif, lambda _m, mot=mot: mot, texte, flags=re.IGNORECASE)
    return re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "<courriel>", texte)


def _lire(chemin: Path) -> str:
    try:
        with open(chemin, "rb") as f:
            f.seek(0, os.SEEK_END)
            taille = f.tell()
            f.seek(max(0, taille - TAILLE_MAX))
            donnees = f.read()
        debut = "(début coupé : seule la fin du fichier est gardée)\n" if taille > TAILLE_MAX else ""
        return debut + donnees.decode("utf-8", errors="replace")
    except OSError as e:
        return f"(illisible : {e})"


def _journaux() -> list[tuple[str, Path]]:
    """(nom dans le .zip, fichier) : ce que le rapport emporte."""
    base = _local()
    limite = time.time() - JOURS * 86400
    pris: list[tuple[str, Path]] = []
    for f in sorted((base / "logs").glob("*.log")):
        try:
            if f.stat().st_mtime >= limite:
                pris.append(("journaux/" + f.name, f))
        except OSError:
            pass
    for nom in ("erreurs.log", "installation_moteur.log", "moteur.log", "moteur-video.log", "moteur/gardien.log",
                "Pixane Video/plantage.txt", "Pixane Motion/plantage.txt", "Pixane Photo/plantage.txt"):
        f = base / nom
        if f.is_file():
            pris.append(("moteur et installation/" + nom.replace("/", " - "), f))
    # journaux des installateurs de la Suite (Inno Setup, SetupLogging) : les 6 plus récents
    temp = Path(os.environ.get("TEMP", ""))
    setups = []
    for f in glob.glob(str(temp / "Setup Log *.txt")):
        try:
            with open(f, "rb") as fi:
                if b"Pixane" in fi.read(4000):
                    setups.append(Path(f))
        except OSError:
            pass
    setups.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for f in setups[:6]:
        pris.append(("installation/" + f.name, f))
    return pris


def description_pc(logiciel: str, version: str) -> str:
    lignes = [f"Rapport de {logiciel} {version}, préparé le {datetime.now():%d/%m/%Y %H:%M}", ""]
    if sys.platform == "win32":
        v = sys.getwindowsversion()
        lignes.append(f"Windows {'11' if v.major == 10 and v.build >= 22000 else v.major} (version {v.build}), "
                      f"{platform.machine()}")
        try:
            import ctypes
            import winreg

            class Memoire(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("total", ctypes.c_ulonglong), ("libre", ctypes.c_ulonglong),
                            ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong),
                            ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            m = Memoire()
            m.dwLength = ctypes.sizeof(Memoire)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
            lignes.append(f"Processeur : {cpu}, {os.cpu_count()} cœurs logiques")
            lignes.append(f"Mémoire : {m.total / 2**30:.1f} Go ({m.libre / 2**30:.1f} Go libres)")
            classe = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, classe) as k:
                for i in range(16):
                    try:
                        with winreg.OpenKey(k, f"{i:04d}") as c:
                            def val(nom, defaut="?"):
                                try:
                                    return winreg.QueryValueEx(c, nom)[0]
                                except OSError:
                                    return defaut
                            carte, pilote, date = val("DriverDesc"), val("DriverVersion"), val("DriverDate", "")
                            memoire = val("HardwareInformation.qwMemorySize", None)
                            if isinstance(memoire, bytes):
                                memoire = int.from_bytes(memoire[:8], "little")
                            go = f", {memoire / 2**30:.1f} Go" if isinstance(memoire, int) and memoire > 0 else ""
                            lignes.append(f"Carte graphique : {carte}{go} (pilote {pilote} {date})".rstrip())
                    except OSError:
                        continue
        except Exception as e:  # renseignements seulement
            lignes.append(f"(description incomplète : {e})")
    try:
        from PySide6.QtGui import QGuiApplication
        for e in QGuiApplication.screens():
            g = e.geometry()
            lignes.append(f"Écran : {g.width()} × {g.height()}, échelle {e.devicePixelRatio():g}")
    except Exception:
        pass
    # logiciels de la Suite installés (désinstallation de Windows)
    try:
        import winreg
        vus = set()
        for racine, chemin in ((winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
                               (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Uninstall")):
            try:
                with winreg.OpenKey(racine, chemin) as k:
                    for i in range(winreg.QueryInfoKey(k)[0]):
                        try:
                            with winreg.OpenKey(k, winreg.EnumKey(k, i)) as c:
                                nom = winreg.QueryValueEx(c, "DisplayName")[0]
                                if "Pixane" in nom and nom not in vus:
                                    vus.add(nom)
                                    try:
                                        ver = winreg.QueryValueEx(c, "DisplayVersion")[0]
                                    except OSError:
                                        ver = ""
                                    lignes.append(f"Installé : {nom} {ver}".rstrip())
                        except OSError:
                            continue
            except OSError:
                continue
    except Exception:
        pass
    moteur = _local() / "moteur"
    lignes.append(f"Moteur IA de la Suite : {'présent' if moteur.is_dir() else 'absent'}")
    return "\n".join(lignes) + "\n"


LISEZMOI = """Rapport de la Suite Pixane / Pixane Suite report

Ce fichier a été préparé par {logiciel} sur votre demande. Rien n'a été envoyé : vous pouvez l'ouvrir et tout lire avant
de le transmettre (par courriel, messagerie, ou joint à un message sur la page GitHub du logiciel).

Il contient :
- avis.txt : ce que vous avez écrit ;
- pc.txt : Windows, processeur, mémoire, cartes graphiques et pilotes, écrans, logiciels Pixane installés ;
- journaux/ : journaux de bord des logiciels Pixane des {jours} derniers jours (ce qu'ils ont fait, leurs erreurs) ;
- moteur et installation/, installation/ : journaux du moteur IA et des installateurs.
Il ne contient ni photo, ni vidéo, ni projet. Le nom de votre compte Windows et celui du PC sont remplacés par
<utilisateur> et <pc>.

This file was prepared by {logiciel} at your request. Nothing has been sent: you can open it and read everything
before passing it on (by e-mail, messaging, or attached to a message on the program's GitHub page).
It contains your comments (avis.txt), a description of the PC (pc.txt) and the logs of the Pixane programs, of the AI
engine and of the installers. No photo, video or project. Your Windows account name and the PC name are replaced.
"""


def fabriquer(destination: Path, logiciel: str, version: str, avis: str) -> Path:
    """Écrit le .zip ; renvoie son chemin."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("LISEZMOI.txt", LISEZMOI.format(logiciel=logiciel, jours=JOURS))
        z.writestr("avis.txt", anonymiser(avis.strip() or "(rien d'écrit)") + "\n")
        z.writestr("pc.txt", anonymiser(description_pc(logiciel, version)))
        for nom, f in _journaux():
            z.writestr(nom, anonymiser(_lire(f)))
    return destination


def bureau() -> Path:
    try:
        from PySide6.QtCore import QStandardPaths
        d = QStandardPaths.writableLocation(QStandardPaths.DesktopLocation)
        if d and Path(d).is_dir():
            return Path(d)
    except Exception:
        pass
    return Path.home() / "Desktop"


def nom_fichier(logiciel: str) -> str:
    return f"{logiciel.replace(' ', '-')}-rapport-{datetime.now():%Y-%m-%d-%H%M}.zip"
