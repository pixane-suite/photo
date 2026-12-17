"""Pilotage de Pixane Photo par un assistant IA (Claude Code, Claude Desktop, ou tout logiciel qui parle le protocole
MCP), comme dans Pixane Video. Décoché par défaut (Préférences > Intelligence artificielle). Le serveur n'écoute que sur
cet ordinateur (127.0.0.1) et demande un jeton tiré au hasard, rangé dans %LOCALAPPDATA%\\Pixane\\assistant\\
pixane-photo.json (lu par relais_mcp.py, le petit relais que l'assistant lance). Rien n'est envoyé sur Internet par
Pixane Photo.

Transport : HTTP « streamable » simplifié (POST /mcp, une réponse JSON par demande), JSON-RPC 2.0 ; méthodes
initialize, ping, tools/list, tools/call. Les outils sont exécutés dans le fil de l'interface (voir assistant_outils).
"""
from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtNetwork import QHostAddress, QTcpServer, QTcpSocket

from . import __version__, journal_bord
from .langue import tr

NOM_SERVEUR = "pixane-photo"
CLE = "ia/assistant"                  # case des Préférences (décochée au départ)
PORT_DEPART = 47831                   # puis les 9 suivants s'il est pris (Pixane Video : 47821 à 47830)
TAILLE_MAX = 4 << 20                  # demande refusée au-delà (4 Mo)
VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")    # la première : la plus récente
_LOCALE = re.compile(r"^https?://(127\.0\.0\.1|localhost)(:\d+)?$")


def fichier_connexion() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(base) / "Pixane" / "assistant" / f"{NOM_SERVEUR}.json"


def relais() -> tuple[str, str]:
    """(python en mode console, script du relais) : la commande que l'assistant lance. Le Python de Pixane Photo
    (python.exe à côté de Pixane.exe) ; relais_mcp.py n'utilise que la bibliothèque standard."""
    exe = Path(sys.executable)
    console = exe.with_name("python.exe")
    return str(console if console.is_file() else exe), str(Path(__file__).with_name("relais_mcp.py"))


def texte_installation() -> str:
    """À coller dans Claude Code ou Claude Desktop (bouton des Préférences)."""
    exe, script = relais()
    j = lambda s: s.replace("\\", "\\\\")
    return (tr("Pilotage de Pixane Photo par un assistant IA (protocole MCP). Pixane Photo doit être ouvert, avec la "
               "case « Laisser un assistant IA piloter Pixane Photo » cochée (Préférences > Intelligence artificielle).")
            + "\n\n" + tr("Claude Code : dans un terminal, tapez")
            + f'\n  claude mcp add -s user {NOM_SERVEUR} -- "{exe}" "{script}"\n'
            + tr("puis redémarrez Claude Code. Si le message « already exists » apparaît, tapez d'abord :")
            + f"\n  claude mcp remove {NOM_SERVEUR} -s user\n\n"
            + tr("Claude Desktop : Paramètres > Développeur > Modifier la configuration, puis ajoutez dans "
                 "claude_desktop_config.json :")
            + f'\n{{\n  "mcpServers": {{\n    "{NOM_SERVEUR}": {{ "command": "{j(exe)}", "args": ["{j(script)}"] }}\n'
              f"  }}\n}}\n\n"
            + tr("Autre assistant compatible MCP : un serveur « stdio » dont la commande est le Python ci-dessus, avec "
                 "le fichier du relais en argument."))


# ---------------------------------------------------------------------- branchement en un clic (comme Pixane Video)
# Claude Code : « claude mcp add -s user » (tous les dossiers), l'ancien branchement du même nom remplacé. Claude
# Desktop : ajout dans claude_desktop_config.json (le reste gardé, copie .avant-pixane). Essais :
# PIXANE_ESSAI_CLAUDE=<faux claude>, PIXANE_ESSAI_CLAUDE_DESKTOP=<faux dossier>.

def _absent() -> str:
    return tr("Claude Code n'est pas installé sur cet ordinateur (commande « claude » introuvable).")


def trouver_claude_code() -> str:
    """Chemin de la commande claude (vide : pas installée)."""
    essai = os.environ.get("PIXANE_ESSAI_CLAUDE")
    if essai:
        return essai
    trouve = shutil.which("claude")               # claude.exe, .cmd… (PATHEXT)
    if trouve:
        return trouve
    for p in (Path.home() / ".local" / "bin" / "claude.exe",
              Path(os.environ.get("APPDATA") or Path.home()) / "npm" / "claude.cmd"):
        if p.is_file():
            return str(p)
    return ""


def _lancer_claude(claude: str, args: list[str]) -> tuple[int, str]:
    """(code de sortie, texte) ; -1 : pas lancé ou trop long."""
    if claude.lower().endswith((".cmd", ".bat")):     # guillemets autour de tout, et de chaque morceau
        commande = 'cmd.exe /d /s /c "' + " ".join(f'"{a}"' for a in [claude, *args]) + '"'
    else:
        commande = [claude, *args]
    try:
        r = subprocess.run(commande, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=90, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, str(e)
    return r.returncode, r.stdout.decode("utf-8", "replace").strip()


def brancher_claude_code() -> tuple[bool, str]:
    """(réussi, message) ; attend la fin de « claude » (quelques secondes)."""
    claude = trouver_claude_code()
    if not claude:
        return False, _absent()
    _lancer_claude(claude, ["mcp", "remove", NOM_SERVEUR, "-s", "user"])     # sinon « already exists »
    code, sortie = _lancer_claude(claude, ["mcp", "add", "-s", "user", NOM_SERVEUR, "--", *relais()])
    journal_bord.info(f"assistant : branchement Claude Code, code {code}", "Assistant")
    if code != 0:
        return False, tr("Claude Code n'a pas accepté le branchement.") + "\n\n" + sortie
    return True, tr("Pixane Photo est branché à Claude Code, dans tous les dossiers. Redémarrez Claude Code (fermez-le et "
                    "relancez « claude ») pour qu'il le voie.")


def _serveur_json() -> dict:
    exe, script = relais()
    return {"command": exe, "args": [script]}


def _ecrire_json(f: Path, doc: dict):
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + ".pixane-tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, f)


def ouvrir_claude_code(dossier: Path) -> tuple[bool, str, int]:
    """(réussi, message, pid). Ouvre Claude Code dans un terminal (Windows Terminal, sinon une console), déjà branché par
    --mcp-config : rien à inscrire ni à redémarrer."""
    claude = trouver_claude_code()
    if not claude:
        return False, _absent(), 0
    config = fichier_connexion().with_name("claude-code-photo.json")     # (Pixane Video a le sien)
    try:
        _ecrire_json(config, {"mcpServers": {NOM_SERVEUR: _serveur_json()}})
    except OSError:
        return False, tr("Impossible d'écrire {fichier}.", fichier=config), 0
    if not dossier.is_dir():
        dossier = Path.home()
    titre = "Claude Code - Pixane Photo"
    terminal = None if os.environ.get("PIXANE_ESSAI_CLAUDE") else shutil.which("wt")
    try:
        if terminal and claude.lower().endswith(".exe"):
            p = subprocess.Popen([terminal, "--title", titre, "-d", str(dossier), claude, "--mcp-config", str(config)],
                                 cwd=str(dossier), close_fds=True)
        else:                                     # la console reste ouverte quand Claude Code se ferme (/k)
            terminal = None
            p = subprocess.Popen(f'cmd.exe /d /s /k "title {titre} & "{claude}" --mcp-config "{config}""',
                                 cwd=str(dossier), creationflags=subprocess.CREATE_NEW_CONSOLE, close_fds=True)
    except OSError as e:
        journal_bord.erreur(f"assistant : Claude Code pas lancé ({e})", "Assistant")
        return False, tr("Claude Code n'a pas pu être lancé."), 0
    journal_bord.info(f"assistant : Claude Code ouvert ({'Windows Terminal' if terminal else 'console'})", "Assistant")
    return True, "", p.pid


def dossiers_claude_desktop() -> list[Path]:
    """Dossiers de configuration de Claude Desktop (vide : pas installé)."""
    essai = os.environ.get("PIXANE_ESSAI_CLAUDE_DESKTOP")
    if essai:
        return [Path(essai)]
    dossiers = []
    if os.environ.get("APPDATA"):
        dossiers.append(Path(os.environ["APPDATA"]) / "Claude")
    if os.environ.get("LOCALAPPDATA"):            # version du Microsoft Store : dossier à part
        dossiers += [p / "LocalCache" / "Roaming" / "Claude"
                     for p in (Path(os.environ["LOCALAPPDATA"]) / "Packages").glob("Claude_*")]
    return [d for d in dossiers if d.is_dir()]


def brancher_claude_desktop() -> tuple[bool, str]:
    dossiers = dossiers_claude_desktop()
    if not dossiers:
        return False, tr("Claude Desktop n'est pas installé sur cet ordinateur (ou n'a jamais été ouvert).")
    for d in dossiers:
        f = d / "claude_desktop_config.json"
        doc = {}
        try:
            contenu = f.read_bytes() if f.exists() else b""
        except OSError:
            return False, tr("Impossible de lire {fichier}.", fichier=f)
        if contenu.strip():
            try:
                doc = json.loads(contenu.decode("utf-8-sig"))
            except ValueError:
                doc = None
            if not isinstance(doc, dict) or not isinstance(doc.get("mcpServers", {}), dict):
                return False, tr("La configuration de Claude Desktop ({fichier}) n'est pas lisible : rien n'a été changé.",
                                 fichier=f)
        try:
            copie = f.with_name(f.name + ".avant-pixane")     # copie de sécurité, une fois
            if contenu.strip() and not copie.exists():
                copie.write_bytes(contenu)
            doc.setdefault("mcpServers", {})[NOM_SERVEUR] = _serveur_json()
            _ecrire_json(f, doc)
        except OSError:
            return False, tr("Impossible d'écrire {fichier}.", fichier=f)
    journal_bord.info(f"assistant : branchement Claude Desktop ({len(dossiers)} dossier(s))", "Assistant")
    return True, tr("Pixane Photo est branché à Claude Desktop. Quittez Claude Desktop (aussi dans la zone de "
                    "notification, près de l'horloge) et relancez-le pour qu'il le voie.")


def brancher_installation(reglages) -> int:
    """Installateur, case « Brancher aux assistants IA » : coche la case et branche ceux qui sont là (sans rien
    demander ; un assistant absent est simplement passé). Renvoie le nombre d'assistants branchés."""
    reglages.setValue(CLE, True)
    reglages.sync()
    faits = 0
    if trouver_claude_code():
        faits += brancher_claude_code()[0]
    if dossiers_claude_desktop():
        faits += brancher_claude_desktop()[0]
    journal_bord.info(f"installation : {faits} assistant(s) IA branché(s)", "Assistant")
    return faits


@dataclass
class Reponse:
    texte: str
    erreur: bool = False
    png: bytes = b""                  # image à montrer à l'assistant (vide : aucune)


@dataclass
class Outil:
    nom: str
    description: str
    schema: dict = field(default_factory=dict)      # JSON Schema des arguments
    modifie: bool = False             # change l'image (point de restauration, liste des changements)


def _rpc_erreur(id_, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}}


class Serveur(QObject):
    """Serveur MCP sur 127.0.0.1. executer(nom, arguments) -> Reponse, appelé dans le fil de l'interface."""
    connecte = Signal(str)
    presence = Signal(int)            # nombre de relais branchés (connexions gardées ouvertes tant qu'ils vivent)
    refuse = Signal()                 # demande sans la bonne clé

    def __init__(self, parent, outils: list[Outil], executer, instructions: str):
        super().__init__(parent)
        self.outils, self.executer, self.instructions = outils, executer, instructions
        self._serveur: QTcpServer | None = None
        self._tampons: dict[QTcpSocket, bytes] = {}
        self._occupe = False                     # une demande est en cours (une image attendue…)
        self._attente: set[QTcpSocket] = set()   # connexions dont une demande attend la fin de celle-ci
        self._presents: set[QTcpSocket] = set()  # connexions qui ont donné la bonne clé
        self.port = 0
        self.jeton = ""
        self.client = ""

    # ------------------------------------------------------------------ marche / arrêt
    def presents(self) -> int:
        return len(self._presents)

    def en_marche(self) -> bool:
        return self._serveur is not None and self._serveur.isListening()

    def demarrer(self) -> bool:
        if self.en_marche():
            return True
        self._serveur = QTcpServer(self)
        for p in range(PORT_DEPART, PORT_DEPART + 10):
            if self._serveur.listen(QHostAddress(QHostAddress.LocalHost), p):
                self.port = p
                break
        if not self._serveur.isListening():
            journal_bord.erreur(f"assistant : aucun port libre de {PORT_DEPART} à {PORT_DEPART + 9}", "Assistant")
            self._serveur.deleteLater()
            self._serveur = None
            return False
        self.jeton = secrets.token_hex(24)
        self._serveur.newConnection.connect(self._nouvelle)
        f = fichier_connexion()                  # lu par relais_mcp.py : seulement dans le profil de l'utilisateur
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps({"port": self.port, "jeton": self.jeton, "pid": os.getpid(),
                                       "logiciel": "Pixane Photo"}), encoding="utf-8")
            os.replace(tmp, f)
        except OSError as e:
            journal_bord.erreur(f"assistant : fichier de connexion pas écrit ({e})", "Assistant")
        journal_bord.info(f"assistant : serveur en marche sur 127.0.0.1:{self.port}", "Assistant")
        return True

    def arreter(self):
        if self._serveur is None:
            return
        self._serveur.close()
        for s in list(self._tampons):
            s.abort()
        self._tampons.clear()
        if self._presents:
            self._presents.clear()
            self.presence.emit(0)
        self._serveur.deleteLater()
        self._serveur = None
        try:
            fichier_connexion().unlink()
        except OSError:
            pass
        journal_bord.info("assistant : serveur arrêté", "Assistant")

    def _nouvelle(self):
        while self._serveur is not None and self._serveur.hasPendingConnections():
            s = self._serveur.nextPendingConnection()
            self._tampons[s] = b""
            s.readyRead.connect(lambda s=s: self._lire(s))
            s.disconnected.connect(lambda s=s: self._fermee(s))

    def _fermee(self, s: QTcpSocket):
        self._tampons.pop(s, None)
        self._attente.discard(s)
        if s in self._presents:
            self._presents.discard(s)
            self.presence.emit(len(self._presents))
        s.deleteLater()

    # ------------------------------------------------------------------ HTTP
    def _repondre(self, s: QTcpSocket, code: int, corps: bytes = b""):
        texte = {200: "OK", 202: "Accepted", 401: "Unauthorized", 403: "Forbidden", 405: "Method Not Allowed",
                 413: "Payload Too Large"}.get(code, "Bad Request")
        r = f"HTTP/1.1 {code} {texte}\r\n".encode()
        if corps:
            r += b"Content-Type: application/json\r\n"
        r += f"Content-Length: {len(corps)}\r\nConnection: keep-alive\r\n\r\n".encode() + corps
        s.write(r)

    def _lire(self, s: QTcpSocket):
        if s not in self._tampons:
            return
        self._tampons[s] += bytes(s.readAll().data())
        if self._occupe:                          # une demande est en cours : celle-ci passera juste après
            self._attente.add(s)
            return
        self._occupe = True
        try:
            self._traiter_tampon(s)
        finally:
            self._occupe = False
        attente, self._attente = self._attente, set()
        for a in attente:
            QTimer.singleShot(0, lambda a=a: self._lire(a) if a in self._tampons else None)

    def _traiter_tampon(self, s: QTcpSocket):
        while s in self._tampons:
            t = self._tampons[s]
            fin = t.find(b"\r\n\r\n")
            if fin < 0:
                if len(t) > 65536:
                    s.abort()
                return
            lignes = t[:fin].split(b"\n")
            premiere = lignes[0].strip().split(b" ")
            entetes = {}
            for l in lignes[1:]:
                k, deux, v = l.partition(b":")
                if deux:
                    entetes[k.strip().lower()] = v.strip()
            try:
                longueur = int(entetes.get(b"content-length", b"0"))
            except ValueError:
                longueur = -1
            if longueur < 0 or longueur > TAILLE_MAX:
                self._repondre(s, 413)
                s.disconnectFromHost()
                return
            if len(t) < fin + 4 + longueur:
                return                            # le corps n'est pas encore arrivé
            corps = t[fin + 4:fin + 4 + longueur]
            self._tampons[s] = t[fin + 4 + longueur:]
            methode, chemin = (premiere + [b"", b""])[:2]
            # une page web ouverte dans un navigateur ne doit pas pouvoir piloter Pixane
            origine = entetes.get(b"origin", b"").decode("latin-1")
            if origine and not _LOCALE.match(origine):
                self._repondre(s, 403)
                continue
            if entetes.get(b"authorization", b"") != b"Bearer " + self.jeton.encode():
                journal_bord.attention("assistant : demande refusée (jeton absent ou faux)", "Assistant")
                self._repondre(s, 401)
                self.refuse.emit()
                continue
            if s not in self._presents:            # le relais reste branché par cette connexion tant qu'il vit
                self._presents.add(s)
                self.presence.emit(len(self._presents))
            if methode != b"POST" or chemin not in (b"/mcp", b"/"):
                self._repondre(s, 405)
                continue
            try:
                doc = json.loads(corps.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                self._repondre(s, 400, json.dumps(_rpc_erreur(None, -32700, "Parse error")).encode())
                continue
            if isinstance(doc, list):              # lot de demandes (anciennes versions du protocole)
                reponses = [r for r in (self.traiter(d) for d in doc if isinstance(d, dict)) if r]
                if s not in self._tampons:
                    return
                self._repondre(s, 200 if reponses else 202,
                               json.dumps(reponses, ensure_ascii=False).encode() if reponses else b"")
                continue
            r = self.traiter(doc if isinstance(doc, dict) else {})
            if s not in self._tampons:
                return
            self._repondre(s, 200 if r else 202, json.dumps(r, ensure_ascii=False).encode() if r else b"")

    # ------------------------------------------------------------------ JSON-RPC
    def traiter(self, d: dict) -> dict:
        """Une demande JSON-RPC -> réponse ({} : notification, pas de réponse). Publique pour les essais."""
        methode = d.get("method", "")
        if "id" not in d or d.get("id") is None:
            return {}                             # notification (initialized, annulation…)
        id_ = d["id"]
        resultat = lambda r: {"jsonrpc": "2.0", "id": id_, "result": r}
        if methode == "initialize":
            p = d.get("params") or {}
            version = p.get("protocolVersion") if p.get("protocolVersion") in VERSIONS else VERSIONS[0]
            self.client = str((p.get("clientInfo") or {}).get("name", ""))
            journal_bord.info(f"assistant : connexion de « {self.client} » (protocole {version})", "Assistant")
            self.connecte.emit(self.client)
            return resultat({"protocolVersion": version,
                             "capabilities": {"tools": {"listChanged": False}},
                             "serverInfo": {"name": NOM_SERVEUR, "title": "Pixane Photo", "version": __version__},
                             "instructions": self.instructions})
        if methode == "ping":
            return resultat({})
        if methode == "tools/list":
            liste = []
            for o in self.outils:
                schema = dict(o.schema)
                schema.setdefault("type", "object")
                schema.setdefault("properties", {})
                outil = {"name": o.nom, "description": o.description, "inputSchema": schema}
                if not o.modifie:
                    outil["annotations"] = {"readOnlyHint": True}
                liste.append(outil)
            return resultat({"tools": liste})
        if methode == "tools/call":
            p = d.get("params") or {}
            nom = p.get("name", "")
            args = p.get("arguments") or {}
            if not any(o.nom == nom for o in self.outils) or self.executer is None:
                return _rpc_erreur(id_, -32602, f"Unknown tool: {nom}")
            journal_bord.info(f"assistant : outil {nom} {json.dumps(args, ensure_ascii=False)[:600]}", "Assistant")
            try:
                r = self.executer(nom, args if isinstance(args, dict) else {})
            except Exception as e:                 # l'assistant voit que l'action n'a pas été faite
                journal_bord.erreur(f"assistant : {nom} : {e!r}", "Assistant")
                r = Reponse(f"Internal error in Pixane Photo: {e}", True)
            contenu = [{"type": "text", "text": r.texte}]
            if r.png:
                import base64
                contenu.append({"type": "image", "data": base64.b64encode(r.png).decode("ascii"),
                                "mimeType": "image/png"})
            if r.erreur:
                journal_bord.erreur(f"assistant : {nom} : {r.texte[:300]}", "Assistant")
            return resultat({"content": contenu, "isError": r.erreur})
        return _rpc_erreur(id_, -32601, f"Method not found: {methode}")
