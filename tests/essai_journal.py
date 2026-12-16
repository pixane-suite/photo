"""Essais du journal de fonctionnement (pixane/journal_bord.py et journal_fenetre.py) : filtre « rien de personnel »,
repère anonyme, une ligne par entrée, 60 jours et 50 Mo, mode dépannage, fenêtre et fiche de bug.
Exemples neutres seulement. Usage : QT_QPA_PLATFORM=offscreen python tests/essai_journal.py [image.png]"""
import os
import re
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PIXANE_REGLAGES", "Pixane-essais-journal")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pixane import journal_bord as jb  # noqa: E402

erreurs = 0


def egal(obtenu, attendu, quoi):
    global erreurs
    if obtenu != attendu:
        erreurs += 1
        print(f"ERREUR {quoi}\n  obtenu  : {obtenu}\n  attendu : {attendu}")


def filtre(texte, attendu):
    egal(jb.filtrer(texte), attendu, texte)


def garde(texte):
    egal(jb.filtrer(texte), texte, texte)


# chemins
filtre(r"Accès refusé : D:\Photos\Artiste Exemple\concert.jpg", "Accès refusé : <chemin>")
filtre(r"Could not find file 'C:\Comptes\utilisateur\Documents\notes secrètes.txt'.", "Could not find file '<chemin>'.")
filtre("Dossier « /media/Artiste Exemple/2024 » introuvable", "Dossier «<chemin>» introuvable")
filtre("No such file /home/utilisateur/films/a.mkv", "No such file <chemin>")
filtre(r"Partage \\nas\musique\album inaccessible", "Partage <chemin>")
filtre("ouvrir C:/Images/vacances.png.", "ouvrir <chemin>.")
# adresses
filtre("sftp://serveur-test/media/x refusé", "<adresse> refusé")
filtre("Connexion à 192.168.0.10:22 refusée", "Connexion à <adresse>:22 refusée")
filtre("Écrire à admin@exemple.be", "Écrire à <adresse>")
filtre("Connexion à fe80::1c2d:3e4f:5a6b:7c8d%12 refusée", "Connexion à <adresse> refusée")
filtre("Serveur 2001:db8:85a3:0:0:8a2e:370:7334 joint", "Serveur <adresse> joint")
filtre("page https://exemple.org/a?b=1 ouverte", "page <adresse> ouverte")
# noms
filtre("Le fichier « photo vacances.jpg » existe déjà", "Le fichier «<nom>» existe déjà")
filtre("Calque “Anniversaire 2026” ajouté", "Calque “<nom>” ajouté")
filtre("Access to the path 'budget.xlsx' is denied.", "Access to the path '<nom>' is denied.")
# rien à enlever
garde("F5 / F6 : 3/4 copiés à 12 Mo/s, TCP/IP")
garde("Démarrage de Pixane Photo 0.34.1 (Windows 11 (version 26300), x64, installé, langue fr, Python 3.12.7)")
garde("Terminé en 10:00:00")
garde("la fenêtre répond de nouveau, après 2.5 s sans réponse")
garde("carte graphique : NVIDIA GeForce RTX 3060 Ti (pilote 32.0.15.6094)")
garde("l'image a été enregistrée")
# piles d'appels : le module gardé, le dossier retiré
egal(jb.pile_lisible('  File "C:\\Programmes\\Pixane\\pixane\\fenetre.py", line 12, in ouvrir'),
     "  fenetre.py ligne 12 dans ouvrir", "pile lisible")
# noms protégés
jb.proteger("Utilisateur", "PC-ESSAI", "ab")
egal(jb.filtrer("Ouvert par utilisateur sur PC-ESSAI"), "Ouvert par <nom> sur <nom>", "mots protégés")
egal(jb.filtrer("utilisateurs ab"), "utilisateurs ab", "mots partiels ou courts")
# repère anonyme
a = jb.pseudonyme("image", "d:/images/essai.png")
if a != jb.pseudonyme("image", "d:/images/essai.png") or a == jb.pseudonyme("image", "autre") \
        or not re.fullmatch(r"image #[0-9a-f]{4}", a):
    erreurs += 1
    print("ERREUR repère anonyme", a)

# nettoyage : 60 jours, 50 Mo, anciens .dmp
with tempfile.TemporaryDirectory() as t:
    d = Path(t)
    auj = date.today()
    for recul in (0, 1, 2, 59, 60, 200):
        (d / f"essai-{auj - timedelta(days=recul):%Y-%m-%d}.log").write_bytes(b"x")
    (d / "ancien.dmp").write_bytes(b"x")
    jb.nettoyer(d, auj)
    reste = sorted(f.name for f in d.iterdir())
    if f"essai-{auj - timedelta(days=59):%Y-%m-%d}.log" not in reste or len(reste) != 4:
        erreurs += 1
        print("ERREUR 60 jours :", reste)
    for f in d.iterdir():
        f.write_bytes(b"x" * (20 * 1024 * 1024))     # 4 jours de 20 Mo : seuls les plus récents restent
    jb.nettoyer(d, auj)
    reste = sorted(f.name for f in d.iterdir())
    if len(reste) != 2 or f"essai-{auj:%Y-%m-%d}.log" not in reste:
        erreurs += 1
        print("ERREUR 50 Mo :", reste)

# journal d'essai (logs\essais)
jb.demarrer("essai-journal")
jb.erreur("échec sur C:\\Comptes\\x\\photo.jpg\nligne deux", "AI")
jb.detail_("détail caché")
jb.detail(True)
jb.detail_("détail noté")
texte = jb.fichier().read_text(encoding="utf-8")
if "\tAI\tError\téchec sur <chemin> \u23CE ligne deux" not in texte:
    erreurs += 1
    print("ERREUR ligne d'erreur :\n" + texte)
if "détail caché" in texte or "\tDetail\tdétail noté" not in texte:
    erreurs += 1
    print("ERREUR mode dépannage")
if "photo.jpg" in texte or "\\x" in texte:
    erreurs += 1
    print("ERREUR nom resté dans le fichier")

# fenêtre et fiche de bug
from PySide6.QtCore import QElapsedTimer  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from pixane import journal_fenetre  # noqa: E402

app = QApplication.instance() or QApplication(sys.argv)
jb.installer_qt()


def attendre(ms):
    c = QElapsedTimer()
    c.start()
    while c.elapsed() < ms:
        app.processEvents()


lg = {"nom": "Pixane Photo", "version": "0.0.0", "depot": "pixane-suite/photo", "fichiers": ["essai-journal"],
      "parties": ("Program", "Project", "AI", "Update"), "reglages": lambda: ["affichage/theme = sombre"]}
f = journal_fenetre.ouvrir(None, lg)
attendre(1500)
jb.info("ligne ajoutée pendant que la fenêtre est ouverte")
attendre(1500)
if f.liste.topLevelItemCount() < 4 or "ligne ajoutée" not in f.liste.topLevelItem(0).text(2):
    erreurs += 1
    print("ERREUR fenêtre : lignes", f.liste.topLevelItemCount())
f.erreurs.setChecked(True)
if f.liste.topLevelItemCount() != 1:
    erreurs += 1
    print("ERREUR erreurs seulement :", f.liste.topLevelItemCount())
f.erreurs.setChecked(False)
f.liste.setCurrentItem(f.liste.topLevelItem(1))
if len(sys.argv) > 1:
    f.grab().save(sys.argv[1])
with tempfile.TemporaryDirectory() as t:
    os.environ["PIXANE_ESSAI_FICHE"] = str(Path(t) / "fiche.md")
    for i in range(400):
        jb.info(f"ligne numéro {i:03d}")
    attendre(1200)
    f.signaler_bug()
    fiche = (Path(t) / "fiche.md").read_text(encoding="utf-8")
    url, etat = (Path(t) / "fiche.md.url").read_text(encoding="utf-8").split("\n")[:2]
    for morceau in ("### Résumé", "### Étapes pour reproduire", "### Environnement", "| Version | Pixane Photo 0.0.0 |",
                    "affichage/theme = sombre", "<details>", "ligne numéro 399"):
        if morceau not in fiche:
            erreurs += 1
            print("ERREUR fiche sans :", morceau)
    if not url.startswith("https://github.com/pixane-suite/photo/issues/new?title=") or len(url) > 6000 \
            or etat != "raccourcie" or " " in url or "ligne%20num%C3%A9ro%20399" not in url:
        erreurs += 1
        print("ERREUR adresse :", len(url), etat)
    os.environ.pop("PIXANE_ESSAI_FICHE")
f.close()
jb.arreter()
jb._fichier.close()
for x in jb.dossier().glob("essai-journal-*"):
    x.unlink()
print(f"{erreurs} erreur(s)")
sys.exit(1 if erreurs else 0)
