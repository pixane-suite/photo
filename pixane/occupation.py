"""Occupation du PC dans la barre d'état (au milieu), comme dans Pixane Video : jauges en couleur du processeur, de la
carte graphique, de la mémoire vidéo et de la mémoire. Mesurées une fois par seconde dans un fil à part, avec les
compteurs de Windows (cartes NVIDIA, AMD et Intel). Vert jusqu'à 60 %, orange jusqu'à 85 %, rouge au-delà. Masquable :
Affichage > Afficher l'occupation du PC (réglage « occupation »)."""
from __future__ import annotations

import ctypes
import sys
import threading
import time
from dataclasses import dataclass

from PySide6.QtCore import QLocale, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

from .langue import tr

CLE = "occupation"
GO = 1024.0 ** 3


@dataclass
class Mesure:
    processeur: float = -1.0              # % (-1 : inconnu)
    carte: float = -1.0                   # % du moteur de la carte le plus occupé (3D, calcul, vidéo…)
    video: float = -1.0                   # octets utilisés sur la carte principale
    video_totale: float = 0.0
    memoire: float = -1.0                 # octets utilisés
    memoire_totale: float = 0.0


class _Memoire(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


class _Valeur(ctypes.Structure):          # PDH_FMT_COUNTERVALUE (valeur en double)
    _fields_ = [("etat", ctypes.c_ulong), ("valeur", ctypes.c_double)]


class _Element(ctypes.Structure):         # PDH_FMT_COUNTERVALUE_ITEM_W
    _fields_ = [("nom", ctypes.c_wchar_p), ("v", _Valeur)]


class Mesureur:
    """Lecture des compteurs ; toujours depuis le même fil."""
    PLUS_DE_DONNEES = 0x800007D2
    FORMAT = 0x00000200 | 0x00008000      # PDH_FMT_DOUBLE | PDH_FMT_NOCAP100

    def __init__(self):
        from .memoire import carte_go
        self.video_totale = carte_go() * GO        # carte principale : celle qui a le plus de mémoire vidéo
        self.k32 = ctypes.WinDLL("kernel32")
        self.pdh = None
        self.requete = ctypes.c_void_p()
        self.moteurs = self.video = None
        self.ouverture = 0.0
        self.repos = self.total = 0
        try:
            p = ctypes.WinDLL("pdh")
            pp, ul = ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(ctypes.c_ulong)
            p.PdhOpenQueryW.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p, pp]
            p.PdhAddEnglishCounterW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_void_p, pp]
            p.PdhCollectQueryData.argtypes = [ctypes.c_void_p]
            p.PdhCloseQuery.argtypes = [ctypes.c_void_p]
            p.PdhGetFormattedCounterArrayW.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ul, ul, ctypes.c_void_p]
            for f in (p.PdhOpenQueryW, p.PdhAddEnglishCounterW, p.PdhCollectQueryData, p.PdhCloseQuery,
                      p.PdhGetFormattedCounterArrayW):
                f.restype = ctypes.c_ulong
            self.pdh = p
        except (OSError, AttributeError):
            pass                                   # pas de compteurs : processeur et mémoire seulement

    def fermer(self):
        if self.pdh is not None and self.requete:
            self.pdh.PdhCloseQuery(self.requete)
        self.requete = ctypes.c_void_p()
        self.moteurs = self.video = None

    def _ouvrir(self):
        """Les compteurs « par moteur » de la carte suivent les programmes ouverts : requête refaite toutes les 15 s."""
        self.fermer()
        if self.pdh.PdhOpenQueryW(None, None, ctypes.byref(self.requete)):
            self.requete = ctypes.c_void_p()
            return

        def compteur(chemin):
            c = ctypes.c_void_p()
            return None if self.pdh.PdhAddEnglishCounterW(self.requete, chemin, None, ctypes.byref(c)) else c
        self.moteurs = compteur(r"\GPU Engine(*)\Utilization Percentage")
        self.video = compteur(r"\GPU Adapter Memory(*)\Dedicated Usage")
        self.pdh.PdhCollectQueryData(self.requete)   # les pourcentages se calculent entre deux lectures
        self.ouverture = time.monotonic()

    def _lire(self, compteur) -> list[tuple[str, float]]:
        if compteur is None:
            return []
        taille, nombre = ctypes.c_ulong(0), ctypes.c_ulong(0)
        lire = self.pdh.PdhGetFormattedCounterArrayW
        if lire(compteur, self.FORMAT, ctypes.byref(taille), ctypes.byref(nombre), None) != self.PLUS_DE_DONNEES:
            return []
        tampon = ctypes.create_string_buffer(taille.value)
        if lire(compteur, self.FORMAT, ctypes.byref(taille), ctypes.byref(nombre), tampon):
            return []
        elements = ctypes.cast(tampon, ctypes.POINTER(_Element))
        return [(elements[i].nom, elements[i].v.valeur) for i in range(nombre.value) if elements[i].v.etat in (0, 1)]

    def mesurer(self) -> Mesure:
        m = Mesure(video_totale=self.video_totale)
        # processeur : temps occupé entre deux mesures (le temps noyau compte aussi le repos)
        r, n, u = ctypes.c_ulonglong(), ctypes.c_ulonglong(), ctypes.c_ulonglong()
        if self.k32.GetSystemTimes(ctypes.byref(r), ctypes.byref(n), ctypes.byref(u)):
            total = n.value + u.value
            if self.total and total > self.total:
                m.processeur = min(100.0, max(0.0, 100.0 * (1 - (r.value - self.repos) / (total - self.total))))
            self.repos, self.total = r.value, total
        e = _Memoire()
        e.dwLength = ctypes.sizeof(e)
        if self.k32.GlobalMemoryStatusEx(ctypes.byref(e)):
            m.memoire_totale, m.memoire = float(e.ullTotalPhys), float(e.ullTotalPhys - e.ullAvailPhys)
        if self.pdh is None:
            return m
        # carte graphique : comme le Gestionnaire des tâches, le moteur le plus occupé (somme des programmes)
        if not self.requete or time.monotonic() - self.ouverture > 15:
            self._ouvrir()
        if self.requete and self.pdh.PdhCollectQueryData(self.requete) == 0:
            par_moteur: dict[str, float] = {}
            for nom, v in self._lire(self.moteurs):
                # « pid_1234_luid_0x…_phys_0_eng_3_engtype_3D » : moteur = tout ce qui suit le numéro du programme
                cle = nom[max(0, nom.find("luid_")):]
                par_moteur[cle] = par_moteur.get(cle, 0.0) + v
            if par_moteur:
                m.carte = min(100.0, max(0.0, max(par_moteur.values())))
            m.video = max((v for _, v in self._lire(self.video)), default=-1.0)
        return m


class Occupation(QWidget):
    _mesure = Signal(object)

    def __init__(self, parent=None, couleurs=None):
        super().__init__(parent)
        self.couleurs = couleurs
        self.mesure = Mesure()
        self._fin: threading.Event | None = None
        self._fil: threading.Thread | None = None
        self._mesure.connect(self._recevoir)
        self.setObjectName("occupation")

    # ------------------------------------------------------------------ marche
    def montrer(self, oui: bool):
        self.setVisible(oui)
        if oui and self._fil is None and sys.platform == "win32":
            self._fin = threading.Event()
            self._fil = threading.Thread(target=self._travail, args=(self._fin,), name="occupation", daemon=True)
            self._fil.start()
        elif not oui:
            self.arreter()

    def arreter(self):
        if self._fil is not None:
            self._fin.set()
            self._fil.join(3)
            self._fil = self._fin = None

    def _travail(self, fin: threading.Event):
        try:
            mesureur = Mesureur()
            while not fin.is_set():
                m = mesureur.mesurer()
                if fin.is_set():
                    break
                self._mesure.emit(m)
                fin.wait(1.0)
            mesureur.fermer()
        except Exception as e:                       # une jauge ne doit jamais gêner le travail
            from . import journal_bord
            journal_bord.erreur(f"occupation du PC : {e!r}")

    def _recevoir(self, m: Mesure):
        if self._fil is None:                        # mesure arrivée après l'arrêt
            return
        self.mesure = m
        go = lambda o: QLocale().toString(o / GO, "f", 1)
        lignes = []
        if m.processeur >= 0:
            lignes.append(tr("Processeur : {p} %", p=round(m.processeur)))
        if m.carte >= 0:
            lignes.append(tr("Carte graphique : {p} %", p=round(m.carte)))
        if m.video >= 0 and m.video_totale > 0:
            lignes.append(tr("Mémoire vidéo : {a} Go sur {b} Go", a=go(m.video), b=go(m.video_totale)))
        if m.memoire >= 0:
            lignes.append(tr("Mémoire : {a} Go sur {b} Go", a=go(m.memoire), b=go(m.memoire_totale)))
        lignes.append(tr("Masquer : Affichage > Afficher l'occupation du PC"))
        self.setToolTip("\n".join(lignes))
        self.update()

    # ------------------------------------------------------------------ affichage (largeurs depuis la police)
    def _largeurs(self) -> tuple[int, int, int, int]:
        fm = self.fontMetrics()
        return fm.horizontalAdvance("VRAM"), fm.height() * 5, fm.horizontalAdvance("100 %"), fm.height()

    def sizeHint(self) -> QSize:
        return QSize(sum(self._largeurs()) * 4, self.fontMetrics().height() + 4)

    def parts(self) -> list[tuple[str, float]]:
        """[(nom, part de 0 à 1, ou -1 : inconnu)]"""
        m = self.mesure
        part = lambda a, b: a / b if a >= 0 and b > 0 else -1.0
        return [(tr("CPU"), part(m.processeur, 100)), (tr("GPU"), part(m.carte, 100)),
                (tr("VRAM"), part(m.video, m.video_totale)), (tr("RAM"), part(m.memoire, m.memoire_totale))]

    def paintEvent(self, _e):
        c = self.couleurs
        if c is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        h = self.fontMetrics().height()
        l_nom, l_barre, l_valeur, espace = self._largeurs()
        une = l_nom + l_barre + l_valeur + espace
        parts = self.parts()[:max(0, (self.width() + espace) // une)]   # fenêtre étroite : jauges entières seulement
        x = max(0, (self.width() - une * len(parts)) // 2)    # au milieu de la place donnée
        haut, h_barre = (self.height() - h) // 2, max(4, h // 2)
        for nom, v in parts:
            p.setPen(QColor(c.discret))
            p.drawText(QRect(x, haut, l_nom, h), Qt.AlignRight | Qt.AlignVCenter, nom)
            fond = QRectF(x + l_nom + h / 3, (self.height() - h_barre) / 2, l_barre - h / 1.5, h_barre)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c.pastille))
            p.drawRoundedRect(fond, h_barre / 2, h_barre / 2)
            if v >= 0:
                v = min(1.0, v)
                p.setBrush(QColor(c.vert if v < 0.6 else c.orange if v < 0.85 else c.rouge))
                plein = QRectF(fond)
                plein.setWidth(max(float(h_barre), fond.width() * v))
                p.drawRoundedRect(plein, h_barre / 2, h_barre / 2)
            p.setPen(QColor(c.texte))
            p.drawText(QRect(x + l_nom + l_barre, haut, l_valeur, h), Qt.AlignRight | Qt.AlignVCenter,
                       f"{round(v * 100)} %" if v >= 0 else "–")
            x += une
        p.end()
