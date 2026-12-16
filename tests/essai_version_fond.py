"""Version de Qwen-Image-Edit utilisée par Récupérer le fond / Effacer : normale (Q5), légère (Q3, PC de 16 Go),
qualité maximale (Q8, seulement choisie et avec une carte graphique de 16 Go et plus). Sans moteur : /object_info
simulé. Réglages à part (PIXANE_REGLAGES). Usage : essai_version_fond.py"""
import os
import sys
from pathlib import Path

os.environ["PIXANE_REGLAGES"] = "Pixane-essais-version"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QSettings

from pixane import completer_moteur, installation_moteur, memoire, recettes

erreurs = []
r = QSettings("Pixane", "Pixane-essais-version")


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


def infos(*qwens):
    combo = lambda l: [list(l), {}]
    return {"UnetLoaderGGUF": {"input": {"required": {"unet_name": combo(qwens)}}},
            "UNETLoader": {"input": {"required": {"unet_name": combo([])}}},
            "TextEncodeQwenImageEditPlus": {}, "FluxKontextMultiReferenceLatentMethod": {},
            "CLIPLoader": {"input": {"required": {"clip_name": combo([recettes.FOND_TEXTE])}}},
            "VAELoader": {"input": {"required": {"vae_name": combo([recettes.FOND_VAE])}}},
            "LoraLoaderModelOnly": {"input": {"required": {"lora_name": combo([recettes.FOND_LORA])}}}}


Q3, Q5, Q8 = ("qwen-image-edit-2511-Q3_K_M.gguf", "qwen-image-edit-2511-Q5_K_M.gguf",
              "qwen-image-edit-2511-Q8_0.gguf")


def choisi(*qwens, choix="auto", ram="32", vram="8"):
    r.setValue(memoire.CLE_FOND, choix)
    os.environ["PIXANE_ESSAI_RAM"], os.environ["PIXANE_ESSAI_VRAM"] = ram, vram
    recettes.configurer(infos(*qwens))
    return recettes._fond["modele"]


ok(choisi(Q5) == Q5, "Q5 seule : Q5")
ok(choisi(Q3, Q5) == Q5, "Q3 et Q5, 32 Go, auto : Q5 (la plus belle)")
ok(choisi(Q3, Q5, ram="16") == Q3, "Q3 et Q5, PC de 16 Go, auto : Q3")
ok(choisi(Q3, Q5, choix="legere") == Q3, "légère choisie : Q3")
ok(choisi(Q3, Q5, Q8) == Q5, "les trois, auto : Q5 (jamais Q8 sans le choisir)")
ok(choisi(Q5, Q8, choix="maximale", vram="24") == Q8, "maximale choisie, carte de 24 Go : Q8")
ok(choisi(Q5, Q8, choix="maximale", vram="8") == Q5, "maximale choisie, carte de 8 Go : Q5 (carte trop petite)")
ok(choisi(Q5, choix="maximale", vram="24") == Q5, "maximale choisie, Q8 pas installée : Q5 en attendant")
ok(choisi(Q8, vram="24") == Q8, "Q8 seule : Q8")

# Installer ou compléter le moteur : la Q8 est à télécharger seulement si elle est choisie (et la carte assez grosse)
r.setValue(memoire.CLE_FOND, "maximale")
os.environ["PIXANE_ESSAI_VRAM"] = "24"
ok(not completer_moteur._modele_vu(infos(Q5), "fond"), "maximale, Q5 seule : la Q8 manque")
ok(completer_moteur._modele_vu(infos(Q5, Q8), "fond"), "maximale, Q8 là : rien à télécharger")
ok(installation_moteur.elements_fond(False)[0][3] == Q8, "catalogue : la Q8 proposée")
os.environ["PIXANE_ESSAI_VRAM"] = "8"
ok(completer_moteur._modele_vu(infos(Q5), "fond"), "maximale mais carte de 8 Go : la Q5 suffit")
ok(installation_moteur.elements_fond(False)[0][3] == Q5, "catalogue, carte de 8 Go : la Q5")
r.setValue(memoire.CLE_FOND, "auto")
ok(installation_moteur.elements_fond(True)[0][3] == Q3, "catalogue léger : la Q3")
ok(memoire.carte_go.__doc__ and 0 <= (lambda: (os.environ.pop("PIXANE_ESSAI_VRAM", None), memoire.carte_go())[1])() < 200,
   f"carte graphique lue : {memoire.carte_go():.1f} Go")
r.clear()
print("ERREURS :", ", ".join(erreurs) if erreurs else "aucune")
sys.exit(1 if erreurs else 0)
