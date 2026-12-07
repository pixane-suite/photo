"""IA > Récupérer le fond SANS sélection (fond_auto.py) et mémoire du moteur (Moteur._avant).
1. Sans moteur : gros modèles déchargés au bon moment, texte repéré et lettres découpées, zones (objet enlevé pris,
   personne gardée protégée, changement sans objet ignoré), mot redessiné par Qwen remplacé par l'Effacer seul.
2. Avec le vrai moteur (si une photo est donnée) : la vraie fenêtre, aucune sélection, la petite fenêtre acceptée,
   propositions capturées, la première posée.
Usage : essai_fond_auto.py dossier_sortie [photo]"""
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais")
import cv2
import numpy as np

from pixane import fond_auto, recettes
from pixane.moteur import Moteur

sortie = Path(sys.argv[1])
sortie.mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


# ---------------------------------------------------------------- 1. sans moteur
# mémoire : Flux puis Qwen -> tout déchargé avant Qwen ; Qwen deux fois -> rien ; SAM (petit) -> rien
m = Moteur()
vide = []
m.liberer = lambda: (vide.append(1), m._gros.clear())
flux = {"1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "flux1-fill-dev-Q8_0.gguf"}},
        "2": {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "clip_l.safetensors", "clip_name2": "t5.safetensors"}}}
qwen = recettes.recuperer_fond("x.png", "", (64, 64), nb=1)[0]
sam = recettes.objets("x.png", ["person"], (64, 64))[0]
m._avant(flux)
verifier(not vide, "premier modèle : rien à décharger")
m._avant(qwen)
verifier(len(vide) == 1, "Flux puis Qwen : modèles déchargés avant Qwen")
m._avant(qwen)
m._avant(sam)
verifier(len(vide) == 1, "Qwen encore, puis SAM (petit) : rien de déchargé")
verifier(recettes.CONSIGNE_TOUT in str(recettes.recuperer_fond("x.png", "", (64, 64), consigne=recettes.CONSIGNE_TOUT)[0]),
         "consigne « tout ce qui gêne » passée à Qwen-Image-Edit")
p, s = recettes.objets("x.png", ["person", "trash can"], (64, 64))
verifier(len(s) == 2 and sum(n["class_type"] == "BatchMasksNode" for n in p.values()) == 2,
         "SAM : un masque vide en tête de chaque liste (pas de plantage quand rien n'est trouvé)")

# texte : un titre écrit sur une image
H, W = 600, 900
rng = np.random.default_rng(3)
img = np.clip(cv2.GaussianBlur(rng.normal(110, 40, (H, W, 3)), (0, 0), 6) + 30, 0, 255).astype(np.uint8)
titre = img.copy()
cv2.putText(titre, "PIXANE", (120, 200), cv2.FONT_HERSHEY_DUPLEX, 4.0, (250, 250, 250), 12, cv2.LINE_AA)
encre = np.any(titre != img, axis=2)
if not fond_auto.modele_texte_present():
    try:
        fond_auto.telecharger_modele_texte()
    except OSError as e:
        print("(repérage du texte pas téléchargé :", e, ")")
if fond_auto.modele_texte_present():
    liste = fond_auto.mots(titre)
    verifier(len(liste) >= 1, f"texte repéré ({len(liste)} morceau(x))")
    lt = fond_auto.lettres(titre, liste)
    verifier(lt[encre].mean() > 0.9 and lt.mean() < 0.15,
             f"lettres découpées ({lt[encre].mean():.0%} des lettres, {lt.mean():.1%} de l'image)")
    verifier(not fond_auto.mots(img), "image sans texte : rien de repéré")
    # Qwen a redessiné les lettres : l'Effacer seul est gardé pour ce mot
    eff = img.copy()
    res = fond_auto.finir_texte(titre, eff, titre.copy(), lt, liste)
    verifier(np.abs(res[encre].astype(int) - img[encre]).mean() < 25, "mot redessiné par Qwen : Effacer seul gardé")
    res = fond_auto.finir_texte(titre, eff, img.copy(), lt, liste)
    verifier(np.abs(res[encre].astype(int) - img[encre]).mean() < 25, "traces bien repeintes : gardées")
else:
    verifier(False, "modèle de repérage du texte présent")

# zones : une poubelle enlevée (prise), une personne gardée (protégée), l'eau redessinée sans objet (ignorée)
org = img.copy()
poub = np.zeros((H, W), bool); poub[380:520, 600:690] = True
pers = np.zeros((H, W), bool); pers[150:560, 250:400] = True
org[poub] = (40, 160, 60)
org[pers] = (200, 120, 90)
res = img.copy()
res[pers] = (200, 120, 90)                              # Qwen a gardé la personne
res[40:110, 520:880] = np.clip(res[40:110, 520:880].astype(int) + 70, 0, 255)   # « vagues » redessinées
z, garde = fond_auto.zones(org, res, [("trash can", poub), ("person", pers)], np.zeros((H, W), bool))
verifier(z[poub].mean() > 0.95, f"poubelle enlevée prise en entier ({z[poub].mean():.0%})")
verifier(not z[pers].any() and garde[pers].all(), "personne gardée par Qwen : protégée")
verifier(not z[40:110, 520:880].any(), "changement sans objet reconnu (eau, matière) : ignoré")
z2, _ = fond_auto.zones(org, res, [("trash can", poub)], poub)
verifier(not z2.any(), "zone protégée (texte gardé) : pas touchée")

# ---------------------------------------------------------------- 2. avec le vrai moteur
if len(sys.argv) >= 3:
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QDialog
    from pixane.dialogues import ChoixResultat
    from pixane.document import FORMAT_IMAGE, tableau
    from pixane.fenetre import Fenetre
    app = QApplication(sys.argv)
    f = Fenetre()
    f.resize(1500, 950)
    f.show()
    f.charger(sys.argv[2])
    verifier(f.doc.selection_vide(), "aucune sélection")
    debut = time.time()
    etat = {"choix": False, "dialogue": False}
    original = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()

    def surveiller():
        if not etat.get("lance"):
            if f.moteur.etat == "prêt":
                print(f"moteur prêt en {time.time() - debut:.0f} s", flush=True)
                etat["lance"] = time.time()
                QTimer.singleShot(500, surveiller)
                f.ia_recuperer_fond()                    # ouvre la petite fenêtre (modale)
                return
            if time.time() - debut > 600:
                verifier(False, "moteur prêt en moins de 10 min")
                app.quit()
                return
        for d in app.topLevelWidgets():
            if (isinstance(d, QDialog) and not isinstance(d, ChoixResultat) and d.isVisible()
                    and not etat["dialogue"]):
                etat["dialogue"] = True
                app.processEvents()
                d.grab().save(str(sortie / "petite_fenetre.png"))
                QTimer.singleShot(300, d.accept)
            if isinstance(d, ChoixResultat) and d.isVisible() and len(getattr(d, "images", [])) >= recettes.NB_FOND \
                    and not etat["choix"]:
                etat["choix"] = True
                print(f"{len(d.images)} propositions en {time.time() - etat['lance']:.0f} s", flush=True)
                for k in range(len(d.images)):
                    d.vignettes.setCurrentRow(k)
                    app.processEvents()
                    d.grab().save(str(sortie / f"propositions_{k}.png"))
                    d.images[k].save(str(sortie / f"proposition_{k}.png"))
                d.vignettes.setCurrentRow(0)
                QTimer.singleShot(300, d.accept)
                QTimer.singleShot(3000, fin)
                return
        if time.time() - debut > 2400:
            verifier(False, "propositions en moins de 40 min")
            app.quit()
            return
        QTimer.singleShot(500, surveiller)

    def fin():
        app.processEvents()
        apres = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
        change = np.any(apres != original, axis=2).mean()
        verifier(etat["dialogue"], "petite fenêtre montrée")
        verifier(0.001 < change < 0.3, f"image retouchée par endroits seulement ({change:.1%} changé)")
        f.grab().save(str(sortie / "fenetre_apres.png"))
        cv2.imwrite(str(sortie / "resultat.png"), cv2.cvtColor(apres, cv2.COLOR_RGBA2BGR))
        f.doc.modifie = False
        f.moteur.arreter()
        app.quit()

    QTimer.singleShot(1000, surveiller)
    app.exec()

print("\n" + ("TOUT EST BON" if not erreurs else f"{len(erreurs)} ÉCHEC(S) : " + " ; ".join(erreurs)))
sys.exit(1 if erreurs else 0)
