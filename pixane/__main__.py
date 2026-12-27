"""Lancement : python -m pixane [photo]"""
import os
import sys
from pathlib import Path

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from . import langue


ICONE = Path(__file__).parent / "ressources" / "pixane.ico"


def traduire_qt(app: QApplication, langue: str) -> None:
    """Traduit les textes fournis par Qt (boutons Oui / Non / Annuler, menu clic droit, fenêtres standard)."""
    QLocale.setDefault(QLocale(langue.replace("-", "_")))
    traducteur = QTranslator(app)
    dossier = QLibraryInfo.path(QLibraryInfo.TranslationsPath)
    code = langue.replace("-", "_")
    if traducteur.load(f"qtbase_{code}", dossier) or traducteur.load(f"qtbase_{code.split('_')[0]}", dossier):
        app.installTranslator(traducteur)


def signaler_erreurs() -> None:
    """Une erreur dans un menu ou un bouton ne doit pas passer inaperçue (avec pythonw, rien ne s'affiche) :
    elle est notée dans %LOCALAPPDATA%\\Pixane\\erreurs.log et montrée à l'écran."""
    import os
    import traceback
    from datetime import datetime
    deja = set()

    def crochet(type_, valeur, tb):
        texte = "".join(traceback.format_exception(type_, valeur, tb))
        from . import journal_bord
        journal_bord.erreur("erreur non attrapée :\n" + journal_bord.pile_lisible(texte.rstrip()))
        try:
            dossier = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Pixane"
            dossier.mkdir(parents=True, exist_ok=True)
            with open(dossier / "erreurs.log", "a", encoding="utf-8") as f:
                f.write(f"--- {datetime.now():%d/%m/%Y %H:%M:%S}\n{texte}\n")
        except OSError:
            pass
        if sys.stderr is not None:
            sys.stderr.write(texte)
        cle = (type_.__name__, str(valeur))
        if cle in deja or QApplication.instance() is None:
            return
        deja.add(cle)
        from PySide6.QtWidgets import QMessageBox
        from .langue import tr
        QMessageBox.warning(None, "Pixane Photo", tr("Une erreur s'est produite : l'action n'a pas pu se faire.\n\n"
                                                "{erreur}\n\nDétails dans le fichier erreurs.log "
                                                "(%LOCALAPPDATA%\\Pixane).", erreur=f"{type_.__name__} : {valeur}"))

    sys.excepthook = crochet


ECHELLES = (75, 85, 100, 115, 125, 150, 200)      # Affichage > Taille de l'interface (en %)


def echelle_interface() -> None:
    """Taille de toute l'interface (Affichage > Taille de l'interface) : facteur donné à Qt avant de créer
    l'application (QT_SCALE_FACTOR), en plus de la mise à l'échelle de Windows. Un QT_SCALE_FACTOR hérité d'un
    Pixane qui se relance (marqué par PIXANE_ECHELLE) est remplacé par le réglage ; un autre (mis à la main) est
    respecté."""
    import os
    from PySide6.QtCore import QSettings
    if os.environ.get("QT_SCALE_FACTOR") and os.environ.get("PIXANE_ECHELLE") == os.environ["QT_SCALE_FACTOR"]:
        del os.environ["QT_SCALE_FACTOR"]
    os.environ.pop("PIXANE_ECHELLE", None)
    if os.environ.get("QT_SCALE_FACTOR"):
        return
    try:
        pc = int(QSettings("Pixane", os.environ.get("PIXANE_REGLAGES", "Pixane")).value("echelle_interface", 100))
    except (TypeError, ValueError):
        pc = 100
    if pc != 100 and 50 <= pc <= 300:
        os.environ["QT_SCALE_FACTOR"] = os.environ["PIXANE_ECHELLE"] = f"{pc / 100:g}"


def main():
    from .ancien_nom import migrer
    migrer()                                # ancien nom (Chrypix) : réglages et dossier repris
    # journal de bord : %LOCALAPPDATA%\Pixane\logs (plantages, fenêtre figée, actions ; rien n'est envoyé)
    from . import journal_bord
    journal_bord.demarrer("Pixane Photo")
    signaler_erreurs()
    # installateur, case « Brancher aux assistants IA » : sans fenêtre, puis s'arrête
    if "/brancher-assistants" in sys.argv[1:]:
        from PySide6.QtCore import QCoreApplication, QSettings
        from . import assistant
        app = QCoreApplication(sys.argv)
        assistant.brancher_installation(QSettings("Pixane", os.environ.get("PIXANE_REGLAGES", "Pixane")))
        journal_bord.arreter()
        sys.exit(0)
    if sys.platform == "win32":
        # pour que la barre des tâches montre l'icône de Pixane et non celle de Python
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("chrypox.Pixane")
    echelle_interface()
    app = QApplication(sys.argv)
    # fichiers ouverts depuis l'Explorateur : s'il y a déjà une fenêtre de Pixane Photo, ils y vont (nouvel onglet)
    fichiers = [a for a in sys.argv[1:] if not a.startswith(("/", "-")) and Path(a).exists()]
    if fichiers:
        from . import instance_unique
        try:
            if instance_unique.envoyer(fichiers):
                journal_bord.arreter()
                sys.exit(0)
        except Exception:                       # le canal ne doit jamais empêcher d'ouvrir
            pass
    journal_bord.installer_qt()
    app.setWindowIcon(QIcon(str(ICONE)))
    # la langue est choisie avant de créer les fenêtres (menu Affichage > Langue ; « auto » = langue de Windows)
    from .fenetre import NOM, Fenetre, reglages
    app.setApplicationName(NOM)
    traduire_qt(app, langue.choisir(reglages().value("langue", langue.AUTO)))
    fenetre = Fenetre()
    fenetre.show()
    journal_bord.suivre_actions(fenetre)
    journal_bord.chien_de_garde(10)
    # essais du journal : PIXANE_ESSAI_JOURNAL=fige (fenêtre bloquée 13 s)
    if os.environ.get("PIXANE_ESSAI_JOURNAL") == "fige":
        from PySide6.QtCore import QTimer
        import time
        QTimer.singleShot(1500, lambda: time.sleep(13))
    try:
        from . import instance_unique
        fenetre._canal_unique = instance_unique.ecouter(fenetre)
    except Exception:
        pass
    for f in fichiers:
        fenetre.charger(f)
    code = app.exec()
    fenetre.reglages.sync()
    journal_bord.finir(code)


if __name__ == "__main__":
    main()
