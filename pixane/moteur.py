"""Moteur IA : ComfyUI lancé en arrière-plan, sans fenêtre.

Le programme cherche d'abord un ComfyUI déjà ouvert (port 8188, celui de Comfy Desktop).
Sinon, il utilise le moteur commun de la Suite (port 8189), tenu par le gardien (gardien_moteur.py) : Photo s'y
inscrit, le gardien le démarre au besoin et ne l'arrête que lorsque plus aucun logiciel Pixane ne s'en sert.
"""
from __future__ import annotations

import glob
import io
import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import websocket

from . import gardien_moteur, memoire, recettes
from .langue import tr

DOSSIER_APP = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Pixane"
DOSSIER_GARDIEN = DOSSIER_APP / "moteur"     # échange avec le gardien du moteur commun (Photo, Video, Motion)
FICHIER_CONFIG = DOSSIER_APP / "config.json"
PORT_EXTERNE = 8188   # ComfyUI Desktop, s'il est ouvert
PORT_INTERNE = 8189   # notre moteur caché
REPOS = 30.0          # s sans nouveau calcul : le moteur est vidé si la mémoire libre est sous SEUIL_REPOS
SEUIL_REPOS = 8.0     # Go libres : en dessous, les gros modèles laissés chargés gênent Windows et les autres logiciels
PAUSE_MEMOIRE = 20    # s : attente au plus, après avoir déchargé le moteur, que Windows rende la mémoire

NOEUDS_NECESSAIRES = ["InpaintCropImproved", "INPAINT_InpaintWithModel", "UltimateSDUpscale"]


def ctypes_kernel32():
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenMutexW.restype = wintypes.HANDLE
    k.OpenMutexW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    return k


class ErreurMoteur(Exception):
    pass


class Annule(Exception):
    pass


def lire_config() -> dict:
    try:
        return json.loads(FICHIER_CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def dossier_comfyui(d: Path) -> Path | None:
    """Dossier qui contient main.py, à partir du dossier donné ou d'un dossier parent courant
    (ComfyUI portable : <dossier>\\ComfyUI ; ComfyUI Desktop : <dossier de base>\\ComfyUI\\ComfyUI)."""
    for c in (d, d / "ComfyUI", d / "ComfyUI" / "ComfyUI"):
        if (c / "main.py").is_file():
            return c
    return None


def python_comfyui(d: Path) -> Path | None:
    """Python qui fait tourner ComfyUI (dossier de main.py donné)."""
    for p in (d / ".venv" / "Scripts" / "python.exe",             # ComfyUI Desktop
              d.parent / "python_embeded" / "python.exe",         # ComfyUI portable
              d.parent / ".venv" / "Scripts" / "python.exe",
              d.parent.parent / ".venv" / "Scripts" / "python.exe"):
        if p.is_file():
            return p
    return None


def options_memoire(dossier: Path) -> list[str]:
    """Mode « mémoire réduite » (PC avec peu de mémoire vive, ou choisi dans les Préférences) : options de ComfyUI,
    seulement celles que ce ComfyUI connaît (une option inconnue l'empêcherait de démarrer)."""
    try:
        from PySide6.QtCore import QSettings
        from . import memoire
        if not memoire.memoire_reduite(QSettings("Pixane", os.environ.get("PIXANE_REGLAGES", "Pixane"))):
            return []
        connues = (Path(dossier) / "comfy" / "cli_args.py").read_text(encoding="utf-8", errors="replace")
        return [o for o in memoire.OPTIONS_REDUITE if f'"{o}"' in connues]
    except Exception:                      # réglages ou ComfyUI illisibles : démarrage normal
        return []


def candidats_comfyui() -> list[Path]:
    """Endroits où chercher ComfyUI, du plus sûr au moins sûr."""
    candidats = []
    conf = lire_config()
    if conf.get("comfyui_dir"):
        candidats.append(Path(conf["comfyui_dir"]))
    try:                                   # choisi dans l'installateur (registre, réglages de Pixane)
        from PySide6.QtCore import QSettings
        choisi = QSettings("Pixane", os.environ.get("PIXANE_REGLAGES", "Pixane")).value("comfyui_dir")
        if choisi:
            candidats.append(Path(str(choisi)))
    except Exception:
        pass
    try:                                   # ComfyUI Desktop : son dossier de base
        base = json.loads((Path(os.environ.get("APPDATA", "")) / "ComfyUI" / "config.json")
                          .read_text(encoding="utf-8")).get("basePath")
        if base:
            candidats.append(Path(base))
    except (OSError, ValueError):
        pass
    candidats.append(DOSSIER_APP / "moteur" / "ComfyUI_windows_portable")   # installé par Pixane
    candidats.append(DOSSIER_APP.parent / "Chrypix" / "moteur" / "ComfyUI_windows_portable")   # ancien nom
    return candidats


def trouver_comfyui() -> dict | None:
    """Renvoie {dir, python, chemins_modeles} ou None si ComfyUI n'est pas installé."""
    conf = lire_config()
    for c in candidats_comfyui():
        d = dossier_comfyui(c)
        python = python_comfyui(d) if d else None
        if d and python:
            chemins = conf.get("extra_model_paths")
            if not chemins:
                yamls = glob.glob(os.path.join(os.environ.get("APPDATA", ""), "Comfy Desktop",
                                               "instance-model-paths", "*.yaml"))
                yamls.sort(key=os.path.getmtime, reverse=True)
                chemins = yamls[0] if yamls else None
            return {"dir": d, "python": python, "chemins_modeles": chemins}
    return None


def _multipart(champs: dict, fichiers: dict) -> tuple[bytes, str]:
    limite = uuid.uuid4().hex
    corps = io.BytesIO()
    for nom, valeur in champs.items():
        corps.write(f'--{limite}\r\nContent-Disposition: form-data; name="{nom}"\r\n\r\n{valeur}\r\n'.encode())
    for nom, (fichier, donnees, mime) in fichiers.items():
        corps.write(f'--{limite}\r\nContent-Disposition: form-data; name="{nom}"; filename="{fichier}"\r\n'
                    f'Content-Type: {mime}\r\n\r\n'.encode())
        corps.write(donnees)
        corps.write(b"\r\n")
    corps.write(f"--{limite}--\r\n".encode())
    return corps.getvalue(), f"multipart/form-data; boundary={limite}"


class Moteur:
    def __init__(self):
        self.url: str | None = None
        self.processus: subprocess.Popen | None = None
        self.etat = "arrêté"
        self.client_id = uuid.uuid4().hex
        self._verrou = threading.Lock()
        self._arret = threading.Event()   # le programme se ferme
        self.infos: dict = {}             # /object_info de ComfyUI (ce qu'il sait faire, ses modèles)
        self.noeuds_manquants: list[str] = []
        self._memoire: float | None = None
        self.externe = False              # ComfyUI déjà ouvert (ComfyUI Desktop) : Pixane ne peut pas le relancer
        self._gros: set[str] = set()      # gros modèles (Flux, Qwen…) chargés par les dernières recettes
        self._tailles: dict[str, float] | None = None    # taille des modèles sur le disque (Go), lue une fois
        self._repos: threading.Timer | None = None      # vidage prévu après un calcul (voir _au_repos)
        self._inscrit = False             # inscrit auprès du gardien du moteur commun
        self.relance = False              # au démarrage : demander au gardien de relancer le moteur (extensions)

    # ------------------------------------------------------------------ réseau
    def _requete(self, chemin: str, donnees: bytes | None = None, type_contenu: str = "application/json",
                 delai: float = 30) -> bytes:
        req = urllib.request.Request(self.url + chemin, data=donnees,
                                     headers={"Content-Type": type_contenu} if donnees is not None else {})
        with urllib.request.urlopen(req, timeout=delai) as r:
            return r.read()

    def _json(self, chemin: str, objet=None, delai: float = 30):
        donnees = json.dumps(objet).encode() if objet is not None else None
        return json.loads(self._requete(chemin, donnees, delai=delai))

    @staticmethod
    def _repond(url: str) -> bool:
        try:
            with urllib.request.urlopen(url + "/system_stats", timeout=2) as r:
                return r.status == 200
        except (OSError, urllib.error.URLError):
            return False

    # ------------------------------------------------------------ démarrage
    def demarrer(self, signaler=lambda texte: None) -> None:
        """Bloquant (à appeler dans un fil secondaire)."""
        self._gros = set()
        url = f"http://127.0.0.1:{PORT_EXTERNE}"
        if self._repond(url):                 # ComfyUI Desktop ouvert : utilisé tel quel
            self.url = url
            self.externe = True
            self._verifier_noeuds()
            self.etat = "prêt"
            signaler(tr("prêt (ComfyUI déjà ouvert)"))
            return

        install = trouver_comfyui()
        if install is None:
            if self._repond(f"http://127.0.0.1:{PORT_INTERNE}"):   # moteur commun déjà là (lancé par un autre)
                install = {}
            else:
                self.etat = "introuvable"
                raise ErreurMoteur(tr("ComfyUI n'est pas installé sur ce PC (ou pas à l'endroit attendu)."))
        if self._arret.is_set():
            return
        self.url = f"http://127.0.0.1:{PORT_INTERNE}"
        self._inscrire()
        if install:
            self._ecrire_commande(install)
            self._lancer_gardien(install)
            if self.relance:                  # nouvelles extensions ou options : relancé pour tous les logiciels
                self._demander("redemarrer")
        if not self._repond(self.url):
            signaler(tr("démarrage…"))
        debut = time.time()
        while time.time() - debut < 240:
            if self._arret.is_set():
                return
            etat = self._etat_gardien()
            if etat.startswith("erreur"):
                self.etat = "erreur"
                raise ErreurMoteur(tr("Le moteur s'est arrêté au démarrage. Détails : {fichier}",
                                      fichier=DOSSIER_APP / 'moteur.log'))
            if self._repond(self.url):
                self._verifier_noeuds()
                self.etat = "prêt"
                signaler(tr("prêt"))
                return
            time.sleep(1)
        self.etat = "erreur"
        raise ErreurMoteur(tr("Le moteur ne répond pas après 4 minutes."))

    # ------------------------------------------------------------ moteur commun (gardien)
    def _inscrire(self):
        """Photo utilise le moteur : le gardien le garde allumé tant que ce fichier (et Photo) existent."""
        DOSSIER_GARDIEN.joinpath("clients").mkdir(parents=True, exist_ok=True)
        pid = os.getpid()
        DOSSIER_GARDIEN.joinpath("clients", str(pid)).write_text(
            f"{pid} {gardien_moteur.heure_creation(pid)} Pixane Photo", encoding="utf-8")
        self._inscrit = True

    def _desinscrire(self):
        if self._inscrit:
            DOSSIER_GARDIEN.joinpath("clients", str(os.getpid())).unlink(missing_ok=True)
            self._inscrit = False

    @staticmethod
    def _ecrire_commande(install: dict):
        arguments = ["main.py", "--listen", "127.0.0.1", "--port", str(PORT_INTERNE), "--disable-auto-launch"]
        if install["chemins_modeles"]:
            arguments += ["--extra-model-paths-config", install["chemins_modeles"]]
        arguments += options_memoire(Path(install["dir"]))
        commande = {"python": str(install["python"]), "dossier": str(install["dir"]), "arguments": arguments,
                    "journal": str(DOSSIER_APP / "moteur.log"), "par": "Pixane Photo"}
        temporaire = DOSSIER_GARDIEN / "commande.json.tmp"
        temporaire.write_text(json.dumps(commande, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(temporaire, DOSSIER_GARDIEN / "commande.json")

    @staticmethod
    def _gardien_en_marche() -> bool:
        k = ctypes_kernel32()
        h = k.OpenMutexW(0x00100000, False, "Local\\PixaneGardienMoteur")   # SYNCHRONIZE
        if h:
            k.CloseHandle(h)
            return True
        return False

    def _lancer_gardien(self, install: dict):
        if self._gardien_en_marche():
            return
        script = Path(__file__).with_name("gardien_moteur.py")
        # indépendant de Photo (il survit à sa fermeture tant qu'un autre logiciel Pixane utilise le moteur)
        subprocess.Popen([str(install["python"]), str(script), str(DOSSIER_GARDIEN)], cwd=str(DOSSIER_GARDIEN),
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
                         | 0x01000000, close_fds=True)            # CREATE_BREAKAWAY_FROM_JOB
        for _ in range(50):
            if self._gardien_en_marche():
                return
            time.sleep(0.1)

    @staticmethod
    def _demander(demande: str, attente: float = 30):
        """Demande au gardien (redemarrer, arreter), puis attend qu'il l'ait prise."""
        f = DOSSIER_GARDIEN / "demande"
        f.write_text(demande, encoding="utf-8")
        debut = time.time()
        while f.exists() and time.time() - debut < attente:
            time.sleep(0.2)

    @staticmethod
    def _etat_gardien() -> str:
        try:
            return (DOSSIER_GARDIEN / "etat").read_text(encoding="utf-8").strip()
        except OSError:
            return ""

    def arreter_pour_tous(self):
        """ComfyUI va être remplacé : le moteur commun est arrêté (pour tous les logiciels) jusqu'au redémarrage."""
        if not self.externe and self._gardien_en_marche():
            self._demander("arreter")
            debut = time.time()
            while self._repond(f"http://127.0.0.1:{PORT_INTERNE}") and time.time() - debut < 20:
                time.sleep(0.5)
        self.etat = "arrêté"

    def _verifier_noeuds(self):
        """Lit ce que ComfyUI a (extensions, modèles). S'il manque quelque chose, Pixane le proposera
        (completer_moteur) ; les actions qui en ont besoin préviennent en attendant."""
        infos = self._json("/object_info", delai=60)
        self.infos = infos
        self.noeuds_manquants = [n for n in NOEUDS_NECESSAIRES if n not in infos]
        recettes.configurer(infos)          # Flux Fill : version complète ou GGUF, selon ce qui est installé

    def dossiers_modeles(self) -> dict[str, list[str]]:
        """Dossiers de modèles de ComfyUI, par genre (le premier est celui où il range les nouveaux)."""
        try:
            return {d["name"]: d["folders"] for d in self._json("/experiment/models", delai=30)}
        except Exception:
            return {}

    def memoire_graphique(self) -> float | None:
        """Mémoire de la carte graphique, en Go (None : inconnue). Lue une fois."""
        if self._memoire is None and self.url:
            try:
                self._memoire = max(d.get("vram_total", 0) for d in self._json("/system_stats", delai=3)["devices"]
                                    ) / 1024 ** 3
            except (OSError, ValueError, KeyError):
                pass
        return self._memoire

    def arreter(self):
        """Photo n'utilise plus le moteur (fermeture) : désinscrit ; le gardien l'arrête si plus personne ne s'en sert."""
        self._arret.set()
        self._desinscrire()
        self.etat = "arrêté"

    # ------------------------------------------------------------ travail
    def envoyer_image(self, png: bytes) -> str:
        nom = f"{uuid.uuid4().hex}.png"
        corps, type_contenu = _multipart({"subfolder": "pixane", "type": "input", "overwrite": "true"},
                                         {"image": (nom, png, "image/png")})
        rep = json.loads(self._requete("/upload/image", corps, type_contenu, delai=120))
        return f"{rep['subfolder']}/{rep['name']}" if rep.get("subfolder") else rep["name"]

    def liberer(self) -> None:
        """Décharge tous les modèles (mémoire vive et carte graphique)."""
        try:
            self._requete("/free", json.dumps({"unload_models": True, "free_memory": True}).encode())
        except (OSError, ValueError):
            pass
        self._gros = set()

    @staticmethod
    def gros_modeles(prompt: dict) -> set[str]:
        """Les gros modèles d'une recette : modèles de dessin (unet) et lecteurs de texte (clip), de 4 à 16 Go."""
        cles = ("unet_name", "clip_name", "clip_name1", "clip_name2")
        return {str(n["inputs"][k]) for n in prompt.values() if isinstance(n, dict)
                for k in cles if isinstance(n.get("inputs", {}).get(k), str)}

    def _avant(self, prompt: dict) -> None:
        """ComfyUI garde en mémoire tous les modèles déjà servis : Flux puis Qwen dépassent 32 Go de mémoire vive.
        Quand une recette a besoin d'autres gros modèles que ceux chargés, tout est déchargé avant (quelques
        secondes de chargement de plus, mais plus de PC saturé)."""
        gros = self.gros_modeles(prompt)
        if gros and self._gros and not gros <= self._gros:
            self.liberer()
        if gros and not gros <= self._gros:
            self._faire_place(gros - self._gros)
        self._gros |= gros

    def _occupe(self) -> bool:
        """Le moteur commun calcule ou a des calculs en attente (pour un autre logiciel de la Suite : Photo ne lance
        les siens qu'un à la fois)."""
        try:
            q = self._json("/queue", delai=5)
            return bool(q.get("queue_running") or q.get("queue_pending"))
        except (OSError, ValueError, AttributeError):
            return False

    def _attendre_libre(self, annuler: threading.Event, progres) -> None:
        """Avant un gros calcul : attendre que le moteur ait fini le travail d'un autre logiciel de la Suite (Photo et
        Video ouverts en même temps). Sinon leurs gros modèles (Qwen + Flux…) seraient chargés ensemble et la mémoire
        déborderait. Ensuite seulement, _avant vérifie la place et vide le moteur si besoin."""
        debut = time.time()
        while self._occupe():
            if annuler.is_set():
                raise Annule()
            progres({"secondes": time.time() - debut, "fraction": None, "restant": None,
                     "etape": tr("En attente : le moteur IA travaille pour un autre logiciel de la Suite")})
            time.sleep(1)

    def _faire_place(self, nouveaux: set[str]) -> None:
        """Avant de charger de gros modèles : assez de mémoire vive libre ? Sinon tout est déchargé (y compris ce
        qu'un autre logiciel de la Suite ou une session précédente a laissé dans le moteur commun), puis pause le
        temps que Windows rende la mémoire. Essais du 11/12/2026 : Flux resté chargé + Qwen = PC à court de mémoire.
        Si la place manque encore après la pause, le calcul part quand même (Windows se sert du disque : plus lent)."""
        manque = memoire.place_manquante(self._taille_go(nouveaux), self.memoire_graphique() or 0.0,
                                         memoire.disponible_go())
        if manque <= 0:
            return
        self.liberer()
        debut = time.time()
        meilleur, depuis = memoire.disponible_go(), debut
        while time.time() - debut < PAUSE_MEMOIRE:
            time.sleep(0.5)
            libre = memoire.disponible_go()
            if memoire.place_manquante(self._taille_go(nouveaux), self.memoire_graphique() or 0.0, libre) <= 0:
                break
            if libre > meilleur + 0.2:
                meilleur, depuis = libre, time.time()
            elif time.time() - depuis > 3:            # la mémoire ne remonte plus : petit PC, inutile d'attendre
                break

    def _taille_go(self, noms: set[str]) -> float:
        """Taille sur le disque des modèles nommés, en Go (8 Go par modèle introuvable : on compte large)."""
        if self._tailles is None:
            self._tailles = {}
            dossiers = self.dossiers_modeles()
            for genre in ("diffusion_models", "unet", "text_encoders", "clip"):
                for d in dossiers.get(genre, []):
                    try:
                        for f in Path(d).rglob("*"):
                            if f.suffix.lower() in (".safetensors", ".gguf", ".sft", ".pt", ".bin", ".pth"):
                                nom = f.relative_to(d).as_posix()
                                self._tailles.setdefault(nom, f.stat().st_size / 1024 ** 3)
                    except OSError:
                        pass
        return sum(self._tailles.get(n.replace("\\", "/"), 8.0) for n in noms)

    def executer(self, prompt: dict, sorties: dict[str, str], annuler: threading.Event,
                 progres=lambda info: None, nb_morceaux: int = 1) -> list[tuple[str, bytes]]:
        """Lance une recette et renvoie [(libellé, png), ...] dans l'ordre de `sorties`.

        `progres` reçoit un dict {secondes, etape, fraction (0..1 ou None), restant (s ou None)}.
        """
        if self._repos is not None:               # un nouveau calcul suit : les modèles chargés resservent
            self._repos.cancel()
        try:
            return self._executer(prompt, sorties, annuler, progres, nb_morceaux)
        finally:
            if self._gros:
                self._repos = threading.Timer(REPOS, self._au_repos)
                self._repos.daemon = True
                self._repos.start()

    def _au_repos(self) -> None:
        """Après un calcul, sans nouveau calcul pendant REPOS s : ComfyUI garde ses gros modèles en mémoire vive
        (24 Go et plus après Qwen ou Flux). Si la mémoire libre du PC est sous SEUIL_REPOS Go, le moteur est vidé,
        pour Windows et les autres logiciels (PC de 16 ou 32 Go). Pas pendant un calcul d'un autre logiciel de la
        Suite. Le calcul suivant recharge son modèle (une demi-minute de plus)."""
        if self._arret.is_set() or not self._gros or not self._verrou.acquire(blocking=False):
            return
        try:
            libre = memoire.disponible_go()
            if 0 < libre < SEUIL_REPOS and not self._occupe():
                self.liberer()
        finally:
            self._verrou.release()

    def _executer(self, prompt: dict, sorties: dict[str, str], annuler: threading.Event,
                  progres, nb_morceaux: int) -> list[tuple[str, bytes]]:
        with self._verrou:
            if self.gros_modeles(prompt):
                self._attendre_libre(annuler, progres)
            self._avant(prompt)
            suivi = Suivi(prompt, nb_morceaux)
            ws = self._ouvrir_ws()
            try:
                try:
                    rep = self._json("/prompt", {"prompt": prompt, "client_id": self.client_id})
                except urllib.error.HTTPError as e:
                    raise ErreurMoteur(tr("ComfyUI refuse la recette : {detail}",
                                          detail=e.read().decode(errors="replace")[:800]))
                pid = rep["prompt_id"]
                derniere_verif = 0.0
                while True:
                    if annuler.is_set():
                        try:                              # (ComfyUI répond ici par un corps vide : pas de json)
                            self._requete("/queue", json.dumps({"delete": [pid]}).encode())
                            # le moteur est commun à la Suite : n'arrêter que notre calcul, jamais celui d'un autre
                            if any(pid in e for e in self._json("/queue", delai=5).get("queue_running") or []):
                                self._requete("/interrupt", json.dumps({"prompt_id": pid}).encode())
                        except (OSError, ValueError):
                            pass
                        raise Annule()
                    fini = False
                    if ws is not None:
                        fini = self._lire_ws(ws, pid, suivi)
                    else:
                        time.sleep(1)
                    # contrôle de secours par l'historique (toutes les 3 s)
                    if not fini and time.time() - derniere_verif > 3:
                        derniere_verif = time.time()
                        fini = pid in self._json(f"/history/{pid}")
                    progres(suivi.info())
                    if fini:
                        break
            finally:
                if ws is not None:
                    try:
                        ws.close()
                    except Exception:
                        pass
            entree = None
            for _ in range(20):          # la fin arrive parfois par le websocket avant que l'historique soit écrit
                entree = self._json(f"/history/{pid}").get(pid)
                if entree is not None:
                    break
                time.sleep(0.5)
            if entree is None:
                raise ErreurMoteur(tr("Le calcul s'est arrêté sans résultat."))
            statut = entree.get("status", {})
            if statut.get("status_str") != "success":
                messages = [m for m in statut.get("messages", []) if m[0] == "execution_error"]
                if not messages and any(m[0] == "execution_interrupted" for m in statut.get("messages", [])):
                    raise ErreurMoteur(tr("Le calcul a été arrêté par un autre logiciel qui utilise le même moteur IA. "
                                          "Relance-le."))
                detail = messages[0][1].get("exception_message", "") if messages else ""
                raise ErreurMoteur(tr("Erreur pendant le calcul. {detail}", detail=detail.strip()[:600]))
            resultats = []
            for noeud, libelle in sorties.items():
                for texte in entree["outputs"].get(noeud, {}).get("text", []):   # sortie texte (PreviewAny)
                    resultats.append((libelle, str(texte).encode("utf-8")))
                images = entree["outputs"].get(noeud, {}).get("images", [])
                for i, im in enumerate(images):
                    params = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"],
                                                     "type": im["type"]})
                    donnees = self._requete(f"/view?{params}", delai=120)
                    resultats.append((f"{libelle} {i + 1}" if len(images) > 1 else libelle, donnees))
            return resultats

    # ------------------------------------------------------------ suivi en direct (WebSocket)
    def _ouvrir_ws(self):
        try:
            ws = websocket.create_connection(self.url.replace("http", "ws", 1) + f"/ws?clientId={self.client_id}",
                                             timeout=5)
            ws.settimeout(0.5)
            return ws
        except Exception:
            return None  # sans suivi en direct : on se contente de l'historique

    @staticmethod
    def _lire_ws(ws, pid: str, suivi: "Suivi") -> bool:
        """Lit les messages disponibles ; renvoie True quand le travail `pid` est terminé."""
        while True:
            try:
                brut = ws.recv()
            except Exception:  # délai dépassé ou connexion perdue : on rend la main
                return False
            if not isinstance(brut, str):
                continue  # image d'aperçu : ignorée
            try:
                msg = json.loads(brut)
            except ValueError:
                continue
            t, d = msg.get("type"), msg.get("data") or {}
            if d.get("prompt_id") not in (None, pid):
                continue
            if t == "executing":
                if d.get("node") is None and d.get("prompt_id") == pid:
                    return True
                suivi.noeud(d.get("node"))
            elif t == "progress":
                suivi.avance(d.get("node"), d.get("value", 0), d.get("max", 1))
            elif t in ("execution_success", "execution_error", "execution_interrupted"):
                return True


ETAPES = {   # textes traduits à l'affichage par tr()
    "LoadImage": "Préparation de l'image", "InpaintCropImproved": "Découpe autour de la zone",
    "INPAINT_LoadInpaintModel": "Chargement de LaMa", "INPAINT_InpaintWithModel": "LaMa efface",
    "UNETLoader": "Chargement de Flux", "DualCLIPLoader": "Chargement de Flux", "VAELoader": "Chargement de Flux",
    "CLIPTextEncode": "Préparation", "InpaintModelConditioning": "Préparation",
    "KSampler": "Calcul Flux", "VAEDecode": "Décodage", "InpaintStitchImproved": "Assemblage",
    "UpscaleModelLoader": "Chargement de RealESRGAN", "ImageUpscaleWithModel": "Agrandissement RealESRGAN",
    "ImageScaleBy": "Mise à la taille", "UltimateSDUpscale": "Redessin des détails", "PreviewImage": "Finition",
}
LOURDS = ("KSampler", "UltimateSDUpscale")


class Suivi:
    """Transforme les messages de ComfyUI en étape, pourcentage et temps restant."""

    def __init__(self, prompt: dict, nb_morceaux: int = 1):
        self.classes = {k: v["class_type"] for k, v in prompt.items()}
        self.lourd = next((k for k, c in self.classes.items() if c in LOURDS), None)
        # plusieurs calculs lourds (une passe par proposition, par groupe : Récupérer le fond) : la barre les compte
        # tous, sinon elle restait à 97 % après le premier
        self.lourds = [k for k, c in self.classes.items() if c in LOURDS]
        self.faits: set = set()
        self.nb_morceaux = max(1, nb_morceaux)
        self.debut = time.time()
        self.etape = tr("En attente du moteur")
        self.detail = ""
        self.noeud_actuel = None
        self.lourd_fini = False
        self.morceau = 0
        self._derniere_valeur = -1
        self.fraction_lourd = 0.0
        self.debut_calcul = None

    def noeud(self, n):
        if len(self.lourds) > 1:
            if self.noeud_actuel in self.lourds and n != self.noeud_actuel:
                self.faits.add(self.noeud_actuel)
                self.fraction_lourd = len(self.faits) / len(self.lourds)
                self.lourd_fini = len(self.faits) >= len(self.lourds)
            if n in self.lourds:
                self.lourd = n
        elif self.lourd is not None and self.noeud_actuel == self.lourd and n != self.lourd:
            self.lourd_fini = True
        self.noeud_actuel = n
        self.etape = tr(ETAPES.get(self.classes.get(n, ""), "Calcul"))
        self.detail = ""
        if n == self.lourd and self.fraction_lourd == 0:
            self.etape = tr("Chargement du modèle en mémoire")

    def avance(self, n, valeur, maximum):
        maximum = max(1, maximum)
        if n is not None and n != self.noeud_actuel:
            self.noeud(n)
        if self.lourd is not None and self.noeud_actuel == self.lourd:
            if self.debut_calcul is None:
                self.debut_calcul = time.time()
            if len(self.lourds) > 1:
                self.fraction_lourd = min(1.0, (len(self.faits) + valeur / maximum) / len(self.lourds))
                self.etape = tr(ETAPES.get(self.classes.get(self.lourd, ""), "Calcul"))
                self.detail = tr("passe {n} sur {total}", n=len(self.faits) + 1, total=len(self.lourds))
                return
            if valeur < self._derniere_valeur:
                self.morceau = min(self.morceau + 1, self.nb_morceaux - 1)
            self._derniere_valeur = valeur
            self.fraction_lourd = min(1.0, (self.morceau + valeur / maximum) / self.nb_morceaux)
            self.etape = tr(ETAPES.get(self.classes.get(self.lourd, ""), "Calcul"))
            self.detail = (tr("morceau {n} sur {total}", n=self.morceau + 1, total=self.nb_morceaux)
                           if self.nb_morceaux > 1 else tr("étape {n} sur {total}", n=valeur, total=maximum))
        else:
            self.detail = f"{valeur} / {maximum}"

    def info(self) -> dict:
        if self.lourd is None:
            fraction = None
        elif self.lourd_fini:
            fraction = 0.97
        else:
            fraction = 0.05 + 0.9 * self.fraction_lourd
        restant = None
        if self.debut_calcul and 0.08 < self.fraction_lourd < 1 and not self.lourd_fini:
            ecoule = time.time() - self.debut_calcul
            restant = int(ecoule / self.fraction_lourd * (1 - self.fraction_lourd)) + 3
        etape = f"{self.etape} — {self.detail}" if self.detail else self.etape
        return {"secondes": int(time.time() - self.debut), "etape": etape, "fraction": fraction,
                "restant": restant}
