"""Essai d'un outil IA avec le vrai moteur, sur une image : Pixane est ouvert, l'outil lancé comme par l'utilisateur
(réglages par défaut, consigne fixe pour Modifier / Créer), les propositions et le résultat enregistrés.
Zone pour les outils qui en demandent une : « centre » (ellipse au milieu, 15 % de l'image) ou le texte trouvé.
Usage : essai_outils_ia.py dossier_sortie image outil [zone.png]     (zone : blanc = ce qu'il faut refaire)
Outils : effacer, remplir, fond (Récupérer le fond sur la zone), agrandir, upscale, debruiter, nettete, restaurer,
modifier, creer, coloriser, lumiere, ciel (sélection du ciel), remplacer_ciel, personnes, portrait, flou_profondeur,
visages_flous, fluidite_visages, nouveau_fond, vetements, visage, maquillage."""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox, QPlainTextEdit

from pixane.choix_personnes import ChoixPersonnes
from pixane.dialogues import Attente, ChoixResultat
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
image, outil = sys.argv[2].strip(), sys.argv[3].strip()
if not Path(image).is_file():
    print("ÉCHEC image introuvable :", repr(image), flush=True)
    sys.exit(2)
CONSIGNES = {"modifier": "Make it look like a golden hour photo, warm sunset light.",
             "creer": "A small red fox sitting in a snowy forest at dawn, photo."}
if os.environ.get("PIXANE_ESSAI_CONSIGNE"):             # une autre consigne pour Modifier / Créer
    CONSIGNES[outil] = os.environ["PIXANE_ESSAI_CONSIGNE"]
ZONE = {"effacer": "centre", "remplir": "centre", "fond": "centre"}
ACTIONS = {"effacer": "ia_effacer", "remplir": "ia_remplir", "fond": "ia_recuperer_fond", "agrandir": "ia_agrandir",
           "upscale": "ia_upscale", "debruiter": "ia_debruiter", "nettete": "ia_nettete", "restaurer": "ia_restaurer",
           "modifier": "ia_modifier", "creer": "ia_creer", "coloriser": "ia_coloriser", "lumiere": "ia_lumiere",
           "ciel": "ia_selection_ciel", "remplacer_ciel": "ia_remplacer_ciel", "personnes": "ia_supprimer_personnes",
           "portrait": "ia_portrait", "flou_profondeur": "ia_flou_profondeur", "visages_flous": "ia_visages_flous",
           "fluidite_visages": "ia_fluidite_visages", "nouveau_fond": "ia_nouveau_fond", "vetements": "ia_vetements",
           "visage": "ia_visage", "maquillage": "ia_visage"}

app = QApplication(sys.argv)
f = Fenetre()
f.resize(1500, 950)
f.show()
f.charger(image)
original = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()
H, W = original.shape[:2]
debut = time.time()
e = {"lance": 0.0, "vus": set(), "messages": [], "choix": 0, "dernier": time.time(), "nb": -1, "stable": 0.0,
     "fini": False, "hist": 0, "attend_pose": 0.0}


def noter(*a):
    print(*a, flush=True)


def poser_zone():
    if ZONE.get(outil) != "centre":
        return
    m = np.zeros((H, W), np.uint8)
    if len(sys.argv) > 4 and sys.argv[4].strip():
        z = cv2.imdecode(np.fromfile(sys.argv[4].strip(), np.uint8), cv2.IMREAD_GRAYSCALE)
        m[cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST) > 127] = 255
    else:
        cv2.ellipse(m, (W // 2, H // 2), (int(W * 0.22), int(H * 0.22)), 0, 0, 360, 255, -1)
    f._poser_selection(m, "zone d'essai")
    cv2.imwrite(str(sortie / "zone.png"), m)


def lancer():
    poser_zone()
    nom = ACTIONS[outil]
    noter("lancé :", nom)
    e["lance"] = time.time()
    e["hist"] = f.historique.count()
    if outil == "maquillage":
        f.ia_visage(True)
    else:
        getattr(f, nom)()
    if outil == "agrandir":                   # barre posée sur la photo : % ajoutés de chaque côté, puis Lancer
        b = f.barre_agrandir
        for cle, v in zip(list(b.ajout), (10, 10, 20, 20)):
            b.ajout[cle].setValue(v)
        noter("agrandir :", {k: a.value() for k, a in b.ajout.items()})
        QTimer.singleShot(1500, b.b_lancer.click)
    e["dernier"] = time.time()


def finir(raison):
    if e["fini"]:
        return
    e["fini"] = True
    app.processEvents()
    apres = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
    if apres.shape == original.shape:
        change = np.any(apres != original, axis=2).mean()
        noter(f"image changée : {change:.1%}")
    else:
        noter(f"nouvelle taille : {apres.shape[1]}x{apres.shape[0]} (avant {W}x{H})")
    if not f.doc.selection_vide():
        from pixane.document import masque
        cv2.imwrite(str(sortie / "selection.png"), masque(f.doc.selection))
    cv2.imwrite(str(sortie / "resultat.png"), cv2.cvtColor(apres, cv2.COLOR_RGBA2BGR))
    f.grab().save(str(sortie / "fenetre_apres.png"))
    noter(f"FIN ({raison}) en {time.time() - e['lance']:.0f} s ; messages : {e['messages']}")
    f.doc.modifie = False
    f.moteur.arreter()
    QTimer.singleShot(500, app.quit)


def surveiller():
    if e["fini"]:
        return
    if not e["lance"]:
        if f.moteur.etat == "prêt":
            noter(f"moteur prêt en {time.time() - debut:.0f} s")
            QTimer.singleShot(300, lancer)
            QTimer.singleShot(1500, surveiller)
            return
        if time.time() - debut > 600:
            noter("ÉCHEC moteur pas prêt en 10 min")
            finir("moteur")
            return
        QTimer.singleShot(500, surveiller)
        return
    occupe = False
    for d in app.topLevelWidgets():
        if not d.isVisible():
            continue
        if isinstance(d, Attente):
            occupe = True
            continue
        if type(d).__name__ == "QFileDialog":           # fenêtre inattendue : on la ferme
            noter("ÉCHEC fenêtre Ouvrir / Enregistrer inattendue")
            d.reject()
            continue
        if isinstance(d, QMessageBox):
            e["messages"].append(d.text()[:200])
            noter("message :", d.text()[:200])
            d.grab().save(str(sortie / f"message_{len(e['messages'])}.png"))
            # question avec boutons (Restaurer…) : le premier bouton d'action, pas « Annuler »
            actions = [b for b in d.buttons() if d.buttonRole(b) in (QMessageBox.AcceptRole, QMessageBox.YesRole)]
            if actions:
                noter("bouton :", actions[0].text())
                actions[0].click()
            else:
                d.accept()
            e["dernier"] = time.time()
            continue
        if isinstance(d, ChoixResultat):
            n = len(getattr(d, "images", []))
            if n != e["nb"]:
                if n >= 1 and e["nb"] < 1:
                    noter(f"1re proposition montrée en {time.time() - e['lance']:.0f} s")
                e["nb"], e["stable"] = n, time.time()
            # toutes les propositions arrivées : nombre stable 20 s, plus rien en cours
            if n >= 1 and time.time() - e["stable"] > 20 and not getattr(d, "_occupe", False):
                noter(f"{n} proposition(s) en {time.time() - e['lance']:.0f} s")
                for k in range(n):
                    d.vignettes.setCurrentRow(k)
                    app.processEvents()
                    d.images[k].save(str(sortie / f"proposition_{k}.png"))
                    noter(f"proposition {k} : {d.vignettes.item(k).text().replace(chr(10), ' ')}")
                d.grab().save(str(sortie / "propositions.png"))
                d.vignettes.setCurrentRow(0)
                e["choix"] += 1
                e["hist"] = f.historique.count()
                e["attend_pose"] = time.time()   # pleine définition, puis pose dans l'image
                QTimer.singleShot(300, d.accept)
                e["dernier"] = time.time()
            occupe = True
            continue
        if isinstance(d, QDialog) and id(d) not in e["vus"]:
            e["vus"].add(id(d))
            nom = type(d).__name__
            noter("fenêtre :", nom)
            d.grab().save(str(sortie / f"fenetre_{nom}.png"))
            if outil in CONSIGNES:
                for t in d.findChildren(QPlainTextEdit):
                    if not t.toPlainText().strip():
                        t.setPlainText(CONSIGNES[outil])
            if isinstance(d, ChoixPersonnes) and outil == "personnes" and not any(d.coches()):
                d._tout(True)                            # seul le sujet principal : on l'efface quand même (l'essai)
                noter("personnes : tout coché")
            if outil == "fluidite_visages":          # curseurs à 0 au départ : 40 % chacun, pour voir la déformation
                from pixane.dialogues_reglage import Curseur
                for c in d.findChildren(Curseur):
                    c.s.setValue(40)
                noter("fluidité : curseurs à 40 %")
            if nom == "DialogueVisage":                  # rien de coché au départ : deux cases (sourire, cernes /
                from PySide6.QtWidgets import QCheckBox     # pour le maquillage, les deux premières)
                cases = d.findChildren(QCheckBox)
                if cases and not any(c.isChecked() for c in cases):
                    choix = [0, 4] if outil == "visage" and len(cases) > 4 else [0, 1]
                    for i in choix:
                        if i < len(cases):
                            cases[i].setChecked(True)
                    noter("cases cochées :", [cases[i].text() for i in choix if i < len(cases)])
            # réglages avec aperçu (portrait, flou…) : le temps de calculer l'aperçu
            QTimer.singleShot(8000 if nom not in ("ChoixPersonnes",) else 1000, d.accept)
            e["dernier"] = time.time()
            occupe = True
            continue
        if isinstance(d, QDialog):
            occupe = True
    if occupe or f.moteur.etat not in ("prêt", "arrêté"):
        e["dernier"] = max(e["dernier"], time.time() - 1)
    taches = getattr(f, "_taches", None)
    if taches:
        e["dernier"] = time.time()
    if e["attend_pose"]:
        if f.historique.count() > e["hist"]:
            noter(f"résultat posé {time.time() - e['attend_pose']:.0f} s après le choix")
            e["attend_pose"] = 0.0
            e["dernier"] = time.time()
        elif time.time() - e["attend_pose"] < 1500:
            e["dernier"] = time.time()
        else:
            noter("ÉCHEC résultat pas posé 25 min après le choix")
            e["attend_pose"] = 0.0
    if time.time() - e["dernier"] > 30:          # plus rien depuis 30 s : fini
        finir("plus rien en cours")
        return
    if time.time() - e["lance"] > 3000:
        noter("ÉCHEC plus de 50 min")
        finir("trop long")
        return
    QTimer.singleShot(1000, surveiller)


QTimer.singleShot(1000, surveiller)
app.exec()
