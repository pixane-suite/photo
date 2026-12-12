"""Agrandir : bord abîmé proposé d'office. Un vrai cadre ou un bord flou est trouvé ; le haut d'un titre ne l'est pas
(l'IA redessinait la bande et coupait les lettres : retours de Christophe, 12/12/2026). Sans moteur."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from pixane import raccord

erreurs = 0


def verifier(ok, texte):
    global erreurs
    print(("ok  " if ok else "ÉCHEC ") + texte)
    erreurs += not ok


rng = np.random.default_rng(4)
g = cv2.GaussianBlur(rng.normal(0, 1, (900, 1400, 3)).astype(np.float32), (0, 0), 6)
photo = np.clip(120 + g / g.std() * 30 + rng.normal(0, 5, g.shape), 0, 255).astype(np.uint8)
verifier(max(raccord.lisere_auto(photo)) <= 1, f"photo saine : rien {raccord.lisere_auto(photo)}")
for coul in (0, 255):
    c = photo.copy()
    c[:14], c[-14:], c[:, :14], c[:, -14:] = coul, coul, coul, coul
    verifier(all(abs(v - 14) <= 1 for v in raccord.lisere_auto(c)), f"cadre de 14 px ({coul}) : {raccord.lisere_auto(c)}")
f = photo.copy()
f[:20] = cv2.GaussianBlur(photo, (0, 0), 6)[:20]
verifier(15 <= raccord.lisere_auto(f)[0] <= 24, f"bord flou de 20 px : {raccord.lisere_auto(f)}")
for nom, fond in (("noir", np.full_like(photo, 8)), ("photo sombre", (photo * 0.25).astype(np.uint8))):
    t = fond.copy()
    cv2.putText(t, "MADRID CITY", (120, 110), cv2.FONT_HERSHEY_DUPLEX, 3.6, (250, 250, 250), 12, cv2.LINE_AA)
    cv2.putText(t, "ANA MENA", (500, 875), cv2.FONT_HERSHEY_DUPLEX, 2.6, (250, 250, 250), 9, cv2.LINE_AA)
    l = raccord.lisere_auto(t)
    verifier(max(l) <= 1, f"titres près du bord ({nom}) : pas un bord abîmé {l}")
print("\nTOUT EST BON" if not erreurs else f"\n{erreurs} ÉCHEC(S)")
sys.exit(bool(erreurs))
