"""Fin commune des essais avec fenêtre : Qt est fermé et détruit dans l'ordre AVANT la sortie directe du programme.
(os._exit seul coupait Qt avec ses fenêtres encore en mémoire : plantage à la sortie, au hasard ; la sortie normale
de Python, elle, détruit parfois les fenêtres dans le désordre.)"""
import os
import sys


def sortir(code=0):
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass
    try:
        import shiboken6
        from PySide6.QtCore import QCoreApplication, QEvent
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is not None:
            for w in app.topLevelWidgets():
                doc = getattr(w, "documents", None)
                for d in doc or []:
                    d.modifie = False
                if getattr(w, "doc", None) is not None:
                    w.doc.modifie = False
            app.closeAllWindows()
            app.processEvents()
            for w in app.topLevelWidgets():
                if shiboken6.isValid(w):
                    w.hide()
                    w.deleteLater()
            QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
            app.processEvents()
            shiboken6.delete(app)
    except Exception as e:                       # la fin ne doit jamais masquer le résultat de l'essai
        print("fin_essai :", e, file=sys.stderr)
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass
    os._exit(code)
