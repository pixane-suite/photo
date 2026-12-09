"""Journal de bord de la Suite Pixane (comme src/journal_bord.* de Pixane Video et Pixane Motion) : ce que fait le
logiciel, ses avertissements et ses erreurs ; en cas de plantage ou de fenêtre figée, où en était chaque fil.

Un fichier par logiciel et par jour dans %LOCALAPPDATA%\\Pixane\\logs (essais avec PIXANE_REGLAGES : logs\\essais),
gardé 14 jours. Rien n'est envoyé nulle part."""
import faulthandler
import os
import platform
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

JOURS_GARDES = 14

_verrou = threading.Lock()
_logiciel = ""
_dossier: Path | None = None
_fichier = None            # fichier du jour (ouvert en binaire : faulthandler y écrit aussi)
_chemin: Path | None = None
_jour = -1
_dernier = ""
_repetitions = 0
_battement = 0.0


def dossier() -> Path | None:
    return _dossier


def fichier() -> Path | None:
    return _chemin


def _ouvrir_jour(maintenant: datetime) -> None:
    global _fichier, _chemin, _jour
    if _fichier:
        try:
            _fichier.close()
        except OSError:
            pass
    _chemin = _dossier / f"{_logiciel}-{maintenant:%Y-%m-%d}.log"
    _fichier = open(_chemin, "ab", buffering=0)
    _jour = maintenant.day
    faulthandler.enable(file=_fichier, all_threads=True)   # plantage de Python ou d'une bibliothèque C


def ecrire(niveau: str, texte: str) -> None:
    """niveau : « info », « ATTENTION », « ERREUR », « PLANTAGE »."""
    global _dernier, _repetitions
    if _dossier is None:
        return
    with _verrou:
        try:
            maintenant = datetime.now()
            if maintenant.day != _jour:
                _ouvrir_jour(maintenant)
            heure = f"{maintenant:%H:%M:%S}.{maintenant.microsecond // 1000:03d}"
            if texte == _dernier and niveau != "PLANTAGE" and _repetitions < 100000:
                _repetitions += 1
                return
            lignes = []
            if _repetitions:
                lignes.append(f"{heure}                    (message précédent répété {_repetitions} fois)")
            _repetitions, _dernier = 0, texte
            texte = texte.replace("\n", "\r\n                       ")
            lignes.append(f"{heure} {os.getpid():5d} {threading.get_native_id():5d} {niveau:<9} {texte}")
            _fichier.write(("\r\n".join(lignes) + "\r\n").encode("utf-8", "replace"))
        except OSError:
            pass


def info(texte: str) -> None:
    ecrire("info", texte)


def attention(texte: str) -> None:
    ecrire("ATTENTION", texte)


def erreur(texte: str) -> None:
    ecrire("ERREUR", texte)


def ecrire_piles(raison: str) -> None:
    """Pile d'appels Python de chaque fil (fenêtre figée)."""
    if _dossier is None:
        return
    ecrire("PLANTAGE", f"piles de tous les fils ({raison}) :")
    with _verrou:
        try:
            faulthandler.dump_traceback(file=_fichier, all_threads=True)
            _fichier.write(b"\r\n")
        except (OSError, ValueError):
            pass


def _pc() -> None:
    from . import __version__
    info(f"==== démarrage de {_logiciel} {__version__} ({sys.executable}, Python {platform.python_version()})")
    if sys.platform == "win32":
        version = sys.getwindowsversion()
        nom = "11" if version.major == 10 and version.build >= 22000 else str(version.major)
        info(f"Windows {nom} (version {version.build})")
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
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
            info(f"processeur : {cpu}, {os.cpu_count()} cœurs logiques ; mémoire : {m.total / 2**30:.1f} Go "
                 f"({m.libre / 2**30:.1f} Go libres)")
            classe = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, classe) as k:
                for i in range(16):
                    try:
                        with winreg.OpenKey(k, f"{i:04d}") as c:
                            carte = winreg.QueryValueEx(c, "DriverDesc")[0]
                            try:
                                pilote = winreg.QueryValueEx(c, "DriverVersion")[0]
                            except OSError:
                                pilote = "?"
                            info(f"carte graphique : {carte} (pilote {pilote})")
                    except OSError:
                        continue
        except Exception:   # renseignements seulement : ne jamais empêcher le démarrage
            pass


def _nettoyer() -> None:
    limite = time.time() - JOURS_GARDES * 86400
    for f in _dossier.glob("*.log"):
        try:
            if f.stat().st_mtime < limite:
                f.unlink()
        except OSError:
            pass


def demarrer(logiciel: str = "Pixane Photo") -> None:
    """Au tout début du programme : ouvre le journal du jour, efface les anciens, écrit le PC utilisé."""
    global _logiciel, _dossier
    if _dossier is not None:
        return
    _logiciel = logiciel
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Pixane" / "logs"
    if os.environ.get("PIXANE_REGLAGES"):
        base = base / "essais"
    try:
        base.mkdir(parents=True, exist_ok=True)
        _dossier = base
        _nettoyer()
        _ouvrir_jour(datetime.now())
    except OSError:
        _dossier = None
        return
    _pc()
    # erreurs dans un fil de calcul (les erreurs du fil principal passent par sys.excepthook, voir __main__)
    ancien = threading.excepthook

    def crochet_fil(args):
        import traceback
        erreur(f"erreur dans le fil « {args.thread.name if args.thread else '?'} » :\n"
               + "".join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback)).rstrip())
        ancien(args)
    threading.excepthook = crochet_fil


def arreter() -> None:
    info("==== fermeture normale")


def installer_qt() -> None:
    """Avertissements et erreurs de Qt dans le journal."""
    from PySide6.QtCore import QtMsgType, qInstallMessageHandler
    detail = os.environ.get("PIXANE_JOURNAL_DETAIL") == "1"

    def sur_message(genre, _contexte, texte):
        if genre in (QtMsgType.QtDebugMsg, QtMsgType.QtInfoMsg):
            if detail:
                info(f"Qt : {texte}")
        elif genre == QtMsgType.QtWarningMsg:
            attention(f"Qt : {texte}")
        else:
            erreur(f"Qt : {texte}")
    qInstallMessageHandler(sur_message)


def chien_de_garde(secondes: int = 10) -> None:
    """Si la fenêtre ne répond plus depuis « secondes » : piles de tous les fils (une fois par blocage), puis la durée
    du blocage quand elle répond de nouveau. À appeler depuis le fil principal, après la création de l'application."""
    global _battement
    from PySide6.QtCore import QCoreApplication, QTimer
    _battement = time.monotonic()

    def pouls():
        global _battement
        _battement = time.monotonic()
    minuteur = QTimer(QCoreApplication.instance())
    minuteur.timeout.connect(pouls)
    minuteur.start(250)

    def garder():
        global _battement
        fige, debut, dernier_tour = False, 0.0, time.monotonic()
        while True:
            time.sleep(1)
            maintenant = time.monotonic()
            if maintenant - dernier_tour > 5:          # sortie de veille : la fenêtre n'y est pour rien
                _battement = maintenant
            dernier_tour = maintenant
            ecart = maintenant - _battement
            if not fige and ecart > secondes:
                fige, debut = True, _battement
                erreur(f"la fenêtre ne répond plus depuis {ecart:.0f} s")
                ecrire_piles("fenêtre figée")
            elif fige and ecart < 2:
                fige = False
                attention(f"la fenêtre répond de nouveau, après {_battement - debut:.1f} s sans réponse")
    threading.Thread(target=garder, name="chien de garde", daemon=True).start()


def suivre_actions(fenetre) -> None:
    """Chaque action (menu, raccourci, bouton d'outil) notée dans le journal."""
    from PySide6.QtGui import QAction
    for a in fenetre.findChildren(QAction):
        if a.property("jb_suivie") or a.isSeparator():
            continue
        a.setProperty("jb_suivie", True)

        def noter(coche=False, a=a):
            t = a.text().replace("&", "") or a.objectName()
            if a.isCheckable():
                t += " (oui)" if coche else " (non)"
            info(f"action : {t}")
        a.triggered.connect(noter)


def ouvrir_dossier() -> None:
    if _dossier is not None:
        os.startfile(str(_dossier))
