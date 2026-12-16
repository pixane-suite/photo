"""Mémoire vive du PC et réglages qui en dépendent (09/12/2026).

Récupérer le fond (Qwen-Image-Edit, environ 15 Go, et son encodeur, 9 Go) et les outils Flux chargent de très gros
modèles : avec 8 Go de mémoire graphique, le reste passe par la mémoire vive. Sous 24 Go, Windows en met une partie
sur le disque et un calcul peut prendre 10 à 30 minutes au lieu de 2, ou le moteur s'arrêter faute de mémoire.

- ram_go() : mémoire vive du PC, en Go ;
- memoire_reduite(reglages) : moteur IA démarré en mode « mémoire réduite » (réglage « moteur_memoire » : auto,
  normale, reduite ; auto = réduite sous 24 Go) ;
- fond_leger(reglages) : version légère de Qwen-Image-Edit voulue (réglage « fond_version » : auto, normale, legere,
  maximale ; auto = légère sous 24 Go) ;
- carte_go() : mémoire de la plus grosse carte graphique, en Go ; fond_maximal(reglages) : version Q8 de
  Qwen-Image-Edit voulue (« maximale », seulement avec une carte d'au moins CARTE_MAXIMALE Go)."""
from __future__ import annotations

import sys

PEU = 24.0                  # Go : en dessous, le PC a peu de mémoire pour les gros modèles
MARGE = 3.0                 # Go laissés libres pour Windows et les autres logiciels avant un gros calcul
CLE_MODE = "moteur_memoire"
CLE_FOND = "fond_version"
CLE_PREVENIR = "prevenir_memoire"
CARTE_MAXIMALE = 16.0       # Go de mémoire graphique pour proposer la qualité maximale (Qwen Q8, 22 Go)
# options de ComfyUI pour le mode « mémoire réduite » : les résultats des étapes ne sont pas gardés (chaque modèle
# est relu au calcul suivant) et la mémoire n'est pas verrouillée (Windows peut la reprendre)
OPTIONS_REDUITE = ["--cache-none", "--disable-pinned-memory"]


def ram_go() -> float:
    """Mémoire vive totale du PC, en Go (0 si on ne sait pas la lire). Essais : PIXANE_ESSAI_RAM=<Go>."""
    import os
    if os.environ.get("PIXANE_ESSAI_RAM"):
        try:
            return float(os.environ["PIXANE_ESSAI_RAM"])
        except ValueError:
            pass
    if sys.platform == "win32":
        try:
            import ctypes

            class Etat(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            e = Etat()
            e.dwLength = ctypes.sizeof(Etat)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e)):
                return e.ullTotalPhys / 1024 ** 3
        except Exception:
            pass
        return 0.0
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3
    except (ValueError, OSError, AttributeError):
        return 0.0


def disponible_go() -> float:
    """Mémoire vive libre maintenant, en Go (0 si on ne sait pas la lire). Essais : PIXANE_ESSAI_LIBRE=<Go>."""
    import os
    if os.environ.get("PIXANE_ESSAI_LIBRE"):
        try:
            return float(os.environ["PIXANE_ESSAI_LIBRE"])
        except ValueError:
            pass
    if sys.platform == "win32":
        try:
            import ctypes

            class Etat(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            e = Etat()
            e.dwLength = ctypes.sizeof(Etat)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e)):
                return e.ullAvailPhys / 1024 ** 3
        except Exception:
            pass
        return 0.0
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_AVPHYS_PAGES") / 1024 ** 3
    except (ValueError, OSError, AttributeError):
        return 0.0


def place_manquante(besoin_go: float, carte_go: float, libre_go: float) -> float:
    """Go qui manquent pour charger des modèles de besoin_go (0 : assez de place). Une partie des modèles va sur la
    carte graphique (carte_go) ; on garde MARGE Go pour Windows et les logiciels ouverts. libre_go 0 : inconnu."""
    if libre_go <= 0 or besoin_go <= 0:
        return 0.0
    en_memoire_vive = max(2.0, besoin_go - 0.6 * max(carte_go, 0.0))
    return max(0.0, en_memoire_vive + MARGE - libre_go)


def peu_de_memoire() -> bool:
    r = ram_go()
    return 0 < r < PEU


def _choix(reglages, cle: str) -> str:
    v = str(reglages.value(cle, "auto") or "auto") if reglages is not None else "auto"
    return v if v in ("auto", "normale", "reduite", "legere", "maximale") else "auto"


def memoire_reduite(reglages) -> bool:
    v = _choix(reglages, CLE_MODE)
    return v == "reduite" or (v == "auto" and peu_de_memoire())


def fond_leger(reglages) -> bool:
    v = _choix(reglages, CLE_FOND)
    return v == "legere" or (v == "auto" and peu_de_memoire())


def carte_go() -> float:
    """Mémoire de la plus grosse carte graphique, en Go (0 si on ne sait pas la lire ; registre de Windows, comme le
    rapport pour l'auteur). Essais : PIXANE_ESSAI_VRAM=<Go>."""
    import os
    if os.environ.get("PIXANE_ESSAI_VRAM"):
        try:
            return float(os.environ["PIXANE_ESSAI_VRAM"])
        except ValueError:
            pass
    if sys.platform != "win32":
        return 0.0
    plus = 0
    try:
        import winreg
        classe = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, classe) as k:
            for i in range(16):
                try:
                    with winreg.OpenKey(k, f"{i:04d}") as c:
                        m = winreg.QueryValueEx(c, "HardwareInformation.qwMemorySize")[0]
                except OSError:
                    continue
                if isinstance(m, bytes):
                    m = int.from_bytes(m[:8], "little")
                if isinstance(m, int):
                    plus = max(plus, m)
    except OSError:
        return 0.0
    return plus / 2 ** 30


def fond_maximal(reglages) -> bool:
    """Qualité maximale (Qwen-Image-Edit Q8) : choisie dans les Préférences, et carte assez grosse (sinon, la normale).
    Jamais en automatique : 22 Go de plus à télécharger, un peu plus lente."""
    return _choix(reglages, CLE_FOND) == "maximale" and carte_go() >= CARTE_MAXIMALE
