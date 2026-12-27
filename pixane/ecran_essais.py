"""Essais seulement (PIXANE_REGLAGES) : les fenêtres s'ouvrent sur le deuxième écran, jamais sur l'écran principal."""
from __future__ import annotations

import os

from PySide6.QtCore import QEvent, QObject
from PySide6.QtWidgets import QApplication, QMenu, QWidget


class _Suivi(QObject):
    def eventFilter(self, o, e):
        if (e.type() == QEvent.Show and isinstance(o, QWidget) and o.isWindow() and not isinstance(o, QMenu)
                and o.screen() is QApplication.primaryScreen()):
            autre = next((s for s in QApplication.screens() if s is not QApplication.primaryScreen()), None)
            if autre is not None:
                a = autre.availableGeometry()
                r = o.frameGeometry()
                o.move(a.x() + max(0, (a.width() - r.width()) // 2), a.y() + max(0, (a.height() - r.height()) // 2))
        return False


def installer():
    app = QApplication.instance()
    if ("PIXANE_REGLAGES" in os.environ and app.platformName() == "windows" and len(app.screens()) > 1
            and getattr(app, "_ecran_essais", None) is None):
        app._ecran_essais = _Suivi(app)
        app.installEventFilter(app._ecran_essais)
