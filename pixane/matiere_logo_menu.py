"""Calque > Copier la matière d'un logo / Coller la matière sur ce calque (26/12/2026) ; calcul : matiere_logo.py."""
from __future__ import annotations

import threading
from dataclasses import dataclass, replace

import cv2
import numpy as np
from PySide6.QtCore import QEventLoop
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication, QMessageBox

from . import matiere_logo
from .dialogues import Attente
from .document import FORMAT_CALQUE, FORMAT_SELECTION, _masque_vers_selection, masque, tableau
from .langue import tr


class Refus(Exception):
    """Ce qui manque, dit à la personne."""


class Respire:
    """À la place du bouton Annuler (assistant IA) : la fenêtre reste dessinée pendant le calcul."""

    def is_set(self) -> bool:
        QApplication.processEvents(QEventLoop.ExcludeUserInputEvents)
        return False


@dataclass
class Matiere:
    rgb: np.ndarray           # image du logo, sans transparence
    logo: np.ndarray          # sa découpe, 0..1
    nom: str
    detoure: bool = False     # détouré ici, dans un cadre : montré par la sélection


def _rgba(img: QImage) -> np.ndarray:
    img = img.convertToFormat(QImage.Format_RGBA8888)
    return np.frombuffer(img.constBits(), np.uint8).reshape(img.height(), img.bytesPerLine())[:, :img.width() * 4].reshape(
        img.height(), img.width(), 4).copy()


def _transparent(c) -> bool:
    return not c.special and (_rgba(c.image)[..., 3] < 128).mean() > 0.02


def serrer(rgb: np.ndarray, large: np.ndarray) -> np.ndarray:
    """Détourage large d'un mot -> la forme du logo seule : les couleurs du fond, prises autour, sont enlevées (GrabCut).
    0..1, bord adouci. La forme large si rien ne se sépare."""
    ys, xs = np.nonzero(large)
    marge = max(12, int(0.15 * (ys.max() - ys.min() + 1)))
    y0, y1 = max(0, ys.min() - marge), min(large.shape[0], ys.max() + 1 + marge)
    x0, x1 = max(0, xs.min() - marge), min(large.shape[1], xs.max() + 1 + marge)
    im = np.ascontiguousarray(rgb[y0:y1, x0:x1])
    dedans = large[y0:y1, x0:x1].astype(np.uint8)
    k = min(1.0, 1100 / max(dedans.shape))                # calcul en petit au-delà : quelques secondes au plus
    if k < 1:
        t = (round(im.shape[1] * k), round(im.shape[0] * k))
        im, dedans = cv2.resize(im, t, interpolation=cv2.INTER_AREA), cv2.resize(dedans, t, interpolation=cv2.INTER_NEAREST)
    dehors = 1 - cv2.dilate(dedans, np.ones((5, 5), np.uint8))
    if dehors.sum() < 100:
        return large.astype(np.float32)
    # probablement le logo : ce qui, dans la forme large, ne ressemble pas au fond d'à côté
    lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32)
    fond = lab[dehors > 0]
    ecart = np.abs(lab - np.median(fond, 0)).sum(2)
    seuil = max(18.0, float(np.percentile(np.abs(fond - np.median(fond, 0)).sum(1), 90)))
    m = np.where(dehors > 0, cv2.GC_BGD, np.where((dedans > 0) & (ecart > seuil), cv2.GC_PR_FGD, cv2.GC_PR_BGD)).astype(np.uint8)
    if (m == cv2.GC_PR_FGD).sum() < 60:
        return large.astype(np.float32)
    try:
        cv2.setRNGSeed(26)
        cv2.grabCut(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return large.astype(np.float32)
    forme = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    part = forme.sum() / max(1, dedans.sum())
    if not 0.08 < part:
        return large.astype(np.float32)
    # miettes enlevées, petits trous (reflet de la couleur du fond) bouchés
    n, ident, st, _ = cv2.connectedComponentsWithStats(forme, connectivity=8)
    if n > 1:
        gros = st[1:, cv2.CC_STAT_AREA].max()
        forme = np.isin(ident, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.02 * gros]).astype(np.uint8)
        n, ident, st, _ = cv2.connectedComponentsWithStats(1 - forme, connectivity=4)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 0.003 * gros:
                forme[ident == i] = 1
    r = np.zeros(large.shape, np.float32)
    r[y0:y1, x0:x1] = np.clip(cv2.resize(cv2.GaussianBlur(forme.astype(np.float32), (0, 0), 0.7), (x1 - x0, y1 - y0),
                                         interpolation=cv2.INTER_LINEAR), 0, 1)
    return r


def prendre(doc) -> Matiere:
    """La matière : la sélection (un cadre autour d'un mot : les lettres y sont détourées), sinon le calque choisi."""
    from .styles import image_rendue
    c = doc.calque_actif
    if doc.selection_vide():
        if not _transparent(c):
            raise Refus(tr("Sélectionne d'abord le logo sur l'image (un cadre autour suffit si ce sont des lettres), ou choisis un "
                           "calque détouré."))
        a = _rgba(image_rendue(c) if c.style is not None and not c.style.vide() else c.image)
        return Matiere(a[..., :3], a[..., 3].astype(np.float32) / 255, c.nom)
    sel = masque(doc.selection)
    rgb = np.ascontiguousarray(doc.rgb_pour_ia(doc.base_ia(sel)))
    if sel.shape != rgb.shape[:2]:
        raise Refus(tr("La sélection n'est pas utilisable ici."))
    zone = sel > 127
    if zone.sum() < 60:
        raise Refus(tr("Zone trop petite pour en copier la matière."))
    ys, xs = np.nonzero(zone)
    plein = zone.sum() / ((ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1))
    if plein > 0.9:                                  # simple cadre : les lettres sont détourées dedans
        from . import fond_auto
        m = fond_auto.lettres_choisies(rgb, zone) if fond_auto.modele_texte_present() else None
        if m is None or m.sum() < 60:
            raise Refus(tr("Aucune lettre reconnue dans ce cadre. Sélectionne la forme du logo elle-même (baguette magique, "
                           "sélection rapide), puis recommence."))
        return Matiere(rgb, serrer(rgb, m), tr("sélection"), True)
    return Matiere(rgb, sel.astype(np.float32) / 255, tr("sélection"))


def lettres_de(doc, index: int) -> np.ndarray:
    """Transparence du calque à habiller, 0..1."""
    c = doc.calques[index]
    if not _transparent(c):
        raise Refus(tr("Choisis d'abord le calque à habiller : un texte, une forme ou un calque détouré."))
    a = _rgba(c.image)[..., 3].astype(np.float32) / 255
    if c.masque is not None and c.masque_actif:
        a = a * (masque(c.masque).astype(np.float32) / 255)
    if (a > 0.5).sum() < 60:
        raise Refus(tr("Zone trop petite pour en copier la matière."))
    return a


def etat_pose(doc, index: int, rgb: np.ndarray, alpha: np.ndarray):
    """Nouveau calque habillé, juste au-dessus ; le calque d'origine est gardé, caché."""
    h, w = alpha.shape
    t = np.ascontiguousarray(np.dstack([rgb, np.clip(alpha * 255 + 0.5, 0, 255).astype(np.uint8)]))
    img = QImage(t.data, w, h, w * 4, QImage.Format_RGBA8888).copy().convertToFormat(FORMAT_CALQUE)
    c = doc.calques[index]
    calques = list(doc.calques)
    calques[index] = replace(c, visible=False)
    calques.insert(index + 1, type(c)(doc.nom_libre(tr("Matière : {nom}", nom=c.nom)), img, dans=c.dans, opacite=c.opacite, mode=c.mode))
    return doc.etat_avec(calques, index + 1)


def montrer(f) -> None:
    """Un cadre était sélectionné : la sélection devient ce qui a vraiment été pris (à corriger au pinceau si besoin)."""
    m = f._matiere_copiee
    if not m.detoure:
        return
    f._commande_calques(f.doc.etat_avec(f.doc.calques, selection=_masque_vers_selection(
        np.where(m.logo > 0.5, 255, 0).astype(np.uint8)).convertToFormat(FORMAT_SELECTION)),
                        tr("Copier la matière d'un logo"))


def copier(f) -> None:
    if not f.doc:
        return
    try:
        f._matiere_copiee = prendre(f.doc)
    except Refus as e:
        QMessageBox.information(f, tr("Copier la matière d'un logo"), str(e))
        return
    montrer(f)
    f.statusBar().showMessage(tr("Matière copiée : choisis le calque du texte ou de la forme (même dans une autre image), puis "
                                 "Calque > Coller la matière sur ce calque."), 10000)


def coller(f) -> None:
    if not f.doc:
        return
    m = getattr(f, "_matiere_copiee", None)
    titre = tr("Coller la matière sur ce calque")
    if m is None:
        QMessageBox.information(f, titre, tr("Aucune matière copiée : sélectionne un logo, puis Calque > Copier la matière d'un logo."))
        return
    doc, index = f.doc, f.doc.actif
    try:
        alpha = lettres_de(doc, index)
    except Refus as e:
        QMessageBox.information(f, titre, str(e))
        return
    from .fenetre import Tache
    calque = doc.calque_actif
    annuler = threading.Event()
    attente = Attente(titre, f, astuce=False)
    attente.etape.setText(tr("Les pixels du logo sont replacés sur les lettres…"))
    attente.annuler.connect(annuler.set)
    tache = Tache(lambda _t: matiere_logo.copier(m.rgb, m.logo, alpha, annuler), "matiere_logo")

    def fermer():
        attente.hide()
        attente.deleteLater()
        f._tache_matiere = None

    def fini(rgb):
        fermer()
        if f.doc is not doc or index >= len(doc.calques) or doc.calques[index] is not calque:
            return                                   # image fermée ou changée entre-temps
        f._commande_calques(etat_pose(doc, index, rgb, alpha), titre)
        f.statusBar().showMessage(tr("Matière posée sur un nouveau calque ; le calque d'origine est caché dessous."), 8000)

    def echec(message):
        fermer()
        if message:
            QMessageBox.warning(f, titre, message.removeprefix("ValueError : "))
    tache.fini.connect(fini)
    tache.echec.connect(echec)
    f._tache_matiere = tache
    tache.lancer()
    attente.show()
