"""Écran d'accueil : 100 fichiers récents en vignettes, lues en arrière-plan, seulement celles qu'on voit ; fichier absent
pas montré ; l'ancienne liste de 10 est complétée une seule fois. Usage : essai_accueil.py <dossier de sortie>"""
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-accueil"
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from pixane import interface_plus, journal_bord
from pixane.fenetre import Fenetre
from pixane.fenetre import Fenetre, reglages

sortie = Path(sys.argv[1])
(sortie / "p").mkdir(parents=True, exist_ok=True)
erreurs = []


def verifier(ok, texte):
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    if not ok:
        erreurs.append(texte)


def attendre(quoi, s=15.0):
    fin, pire = time.time() + s, 0.0
    while not quoi() and time.time() < fin:
        t = time.time()
        app.processEvents()
        pire = max(pire, time.time() - t)
        time.sleep(0.002)
    return quoi(), pire


app = QApplication(sys.argv)
reglages().clear()
fichiers = []
for x in (sortie / "p").glob("souvent*.piximg"):        # restes d'un essai précédent
    x.unlink()
for i in range(120):
    f = sortie / "p" / f"photo {i:03}.png"
    im = QImage(1600, 900, QImage.Format_RGB32)
    im.fill(QColor.fromHsv(i * 3 % 360, 200, 220))
    im.save(str(f))
    fichiers.append(str(f))
for i in range(6):                                    # projets à côté, pas encore dans la liste (vignette illisible exprès)
    (sortie / "p" / f"projet {i}.piximg").write_bytes(b"abime")
reglages().setValue("recents", fichiers[:9] + [str(sortie / "absent.png")])
lent = interface_plus.apercu_fichier


def apercu(*a):                                       # comme un disque réseau
    time.sleep(0.05)
    return lent(*a)


interface_plus.apercu_fichier = apercu
f = Fenetre()
f.resize(1500, 900)
f.show()
a = f.accueil
ok, pire = attendre(lambda: a.recents.count() == 15 and len(a._a_jour) == 16)
verifier(ok, f"liste de 10 complétée par les 6 projets du dossier, fichier absent pas montré ({a.recents.count()})")
verifier(len(f._recents()) == 16, "le fichier absent reste dans la liste (disque débranché)")
for c in fichiers:
    f._ajouter_recent(c)
verifier(len(f._recents()) == 100 and f._recents()[0] == fichiers[-1], "100 fichiers gardés, le dernier en tête")
f._remplir_recents()
verifier(len([x for x in f.m_recents.actions() if x.text() and not x.isSeparator()]) == 11, "menu : 10 et « Effacer la liste »")
a.remplir()
ok, pire = attendre(lambda: len(a._a_jour) > 20 and not a._en_cours)
n = len(a._a_jour)
verifier(ok and n < 100, f"seulement les vignettes visibles sont lues ({n} sur 100)")
verifier(pire < 0.25, f"la fenêtre reste fluide (au pire {pire * 1000:.0f} ms)")
a.grab().save(str(sortie / "accueil.png"))
b = a.recents.verticalScrollBar()
verifier(b.maximum() > 0, "on peut faire défiler")
b.setValue(b.maximum())
ok, _ = attendre(lambda: fichiers[20] in a._a_jour and not a._en_cours)
verifier(ok and fichiers[20] in a._vues, "en bas de la liste : vignettes lues à leur tour")
f._ajouter_recent(fichiers[30])
a.remplir()
verifier(not a.recents.item(0).icon().isNull() and a.recents.count() == 100, "un fichier rouvert passe en tête")
a.recents.itemClicked.emit(a.recents.item(0))
app.processEvents()
verifier(f.doc is not None and f.doc.chemin and Path(f.doc.chemin) == Path(fichiers[30]), "un clic l'ouvre")
# favoris et projets les plus ouverts
from pixane.document import Document
projets = []
for i in range(3):
    c = sortie / "p" / f"souvent {i}.piximg"
    if not c.exists():
        im = QImage(800, 450, QImage.Format_ARGB32_Premultiplied)
        im.fill(QColor.fromHsv(i * 100, 220, 230))
        Document(im).enregistrer(str(c))
    projets.append(str(c))
f.doc.modifie = False
for c, n in zip(projets, (2, 4, 1)):
    for _ in range(n):
        f._compter_ouverture(c)
f._compter_ouverture(fichiers[0])
verifier(f._plus_utilises() == [projets[1], projets[0]], "les plus ouverts d'abord ; une seule ouverture ou une photo : pas dans la ligne")


def menu(chemin, rang):
    m = a.menu_fichier(chemin)
    m.actions()[rang].trigger()
    m.deleteLater()


f.fermer_onglet()
f._maj_accueil()
menu(fichiers[5], 1)
verifier(f._favoris() == [fichiers[5]] and a.preferes.count() == 3 and a.preferes.item(0).text().startswith("★"), "favori en tête de la ligne")
ok, _ = attendre(lambda: all(c in a._vues for c in (fichiers[5], projets[0], projets[1])) and not a._en_cours)
verifier(ok and a.preferes.isVisible(), "ses vignettes sont lues")
attendre(lambda: False, 0.3)
a.grab().save(str(sortie / "accueil-favoris.png"))
menu(fichiers[5], 1)
verifier(not f._favoris() and a.preferes.count() == 2, "enlevé des favoris")
for c in projets[:2]:
    menu(c, 2)
verifier(not a.preferes.isVisible() and not a.titre_preferes.isVisible() and Path(projets[0]).exists(), "plus rien : la ligne disparaît, les fichiers restent")
for i in range(400):
    f._ouvertures()[f"C:/x{i}.piximg"] = 1
f._compter_ouverture(projets[0])
verifier(len(f._ouvertures()) == 300 and projets[0] in f._ouvertures(), "compteur borné")
f.reglages.setValue("ouvertures", "abîmé")
f._ouv = None
verifier(f._plus_utilises() == [], "compteur illisible : ignoré")
f.close()
f2 = Fenetre()
f2.show()
attendre(lambda: False, 1.0)
verifier(len(f2._recents()) == 100, "pas complétée une deuxième fois")
f2.close()
reglages().clear()
print("ERREURS :", erreurs or "aucune")
journal_bord.finir(1 if erreurs else 0)
