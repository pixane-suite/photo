"""Crash test de Pixane Photo : un robot clique, tape, glisse, ouvre les menus et met des valeurs extrêmes au hasard ; la
graine rejoue la même suite. Le moteur IA, Internet et les autres programmes sont coupés ; tout s'écrit dans son dossier.
Usage : singe.py <graine> <secondes> <dossier à lui> <dossier d'images>     (code 3 : défauts, dans gestes.txt)
Pareil que src/singe.h de Pixane Motion et Pixane Video."""
import faulthandler
import hashlib
import math
import os
import random
import re
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
GRAINE, SECONDES, DOSSIER = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
FICHIERS = [p for p in sorted(Path(sys.argv[4]).rglob("*.*")) if p.is_file()]
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
assert os.environ.get("PIXANE_REGLAGES"), "réglages à part obligatoires"
(DOSSIER / "sorties").mkdir(parents=True, exist_ok=True)
sys.stdout.reconfigure(encoding="utf-8")
from PySide6.QtCore import QEvent, QEventLoop, QMimeData, QPointF, Qt, QTimer, QUrl, QPoint, QStandardPaths, QCoreApplication
from PySide6.QtGui import (QContextMenuEvent, QDesktopServices, QDragEnterEvent, QDropEvent, QKeyEvent, QMouseEvent, QWheelEvent)
from PySide6 import QtWidgets as W
from PySide6.QtWidgets import QApplication
import shiboken6

QStandardPaths.setTestModeEnabled(True)
QCoreApplication.setAttribute(Qt.AA_DontUseNativeDialogs)


def coupe(*a, **k):
    raise urllib.error.URLError("coupé pour l'essai")


def refuse(*a, **k):
    raise OSError("programme refusé pour l'essai")


urllib.request.urlopen = coupe
subprocess.Popen = type("Popen", (), {"__init__": refuse})
subprocess.run = os.startfile = refuse
QDesktopServices.openUrl = staticmethod(lambda u: True)
import pixane.fenetre as fen
from pixane.document import Document
from pixane.moteur import Moteur
Moteur.demarrer = refuse
fen.Fenetre._moteur_en_echec = lambda self, *a: None

INTERDIT = re.compile(r"install|télécharg|mise à jour|mises à jour|github|signaler|rapport|claude|codex|gemini|lm studio|brancher|"
                      r"éteindre|quitter|redémarr|relancer|wiki|licence|traduire|moteur ia|dossier des|ouvrir le dossier|"
                      r"montrer dans|explorateur|capture|réinitialiser les réglages|taille de l'interface|langue|assistant|soutenir|"
                      r"journal de|imprimer|scanner", re.I)
TEXTES = ["", "a", "0", "-1", "1e308", "nan", "É€漢字👩‍👩‍👧‍👦🎬", "مرحبا بالعالم", "<b>&amp;\"'%1%n\\/:*?|{x}{", "ligne 1\nligne 2\n\n\tfin",
          "W" * 3000, "  "]
TOUCHES = [Qt.Key_Space, Qt.Key_Delete, Qt.Key_Escape, Qt.Key_Return, Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down, Qt.Key_Tab,
           Qt.Key_Backspace, Qt.Key_B, Qt.Key_E, Qt.Key_M, Qt.Key_L, Qt.Key_W, Qt.Key_C, Qt.Key_J, Qt.Key_S, Qt.Key_G, Qt.Key_T, Qt.Key_V,
           Qt.Key_X, Qt.Key_D, Qt.Key_I, Qt.Key_U, Qt.Key_P, Qt.Key_Q, Qt.Key_BracketLeft, Qt.Key_BracketRight]
h = random.Random(GRAINE)
app = QApplication([])


def n(m):
    return h.randrange(m) if m > 0 else 0


def interdit(t):
    return bool(INTERDIT.search(t or ""))


def propre(t):
    return " ".join((t or "").replace("&", "").split())[:70]


def vivant(w):
    return w is not None and shiboken6.isValid(w)


class Singe:
    def __init__(self, f):
        self.f, self.nb, self.defauts, self.vus, self.fini = f, 0, 0, set(), False
        self.debut, self.respire, self.derniere, self.dans, self.memoire = time.monotonic(), False, None, 0, 0
        self.gestes = open(DOSSIER / "gestes.txt", "w", encoding="utf-8")
        self.piles = open(DOSSIER / "fige.txt", "w", encoding="utf-8")
        sys.excepthook = self.exception
        QTimer.singleShot(800, self.pas)

    def noter(self, t):
        self.gestes.write(f"{self.nb} {time.monotonic() - self.debut:.1f} {t}\n".encode("utf-8", "replace").decode())
        self.gestes.flush()

    def defaut(self, t, cle=None):
        self.defauts += 1
        if (cle or t[:30]) in self.vus:
            return
        self.vus.add(cle or t[:30])
        self.noter("DEFAUT " + t)
        print(f"DEFAUT (pas {self.nb}) {t}", flush=True)

    def exception(self, type_, valeur, tb):
        e = traceback.extract_tb(tb)
        lieu = [x for x in e if "pixane" in x.filename] or e
        self.defaut(f"exception {type_.__name__} : {valeur} | " + " < ".join(
            f"{Path(x.filename).name}:{x.lineno} {x.name}" for x in reversed(lieu[-5:])), f"{type_.__name__}{lieu[-1].filename}{lieu[-1].lineno}")

    # ---------------------------------------------------------------- ce qu'il sait de la photo
    def etat(self):
        d = self.f.doc
        if d is None:
            return None
        d._fusion = None
        im = d.image
        return (hashlib.sha1(bytes(im.constBits())).hexdigest(), d.taille().toTuple() if hasattr(d.taille(), "toTuple") else d.taille(), d.mode,
                tuple((c.nom, c.visible, c.opacite, c.verrou, c.mode, c.groupe, c.dans, c.ecretage, c.masque_actif, c.masque is None,
                       c.style is None, c.texte is None) for c in d.calques))

    def hors_historique(self):
        """La photo a changé sans étape dans l'historique : Annuler puis Rétablir la perdraient."""
        d, p = self.f.doc, self.f.historique
        if d is None or self.f.canevas.travail() or app.activeModalWidget() or any(
                w.isVisible() and type(w).__name__ == "DialogueStyle" for w in app.topLevelWidgets()):
            return
        i = p.index()
        k = p.command(i - 1) if i else p.command(0) if p.count() else None
        voulu = getattr(k, "apres" if i else "avant", None)
        if voulu is None or not isinstance(voulu, tuple) or not isinstance(voulu[0], (tuple, list)):
            return
        ecart = [(x.nom, [c for c in x.__dataclass_fields__ if c != "ouvert" and getattr(x, c) is not getattr(y, c)
                          and getattr(x, c) != getattr(y, c)]) for x, y in zip(voulu[0], d.calques) if x is not y]
        ecart = [e for e in ecart if e[1]]
        if ecart or len(voulu[0]) != len(d.calques):
            self.defaut(f"photo différente de sa dernière étape « {k.text()} » : {len(voulu[0])} / {len(d.calques)} calques, {ecart[:2]}",
                        f"hors{k.text()}{ecart[:1]}")

    def controler(self):
        d = self.f.doc
        if d is None:
            return
        for c in d.calques:
            if not math.isfinite(c.opacite) or not 0 <= c.opacite <= 1:
                self.defaut(f"opacité impossible : {c.opacite}")
            if not c.special and (c.image.isNull() or c.image.size() != d.image.size()):
                self.defaut(f"calque d'une autre taille que la photo : {c.nom[:30]} {c.image.size()} / {d.image.size()}")

    def respirer(self):
        self.respire = True
        app.processEvents(QEventLoop.ExcludeUserInputEvents)
        self.respire = False

    @staticmethod
    def fenetre_style():
        """La fenêtre Style du calque retient les clics et les touches de la fenêtre principale : comme une modale."""
        return next((w for w in app.topLevelWidgets() if type(w).__name__ == "DialogueStyle" and w.isVisible()), None)

    # ---------------------------------------------------------------- un geste
    def pas(self):
        if self.fini:
            return
        modale, popup = app.activeModalWidget() or self.fenetre_style(), app.activePopupWidget()
        if self.respire and not modale and not popup:
            return QTimer.singleShot(5, self.pas)
        faulthandler.dump_traceback_later(25, file=self.piles)
        self.hors_historique()
        self.nb += 1
        temps = time.monotonic() - self.debut > SECONDES
        if temps and not modale and not popup:
            return self.terminer()
        QTimer.singleShot(15 if modale or popup else 5, self.pas)
        if popup:
            return self.dans_menu(popup, temps)
        if modale:
            return self.dans_fenetre(modale, temps)
        self.dans = 0
        if self.f.doc is None and n(3):
            return self.deposer()
        k = n(20)
        if k < 5:
            self.menu()
        elif k < 8:
            self.souris(self.cible(self.f))
        elif k < 13:
            self.souris(self.f.canevas)
        elif k < 16:
            self.reglage(self.f)
        elif k == 16:
            self.clavier()
        elif k == 17:
            self.historique()
        elif k == 18:
            self.deposer() if not n(3) else self.enregistrer()
        else:
            t = (500 + n(1500), 400 + n(900))
            self.noter(f"taille {t}")
            self.f.resize(*t)

    def historique(self):
        if self.f.canevas.travail() is not None:       # transformation, recadrage… pas encore validé
            self.noter("retour (travail en cours)")
            return self.f.retour()
        p, k = self.f.historique, 1 + n(4 if n(4) else 40)
        self.noter(f"annuler puis refaire {k}")
        avant, i = self.etat(), p.index()
        for _ in range(k):
            if p.canUndo():
                p.undo()
        if not n(3):
            return
        self.respirer()
        if self.f.historique is not p:
            return
        while p.canRedo() and p.index() < i:
            p.redo()
        apres = self.etat()
        if avant != apres and avant and apres and p.index() == i:
            ou = [("pixels", "taille", "mode", "calques")[x] for x in range(4) if avant[x] != apres[x]]
            detail = [(a, b) for a, b in zip(avant[3], apres[3]) if a != b][:1]
            self.defaut(f"annuler puis refaire {k} fois ne redonne pas la même photo : {ou} {detail} (étape « {p.undoText()} »)", f"annuler{ou}{p.undoText()}")
        self.controler()

    def enregistrer(self):
        d = self.f.doc
        if d is None or not d.calques:
            return
        ext = h.choice([".piximg", ".piximg", ".ora", ".psd", ".png", ".jpg", ".tif", ".webp"])
        c = DOSSIER / "sorties" / f"relu{n(4)}{ext}"
        self.noter(f"enregistrer et relire {ext}")
        avant, chemin, modifie = self.etat(), d.chemin, d.modifie
        d.enregistrer(c)
        d.chemin, d.modifie = chemin, modifie
        r = Document.ouvrir(c)
        if r.taille() != d.taille():
            self.defaut(f"relu {ext} : taille {r.taille()} au lieu de {d.taille()}", "relu taille" + ext)
        elif ext == ".piximg":
            a, b = d.image, r.image
            if len(r.calques) != len(d.calques):
                self.defaut(f"relu {ext} : {len(r.calques)} calques au lieu de {len(d.calques)}", "relu calques")
            elif a != b:
                import numpy as np
                from pixane.document import tableau
                e = np.abs(tableau(a).astype(int) - tableau(b).astype(int))
                if e.max() > 3:
                    self.defaut(f"relu {ext} : pixels différents (au plus {e.max()}, {float((e.max(-1) > 3).mean()):.4f} de la photo), calques "
                                f"{[(c.nom[:15], c.mode, c.texte is not None, c.style is not None, c.hors is not None) for c in d.calques][:6]}", "relu pixels")

    def menu(self):
        l, chemin, a = self.f.menuBar().actions(), [], None
        while l:
            ok = [x for x in l if x.isEnabled() and x.isVisible() and not x.isSeparator() and not interdit(propre(x.text()))]
            if not ok:
                return
            a = h.choice(ok)
            chemin.append(propre(a.text()))
            m = a.menu()
            if m is None:
                break
            m.aboutToShow.emit()
            l = m.actions()
        if a is None or a.menu() is not None:
            return
        self.noter("menu " + " > ".join(chemin))
        a.trigger()
        self.controler()

    def permis(self, w):
        if isinstance(w, W.QAbstractButton) and (interdit(w.text()) or interdit(w.toolTip())):
            return False
        x = w
        while x is not None:
            if isinstance(x, W.QMenuBar) or (x.isWindow() and not isinstance(x, W.QMainWindow) and interdit(x.windowTitle())):
                return False
            x = x.parentWidget()
        return True

    def cible(self, racine):
        l = [w for w in racine.findChildren(W.QWidget) if w.isVisible() and w.isEnabled() and w.width() > 3 and w.height() > 3
             and w.window() is racine.window() and not w.visibleRegion().isEmpty() and self.permis(w)]
        return h.choice(l) if l else None

    def ev(self, w, t, p, b, bs, m):
        if vivant(w):
            app.sendEvent(w, QMouseEvent(t, p, w.mapToGlobal(p), b, bs, m))

    def touches(self):
        m = Qt.NoModifier
        for t, x in ((Qt.ShiftModifier, 5), (Qt.ControlModifier, 6), (Qt.AltModifier, 9)):
            if not n(x):
                m |= t
        return m

    def souris(self, w):
        if not vivant(w):
            return
        m, a = self.touches(), QPointF(n(w.width()), n(w.height()))
        b = Qt.LeftButton if n(7) else Qt.RightButton if n(3) else Qt.MiddleButton
        k = n(10)
        self.noter(f"souris {type(w).__name__} {w.objectName()} ({a.x():.0f},{a.y():.0f}) bouton {b.name} {m} sorte {k} outil {getattr(self.f.canevas, 'outil', '')}")
        N = QEvent.Type
        if k == 0:
            app.sendEvent(w, QWheelEvent(a, w.mapToGlobal(a), QPoint(), QPoint(0, h.choice((-120, 120)) * (1 + n(8))), Qt.NoButton, m, Qt.NoScrollPhase, False))
            return
        self.ev(w, N.MouseMove, a, Qt.NoButton, Qt.NoButton, m)
        self.ev(w, N.MouseButtonPress, a, b, b, m)
        p = a
        if k >= 5 and b == Qt.LeftButton:
            for _ in range(1 + n(7)):
                e = 1 if n(12) else 30
                p = QPointF(p.x() + (n(401) - 200) * e, p.y() + (n(301) - 150) * e)
                self.ev(w, N.MouseMove, p, Qt.NoButton, b, m)
                if not n(30) and not app.activeModalWidget():
                    self.noter("  annuler pendant le geste")
                    self.f.retour()
                if not n(6):
                    self.respirer()
        self.ev(w, N.MouseButtonRelease, p, b, Qt.NoButton, m)
        if k == 4 and b == Qt.LeftButton:
            self.ev(w, N.MouseButtonDblClick, a, b, b, m)
            self.ev(w, N.MouseButtonRelease, a, b, Qt.NoButton, m)
        if b == Qt.RightButton and vivant(w):
            app.sendEvent(w, QContextMenuEvent(QContextMenuEvent.Mouse, a.toPoint(), w.mapToGlobal(a.toPoint()), m))
        self.controler()

    def clavier(self):
        w = app.focusWidget() if n(2) else self.f.canevas
        w = w if vivant(w) else self.f
        k, m = h.choice(TOUCHES), self.touches()
        self.noter(f"touche {k.name} {m} sur {type(w).__name__}")
        t = chr(k.value).lower() if k.value < 128 else ""
        for _ in range(1 + n(3)):
            for type_ in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
                if vivant(w):
                    app.sendEvent(w, QKeyEvent(type_, k.value, m, t))

    def reglage(self, racine):
        sortes = (W.QAbstractSpinBox, W.QComboBox, W.QAbstractButton, W.QTextEdit, W.QPlainTextEdit, W.QLineEdit, W.QSlider, W.QAbstractItemView)
        l = [w for w in racine.findChildren(W.QWidget) if isinstance(w, sortes) and w.isEnabled() and w.isVisibleTo(racine)
             and not isinstance(w, W.QHeaderView) and self.permis(w)]
        if not l:
            return
        w = h.choice(l)
        nom = f"{type(w).__name__} {w.objectName()} [{propre(w.toolTip())[:40]}]"
        if isinstance(w, (W.QSpinBox, W.QDoubleSpinBox, W.QSlider)):
            a, b = w.minimum(), w.maximum()
            v = a if not n(4) else b if not n(4) else a + (b - a) * h.random()
            v = v if isinstance(w, W.QDoubleSpinBox) else int(v)
            self.noter(f"valeur {nom} = {v}")
            w.setValue(v)
        elif isinstance(w, W.QComboBox):
            v = n(w.count())
            if not w.count() or interdit(w.itemText(v)):
                return
            self.noter(f"choix {nom} = {propre(w.itemText(v))}")
            w.setCurrentIndex(v)
            if vivant(w):
                w.activated.emit(v)
        elif isinstance(w, W.QLineEdit):
            if isinstance(w.parentWidget(), W.QAbstractSpinBox):
                return
            t = h.choice(TEXTES)
            self.noter(f"texte {nom} = {t[:20]!r}")
            w.setText(t)
            for s in ("textEdited", "returnPressed", "editingFinished"):
                if vivant(w):
                    getattr(w, s).emit(*([t] if s == "textEdited" else []))
        elif isinstance(w, (W.QTextEdit, W.QPlainTextEdit)):
            self.noter(f"texte {nom}")
            w.setPlainText(h.choice(TEXTES))
        elif isinstance(w, W.QAbstractItemView):
            k = w.model().rowCount() if w.model() else 0
            if not k:
                return
            i = w.model().index(n(k), 0)
            if interdit(str(i.data() or "")):
                return
            self.noter(f"ligne {nom} = {propre(str(i.data()))}")
            w.setCurrentIndex(i)
            for s, x in (("clicked", 2), ("doubleClicked", 5)):
                if vivant(w) and not n(x):
                    getattr(w, s).emit(i)
        elif isinstance(w, W.QAbstractButton):
            self.noter(f"bouton {nom} « {propre(w.text())} »")
            w.click()
        self.controler()

    def deposer(self):
        d = QMimeData()
        l = [h.choice(FICHIERS) for _ in range(1 + n(2))]
        d.setUrls([QUrl.fromLocalFile(str(p)) for p in l])
        self.noter("déposer " + ", ".join(p.name for p in l))
        p = QPointF(n(600), n(400))
        a = QDragEnterEvent(p.toPoint(), Qt.CopyAction, d, Qt.LeftButton, Qt.NoModifier)
        app.sendEvent(self.f, a)
        if a.isAccepted():
            app.sendEvent(self.f, QDropEvent(p, Qt.CopyAction, d, Qt.LeftButton, Qt.NoModifier))
        while len(self.f.documents) > 6:              # mémoire : six photos au plus
            self.f.documents[0].modifie = False
            self.f.fermer_onglet(0)
        self.controler()

    def dans_menu(self, p, temps):
        self.dans += 1
        if not isinstance(p, W.QMenu) or temps or not n(4) or self.dans > 12:
            self.dans = 0
            self.noter("menu fermé")
            p.close()
            return
        ok = [x for x in p.actions() if x.isEnabled() and x.isVisible() and not x.isSeparator() and not interdit(propre(x.text()))]
        if not ok:
            p.close()
            return
        a = h.choice(ok)
        self.noter("menu ouvert : " + propre(a.text()))
        p.setActiveAction(a)
        if a.menu() is None:
            self.dans = 0
            app.sendEvent(p, QKeyEvent(QEvent.Type.KeyPress, Qt.Key_Return, Qt.NoModifier))

    def dans_fenetre(self, w, temps):
        if w is not self.derniere:
            self.derniere, self.dans = w, 0
            self.noter(f"fenêtre « {propre(w.windowTitle())} » {type(w).__name__} {propre(w.text()) if isinstance(w, W.QMessageBox) else ''}")
        self.dans += 1
        if isinstance(w, W.QFileDialog):
            if not n(5) or temps or self.dans > 5:
                return w.reject()
            if w.fileMode() == W.QFileDialog.Directory:
                c = DOSSIER / "sorties"
            elif w.acceptMode() == W.QFileDialog.AcceptOpen:
                c = h.choice(FICHIERS)
            else:
                s = re.search(r"\*(\.\w+)", w.selectedNameFilter() or "")
                c = DOSSIER / "sorties" / f"f{n(5)}{s.group(1) if s else '.sortie'}"
            self.noter(f"fichier {c.name}")
            w.setNameFilter("* (*)")
            w.setOption(W.QFileDialog.DontConfirmOverwrite)
            w.setDirectory(str(c.parent))
            w.selectFile(str(c))
            return w.accept()
        if isinstance(w, W.QProgressDialog) and not temps and n(60):
            return None
        if temps or self.dans > 10 + n(30) or interdit(w.windowTitle()):
            self.noter("fenêtre fermée")
            if self.dans == 400:
                self.defaut(f"la fenêtre « {propre(w.windowTitle())} » ne se ferme pas")
            if isinstance(w, W.QDialog):
                w.reject()
                if self.dans > 80 and vivant(w) and w.isVisible() and isinstance(w, W.QMessageBox) and w.buttons():
                    w.buttons()[-1].click()
            else:
                w.close()
            return None
        if isinstance(w, W.QMessageBox):
            l = [x for x in w.buttons() if not interdit(x.text())]
            if not l or interdit(w.text()):
                return w.reject()
            x = h.choice(l)
            self.noter(f"réponse « {propre(x.text())} »")
            return x.click()
        if n(5):
            return self.reglage(w)
        return self.souris(self.cible(w))

    def terminer(self):
        self.controler()
        self.fini = True
        faulthandler.dump_traceback_later(25, file=self.piles)
        import ctypes
        from ctypes import wintypes

        class PM(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("f", wintypes.DWORD)] + [(x, ctypes.c_size_t) for x in "abcdefgh"]
        m = PM()
        m.cb = ctypes.sizeof(m)
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(m), m.cb)
        self.noter("FIN")
        print(f"FIN graine {GRAINE} : {self.nb} gestes en {time.monotonic() - self.debut:.0f} s, {self.defauts} défaut(s), mémoire au plus "
              f"{m.a / 2 ** 20:.0f} Mo", flush=True)
        for d in self.f.documents:
            d.modifie = False
        self.f._peut_fermer_tout = lambda: True
        self.f.close()                                # comme la vraie fermeture
        app.exit(3 if self.defauts else 0)


faulthandler.enable(open(DOSSIER / "plantage.txt", "w"))
f = fen.Fenetre()
f.show()
singe = Singe(f)
code = app.exec()
from pixane.journal_bord import finir
finir(code)
