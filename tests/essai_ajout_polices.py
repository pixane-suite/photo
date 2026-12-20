"""« Ajouter une police… » : dans un dossier à part, rien n'est installé dans Windows ; puis le bouton + du panneau Texte.
Usage : essai_ajout_polices.py Lobster.ttf Pacifico.ttf Lobster_Two.zip Faux.ttf"""
import os
import shutil
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication

from pixane import installation_polices as ip, polices_chaud, styles_polices
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: None
Fenetre._moteur_en_echec = lambda self, *a: None
erreurs = 0


def verifier(ok, texte):
    global erreurs
    print(("ok    " if ok else "ÉCHEC ") + texte)
    erreurs += not ok


app = QApplication(sys.argv)
l = [Path(x) for x in sys.argv[1:]]
d = Path(tempfile.mkdtemp())
la = d / "pas encore là"
styles_polices._dossiers = lambda: [la]
f = Fenetre()
b = ip.installer(l, la)
print("     ", b)
verifier((b.nouvelles, b.deja, b.refuses) == (5, 0, 1), "2 fichiers et un zip de 3 polices ajoutés, faux fichier refusé")
noms = f.surveillance_polices.verifier()
verifier({"Lobster", "Pacifico", "Lobster Two"} <= set(noms) and "Pacifico" in QFontDatabase.families(), "dans les listes tout de suite")
b = ip.installer(l, la)
verifier((b.nouvelles, b.deja, b.refuses) == (0, 5, 1), "ajoutées une deuxième fois : pas de double")
shutil.copyfile(l[1], d / "Lobster.ttf")
verifier(ip.installer([d / "Lobster.ttf"], la).nouvelles == 1 and (la / "Lobster (2).ttf").exists(), "même nom, autre police : rien d'écrasé")
verifier(ip.installer([d / "absent.ttf"], la).refuses == 1, "fichier absent : refusé")
ip.demander = lambda fenetre: ["Pacifico"]
f.panneau_texte.b_ajouter_police.click()
verifier(f.panneau_texte.police.currentFont().family() == "Pacifico", "bouton + : la police ajoutée est choisie")
print(erreurs, "erreur(s)")
sys.stdout.flush()
os._exit(erreurs != 0)
