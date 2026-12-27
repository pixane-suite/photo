"""Journal de fonctionnement de la Suite Pixane (mêmes règles que src/journal_bord.* de Pixane Video et Pixane Motion).

Un fichier par logiciel et par jour dans %LOCALAPPDATA%\\Pixane\\logs (essais avec PIXANE_REGLAGES : logs\\essais),
gardé 60 jours et 50 Mo au plus : les plus anciens jours partent seuls. L'essentiel est toujours noté (démarrage,
fermeture, mises à jour, messages d'erreur, plantages) ; le détail technique seulement en mode dépannage (case de la
fenêtre du journal), qui s'arrête à la fermeture du logiciel.

Rien de personnel, même dans le fichier : chaque ligne passe par filtrer() (chemins, adresses, noms entre guillemets,
nom de l'utilisateur et du PC remplacés par <chemin>, <adresse>, <nom>). Rien n'est envoyé nulle part.

Ligne : « 2026-12-16 10:22:33.123<tab>Program<tab>Info<tab>texte » (partie et niveau : noms fixes, jamais traduits)."""
import faulthandler
import hashlib
import os
import platform
import re
import sys
import threading
import time
import traceback
from datetime import date, datetime, timedelta
from pathlib import Path

JOURS_GARDES = 60
TAILLE_MAX = 50 * 1024 * 1024

# parties du programme (noms écrits dans le fichier : ne jamais renommer)
PARTIES = ("Program", "Project", "Export", "AI", "Assistant", "Update", "Media")
NIVEAUX = ("Info", "Error", "Detail")

_verrou = threading.Lock()
_logiciel = ""
_dossier: Path | None = None
_fichier = None
_chemin: Path | None = None
_jour = None
_dernier = ""
_repetitions = 0
_battement = 0.0
_detail = False
_detail_coupe = False
_plantage = None          # fichier pour faulthandler (plantage de Python ou d'une bibliothèque C)


# ---------------------------------------------------------------- filtre « rien de personnel »
# Mêmes règles que le journal de TwinPanel : mieux vaut trop enlever que pas assez.
_GUILLEMET_CHEMIN = re.compile(r"(?P<o>[«\"'‘“])(?P<i>[^«»\"'‘’“”\r\n]*[\\/][^«»\"'‘’“”\r\n]*)(?P<f>[»\"'’”])")
_GUILLEMET_NOM = re.compile(r"(?P<o>«\u00A0?|“|\")(?P<i>[^«»“”\"\r\n]{1,300})(?P<f>\u00A0?»|”|\")")
_APOSTROPHE_FICHIER = re.compile(r"(?<=['‘])[^'‘’\r\n\\/]{1,200}\.[A-Za-z0-9]{1,10}(?=['’])")
_ADRESSE_WEB = re.compile(r"\b[a-zA-Z][a-zA-Z0-9+.\-]*://[^\s'\"«»<>]*")
_COURRIEL = re.compile(r"\b[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+\b")
_CHEMIN_WINDOWS = re.compile(r"(?<![\w])[a-zA-Z]:[\\/][^\t\r\n'\"«»<>|?*]*")
_CHEMIN_RESEAU = re.compile(r"\\\\[^\\\s'\"«»]+\\[^\t\r\n'\"«»<>|?*]*")
_CHEMIN_UNIX = re.compile(r"(?<![\w:./~\-<])(?:~/?|/)[^\s'\"«»<>|/]+(?:/[^\s'\"«»<>|/]*)*")
# IPv6 : au moins cinq groupes, ou une forme abrégée avec « :: » (une heure « 10:00:00 » n'en a que trois)
_IPV6 = re.compile(r"(?<![\w:.])(?:(?:[0-9a-fA-F]{1,4}:){4,7}[0-9a-fA-F]{1,4}|(?:[0-9a-fA-F]{1,4}:){1,6}:"
                   r"(?:[0-9a-fA-F]{1,4}(?::[0-9a-fA-F]{1,4}){0,5})?|::(?:[0-9a-fA-F]{1,4}(?::[0-9a-fA-F]{1,4}){0,6}))"
                   r"(?:%\w+)?(?![\w:])")
_OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|\d\d?)"
_IPV4 = re.compile(rf"(?<![\d.]){_OCTET}(?:\.{_OCTET}){{3}}(?![\d.])")
_mots: list[str] = []
_mots_re = None


def _ponctuation(m: str) -> str:
    """Un chemin non entouré de guillemets s'arrête au texte ; sa ponctuation finale (« . », « ) »…) est gardée."""
    i = len(m)
    while i > 0 and m[i - 1] in ".,;): ":
        i -= 1
    return m[i:]


def filtrer(texte) -> str:
    """Retire d'un texte ce qui pourrait être personnel (chemins, adresses, noms entre guillemets, noms protégés)."""
    if not texte:
        return ""
    t = str(texte)
    t = _GUILLEMET_CHEMIN.sub(lambda m: m["o"] + "<chemin>" + m["f"], t)
    t = _GUILLEMET_NOM.sub(lambda m: m[0] if m["i"].strip() == "<chemin>" else m["o"] + "<nom>" + m["f"], t)
    t = _APOSTROPHE_FICHIER.sub("<nom>", t)
    t = _ADRESSE_WEB.sub("<adresse>", t)
    t = _COURRIEL.sub("<adresse>", t)
    t = _CHEMIN_RESEAU.sub(lambda m: "<chemin>" + _ponctuation(m[0]), t)
    t = _CHEMIN_WINDOWS.sub(lambda m: "<chemin>" + _ponctuation(m[0]), t)
    t = _CHEMIN_UNIX.sub("<chemin>", t)
    t = _IPV6.sub("<adresse>", t)
    t = _IPV4.sub("<adresse>", t)
    if _mots_re is not None:
        t = _mots_re.sub("<nom>", t)
    return t


def proteger(*mots) -> None:
    """Noms à ne jamais écrire (nom de l'utilisateur, du PC…) ; ceux de moins de 3 caractères sont ignorés."""
    global _mots_re
    with _verrou:
        for m in mots:
            m = (m or "").strip()
            if len(m) >= 3 and m.lower() not in (x.lower() for x in _mots):
                _mots.append(m)
        if _mots:
            _mots_re = re.compile(r"(?<![\w])(?:" + "|".join(re.escape(m) for m in sorted(_mots, key=len, reverse=True))
                                  + r")(?![\w])", re.IGNORECASE)


def pseudonyme(sorte: str, identite: str) -> str:
    """Repère anonyme et stable : « image #3fa2 » (empreinte SHA-256 : impossible de retrouver le nom)."""
    return f"{sorte} #{hashlib.sha256(identite.encode('utf-8')).hexdigest()[:4]}"


def pile_lisible(texte: str) -> str:
    """Pile d'appels Python : « File "D:\\…\\fenetre.py", line 12, in f » devient « fenetre.py ligne 12 dans f »
    (le nom du module est gardé, le dossier retiré)."""
    return re.sub(r'File "(?:[^"]*[\\/])?([^"\\/]+)", line (\d+),? in (\S+)', r"\1 ligne \2 dans \3", texte)


# ---------------------------------------------------------------- écriture
def dossier() -> Path | None:
    return _dossier


def fichier() -> Path | None:
    return _chemin


def detail_actif() -> bool:
    return _detail


def detail(oui: bool) -> None:
    """Mode dépannage : le détail technique est noté aussi. Jamais enregistré (repart éteint au démarrage)."""
    global _detail
    _detail = bool(oui)
    if oui:
        os.environ["PIXANE_DEPANNAGE"] = "1"     # pour les programmes lancés ensuite
        _installer_espion()
    else:
        os.environ.pop("PIXANE_DEPANNAGE", None)


def _jour_du_nom(nom: str) -> date | None:
    m = re.match(r"^.+-(\d{4})-(\d{2})-(\d{2})\.log$", nom)
    if not m:
        return None
    try:
        return date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return None


def nettoyer(dossier_: Path, aujourdhui: date) -> None:
    """Plus de 60 jours, ou plus de 50 Mo en tout : les plus anciens jours partent (jamais celui d'aujourd'hui).
    Aussi les anciens fichiers .dmp des versions précédentes (ils pouvaient contenir de la mémoire)."""
    limite = aujourdhui - timedelta(days=JOURS_GARDES - 1)
    gardes = []
    for f in dossier_.iterdir():
        try:
            if not f.is_file():
                continue
            if f.suffix.lower() == ".dmp":
                f.unlink()
                continue
            jour = _jour_du_nom(f.name)
            if jour is None:
                continue
            if jour < limite:
                f.unlink()
            else:
                gardes.append((jour, f.stat().st_size, f))
        except OSError:
            pass
    total = sum(t for _, t, _ in gardes)
    for jour, taille, f in sorted(gardes, key=lambda x: x[0]):
        if total <= TAILLE_MAX or jour >= aujourdhui:
            break
        try:
            f.unlink()
            total -= taille
        except OSError:
            pass


def _ouvrir_jour(maintenant: datetime) -> None:
    global _fichier, _chemin, _jour, _detail_coupe
    if _fichier:
        try:
            _fichier.close()
        except OSError:
            pass
    nettoyer(_dossier, maintenant.date())
    _chemin = _dossier / f"{_logiciel}-{maintenant:%Y-%m-%d}.log"
    _fichier = open(_chemin, "ab", buffering=0)
    _jour = maintenant.date()
    _detail_coupe = False


def _une_ligne(t: str) -> str:
    return t.replace("\r\n", "\n").replace("\n", " \u23CE ").replace("\r", " ").replace("\t", " ").strip()


def ecrire(niveau: str, texte: str, partie: str = "Program") -> None:
    """niveau : « info », « attention » (écrit en Info), « erreur », « plantage » (écrits en Error), « detail »."""
    global _dernier, _repetitions, _detail_coupe
    if _dossier is None:
        return
    n = {"info": "Info", "attention": "Info", "erreur": "Error", "plantage": "Error", "detail": "Detail"}.get(
        niveau.lower(), "Info")
    if n == "Detail" and not _detail:
        return
    message = _une_ligne(filtrer(texte))
    if niveau.lower() == "attention":
        message = "attention : " + message
    partie = partie if partie in PARTIES else "Program"
    with _verrou:
        try:
            maintenant = datetime.now()
            if maintenant.date() != _jour:
                _ouvrir_jour(maintenant)
            if n == "Detail":
                # un seul jour ne prend jamais tout : au-delà de la moitié de la limite, le détail s'arrête
                if _detail_coupe:
                    return
                if _chemin.stat().st_size > TAILLE_MAX // 2:
                    _detail_coupe = True
                    n, message = "Info", "Taille limite atteinte : le détail technique n'est plus noté aujourd'hui."
            heure = f"{maintenant:%Y-%m-%d %H:%M:%S}.{maintenant.microsecond // 1000:03d}"
            cle = partie + n + message
            if cle == _dernier and niveau.lower() != "plantage" and _repetitions < 100000:
                _repetitions += 1
                return
            lignes = []
            if _repetitions:
                lignes.append(f"{heure}\t{partie}\tInfo\t(message précédent répété {_repetitions} fois)")
            _repetitions, _dernier = 0, cle
            lignes.append(f"{heure}\t{partie}\t{n}\t{message}")
            _fichier.write(("\r\n".join(lignes) + "\r\n").encode("utf-8", "replace"))
        except OSError:
            pass


def info(texte: str, partie: str = "Program") -> None:
    ecrire("info", texte, partie)


def attention(texte: str, partie: str = "Program") -> None:
    ecrire("attention", texte, partie)


def erreur(texte: str, partie: str = "Program") -> None:
    ecrire("erreur", texte, partie)


def detail_(texte: str, partie: str = "Program") -> None:
    if _detail:
        ecrire("detail", texte, partie)


def exception(quoi: str, e: BaseException, partie: str = "Program") -> None:
    """Une erreur avec tout son détail : sa sorte, son message, les erreurs d'origine et l'endroit du code."""
    erreur(f"{quoi} : " + pile_lisible("".join(traceback.format_exception(type(e), e, e.__traceback__)).rstrip()),
           partie)


def ecrire_piles(raison: str) -> None:
    """Pile d'appels Python de chaque fil (fenêtre figée)."""
    if _dossier is None:
        return
    noms = {t.ident: t.name for t in threading.enumerate()}
    for ident, cadre in sys._current_frames().items():
        pile = "".join(traceback.format_stack(cadre)).rstrip()
        ecrire("plantage", f"pile du fil {ident} [{noms.get(ident, '?')}] ({raison}) :\n" + pile_lisible(pile))


# ---------------------------------------------------------------- le PC
def texte_systeme() -> str:
    if sys.platform == "win32":
        v = sys.getwindowsversion()
        nom = "11" if v.major == 10 and v.build >= 22000 else "10" if v.major == 10 else str(v.major)
        return f"Windows {nom} (version {v.build}), x64"
    return platform.platform()


def memoire_go() -> float:
    try:
        import ctypes

        class Memoire(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("total", ctypes.c_ulonglong), ("libre", ctypes.c_ulonglong),
                        ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong),
                        ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
        m = Memoire()
        m.dwLength = ctypes.sizeof(Memoire)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.total / 2 ** 30
    except Exception:
        return 0.0


def cartes_graphiques() -> str:
    cartes = []
    try:
        import winreg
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
                        cartes.append(f"{carte} (pilote {pilote})")
                except OSError:
                    continue
    except Exception:
        pass
    return " ; ".join(cartes) or "?"


def memoire_utilisee() -> str:
    try:
        import ctypes
        from ctypes import wintypes

        class Compteurs(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("a", ctypes.c_size_t), ("b", ctypes.c_size_t), ("c", ctypes.c_size_t),
                        ("d", ctypes.c_size_t), ("e", ctypes.c_size_t), ("f", ctypes.c_size_t)]
        c = Compteurs()
        c.cb = ctypes.sizeof(Compteurs)
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return f"{c.WorkingSetSize / 2 ** 20:.0f} Mo"
    except Exception:
        return "?"


def installation() -> str:
    dossier_programme = Path(sys.executable).resolve().parent
    for d in (dossier_programme, dossier_programme.parent):
        if (d / "unins000.exe").exists():
            return "installé"
    return "compilé ou copié"


def _pc() -> None:
    from . import __version__
    langue_ = "?"
    try:
        import ctypes
        tampon = ctypes.create_unicode_buffer(85)
        ctypes.windll.kernel32.GetUserDefaultLocaleName(tampon, 85)
        langue_ = tampon.value.split("-")[0] or "?"
    except Exception:
        pass
    info(f"Démarrage de {_logiciel} {__version__} ({texte_systeme()}, {installation()}, langue {langue_}, "
         f"Python {platform.python_version()})")
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        info(f"processeur : {cpu}, {os.cpu_count()} cœurs logiques ; mémoire : {memoire_go():.1f} Go ; "
             f"carte graphique : {cartes_graphiques()}")
    except Exception:   # renseignements seulement : ne jamais empêcher le démarrage
        pass


def _plantage_precedent() -> None:
    """Le fichier de plantage de la séance précédente (écrit par faulthandler) : résumé filtré dans le journal."""
    global _plantage
    chemin = _dossier / f"{_logiciel}-plantage.txt"
    try:
        if chemin.exists() and chemin.stat().st_size > 0:
            texte = chemin.read_text(encoding="utf-8", errors="replace").strip()
            ecrire("plantage", "Arrêt imprévu lors de la séance précédente :\n" + pile_lisible(texte)[-6000:])
        _plantage = open(chemin, "w", encoding="utf-8")
        faulthandler.enable(file=_plantage, all_threads=True)
    except OSError:
        pass


def demarrer(logiciel: str = "Pixane Photo") -> None:
    """Au tout début du programme : ouvre le journal du jour, efface les anciens, écrit la première ligne."""
    global _logiciel, _dossier, _detail
    if _dossier is not None:
        return
    _logiciel = logiciel
    _detail = False         # le mode dépannage repart éteint à chaque démarrage
    os.environ.pop("PIXANE_DEPANNAGE", None)
    proteger(os.environ.get("USERNAME"), os.environ.get("COMPUTERNAME"), os.environ.get("USERDOMAIN"))
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Pixane" / "logs"
    if os.environ.get("PIXANE_REGLAGES"):
        base = base / "essais"
    try:
        base.mkdir(parents=True, exist_ok=True)
        _dossier = base
        _ouvrir_jour(datetime.now())
    except OSError:
        _dossier = None
        return
    _pc()
    _plantage_precedent()
    # erreurs dans un fil de calcul (les erreurs du fil principal passent par sys.excepthook, voir __main__)
    ancien = threading.excepthook

    def crochet_fil(args):
        nom = args.thread.name if args.thread else "?"
        erreur(f"erreur dans le fil [{nom}] :\n" + pile_lisible(
            "".join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback)).rstrip()))
        ancien(args)
    threading.excepthook = crochet_fil


def arreter() -> None:
    info(f"Fermeture de {_logiciel}")
    try:
        faulthandler.disable()
        if _plantage:
            _plantage.close()
            (_dossier / f"{_logiciel}-plantage.txt").unlink(missing_ok=True)   # fermeture normale : rien à garder
    except OSError:
        pass


# ---------------------------------------------------------------- partie Qt
def finir(code: int = 0) -> None:
    """Fin du logiciel, fenêtre déjà fermée et réglages rangés : sans laisser Python détruire les fenêtres une à une dans un
    ordre au hasard, ce qui plante parfois (accès mémoire interdit) après la fermeture."""
    from PySide6.QtCore import QSettings
    QSettings("Pixane", os.environ.get("PIXANE_REGLAGES", "Pixane")).sync()
    arreter()
    for s in (sys.stdout, sys.stderr):
        try:
            s.flush()
        except (AttributeError, OSError, ValueError):
            pass
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.TerminateProcess(ctypes.c_void_p(-1), code)
    os._exit(code)


def installer_qt() -> None:
    """Messages de Qt dans le journal (ordinaires : en mode dépannage seulement) ; chaque message d'erreur affiché."""
    from PySide6.QtCore import QtMsgType, qInstallMessageHandler

    def sur_message(genre, _contexte, texte):
        if genre in (QtMsgType.QtDebugMsg, QtMsgType.QtInfoMsg):
            detail_(f"Qt : {texte}")
        elif genre == QtMsgType.QtWarningMsg:
            attention(f"Qt : {texte}")
        else:
            erreur(f"Qt : {texte}")
    qInstallMessageHandler(sur_message)
    _suivre_messages()


def _suivre_messages() -> None:
    """Chaque message d'erreur affiché (QMessageBox.critical / warning) est toujours noté ; en mode dépannage, la
    réponse donnée aux questions."""
    from PySide6.QtWidgets import QMessageBox
    if getattr(QMessageBox, "_jb_suivi", False):
        return
    QMessageBox._jb_suivi = True
    critique, avertir, question = QMessageBox.critical, QMessageBox.warning, QMessageBox.question

    def texte_bouton(r):
        try:
            return QMessageBox.StandardButton(r).name
        except (ValueError, TypeError, AttributeError):
            return str(r)

    def critical(parent, titre, texte, *a, **k):
        erreur(f"Message affiché [{titre}] : {texte}")
        return critique(parent, titre, texte, *a, **k)

    def warning(parent, titre, texte, *a, **k):
        erreur(f"Message affiché [{titre}] : {texte}")
        return avertir(parent, titre, texte, *a, **k)

    def question_(parent, titre, texte, *a, **k):
        r = question(parent, titre, texte, *a, **k)
        detail_(f"Question [{titre}] : {texte_bouton(r)}")
        return r
    QMessageBox.critical = staticmethod(critical)
    QMessageBox.warning = staticmethod(warning)
    QMessageBox.question = staticmethod(question_)


_source = ("", 0.0)
_espion = None


def _installer_espion() -> None:
    """Mode dépannage : d'où vient une commande (touche, menu, bouton). Le filtre n'est posé qu'en mode dépannage
    (chaque évènement de la fenêtre y passe)."""
    global _espion
    try:
        from PySide6.QtCore import QEvent, QObject
        from PySide6.QtWidgets import QAbstractButton, QApplication, QMenu
    except ImportError:
        return
    app = QApplication.instance()
    if _espion is not None or app is None:
        return

    class Espion(QObject):
        def eventFilter(self, o, e):
            global _source
            if not _detail:
                return False
            t = e.type()
            if t == QEvent.Shortcut:
                _source = (f"touche {e.key().toString()}", time.monotonic())
            elif t == QEvent.MouseButtonRelease:
                if isinstance(o, QMenu):
                    _source = (f"menu {o.title().replace('&', '')}", time.monotonic())
                elif isinstance(o, QAbstractButton):
                    _source = ("bouton", time.monotonic())
            return False
    _espion = Espion(app)
    app.installEventFilter(_espion)


def chien_de_garde(secondes: int = 10) -> None:
    """Si la fenêtre ne répond plus depuis « secondes » : piles de tous les fils (une fois par blocage), puis la durée
    du blocage quand elle répond de nouveau. En mode dépannage : aussi les petits blocages (plus d'1,5 s) et la
    mémoire utilisée toutes les 5 minutes. À appeler depuis le fil principal, après la création de l'application."""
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
        fige, debut, dernier_tour, pause, tours = False, 0.0, time.monotonic(), 0.0, 0
        while True:
            time.sleep(1)
            tours += 1
            maintenant = time.monotonic()
            if maintenant - dernier_tour > 5:          # sortie de veille : la fenêtre n'y est pour rien
                _battement = maintenant
            dernier_tour = maintenant
            ecart = maintenant - _battement
            if ecart > 1.5:
                pause = max(pause, ecart)
            elif pause:
                detail_(f"Fenêtre figée pendant environ {pause:.1f} s")
                pause = 0.0
            if tours % 300 == 0 and _detail:
                detail_(f"Mémoire : {memoire_utilisee()} utilisée, {threading.active_count()} fils Python")
            if not fige and ecart > secondes:
                fige, debut = True, _battement
                erreur(f"la fenêtre ne répond plus depuis {ecart:.0f} s")
                ecrire_piles("fenêtre figée")
            elif fige and ecart < 2:
                fige = False
                attention(f"la fenêtre répond de nouveau, après {_battement - debut:.1f} s sans réponse")
    threading.Thread(target=garder, name="chien de garde", daemon=True).start()


def suivre_actions(fenetre) -> None:
    """Mode dépannage : chaque commande (menu, raccourci, bouton d'outil), avec sa touche, son menu ou son bouton."""
    from PySide6.QtGui import QAction
    for a in fenetre.findChildren(QAction):
        if a.property("jb_suivie") or a.isSeparator():
            continue
        a.setProperty("jb_suivie", True)

        def noter(coche=False, a=a):
            if not _detail:
                return
            t = re.sub(r"&(?!&)", "", a.text()) or a.objectName()
            if a.isCheckable():
                t += " (oui)" if coche else " (non)"
            source = _source[0] if time.monotonic() - _source[1] < 0.4 else "autre"
            detail_(f"Commande : {t} ({source})")
        a.triggered.connect(noter)


def ouvrir_dossier() -> None:
    if _dossier is not None:
        os.startfile(str(_dossier))


def reglages_simples(reglages) -> list[str]:
    """Réglages enregistrés : cases, choix courts et nombres, jamais un texte libre, un chemin, une taille de fenêtre
    ni une liste (pour une liste, seulement son nombre d'éléments)."""
    interdit = re.compile(r"geometr|etat|state|fenetre|position|dossier|chemin|recent|fichier|projet|dernier|splitter|"
                          r"colonne|cle|jeton|token|mot|api|url|adresse|nom|texte|police|chaine|modele|liste|favori|"
                          r"dock|consigne|calque", re.IGNORECASE)
    choix = re.compile(r"^[A-Za-z0-9_.\-]{1,24}$")
    r = []
    for cle in reglages.allKeys():
        if interdit.search(cle):
            continue
        v = reglages.value(cle)
        if isinstance(v, (list, tuple)):
            r.append(f"{cle} : {len(v)} élément(s)")
            continue
        if v is None or isinstance(v, (bytes, bytearray)) or type(v).__name__ == "QByteArray":
            continue
        t = str(v)
        if t and choix.match(t):
            r.append(f"{cle} = {t}")
    return r
