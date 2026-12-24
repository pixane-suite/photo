"""Relais entre un assistant IA (Claude Code, Claude Desktop… : protocole MCP par l'entrée et la sortie standard) et
Pixane Photo ouvert (serveur sur 127.0.0.1, voir assistant.py). Chaque ligne reçue (une demande JSON-RPC) est envoyée à
Pixane Photo avec le jeton lu dans %LOCALAPPDATA%\\Pixane\\assistant\\pixane-photo.json ; la réponse est écrite sur une
ligne. Rien d'autre n'est lu ni envoyé. Bibliothèque standard seulement (lancé seul, sans le reste de Pixane).
Une demande qui arrive pendant qu'une autre travaille (calcul de l'IA) part tout de suite par une autre connexion :
Pixane Photo répond alors « occupé » au lieu de la laisser attendre derrière (21/12/2026).
Usage : python relais_mcp.py"""
import http.client
import json
import os
import sys
import threading
import time
from pathlib import Path

ABSENT = ('Pixane Photo is not open, or the option "Let an AI assistant control Pixane Photo" is not ticked '
          "(Preferences > Artificial intelligence). / Pixane Photo n'est pas ouvert, ou la case « Laisser un assistant "
          "IA piloter Pixane Photo » n'est pas cochée (Préférences > Intelligence artificielle).")


def fichier() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(base) / "Pixane" / "assistant" / "pixane-photo.json"


_ECRITURE = threading.Lock()


def ecrire(o) -> None:
    with _ECRITURE:                              # réponses de plusieurs demandes en même temps : une ligne chacune
        sys.stdout.buffer.write(json.dumps(o, ensure_ascii=False).encode("utf-8") + b"\n")
        sys.stdout.buffer.flush()


class Liaison:
    """Une seule connexion gardée ouverte vers Pixane Photo (rouverte si le port ou le jeton change)."""

    def __init__(self):
        self.conn = None
        self.port = 0
        self.jamais_partie = False              # la dernière demande n'a atteint aucun Pixane Photo

    def envoyer(self, demande: bytes) -> tuple[bytes, str]:
        """-> (corps de la réponse, problème) ; corps vide et pas de problème : notification acceptée."""
        self.jamais_partie = True
        try:
            c = json.loads(fichier().read_text(encoding="utf-8"))
            port, jeton = int(c["port"]), str(c["jeton"])
        except (OSError, ValueError, KeyError, TypeError):
            return b"", ABSENT
        for essai in range(2):                   # connexion tombée (Pixane relancé) : une nouvelle
            if self.conn is None or self.port != port:
                if self.conn is not None:
                    self.conn.close()
                # une action longue (images calculées par l'IA, puis choix de l'utilisateur) : jusqu'à 1 heure
                self.conn, self.port = http.client.HTTPConnection("127.0.0.1", port, timeout=3600), port
            try:
                self.conn.request("POST", "/mcp", body=demande, headers={
                    "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                    "Authorization": f"Bearer {jeton}"})
                r = self.conn.getresponse()
                corps = r.read()
                self.jamais_partie = False
            except TimeoutError:
                self.jamais_partie = False
                # jamais renvoyée : l'action tourne peut-être encore dans Pixane Photo (la refaire la lancerait 2 fois)
                self.conn.close()
                self.conn = None
                return b"", ("Pixane Photo is still busy with this action (over 1 hour). Do not send it again: call "
                             "read_state in a while to see the result. / Pixane Photo travaille encore sur cette action.")
            except (OSError, http.client.HTTPException) as e:
                if not isinstance(e, ConnectionRefusedError):
                    self.jamais_partie = False   # peut-être reçue : ne pas la renvoyer à une autre fenêtre
                self.conn.close()
                self.conn = None
                if essai == 0:
                    continue
                return b"", "Pixane Photo does not answer (closed?). / Pixane Photo ne répond pas (fermé ?)."
            if r.status == 401:
                return b"", ("Pixane Photo refused the connection (key changed: restart the assistant). / Pixane Photo "
                             "a refusé la connexion (clé changée : relancez l'assistant).")
            if r.status not in (200, 202):
                return corps, f"Pixane Photo answered with error {r.status}."
            return corps, ""
        return b"", "Pixane Photo does not answer."


def traiter(liaison: Liaison, demande: bytes, o) -> None:
    notification = not isinstance(o, dict) or "id" not in o
    corps, probleme = liaison.envoyer(demande)
    # deux fenêtres de Pixane Photo, celle qui répondait vient de se fermer : l'autre reprend la liaison en 2 s
    fin = time.monotonic() + 6
    while (probleme and not corps and liaison.jamais_partie and not notification and o.get("method") == "tools/call"
           and time.monotonic() < fin):
        time.sleep(0.5)
        corps, probleme = liaison.envoyer(demande)
    if notification:
        return
    if probleme and not corps:
        ecrire({"jsonrpc": "2.0", "id": o.get("id"), "error": {"code": -32000, "message": probleme}})
        return
    if corps:
        try:
            ecrire(json.loads(corps.decode("utf-8")))
        except (ValueError, UnicodeDecodeError):
            ecrire({"jsonrpc": "2.0", "id": o.get("id"), "error": {"code": -32000, "message": probleme or
                                                                   "Unreadable answer from Pixane Photo."}})


def liberer_dossier() -> None:
    """L'assistant lance le relais dans le dossier de travail de l'utilisateur : Windows refuserait de supprimer ou de
    renommer ce dossier tant que le relais vit. Il se place donc à la racine du disque de Windows."""
    try:
        os.chdir(os.environ.get("SystemDrive", "C:") + os.sep)
    except OSError:
        pass


def main() -> int:
    liberer_dossier()
    libres = [Liaison()]                         # connexions libres (une de plus si toutes travaillent)
    verrou = threading.Lock()

    def lancer(demande: bytes, o) -> None:
        with verrou:
            liaison = libres.pop() if libres else Liaison()
        try:
            traiter(liaison, demande, o)
        finally:
            with verrou:
                libres.append(liaison)

    for ligne in sys.stdin.buffer:
        demande = ligne.strip()
        if not demande:
            continue
        try:
            o = json.loads(demande.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            ecrire({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        threading.Thread(target=lancer, args=(demande, o), daemon=True).start()
    return 0


if __name__ == "__main__":
    sys.exit(main())
