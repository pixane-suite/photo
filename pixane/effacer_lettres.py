"""Effacer (Maj+E) sur un titre : « Seulement les lettres » (26/12/2026). Effacer redessine tout ce qui entoure les
lettres ; derrière un titre fin posé sur un vêtement, de la dentelle ou un visage, l'IA réinventait tout. Ici LaMa ne
refait que les pixels des lettres, en quelques secondes, et le reste de la photo ne change pas."""
from __future__ import annotations

import threading

import cv2
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication, QMessageBox

from .dialogues import Attente
from .document import masque
from .langue import tr

EPAIS = 0.03             # trait des lettres (part du petit côté) : au-delà, LaMa laisse une zone floue


def chercher(f) -> tuple[np.ndarray, bool] | None:
    """-> (lettres choisies 0..255, traits fins ?) ; None si la sélection n'est pas surtout du texte."""
    from . import fond_auto
    if not fond_auto.modele_texte_present():
        return None
    doc = f.doc
    sel = masque(doc.selection)
    zone = sel > 127
    if not zone.any():
        return None
    rgb = np.ascontiguousarray(doc.rgb_pour_ia(doc.base_ia(sel)))
    H, W = rgb.shape[:2]
    if zone.shape != (H, W):
        return None
    # une sélection fine (lettres à la baguette) ne remplit pas le cadre d'un mot : un peu élargie pour comparer
    r = max(6, int(0.01 * max(H, W)))
    cadre = cv2.dilate(zone.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0
    dans = np.zeros((H, W), bool)
    for b in fond_auto.mots(rgb):
        if (b & cadre).sum() > 0.5 * b.sum():
            dans |= b
    if (zone & dans).sum() < 0.35 * zone.sum():          # un objet qui porte un mot : ce n'est pas le mot qu'on efface
        return None
    m = fond_auto.lettres_choisies(rgb, cadre)
    if m is None or m.sum() < 20:
        return None
    trait = 2 * float(np.percentile(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3)[m], 98))
    n = max(1, round(0.001 * max(H, W)))                 # le bord adouci des lettres : sinon il en reste un fantôme
    m = cv2.dilate(np.where(m & cadre, 255, 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2))
    return m, trait < EPAIS * min(H, W)


def _montrer(f, m: np.ndarray | None) -> None:
    """Les lettres trouvées, en orange sur la photo pendant la question : on voit ce qui sera refait."""
    image = None
    if m is not None:
        H, W = m.shape
        a = np.zeros((H, W, 4), np.uint8)
        a[m > 127] = (255, 150, 0, 200)
        image = QImage(a.data, W, H, W * 4, QImage.Format_RGBA8888).copy()
    f.canevas.indice_effacer = image
    f.canevas.update()


def demander(f, fines: bool) -> str:
    """« lettres », « zone » ou « » (annulé)."""
    q = QMessageBox(f)
    q.setWindowTitle(tr("Effacer un texte"))
    q.setText(tr("La sélection contient un texte. Que faut-il refaire ?"))
    q.setInformativeText(tr(
        "Seulement les lettres (en orange sur la photo) : quelques secondes, le reste de la photo ne change pas. Conseillé "
        "pour un titre fin sur un vêtement, des cheveux ou un visage ; un léger flou peut rester à la place de grosses lettres.\n\n"
        "Toute la zone : plusieurs minutes, propositions au choix. L'IA redessine aussi ce qu'il y a entre les lettres."))
    lettres = q.addButton(tr("Seulement les lettres"), QMessageBox.AcceptRole)
    zone = q.addButton(tr("Toute la zone"), QMessageBox.ActionRole)
    q.addButton(tr("Annuler"), QMessageBox.RejectRole)
    q.setDefaultButton(lettres if fines else zone)
    q.exec()
    choisi = q.clickedButton()
    return "lettres" if choisi == lettres else "zone" if choisi == zone else ""


def proposer(f) -> bool:
    """Au début d'Effacer. True : c'est traité (lettres effacées, ou annulé). Pas pour l'assistant IA (il a ai_erase exact),
    ni sur un fond propre, où la proposition « Fond uni » est meilleure."""
    if f._choix_pilote:
        return False
    QApplication.setOverrideCursor(Qt.WaitCursor)
    try:
        trouve = chercher(f)
        if trouve is not None and f._fond_propre():
            trouve = None
    except Exception:                                    # le repérage ne doit jamais empêcher d'effacer
        trouve = None
    finally:
        QApplication.restoreOverrideCursor()
    if trouve is None:
        return False
    _montrer(f, trouve[0])
    try:
        choix = demander(f, trouve[1])
    finally:
        _montrer(f, None)
    if choix != "lettres":
        return choix != "zone"
    if f.moteur.etat != "prêt":
        QMessageBox.information(f, tr("Effacer un texte"), tr(
            "Le moteur IA n'est pas encore prêt. Attends que la pastille en bas à gauche indique « Moteur IA prêt »."))
        return True

    annuler = threading.Event()
    attente = Attente(tr("Effacer les lettres"), f)
    attente.annuler.connect(annuler.set)

    def fermer():
        attente.hide()
        attente.deleteLater()

    def echec(message):
        fermer()
        if message:
            QMessageBox.warning(f, tr("Effacer un texte"), message)

    def fini():
        fermer()
        f.statusBar().showMessage(tr("Lettres effacées, le reste n'a pas changé. Ctrl+Z pour revenir."), 6000)
    f.suppression.forme(trouve[0], echec, fini, annuler, attente.maj, deselectionner=True)
    attente.show()
    return True
