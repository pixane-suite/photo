"""IA > Effacer sur du texte : lettres bouchées avec les couleurs voisines, puis Qwen-Image-Edit repeint les taches
(fenetre.ia_effacer -> Récupérer le fond, fond_choix.boucher).
Vraie fenêtre et vrai moteur : le texte de l'image donnée est sélectionné (repérage + lettres de fond_auto), puis
Effacer ; propositions capturées, la première posée ; les lettres doivent avoir disparu, le reste intact.
Usage : essai_effacer_texte.py dossier_sortie image [sélection.npy] (sinon : les lettres trouvées par fond_auto)"""
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais")
import cv2
import numpy as np
from PySide6.QtCore import QTimer
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox, QPushButton

from pixane import fond_auto, recettes
from pixane.dialogues import ChoixResultat
from pixane.document import FORMAT_IMAGE, qimage_rgba, tableau
from pixane.fenetre import Fenetre
from pixane.langue import tr

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


app = QApplication(sys.argv)
f = Fenetre()
f.resize(1500, 950)
f.show()
f.charger(sys.argv[2])
original = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()
rgb = np.ascontiguousarray(original[:, :, :3])
lt = np.load(sys.argv[3]) if len(sys.argv) >= 4 else fond_auto.lettres(rgb, fond_auto.mots(rgb))
m = np.where(lt, 255, 0).astype(np.uint8)
sel = f.doc.selection
p = QPainter(sel)
p.setCompositionMode(QPainter.CompositionMode_Source)
p.drawImage(0, 0, qimage_rgba(np.ascontiguousarray(np.dstack([np.zeros_like(m)] * 3 + [m]))).convertToFormat(sel.format()))
p.end()
f.doc.change.emit()
verifier(lt.mean() > 0.01, f"texte sélectionné ({lt.mean():.1%} de l'image)")
debut = time.time()
etat = {"choix": False}


def surveiller():
    if not etat.get("lance"):
        if f.moteur.etat == "prêt":
            print(f"moteur prêt en {time.time() - debut:.0f} s", flush=True)
            etat["lance"] = time.time()
            verifier(f._traces_texte() is not None, "sélection reconnue comme du texte")
            QTimer.singleShot(500, surveiller)
            f.ia_effacer()
            return
        if time.time() - debut > 600:
            verifier(False, "moteur prêt en moins de 10 min")
            app.quit()
            return
    for d in app.topLevelWidgets():
        if isinstance(d, (QMessageBox, QDialog)) and not isinstance(d, ChoixResultat) and d.isVisible():
            print("fenêtre fermée :", d.windowTitle(), flush=True)
            zone = [b for b in d.findChildren(QPushButton) if b.text() == tr("Toute la zone")]   # question « lettres / zone »
            QTimer.singleShot(200, zone[0].click if zone else d.accept)
        n = len(getattr(d, "images", [])) if isinstance(d, ChoixResultat) and d.isVisible() else 0
        if n != etat.get("n", 0) and isinstance(d, ChoixResultat):       # montrées une par une ; la 2e peut être écartée
            etat["n"], etat["stable"] = n, time.time()
            print(f"{n} proposition(s) à {time.time() - etat['lance']:.0f} s", flush=True)
        if n and not etat["choix"] and (n >= recettes.NB_FOND or (
                time.time() - etat["stable"] > 20 and not getattr(d, "_occupe", False))):
            etat["choix"] = True
            print(f"{len(d.images)} propositions en {time.time() - etat['lance']:.0f} s", flush=True)
            for k in range(len(d.images)):
                d.vignettes.setCurrentRow(k)
                app.processEvents()
                d.grab().save(str(sortie / f"propositions_{k}.png"))
            d.vignettes.setCurrentRow(0)
            QTimer.singleShot(300, d.accept)
            QTimer.singleShot(3000, fin)
            return
    pas = f.historique.count()
    if pas != etat.get("pas", pas):
        # texte sur un fond uni ou un dégradé doux : rempli tout de suite, sans IA et sans fenêtre de choix
        print(f"posé sans choix : « {f.historique.undoText()} » en {time.time() - etat['lance']:.0f} s", flush=True)
        etat["choix"] = True
        QTimer.singleShot(1500, fin)
        return
    etat["pas"] = pas
    if time.time() - debut > 900:
        verifier(False, "propositions en moins de 15 min")
        for i, d in enumerate(w for w in app.topLevelWidgets() if w.isVisible()):
            d.grab().save(str(sortie / f"bloque_{i}.png"))
        f.doc.modifie = False
        f.moteur.arreter()
        app.quit()
        return
    QTimer.singleShot(500, surveiller)


def fin():
    app.processEvents()
    apres = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
    change = np.any(apres != original, axis=2)
    loin = ~(cv2.dilate(lt.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0)
    verifier(change[lt].mean() > 0.8, f"lettres remplacées ({change[lt].mean():.0%})")
    verifier(change[loin].mean() < 0.01, f"le reste intact ({change[loin].mean():.2%} changé loin du texte)")
    cv2.imwrite(str(sortie / "resultat.png"), cv2.cvtColor(apres, cv2.COLOR_RGBA2BGR))
    f.doc.modifie = False
    f.moteur.arreter()
    app.quit()


QTimer.singleShot(1000, surveiller)
app.exec()
print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)))
sys.exit(1 if erreurs else 0)
