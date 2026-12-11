"""Place en mémoire avant un gros calcul (moteur.Moteur._faire_place, memoire.place_manquante), sans moteur :
faux fichiers de modèles, fausse mémoire libre, appels /free comptés.
Usage : essai_memoire_place.py"""
import sys
import tempfile
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pixane import memoire, moteur as M

erreurs = []


def verifier(ok, texte):
    print(("ok    " if ok else "ÉCHEC ") + texte)
    if not ok:
        erreurs.append(texte)


# calcul de la place
verifier(memoire.place_manquante(10, 8, 0) == 0, "mémoire libre inconnue : rien à faire")
verifier(memoire.place_manquante(10, 8, 30) == 0, "assez de place : rien à faire")
verifier(memoire.place_manquante(24, 8, 8) > 10, "Qwen (24 Go) avec 8 Go libres : il manque de la place")
verifier(memoire.place_manquante(1, 8, 5.5) == 0 and memoire.place_manquante(1, 8, 4.5) > 0, "petit modèle : 2 Go comptés au moins, + marge")

with tempfile.TemporaryDirectory() as d:
    (Path(d) / "sous").mkdir()
    for nom, go in (("qwen.safetensors", 15), ("sous/encodeur.safetensors", 9)):
        with open(Path(d) / nom, "wb") as f:
            f.truncate(int(go * 1024 ** 3))          # fichier creux : aucune place prise sur le disque
    m = M.Moteur()
    m.dossiers_modeles = lambda: {"diffusion_models": [d], "text_encoders": [d]}
    m.memoire_graphique = lambda: 8.0
    appels = []
    m._requete = lambda chemin, *a, **k: appels.append(chemin) or b"{}"
    verifier(abs(m._taille_go({"qwen.safetensors", "sous\\encodeur.safetensors"}) - 24) < 0.01,
             "taille des modèles lue sur le disque (sous-dossier compris)")
    verifier(m._taille_go({"inconnu.gguf"}) == 8.0, "modèle introuvable : 8 Go comptés")
    prompt = {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen.safetensors"}},
              "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "sous/encodeur.safetensors"}}}

    # 1. assez de place : pas de déchargement
    memoire.disponible_go = lambda: 28.0
    m._gros = set()
    m._avant(prompt)
    verifier(appels == [], "28 Go libres : rien déchargé")

    # 2. place prise (Flux resté d'une autre session) : déchargé, la mémoire revient, départ sans attendre 20 s
    suite = iter([6.0, 6.0, 12.0, 24.0])
    memoire.disponible_go = lambda: next(suite, 24.0)
    m._gros = set()
    t = time.time()
    m._avant(prompt)
    verifier(appels == ["/free"] and time.time() - t < 5, f"6 Go libres : moteur déchargé, puis départ ({time.time() - t:.1f} s)")

    # 3. petit PC : la mémoire ne remonte pas, la pause s'arrête vite
    appels.clear()
    memoire.disponible_go = lambda: 9.0
    m._gros = set()
    t = time.time()
    m._avant(prompt)
    verifier(appels == ["/free"] and time.time() - t < 6, f"petit PC : pause courte ({time.time() - t:.1f} s)")

    # 4. mêmes modèles déjà chargés par Photo : rien à refaire
    appels.clear()
    m._avant(prompt)
    verifier(appels == [], "modèles déjà chargés : pas de nouvelle vérification")

    # 5. Photo et Video ouverts ensemble : le moteur calcule pour Video -> Photo attend la fin avant son gros calcul
    import threading
    files = iter([{"queue_running": [["video"]]}, {"queue_running": [["video"]]}, {"queue_pending": [["video"]]}])
    m._json = lambda chemin, *a, **k: next(files, {"queue_running": [], "queue_pending": []})
    etapes = []
    t = time.time()
    m._attendre_libre(threading.Event(), lambda i: etapes.append(i["etape"]))
    verifier(len(etapes) == 3 and "autre logiciel" in etapes[0] and time.time() - t >= 2.5,
             f"moteur occupé par un autre logiciel : attente ({len(etapes)} s), message affiché")
    from pixane.moteur import Annule
    m._json = lambda chemin, *a, **k: {"queue_running": [["video"]]}
    stop = threading.Event()
    stop.set()
    try:
        m._attendre_libre(stop, lambda i: None)
        verifier(False, "Annuler pendant l'attente")
    except Annule:
        verifier(True, "Annuler pendant l'attente : arrêt immédiat")
    m._json = lambda chemin, *a, **k: (_ for _ in ()).throw(OSError("pas de réponse"))
    verifier(m._occupe() is False, "moteur qui ne répond pas à /queue : pas d'attente sans fin")

    # 6. au repos après un calcul : vidé seulement si la mémoire libre est basse et le moteur ne calcule pas
    m._json = lambda chemin, *a, **k: {"queue_running": [], "queue_pending": []}
    for libre, gros, attendu, quoi in [(5.0, {"qwen"}, ["/free"], "5 Go libres après Qwen : moteur vidé"),
                                       (20.0, {"qwen"}, [], "20 Go libres : modèles gardés (calcul suivant rapide)"),
                                       (5.0, set(), [], "rien de chargé : rien à vider"),
                                       (0.0, {"qwen"}, [], "mémoire illisible : rien à vider")]:
        appels.clear()
        memoire.disponible_go = lambda l=libre: l
        m._gros = set(gros)
        m._au_repos()
        verifier(appels == attendu, quoi)
    appels.clear()
    memoire.disponible_go = lambda: 5.0
    m._gros = {"qwen"}
    m._json = lambda chemin, *a, **k: {"queue_running": [["video"]]}
    m._au_repos()
    verifier(appels == [], "un autre logiciel calcule : pas de vidage")
    m._verrou.acquire()
    m._json = lambda chemin, *a, **k: {"queue_running": [], "queue_pending": []}
    m._au_repos()
    m._verrou.release()
    verifier(appels == [], "calcul en cours dans Photo : pas de vidage")

print("ERREURS :", erreurs if erreurs else "aucune")
sys.exit(1 if erreurs else 0)
