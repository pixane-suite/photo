"""Une seule fenêtre de Pixane Photo pour ouvrir des fichiers (22/12/2026, signalé par Christophe) : un double-clic sur
un .piximg (ou une image associée) quand Pixane Photo est déjà ouvert l'ouvre dans un nouvel onglet de la fenêtre
ouverte, au lieu de lancer une deuxième session. Lancé sans fichier (raccourci), Pixane Photo s'ouvre comme avant.

Canal local (QLocalServer : tube nommé sous Windows), propre à l'utilisateur Windows et aux réglages (les essais avec
PIXANE_REGLAGES ont le leur et ne reçoivent jamais les fichiers de la vraie installation)."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from PySide6.QtCore import QTimer, Qt
from PySide6.QtNetwork import QLocalServer, QLocalSocket


def nom_canal() -> str:
    utilisateur = os.environ.get("USERNAME") or os.environ.get("USER") or "x"
    reglages = os.environ.get("PIXANE_REGLAGES", "Pixane")
    return "PixanePhoto-" + re.sub(r"[^\w.-]", "_", f"{utilisateur}-{reglages}")


def envoyer(chemins: list[str]) -> bool:
    """Passe les fichiers à la fenêtre de Pixane Photo déjà ouverte. True : elle les a reçus (cette session-ci peut
    s'arrêter) ; False : aucune fenêtre ouverte (ou pas de réponse), cette session s'ouvre normalement."""
    s = QLocalSocket()
    s.connectToServer(nom_canal())
    if not s.waitForConnected(800):
        return False
    if sys.platform == "win32":                 # la fenêtre qui reçoit a le droit de passer au premier plan
        try:
            import ctypes
            ctypes.windll.user32.AllowSetForegroundWindow(-1)      # ASFW_ANY
        except Exception:
            pass
    donnees = json.dumps([str(Path(c).resolve()) for c in chemins]).encode("utf-8") + b"\n"
    s.write(donnees)
    s.flush()
    s.waitForBytesWritten(2000)                  # (rend parfois False alors que tout est parti : flush l'a déjà fait)
    if True:                                     # accusé de réception : la fenêtre a bien lu
        recu = bytearray()
        import time
        fin = time.monotonic() + 5
        while len(recu) < 2 and time.monotonic() < fin:
            if not s.bytesAvailable():
                s.waitForReadyRead(100)
            recu.extend(bytes(s.readAll()))
            if s.state() == QLocalSocket.UnconnectedState and not s.bytesAvailable():
                break
        ok = bytes(recu).startswith(b"ok")
    s.disconnectFromServer()
    return ok


def ecouter(fenetre) -> QLocalServer | None:
    """Fenêtre principale : reçoit les fichiers des sessions lancées ensuite, les ouvre et passe au premier plan."""
    serveur = QLocalServer(fenetre)
    serveur.setSocketOptions(QLocalServer.UserAccessOption)
    if not serveur.listen(nom_canal()):
        QLocalServer.removeServer(nom_canal())           # reste d'une session arrêtée brutalement
        if not serveur.listen(nom_canal()):
            return None

    def nouvelle():
        while serveur.hasPendingConnections():
            c = serveur.nextPendingConnection()
            tampon = bytearray()

            def lire(c=c, tampon=tampon):
                tampon.extend(bytes(c.readAll()))
                if not tampon.endswith(b"\n"):
                    return
                try:
                    chemins = json.loads(tampon.decode("utf-8"))
                except ValueError:
                    chemins = []
                c.write(b"ok")                   # la session qui envoie ferme elle-même le canal
                c.flush()
                QTimer.singleShot(0, lambda: ouvrir(chemins))
            c.readyRead.connect(lire)
            c.disconnected.connect(c.deleteLater)

    def ouvrir(chemins):
        if fenetre.isMinimized():
            fenetre.setWindowState(fenetre.windowState() & ~Qt.WindowMinimized)
        fenetre.show()
        fenetre.raise_()
        fenetre.activateWindow()
        for c in chemins:
            if Path(c).exists():
                fenetre.charger(c)
    serveur.newConnection.connect(nouvelle)
    return serveur
