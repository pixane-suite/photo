"""Photos minuscules (1 × 1, 3000 × 2, 2 × 700…) : chaque filtre, chaque réglage et les outils du menu Image répondent sans
erreur. Usage : essai_petites_photos.py"""
import os
import sys
import traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-petites"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import numpy as np
from PySide6.QtWidgets import QApplication

app = QApplication([])
from pixane import echelle_contenu, filtres
from pixane.fluidite import deformer
from pixane.retouche_plus import trouver_document

echecs, nb = [], 0


def essayer(nom, fonction):
    global nb
    nb += 1
    try:
        fonction()
    except Exception as e:
        t = traceback.extract_tb(e.__traceback__)[-1]
        echecs.append(f"{nom} : {type(e).__name__} {str(e)[:90]!r} ({Path(t.filename).name}:{t.lineno})")
        print("ÉCHEC", echecs[-1])


rng = np.random.default_rng(1)
for h, w in ((1, 1), (1, 2), (2, 1), (2, 3000), (3000, 2), (3, 3), (1, 700), (17, 5)):
    a = rng.integers(0, 256, (h, w, 4), np.uint8)
    for plein in (True, False):
        b = a.copy()
        if plein:
            b[..., 3] = 255
        for type_, liste in filtres.FILTRES.items():
            for quoi in ("depart", "min", "max"):
                p = {x[0]: x[{"depart": 4, "min": 2, "max": 3}[quoi]] for x in liste}
                essayer(f"filtre {type_} {quoi} {w}×{h}{'' if plein else ' transparente'}", lambda: filtres.FONCTIONS[type_](b.copy(), p))
    essayer(f"échelle d'après le contenu {w}×{h}", lambda: echelle_contenu.cartes(a[..., :3], w + 3, h + 3))
    essayer(f"feuille {w}×{h}", lambda: trouver_document(a[..., :3].copy()))
    essayer(f"fluidité {w}×{h}", lambda: deformer(a, np.ones((h, w, 2), np.float32)))
print(f"{nb} essais,", "TOUT EST BON" if not echecs else f"{len(echecs)} ÉCHEC(S)")
sys.stdout.flush()
os._exit(1 if echecs else 0)
