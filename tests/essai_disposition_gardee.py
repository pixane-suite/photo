"""Place de la fenêtre et des panneaux gardée après un arrêt brutal.
Usage : essai_disposition_gardee.py   (se relance lui-même : ranger puis être coupé net, puis relire)"""
import ctypes
import os
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essai-disposition"
from PySide6.QtCore import QSettings, Qt, QTimer

etape = sys.argv[1] if len(sys.argv) > 1 else ""
if not etape:
    QSettings("Pixane", "Pixane-essai-disposition").clear()
    codes = [subprocess.run([sys.executable, __file__, e], timeout=120).returncode for e in ("ranger", "relire")]
    QSettings("Pixane", "Pixane-essai-disposition").clear()
    print("codes", codes)
    sys.exit(0 if codes == [77, 0] else 1)

from PySide6.QtWidgets import QApplication
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur
Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None

app = QApplication([])
f = Fenetre()
f.show()


def couper_net(code):
    """Comme un plantage : ni closeEvent, ni fin de Qt."""
    ctypes.windll.kernel32.TerminateProcess(ctypes.c_void_p(-1), code)


def ranger():
    f._verrouiller_panneaux(False)
    f.dock_info.show()
    f.dock_info.setFloating(True)
    f.dock_info.move(300, 260)
    f.addDockWidget(Qt.LeftDockWidgetArea, f.dock_navigateur)
    f.dock_navigateur.show()
    n = []
    vrai = f._sauver_interface
    f._sauver_interface = lambda: (n.append(1), vrai())
    f._minuteur_disposition.setInterval(200)

    def couper():
        print("ok  " if len(n) == 1 else "ÉCHEC ", f"enregistrée une seule fois tant que rien ne bouge ({len(n)})", flush=True)
        couper_net(77 if len(n) == 1 else 1)
    QTimer.singleShot(2500, couper)


def relire():
    bons = [(f.dock_info.isVisible() and f.dock_info.isFloating(), "panneau détaché retrouvé"),
            (f.dock_navigateur.isVisible() and f.dockWidgetArea(f.dock_navigateur) == Qt.LeftDockWidgetArea, "panneau à gauche retrouvé")]
    for ok, texte in bons:
        print("ok  " if ok else "ÉCHEC ", texte, flush=True)
    couper_net(0 if all(ok for ok, _t in bons) else 1)


QTimer.singleShot(1500, ranger if etape == "ranger" else relire)
app.exec()
