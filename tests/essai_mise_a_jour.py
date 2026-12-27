"""Essai : Télécharger et installer (sans vraiment installer), nouvelles options."""
import os, sys
from pathlib import Path
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv)
from pixane import mises_a_jour as m
from pixane import nouvelles_options as n
erreurs = []
def ok(c, t):
    print(("ok  " if c else "ERREUR ") + t)
    if not c: erreurs.append(t)

# installateur trouvé dans une version
liste = [{"tag_name": "v9.0.0", "body": "x", "html_url": "u", "assets": [
    {"name": "Pixane-Photo-Setup-9.0.0-64bits.exe", "size": 5, "digest": "sha256:ABC", "browser_download_url": "d"}]},
    {"tag_name": "v8.0.0", "body": "y", "html_url": "u8", "assets": []}]
info = m.trier_nouveautes(liste, "0.28.0", False)
ok(info["installateur"] is None, "version sans signature : pas d'installation automatique")
signes = [{"name": n, "browser_download_url": n} for n in ("pixane-maj.json", "pixane-maj.json.sig")]
liste[0]["assets"] += signes
info = m.trier_nouveautes(liste, "0.28.0", False)
ok({c: info["installateur"][c] for c in ("url", "nom", "taille", "sha256")} == {"url": "d", "nom": "Pixane-Photo-Setup-9.0.0-64bits.exe", "taille": 5, "sha256": "abc"},
   "installateur et empreinte lus")
ok(m.installateur_de([{"name": "Pixane-Photo-Setup-9.0.0-64bits.exe", "size": 5, "browser_download_url": "d"}]) is None,
   "sans empreinte : pas d'installation automatique")
ok(m.dossier_installe() is None, "dossier de développement : pas de mise à jour automatique")
a = m.arguments_installateur(Path(r"D:\Programmes\Pixane\Pixane Photo"), "en")
ok('/DIR="D:\Programmes\Pixane\Pixane Photo"' in a and "/MISEAJOUR" in a and "/LANG=english" in a, "arguments : " + " ".join(a))

# vrai téléchargement (petit) : on se sert de la 0.27.0 publiée, en ne gardant que le début -> empreinte fausse
vrai = m.nouveautes(locale="0.26.0")["installateur"]
ok(len(m.verifier_signature(vrai)["sha256"]) == 64, "version publiée : signature de l'auteur juste")
try:
    m.verifier_signature(dict(vrai, nom="Pixane-Photo-Setup-99.0.0-64bits.exe"))
    ok(False, "autre fichier que celui du manifeste refusé")
except OSError:
    ok(True, "autre fichier que celui du manifeste refusé")
m.verifier_signature = lambda inst: inst       # la suite porte sur le téléchargement seul
faux = dict(vrai, taille=vrai["taille"], sha256="0" * 64, nom="essai-faux.exe")
try:
    m.telecharger_installateur(faux, annule=lambda: False)
    ok(False, "empreinte fausse refusée")
except OSError as e:
    ok("empreinte" in str(e) and not (m.dossier_telechargement() / "essai-faux.exe").exists()
       and not (m.dossier_telechargement() / "essai-faux.part").exists(), "empreinte fausse refusée, fichier effacé")
compte = {"n": 0}
def annule():
    compte["n"] += 1
    return compte["n"] > 5
try:
    m.telecharger_installateur(dict(vrai, nom="essai-annule.exe"), annule=annule)
    ok(False, "annulation")
except InterruptedError:
    ok(not (m.dossier_telechargement() / "essai-annule.part").exists(), "annulation : rien ne reste")
vus = []
chemin = m.telecharger_installateur(vrai, progres=vus.append)
ok(chemin.exists() and chemin.stat().st_size == vrai["taille"] and vus and vus[-1]["fraction"] == 1.0,
   f"vrai téléchargement vérifié ({len(vus)} étapes)")
chemin.unlink()

# nouvelles options
montrer, connues = n.a_proposer(None, set(), True)
ok(montrer == [] and "visages" in connues, "premier démarrage : rien proposé, tout noté")
montrer, connues = n.a_proposer({o.cle for o in n.OPTIONS} - {"visages"}, set(), True)
ok([o.cle for o in montrer] == ["visages"], "option nouvelle (visages) proposée")
montrer, _ = n.a_proposer({"schnell"}, {"visages", "kontext", "profondeur", "description"}, False)
ok([o.cle for o in montrer] == ["polices_google"], "moteur pas prêt : seulement les options sans moteur")

from pixane.fenetre import Fenetre
f = Fenetre()
f.reglages.remove(n.REGLAGE)
ok(f.proposer_nouvelles_options() is False and n.lire_connues(f.reglages), "fenêtre : premier passage silencieux")
n.ecrire_connues(f.reglages, n.lire_connues(f.reglages) - {"polices_google"})
f.reglages.setValue("polices_google", False)
os.environ["PIXANE_PROPOSER"] = "1"
from pixane import polices_google
polices_google.lancer_en_fond = lambda *a, **k: None     # pas de vrai téléchargement de polices
ok(f.proposer_nouvelles_options(choix={"polices_google"}) is True
   and str(f.reglages.value("polices_google")).lower() == "true", "polices Google choisies : option activée")
ok(f.proposer_nouvelles_options(choix=set()) is False, "montrée une seule fois")
f.reglages.setValue("polices_google", False)
d = n.DialogueNouvellesOptions([o for o in n.OPTIONS if o.cle in ("visages", "schnell")])
ok(d.choisies() == {"visages"}, "fenêtre : cases cochées d'office")
f.moteur.arreter()
f.close()
print("ERREURS :", erreurs or "aucune")
