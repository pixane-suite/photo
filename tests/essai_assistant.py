"""Pilote par assistant IA (MCP) : serveur de Pixane Photo + vrai relais (relais_mcp.py lancé à part, comme par Claude).
Sans moteur IA. Réglages et fichier de connexion à part (PIXANE_REGLAGES, LOCALAPPDATA dans le dossier de sortie).
Usage : essai_assistant.py image dossier_sortie"""
import json
from dataclasses import replace
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

sortie = Path(sys.argv[2])
sortie.mkdir(parents=True, exist_ok=True)
os.environ["PIXANE_REGLAGES"] = "Pixane-essais-assistant"   # ne touche pas aux réglages de l'utilisateur
os.environ["LOCALAPPDATA"] = str(sortie / "localappdata")    # fichier de connexion et journaux à part
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from PySide6.QtCore import QBuffer, QIODevice, QSettings
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from pixane import assistant
from pixane.document import FORMAT_IMAGE, tableau
from pixane.fenetre import Fenetre
from pixane.moteur import Moteur

Moteur.demarrer = lambda self, signaler=None: (_ for _ in ()).throw(Exception("moteur désactivé pour l'essai"))
Fenetre._moteur_en_echec = lambda self, *a: None
QSettings("Pixane", "Pixane-essais-assistant").setValue(assistant.CLE, True)
app = QApplication(sys.argv)
f = Fenetre()
f.resize(1300, 850)
f.show()
f.charger(sys.argv[1])
app.processEvents()
erreurs = []


def ok(cond, texte):
    print(("ok  " if cond else "ÉCHEC ") + texte, flush=True)
    if not cond:
        erreurs.append(texte)


ok(f.assistant.serveur is not None and f.assistant.serveur.en_marche(), "serveur en marche (case cochée)")
fichier = assistant.fichier_connexion()
ok(fichier.is_file() and json.loads(fichier.read_text())["port"] == f.assistant.serveur.port, "fichier de connexion écrit")
original = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE)).copy()

# ---- pastilles et jauges de la barre d'état
pastille = f.assistant.pastille
ok(pastille.isVisible() and pastille.property("etat") == "gris", f"pastille grise : {pastille.text()}")
fin = time.time() + 6
while time.time() < fin and f.occupation.mesure.processeur < 0:
    app.processEvents()
    time.sleep(0.02)
m = f.occupation.mesure
ok(0 <= m.processeur <= 100 and 0 < m.memoire < m.memoire_totale, f"jauges : {f.occupation.toolTip()!r}")
f.a_occupation.setChecked(False)
ok(not f.occupation.isVisible() and f.occupation._fil is None, "occupation masquée : mesures arrêtées")
f.a_occupation.setChecked(True)
ok(f.occupation.isVisible() and f.occupation._fil is not None, "occupation remontrée")

# ---- le relais, lancé comme par l'assistant
exe, script = assistant.relais()
relais = subprocess.Popen([exe, script], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=dict(os.environ))
lignes = []
threading.Thread(target=lambda: [lignes.append(l) for l in relais.stdout], daemon=True).start()
compteur = [0]


def demander(methode, params=None, notification=False, attente=60):
    d = {"jsonrpc": "2.0", "method": methode}
    if params is not None:
        d["params"] = params
    if not notification:
        compteur[0] += 1
        d["id"] = compteur[0]
    relais.stdin.write(json.dumps(d).encode() + b"\n")
    relais.stdin.flush()
    if notification:
        return None
    fin = time.time() + attente
    while time.time() < fin:
        app.processEvents()
        for l in list(lignes):
            r = json.loads(l)
            if r.get("id") == d["id"]:
                lignes.remove(l)
                return r
        time.sleep(0.02)
    return None


def outil(nom, **args):
    r = demander("tools/call", {"name": nom, "arguments": args})
    if r is None or "result" not in r:
        return None, True, r
    res = r["result"]
    return res["content"], res.get("isError", False), r


r = demander("initialize", {"protocolVersion": "2025-06-18", "clientInfo": {"name": "essai"}, "capabilities": {}})
ok(r is not None and r["result"]["serverInfo"]["name"] == "pixane-photo" and r["result"]["instructions"],
   "initialize : nom du serveur et conseils")
ok(pastille.property("etat") == "vert" and "essai" in pastille.text(), f"pastille verte : {pastille.text()}")
demander("notifications/initialized", notification=True)
r = demander("tools/list")
noms = [o["name"] for o in r["result"]["tools"]] if r else []
ok(len(noms) >= 25 and "read_state" in noms and "ai_erase" in noms, f"tools/list : {len(noms)} outils")
ok(all(("annotations" in o) != (o["name"] in {x.nom for x in f.assistant.outils if x.modifie})
       for o in r["result"]["tools"]), "outils de lecture marqués « lecture seule »")

c, err, _ = outil("read_state")
etat = json.loads(c[0]["text"]) if c else {}
H, W = original.shape[:2]
ok(not err and etat["image"]["width"] == W and etat["layers"], f"read_state : {W} x {H}, {len(etat.get('layers', []))} calque(s)")
c, err, _ = outil("view_image", max_size=512)
ok(not err and any(x["type"] == "image" for x in c), "view_image : image PNG rendue")
c, err, _ = outil("list_adjustments")
liste = json.loads(c[0]["text"]) if c else {}
ok(not err and "base" in liste.get("adjustments", {}) and "flou" in liste.get("filters", {}), "list_adjustments")

# réglage : le premier paramètre numérique de « base » poussé
defauts = liste["adjustments"]["base"]["defaults"]
cle = next(k for k, v in defauts.items() if isinstance(v, (int, float)) and not isinstance(v, bool))
c, err, _ = outil("adjust", type="base", params={cle: defauts[cle] + 30})
apres = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
ok(not err and np.any(apres != original), f"adjust base ({cle}) : image changée")
c, err, _ = outil("adjust", type="base", params={"inconnu": 1})
ok(err and "Unknown parameter" in c[0]["text"], "paramètre inconnu refusé")
c, err, _ = outil("apply_filter", type="flou")
ok(not err, "apply_filter flou")
c, err, _ = outil("select", kind="rectangle", x=10, y=10, width=200, height=120)
r_sel = f.doc.rect_selection()
ok(not err and r_sel is not None and (r_sel.width(), r_sel.height()) == (200, 120), "select rectangle")
c, err, _ = outil("select", kind="ellipse", x=300, y=10, width=100, height=100, mode="add")
ok(not err and f.doc.rect_selection().width() > 300, "select ellipse ajoutée")
c, err, _ = outil("crop")
ok(not err and f.doc.taille()[1] == 120, f"crop à la sélection : {f.doc.taille()}")
c, err, _ = outil("undo")
ok(not err and f.doc.taille() == (W, H), "undo : taille d'avant")
c, err, _ = outil("resize", percent=50)
ok(not err and f.doc.taille() == (round(W / 2), round(H / 2)), f"resize 50 % : {f.doc.taille()}")
c, err, _ = outil("rotate", angle=90)
ok(not err and f.doc.taille() == (round(H / 2), round(W / 2)), "rotate 90")
c, err, _ = outil("flip", direction="horizontal")
ok(not err, "flip horizontal")
c, err, _ = outil("layer", action="new", name="Essai")
ok(not err and f.doc.calque_actif.nom == "Essai", "layer new")
c, err, _ = outil("set_layer", index=f.doc.actif, opacity=50, blend_mode="normal")
ok(not err and abs(f.doc.calque_actif.opacite - 0.5) < 1e-6, "set_layer opacité 50")
c, err, _ = outil("add_text", text="Bonjour", size=40, color="#ff0000")
ok(not err and f.doc.calque_actif.texte is not None and f.doc.calque_actif.texte.texte == "Bonjour", "add_text")
c, err, _ = outil("choose_layer", index=0)
ok(not err and f.doc.actif == 0, "choose_layer 0")
c, err, _ = outil("export_image", file=str(sortie / "export.jpg"), quality=80)
ok(not err and (sortie / "export.jpg").stat().st_size > 1000, "export_image JPEG")
c, err, _ = outil("ai_erase")
ok(err and "not ready" in c[0]["text"], "outil IA sans moteur : message clair")
c, err, r = outil("nexiste_pas")
ok(r is not None and "error" in r, "outil inconnu : erreur JSON-RPC")
app.processEvents()
ok(f.assistant.dock.isVisible() and f.assistant.liste.count() >= 10, f"panneau : {f.assistant.liste.count()} changements")
f.assistant.tout_refuser()
app.processEvents()
remis = tableau(f.doc.image.convertToFormat(FORMAT_IMAGE))
ok(remis.shape == original.shape and not np.any(remis != original), "Tout refuser : image d'origine")
ok(f.historique.canRedo(), "Tout refuser : Ctrl+Y retrouve les changements")
ok(f.assistant.liste.count() == 0 and not f.assistant.b_refuser.isEnabled(), "panneau vidé")

# ---- outils du 21/12/2026 : calques, texte, zone de travail, formes, importer / copier, IA
from PySide6.QtGui import QColor, QImage  # noqa: E402
W0, H0 = f.doc.taille()
pochette = QImage(500, 500, QImage.Format_ARGB32)
pochette.fill(QColor("#c03030"))
pochette.save(str(sortie / "pochette.png"))
c, err, _ = outil("import_layer", file=str(sortie / "pochette.png"))
r = f.doc.bornes([f.doc.actif])
ok(not err and (r.width(), r.height()) == (500, 500) and f.doc.calque_actif.nom == "pochette",
   f"import_layer : {c[0]['text'] if c else ''}")
k = f.doc.actif
c, err, _ = outil("transform_layer", height=H0, align="center")
r = f.doc.bornes([k])
ok(not err and abs(r.height() - H0) <= 1 and abs(r.width() - H0) <= 1 and abs(r.x() + r.width() / 2 - W0 / 2) <= 1,
   f"transform_layer hauteur de l'image, centré : {c[0]['text'] if c else ''}")
c, err, _ = outil("transform_layer", index=k, scale=40)
c, err, _ = outil("transform_layer", index=k, fit="contain")
r = f.doc.bornes([k])
ok(not err and r.width() <= W0 + 1 and r.height() <= H0 + 1 and max(r.width() - W0, r.height() - H0) >= -1,
   f"transform_layer fit contain : {r.width()} x {r.height()}")
c, err, _ = outil("transform_layer", index=k, scale=50, angle=30, flip="horizontal", x=100, y=120)
r = f.doc.bornes([k])
ok(not err and abs(r.x() + r.width() / 2 - 100) <= 2 and abs(r.y() + r.height() / 2 - 120) <= 2,
   "transform_layer échelle, angle, miroir, place")
c, err, _ = outil("transform_layer", index=k)
ok(err and "Nothing to change" in c[0]["text"], "transform_layer sans paramètre : refusé")
c, err, _ = outil("add_text", text="Titre", size=50, letter_spacing=10, line_spacing=1.5, align="center",
                  font="Segoe UI")
t_ = f.doc.calque_actif.texte
ok(not err and t_ is not None and abs(t_.lettres - 20) < 1e-6 and t_.interligne == 1.5 and t_.alignement == "centre",
   "add_text espacement, interligne, alignement")
kt = f.doc.actif
c, err, _ = outil("edit_text", index=kt, text="Nouveau", color="#00ff00", size=100)
t_ = f.doc.calques[kt].texte
ok(not err and t_.texte == "Nouveau" and t_.taille == 100 and t_.lettres == 20 and t_.couleur.lower() == "#ff00ff00",
   "edit_text : seuls les paramètres donnés changent")
c, err, _ = outil("edit_text", index=0)
ok(err, "edit_text sur un calque qui n'est pas du texte : refusé")
c, err, _ = outil("add_text", text="x", font="Police qui n'existe pas")
ok(err and "list_fonts" in c[0]["text"], "police inconnue : refusée")
c, err, _ = outil("transform_layer", index=kt, scale=200)
ok(not err and f.doc.calques[kt].texte is not None and f.doc.calques[kt].texte.taille == 200,
   "transform_layer d'un texte : reste un texte")
c, err, _ = outil("list_fonts", filter="segoe")
fl = json.loads(c[0]["text"].split(" (first")[0]) if c else {}
ok(not err and fl.get("count", 0) > 0 and all("segoe" in x.lower() for x in fl["fonts"]), f"list_fonts : {fl.get('count')}")
n = len(f.doc.calques)
nom_haut = f.doc.calques[kt].nom
c, err, _ = outil("layer", action="move_to", index=kt, position=0)
ok(not err and f.doc.calques[0].nom == nom_haut and len(f.doc.calques) == n, "layer move_to 0")
c, err, _ = outil("layer", action="move_up", index=0)
ok(not err and f.doc.calques[1].nom == nom_haut, "layer move_up")
c, err, _ = outil("layer", action="move_down", index=1)
ok(not err and f.doc.calques[0].nom == nom_haut, "layer move_down")
c, err, _ = outil("layer", action="rename", index=0, name="Renommé")
ok(not err and f.doc.calques[0].nom == "Renommé", "layer rename")
c, err, _ = outil("layer", action="delete", index=0)
ok(not err and len(f.doc.calques) == n - 1 and all(x.nom != "Renommé" for x in f.doc.calques), "layer delete")
c, err, _ = outil("draw_shape", type="rectangle", x=10, y=20, width=200, height=100, color="#0000ff", fill=True,
                  opacity=50)
r = f.doc.bornes([f.doc.actif])
ok(not err and f.doc.calque_actif.forme is not None and abs(f.doc.calque_actif.opacite - 0.5) < 1e-6
   and abs(r.width() - 200) <= 2, f"draw_shape rectangle : {r.width()} x {r.height()}")
c, err, _ = outil("draw_shape", type="line", x=0, y=0, x2=300, y2=300, thickness=8)
ok(not err and f.doc.calque_actif.forme is not None, "draw_shape ligne")
c, err, _ = outil("draw_shape", type="ellipse", x=5, y=5)
ok(err, "draw_shape ellipse sans taille : refusé")
c, err, _ = outil("view_image", x=0, y=0, width=300, height=200)
ok(not err and any(x["type"] == "image" for x in c) and "100 %" in c[0]["text"], "view_image région à 100 %")
c, err, _ = outil("view_image", layer=k)
ok(not err and "alone" in c[0]["text"], "view_image un seul calque")
c, err, _ = outil("canvas_size", width=W0 + 100, height=H0, anchor="left", color="#ffffff")
ok(not err and f.doc.taille() == (W0 + 100, H0), f"canvas_size : {f.doc.taille()}")
c, err, _ = outil("canvas_size", width=W0, height=H0 + 60, anchor="bottom")
ok(not err and f.doc.taille() == (W0, H0 + 60), "canvas_size ancre en bas, transparent")
c, err, _ = outil("ai_outpaint", left=100)
ok(err and "not ready" in c[0]["text"], "ai_outpaint sans moteur : message clair")
c, err, _ = outil("ai_fill", prompt="un ciel")
ok(err and ("not ready" in c[0]["text"] or "Select" in c[0]["text"]), "ai_fill sans moteur : message clair")
c, err, _ = outil("ai_upscale", index=k, fit_to_canvas="contain")
ok(err and "not ready" in c[0]["text"], "ai_upscale d'un calque sans moteur : message clair")
# moteur « prêt » simulé : les réglages arrivent bien jusqu'à Agrandir et à l'Upscale du calque
vu = {}
etat_moteur = getattr(f.moteur, "etat", "")
f.moteur.etat = "prêt"
lancer_agrandir, upscale_calque = f._lancer_agrandir, f._upscale_calque
f._lancer_agrandir = lambda: vu.update(agrandir=f.barre_agrandir.valeurs_px()[0], cadre=list(f.canevas.cadre),
                                       texte=f.barre_agrandir.texte.text()) or f._fin_agrandir()
f._upscale_calque = lambda i, bornes, v, nouveau=None: vu.update(upscale=(i, v["facteur"], v["cible"], nouveau))
c, err, _ = outil("ai_outpaint", left=100, right=50, top=0, prompt="mer", repair_edges=False, keep_edge_tone=True)
assert f.barre_agrandir.teinte.isChecked(), "keep_edge_tone : case « Garder la teinte du bord » cochée"
def attendu(h, b, g, d):
    """Marges vues par Agrandir : depuis le calque choisi quand du vide l'entoure (le cadre part du calque)."""
    v = f.doc.contenu()
    W0, H0 = f.doc.taille()
    return (h, b, g, d) if v is None else (v[1] + h, H0 - v[3] + b, v[0] + g, W0 - v[2] + d)


ok(vu.get("agrandir") == attendu(0, 0, 100, 50) and vu.get("cadre") == list(attendu(0, 0, 100, 50)) and vu.get("texte") == "mer"
   and "cancelled" in c[0]["text"], f"ai_outpaint : marges transmises {vu.get('agrandir')}")
c, err, _ = outil("ai_outpaint", width=f.doc.taille()[0] + 200, repair_edges=False)
ok(vu.get("agrandir") == attendu(0, 0, 100, 100), f"ai_outpaint largeur finale : {vu.get('agrandir')}")
c, err, _ = outil("ai_outpaint", width=f.doc.taille()[0] + 200, height=f.doc.taille()[1] + 40, anchor="top_left",
                  index=0, repair_edges=False)
ok(vu.get("agrandir") == attendu(0, 40, 0, 200) and f.doc.actif == 0, f"ai_outpaint ancre en haut à gauche : {vu.get('agrandir')}")
c, err, _ = outil("ai_outpaint", width=10)
ok(err and "larger" in c[0]["text"], "ai_outpaint plus petit : refusé")
c, err, _ = outil("ai_edit", instruction="")
ok(err, "ai_edit sans consigne : refusé")
c, err, _ = outil("ai_upscale", index=k, factor=4)
ok(vu.get("upscale") == (k, 4, "agrandi", False) and "no proposal" in c[0]["text"], f"ai_upscale d'un calque : {vu.get('upscale')}")
f._lancer_agrandir, f._upscale_calque = lancer_agrandir, upscale_calque
f.moteur.etat = etat_moteur
app.processEvents()
nb_changements = f.assistant.liste.count()
ok(nb_changements >= 15, f"panneau : {nb_changements} changements")
premier = f.doc
c, err, _ = outil("new_image", width=400, height=300)
autre = f.doc
c, err, _ = outil("copy_layer_to", index=0, image=premier.nom_affiche())
ok(not err and f.doc is premier and len(premier.calques) > 0, f"copy_layer_to : {c[0]['text'] if c else ''}")
c, err, _ = outil("copy_layer_to", index=k, image=autre.nom_affiche())
ok(not err and f.doc is autre and len(autre.calques) == 2, "copy_layer_to vers une image d'une autre taille")
f.assistant.tout_refuser()
app.processEvents()
ok(len(autre.calques) == 1, "Tout refuser après copy_layer_to : seulement la copie enlevée")
f.assistant._finir()

# ---- sécurité : sans le jeton, ou depuis une page web
port = f.assistant.serveur.port
resultats = {}


def http(nom, entetes):
    q = urllib.request.Request(f"http://127.0.0.1:{port}/mcp", data=b'{"jsonrpc":"2.0","id":1,"method":"ping"}',
                               headers=entetes, method="POST")
    try:
        resultats[nom] = urllib.request.urlopen(q, timeout=5).status
    except urllib.error.HTTPError as e:
        resultats[nom] = e.code
    except OSError as e:
        resultats[nom] = str(e)


for nom, ent in (("sans jeton", {}), ("faux jeton", {"Authorization": "Bearer 1234"}),
                 ("page web", {"Authorization": "Bearer " + f.assistant.serveur.jeton, "Origin": "https://exemple.com"}),
                 ("bon jeton", {"Authorization": "Bearer " + f.assistant.serveur.jeton})):
    t = threading.Thread(target=http, args=(nom, ent))
    t.start()
    while t.is_alive():
        app.processEvents()
        time.sleep(0.01)
ok(resultats == {"sans jeton": 401, "faux jeton": 401, "page web": 403, "bon jeton": 200}, f"sécurité : {resultats}")

ok(pastille.property("etat") == "vert", "demande refusée : l'assistant connecté reste vert")

# ---- branchement en un clic : faux claude.cmd (note ses arguments) et faux dossier de Claude Desktop
faux = sortie / "faux claude é"
faux.mkdir(exist_ok=True)
note = faux / "note.txt"
note.unlink(missing_ok=True)
(faux / "claude.cmd").write_text('@echo off\r\necho %*>>"%~dp0note.txt"\r\nexit /b 0\r\n', encoding="ascii")
bureau = faux / "Desktop"
bureau.mkdir(exist_ok=True)
for x in bureau.iterdir():
    x.unlink()
conf = bureau / "claude_desktop_config.json"
conf.write_text('{"theme": "sombre", "mcpServers": {"autre": {"command": "x"}}}', encoding="utf-8")
os.environ["PIXANE_ESSAI_CLAUDE"] = str(faux / "claude.cmd")
os.environ["PIXANE_ESSAI_CLAUDE_DESKTOP"] = str(bureau)
# Codex, Gemini CLI, LM Studio : faux dossier de l'utilisateur
import shutil  # noqa: E402
import tomllib  # noqa: E402
maison = faux / "maison"
shutil.rmtree(maison, ignore_errors=True)
maison.mkdir()
os.environ["PIXANE_ESSAI_MAISON"] = str(maison)
autres = ((".codex", "config.toml", assistant.brancher_codex), (".gemini", "settings.json", assistant.brancher_gemini),
          (".lmstudio", "mcp.json", assistant.brancher_lm_studio))
ok(not any(faire()[0] for _, _, faire in autres) and not list(maison.iterdir()), "assistants absents : rien écrit")
for d_, f_, faire in autres:
    (maison / d_).mkdir()
    ok(faire()[0] and "pixane-photo" in (maison / d_ / f_).read_text(encoding="utf-8"), f"{d_} : fichier créé")
toml = maison / ".codex" / "config.toml"
toml.write_bytes('# é\r\nmodel = "x"\r\n[mcp_servers.pixane-photo]\r\ncommand = "ancien"\r\nargs = [\r\n"a",\r\n]\r\n\r\n'
                 '# suite\r\n[mcp_servers.autre]\r\ncommand = "y"\r\n'.encode())
bon, message = assistant.brancher_codex()
d = tomllib.loads(toml.read_text(encoding="utf-8"))
ok(bon and d["model"] == "x" and d["mcp_servers"]["autre"] == {"command": "y"} and "# suite" in toml.read_text("utf-8")
   and d["mcp_servers"]["pixane-photo"]["args"][0].endswith("relais_mcp.py"), "Codex : ancien remplacé, le reste gardé")
for t in ('mcp_servers = { a = { command = "x" } }\n', '[mcp_servers]\npixane-photo = { command = "z" }\n', "abîmé ["):
    toml.write_text(t, encoding="utf-8")
    ok(not assistant.brancher_codex()[0] and toml.read_text(encoding="utf-8") == t, "Codex écrit autrement : rien changé")
toml.unlink()
js = maison / ".gemini" / "settings.json"
js.write_text('// remarque\n{"a": 1}', encoding="utf-8")
ok(not assistant.brancher_gemini()[0] and js.read_text(encoding="utf-8").startswith("// r"), "Gemini avec remarques : rien changé")
js.write_text('{"a": 1, "mcpServers": {"b": {"url": "u"}}}', encoding="utf-8")
ok(assistant.brancher_gemini()[0] and json.loads(js.read_text("utf-8"))["mcpServers"]["b"] == {"url": "u"}, "Gemini : reste gardé")
js.unlink()
ok([assistant.nom_client(c) for c in ("codex-mcp-client", "gemini-cli-mcp-client", "claude-ai", "zed")]
   == ["Codex", "Gemini CLI", "Claude Desktop", "zed"], "noms des assistants")
bon, message = assistant.brancher_claude_code()
lignes_note = note.read_text(errors="replace").splitlines()
ok(bon and len(lignes_note) == 2 and "remove" in lignes_note[0] and '"add" "-s" "user" "pixane-photo" "--"' in lignes_note[1]
   and "relais_mcp.py" in lignes_note[1], f"brancher à Claude Code : {lignes_note}")
bon, message = assistant.brancher_claude_desktop()
d = json.loads(conf.read_text(encoding="utf-8"))
ok(bon and d["theme"] == "sombre" and d["mcpServers"]["autre"] == {"command": "x"}
   and d["mcpServers"]["pixane-photo"]["args"][0].endswith("relais_mcp.py")
   and (bureau / "claude_desktop_config.json.avant-pixane").is_file(), "brancher à Claude Desktop : le reste gardé")
conf.write_text("pas du json", encoding="utf-8")
bon, message = assistant.brancher_claude_desktop()
ok(not bon and conf.read_text() == "pas du json", "configuration illisible : rien changé")
conf.write_text("{}", encoding="utf-8")
note.unlink()
r = subprocess.run([sys.executable, "-m", "pixane", "/brancher-assistants"], timeout=60,
                   cwd=Path(__file__).resolve().parents[1])
ok(r.returncode == 0 and "relais_mcp.py" in note.read_text(errors="replace") and "pixane-photo" in conf.read_text()
   and toml.is_file() and js.is_file(), "/brancher-assistants (installateur) : tous branchés, sans fenêtre")
note.unlink()
bon, message, pid = assistant.ouvrir_claude_code(sortie)
fin = time.time() + 15
while time.time() < fin and not note.exists():
    time.sleep(0.1)
time.sleep(0.3)
config = fichier.with_name("claude-code-photo.json")
ok(bon and note.exists() and "--mcp-config" in note.read_text(errors="replace")
   and "pixane-photo" in json.loads(config.read_text(encoding="utf-8"))["mcpServers"], "ouvrir Claude Code : branché")
subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)      # la console de l'essai
# dossier fixe, quelle que soit l'image ouverte (22/12/2026)
recus = []
vrai_ouvrir, assistant.ouvrir_claude_code = assistant.ouvrir_claude_code, lambda d: (recus.append(d), (True, "", 0))[1]
for choisi in ("", str(sortie / "claude ici")):
    f.reglages.setValue(assistant.CLE_DOSSIER, choisi)
    for images in ("C:/images/a", "D:/images/b"):
        f.reglages.setValue("dossier", images)
        f.assistant.ouvrir_claude_code()
assistant.ouvrir_claude_code = vrai_ouvrir
ok(recus == [assistant.dossier_depart()] * 2 + [sortie / "claude ici"] * 2, f"Claude Code : dossier fixe {recus}")
from pixane.preferences import DialoguePreferences  # noqa: E402
dp = DialoguePreferences(f)
ok(dp.valeurs()["dossier_claude"] == str(sortie / "claude ici"), "Préférences : dossier de Claude Code")
f.reglages.setValue(assistant.CLE_DOSSIER, "")
note.unlink(missing_ok=True)
bon, message, pid = assistant.ouvrir_claude_code(sortie / "dossier neuf")
ok(bon and (sortie / "dossier neuf").is_dir(), "dossier de Claude Code créé au besoin")
subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
(sortie / "un fichier").write_text("x")
ok(not assistant.ouvrir_claude_code(sortie / "un fichier")[0], "dossier inaccessible : message, rien lancé")

# ---- propositions choisies par l'assistant (21/12/2026) : faux moteur qui rend des images unies
from PySide6.QtGui import QColor as _QColor
couleurs_essai = [_QColor(200, 30, 30), _QColor(30, 30, 200), _QColor(30, 160, 30), _QColor(220, 200, 20),
                  _QColor(120, 40, 160), _QColor(20, 180, 180)]
compte = {"n": 0}
envoyer_image, executer_moteur, ia_nettete = f.moteur.envoyer_image, f.moteur.executer, f.ia_nettete


def faux_executer(prompt, sorties, annuler, progres, morceaux=1):
    for _i in range(2):
        img = QImage(f.doc.image.size(), QImage.Format_ARGB32)
        img.fill(couleurs_essai[compte["n"] % len(couleurs_essai)])
        compte["n"] += 1
        b = QBuffer()
        b.open(QIODevice.WriteOnly)
        img.save(b, "PNG")
        yield f"Essai {compte['n']}", bytes(b.data())


etat_moteur = getattr(f.moteur, "etat", "")
f.moteur.etat = "prêt"
f.moteur.envoyer_image = lambda donnees: "essai.png"
f.moteur.executer = faux_executer
f.ia_nettete = lambda: f._lancer("Essai", False, lambda nom: ({}, ["x"]))
c, err, _ = outil("new_image", width=320, height=200, color="#808080")
app.processEvents()
c, err, _ = outil("ai_sharpen")
images = [x for x in (c or []) if x.get("type") == "image"]
ok(not err and "2 proposal(s) ready" in c[0]["text"] and images and f.choix_ouvert is not None
   and f.choix_ouvert.isVisible(), f"propositions montrées à l'assistant : {c[0]['text'][:80] if c else c}")
c, err, _ = outil("ai_erase")
ok(err and "already open" in c[0]["text"], "autre outil IA pendant la fenêtre ouverte : refusé")
c, err, _ = outil("view_proposal", n=2, x=0, y=0, width=50, height=40)
ok(not err and any(x.get("type") == "image" for x in c), "view_proposal : une région à 100 %")
c, err, _ = outil("more_proposals")
ok(not err and "numbers 3 to 4" in c[0]["text"], f"more_proposals : {c[0]['text'][:60] if c else c}")
avant_pick = f.historique.index()
c, err, _ = outil("pick_proposal", n=3)
app.processEvents()
px = f.doc.image.pixelColor(5, 5)
ok(not err and f.historique.index() != avant_pick and f.choix_ouvert is None
   and (px.red(), px.green(), px.blue()) == (30, 160, 30), f"pick_proposal 3 appliquée : {px.name()}")
avant_auto = f.historique.index()
c, err, _ = outil("ai_sharpen", choose=2)
app.processEvents()
px = f.doc.image.pixelColor(5, 5)
ok(not err and f.historique.index() != avant_auto and (px.red(), px.green(), px.blue()) == (20, 180, 180),
   f"choose=2 : appliquée tout de suite ({px.name()})")
avant_annule = f.historique.index()
c, err, _ = outil("ai_sharpen")
c, err, _ = outil("cancel_proposals")
app.processEvents()
ok(not err and f.historique.index() == avant_annule and (f.choix_ouvert is None or not f.choix_ouvert.isVisible()),
   "cancel_proposals : rien de changé, fenêtre fermée")
c, err, _ = outil("pick_proposal", n=1)
ok(err and "No proposals window" in c[0]["text"], "pick_proposal sans fenêtre : message clair")
# Upscale d'un calque : par les propositions aussi (la fenêtre bloquait l'assistant, 21/12/2026)
lancer_upscale = f._upscale_calque
f._upscale_calque = lambda i, bornes, v, nouveau=None: f._lancer("Upscale", False, lambda nom: ({}, ["x"]))
c, err, _ = outil("ai_upscale", index=f.doc.actif, factor=2, fit_to_canvas="contain")
ok(not err and "proposal(s) ready" in c[0]["text"], f"ai_upscale d'un calque : propositions ({c[0]['text'][:60] if c else c})")
c, err, _ = outil("pick_proposal", n=1)
ok(not err and "Upscale x2 of layer" in c[0]["text"] and ("fitted" in c[0]["text"] or "already fits" in c[0]["text"]),
   f"ai_upscale : après le choix, remis à la taille de l'image ({c[0]['text'][:90] if c else c})")
f._upscale_calque = lancer_upscale
# une demande pendant qu'une autre attend une fenêtre : réponse « occupé » tout de suite (relais à plusieurs connexions)
from PySide6.QtCore import QTimer as _QTimer


def envoyer(methode, params):
    compteur[0] += 1
    d = {"jsonrpc": "2.0", "id": compteur[0], "method": methode, "params": params}
    relais.stdin.write(json.dumps(d).encode() + b"\n")
    relais.stdin.flush()
    return compteur[0]


occupe = {}
limite_occupe = time.time() + 30


def verifier_occupe():
    for l in list(lignes):
        r = json.loads(l)
        if r.get("id") == occupe.get("id"):
            occupe["r"] = r
            occupe["t"] = time.time()
            lignes.remove(l)
        elif r.get("id") == occupe.get("id_lire"):
            occupe["lu"] = r
            occupe["t_lu"] = time.time()
            lignes.remove(l)
    if ("r" not in occupe or "lu" not in occupe) and time.time() < limite_occupe:
        _QTimer.singleShot(200, verifier_occupe)
        return
    w = QApplication.activeModalWidget()
    if w is not None:
        w.reject()


def envoyer_occupe():
    occupe["id"] = envoyer("tools/call", {"name": "flip", "arguments": {"direction": "vertical"}})
    occupe["id_lire"] = envoyer("tools/call", {"name": "read_state", "arguments": {}})
    occupe["envoi"] = time.time()
    _QTimer.singleShot(200, verifier_occupe)


_QTimer.singleShot(1500, envoyer_occupe)
c, err, _ = outil("ai_sharpen", choose="user")
texte_occ = ((occupe.get("r") or {}).get("result") or {}).get("content", [{}])[0].get("text", "")
ok("busy with ai_sharpen" in texte_occ and occupe["t"] - occupe["envoi"] < 5,
   f"demande pendant une fenêtre ouverte : « occupé » tout de suite ({texte_occ[:70]})")
ok(c and "cancelled" in c[0]["text"], "choose=user : l'utilisateur ferme la fenêtre, rien de changé")
texte_lu = ((occupe.get("lu") or {}).get("result") or {}).get("content", [{}])[0].get("text", "")
ok('"layers"' in texte_lu and occupe.get("t_lu", 1e9) - occupe["envoi"] < 5,
   f"read_state pendant un calcul : répond vraiment ({texte_lu[:50]})")
# ---- 21/12/2026 : Agrandir autour d'un calque, graisses, hauteur des capitales, noir et blanc gardé
c, err, _ = outil("import_layer", file=sys.argv[1], fit="contain")
k_img = f.doc.actif
vu_vide = {}
lancer_agrandir2 = f._lancer_agrandir
f._lancer_agrandir = lambda: vu_vide.update(pret=f.barre_agrandir.b_lancer.isEnabled()) or f._fin_agrandir()
c, err, _ = outil("ai_outpaint", index=k_img, fill_canvas=True, repair_edges=False)
ok(not err and vu_vide.get("pret") and f.doc.taille() == (320, 200), f"ai_outpaint fill_canvas : vide autour du calque ({c[0]['text'][:60] if c else c})")
c, err, _ = outil("ai_outpaint", index=0, fill_canvas=True)
ok(err and "already covers" in c[0]["text"], "ai_outpaint fill_canvas sur un calque plein : refusé")
f._lancer_agrandir = lancer_agrandir2
from PySide6.QtGui import QFontDatabase as _QFD, QFontInfo as _QFI
from pixane.texte import police as _police
c, err, _ = outil("list_fonts", family="Segoe UI")
ok(not err and '"weight"' in c[0]["text"], "list_fonts family : styles et graisses")
f.panneau_texte.defaut = replace(f.panneau_texte.defaut, gras=True)
c, err, _ = outil("add_text", text="Light", font="Segoe UI", weight="light", cap_height=50)
t_l = f.doc.calque_actif.texte
ok(not err and t_l.graisse == 300 and not t_l.gras and _QFI(_police(t_l)).weight() <= 350
   and 65 <= t_l.taille <= 80, f"add_text weight light, cap_height 50 : taille {t_l.taille}")
c, err, _ = outil("add_text", text="Normal")
ok(not err and not f.doc.calque_actif.texte.gras, "add_text : pas gras par défaut (même si le panneau l'est)")
c, err, _ = outil("edit_text", bold=True)
ok(not err and f.doc.calque_actif.texte.gras and f.doc.calque_actif.texte.graisse == 0, "edit_text bold : gras")
# style du panneau Texte (espacement -14 %, largeur 112 %) : pas repris par add_text (cursives collées, 21/12/2026)
f.panneau_texte.defaut = replace(f.panneau_texte.defaut, lettres=-14.0, echelle_h=112.0, ligne_base=1.0)
c, err, _ = outil("add_text", text="Machine Gun Kelly's", size=60)
t_n = f.doc.calque_actif.texte
ok(not err and t_n.lettres == 0 and t_n.echelle_h == 100 and t_n.ligne_base == 0 and t_n.alignement == "centre",
   "add_text : style neutre (pas celui du panneau Texte)")
c, err, _ = outil("edit_text", width_scale=80, letter_spacing=-3)
t_n = f.doc.calque_actif.texte
ok(not err and t_n.echelle_h == 80 and abs(t_n.lettres * t_n.taille / 100 + 3) < 1e-6, "edit_text width_scale")
c, err, _ = outil("read_state")
etat_t = [l for l in json.loads(c[0]["text"])["layers"] if l.get("text") == "Machine Gun Kelly's"]
ok(etat_t and etat_t[0].get("width_scale") == 80 and etat_t[0].get("letter_spacing") == -3
   and etat_t[0].get("font"), "read_state : police, largeur et espacement du texte")
from pixane.recettes import sans_negations
ok(sans_negations("dark night, teal water, no people, no text") == "dark night, teal water"
   and sans_negations("a beach with no people and calm sea") == "a beach, calm sea"
   and sans_negations("fond noir, sans personne") == "fond noir", "consigne : négations retirées pour Flux")
from pixane.raccord import Geometrie, bords_sombres, fond_prolonge
_r = np.random.default_rng(3)
_nuit = np.clip(np.full((300, 240, 3), 14.0) + _r.normal(0, 8, (300, 240, 3)), 0, 255).astype(np.uint8)
_nuit[230:, :] = (20, 110, 120)
_nuit[230:250:4, :] = (60, 160, 170)                 # vagues : le bord n'est pas uni
_geo = Geometrie(coupe=(0, 0, 0, 0), marges=(0, 0, 150, 150), taille=(540, 300), travail=(540, 300), bande=(20, 20))
_fp = fond_prolonge(_nuit, _geo, forcer=True)
ok(bords_sombres(_nuit, _geo.marges) and _fp is not None and _fp.shape == (300, 540, 3)
   and float(_fp[:200, :100].mean()) < 40, "Agrandir : Fond prolongé proposé sur un bord sombre")
# 22/12/2026 : fond lisse sans IA, raccord de ton, papier presque uni
from pixane import lisse as _lisse
_yy, _xx = np.mgrid[0:400, 0:400].astype(np.float32)
_deg = np.dstack([240 - 30 * _yy / 400, 90 - 60 * _yy / 400 + 20 * _xx / 400, 140 - 80 * _yy / 400])
_img = np.clip(_deg + 0.5, 0, 255).astype(np.uint8)
_avec_logo = _img.copy()
_avec_logo[300:340, 120:280] = 255
_z = np.zeros((400, 400), bool)
_z[290:350, 110:290] = True
_rl = _lisse.remplir(_avec_logo, _z)
ok(_rl is not None and float(np.abs(_rl.astype(np.float32) - _img)[_z].mean()) < 1.5,
   "Lisse (sans IA) : dégradé refait sous un logo")
_gr = np.clip(np.full((400, 400, 3), 30.0) + _r.normal(0, 5, (400, 400, 1)), 0, 255).astype(np.uint8)
_prop = _gr.copy()
_prop[_z] = np.clip(_gr[_z].astype(int) - 10, 0, 255)
_rc = _lisse.raccorder(_prop, _gr, _z)
ok(abs(float(_rc[_z].astype(np.float32).mean() - _gr[_z].astype(np.float32).mean())) < 1.5,
   "raccord de ton : rectangle trop sombre ramené au ton d'à côté")
_tex = cv2.GaussianBlur(_r.normal(120, 60, (400, 400, 3)).astype(np.float32), (0, 0), 3) * 4 - 360
ok(not _lisse.possible(np.clip(_tex, 0, 255).astype(np.uint8), _z), "Lisse : pas proposé sur un fond texturé")
from pixane.raccord import bords_presque_unis
_pap = np.clip(np.full((300, 240, 3), (236, 226, 204), np.float32)
               + cv2.GaussianBlur(_r.normal(0, 30, (300, 240, 1)).astype(np.float32), (0, 0), 6)[..., None]
               + _r.normal(0, 3, (300, 240, 1)), 0, 255).astype(np.uint8)
_fp2 = fond_prolonge(_pap, _geo, forcer=True)
ok(bords_presque_unis(_pap, _geo.marges) and _fp2 is not None
   and abs(float(_fp2[:, :140].mean()) - float(_pap.mean())) < 4, "Agrandir : Fond prolongé sur un papier clair")
from pixane.document import garder_gris, noir_blanc
gris_a = np.full((40, 40, 4), 30, np.uint8)
gris_o = gris_a.copy()
gris_o[5:15, 5:15, :3] = (10, 34, 40)
gris_r = garder_gris(gris_a, gris_o)
ok(noir_blanc(gris_a) and int(np.ptp(gris_r[10, 10, :3])) == 0 and (gris_r[0, 0] == gris_a[0, 0]).all(),
   "photo noir et blanc : le résultat de l'IA reste gris")
f.moteur.envoyer_image, f.moteur.executer, f.ia_nettete = envoyer_image, executer_moteur, ia_nettete
f.moteur.etat = etat_moteur

# ---- 21/12/2026 (soir) : enregistrer en projet, fermer, vider la sélection, noms anglais des filtres, graisse absente
projet = sortie / "projet_essai.piximg"
projet.unlink(missing_ok=True)
c, err, _ = outil("add_text", text="Projet", size=30)
c, err, _ = outil("save_project", file=str(sortie / "projet_essai"))
ok(not err and projet.is_file() and not f.doc.modifie, f"save_project : .piximg ajouté, modified false ({c[0]['text'][:60]})")
c, err, _ = outil("save_project")
ok(not err, "save_project sans file : même endroit (Ctrl+S)")
(sortie / "autre.piximg").write_bytes(b"x")
c, err, _ = outil("save_project", file=str(sortie / "autre.piximg"))
ok(err and "already exists" in c[0]["text"], "save_project : fichier existant pas écrasé sans overwrite")
c, err, _ = outil("save_project", file=str(sortie / "x.jpg"))
ok(err and "export_image" in c[0]["text"], "save_project en .jpg : renvoie vers export_image")
c, err, _ = outil("read_state")
etat_p = json.loads(c[0]["text"])
ok(any(d["project"] and d["file"] == str(projet) for d in etat_p["open_images_files"]), "read_state : fichier du projet")
c, err, _ = outil("choose_layer", index=0)
c, err, _ = outil("layer", action="duplicate")
c, err, _ = outil("select", kind="rectangle", x=10, y=10, width=40, height=30)
calque_v = f.doc.actif
c, err, _ = outil("layer", action="clear")
ok(not err and "transparent" in c[0]["text"], f"layer clear ({c[0]['text'][:60]})")
c, err, _ = outil("select", kind="none")
c, err, _ = outil("layer", action="clear")
ok(err and "select" in c[0]["text"], "layer clear sans sélection : refusé")
c, err, _ = outil("choose_layer", index=0)
c, err, _ = outil("apply_filter", type="grain", params={"amount": 10, "size": 1})
ok(not err, f"apply_filter grain avec amount / size ({c[0]['text'][:60] if c else ''})")
c, err, _ = outil("list_adjustments")
ok("grain" in json.dumps([o for o in f.assistant.outils if o.nom == "apply_filter"][0].description), "apply_filter : paramètres décrits")
ok("quantite 1-100" in [o for o in f.assistant.outils if o.nom == "apply_filter"][0].description, "description : quantite 1-100")
if "Montserrat" in _QFD.families() and not any(_QFD.weight("Montserrat", s) >= 650 for s in _QFD.styles("Montserrat")):
    c, err, _ = outil("add_text", text="Gras", font="Montserrat", weight="bold")
    ok(not err and "Warning" in c[0]["text"] and "Medium" in c[0]["text"], "Montserrat sans fichier gras : prévenu")
n_avant = len(f.documents)
c, err, _ = outil("new_image", width=64, height=64)
c, err, _ = outil("add_text", text="x", size=10)
c, err, _ = outil("close_image")
ok(err and "unsaved" in c[0]["text"] and len(f.documents) == n_avant + 1, "close_image : refusé si pas enregistré")
c, err, _ = outil("close_image", discard=True)
ok(not err and len(f.documents) == n_avant, f"close_image discard ({c[0]['text'][:60]})")

# ---- titres vectoriels : texte stylé, styles de calque, rectangle arrondi, SVG
import tempfile  # noqa: E402
from pixane import calque_forme as _cf  # noqa: E402
c, err, _ = outil("new_image", width=800, height=400)
c, err, _ = outil("add_text", text="CANDY", size=120, color="#FFD43B", outline_color="#E8590C", outline_width=8,
                  shadow_distance=10, shadow_blur=6, shadow_opacity=50, background_color="#1A1A40",
                  background_padding=20, background_radius=30)
t = f.doc.calque_actif.texte
ok(not err and t.contour and abs(t.pct(t.contour_epaisseur) - 8) < 0.01 and t.ombre and t.fond
   and abs(t.pct(t.fond_arrondi) - 30) < 0.01 and abs(QColor(t.ombre_couleur).alphaF() - 0.5) < 0.01,
   f"add_text : contour, ombre, fond arrondi ({c[0]['text'][:50]})")
c, err, _ = outil("edit_text", outline_color="none", shadow=False, background=False, curve=60)
t = f.doc.calque_actif.texte
ok(not err and not t.contour and not t.ombre and not t.fond and t.courbe == 60, "edit_text : effets enlevés, courbe")
c, err, _ = outil("edit_text", path=[[100, 350], [700, 50]])
t = f.doc.calque_actif.texte
ok(not err and len(t.trace) >= 2 and t.courbe == 0, f"edit_text : texte sur une diagonale ({len(t.trace)} points)")
i_texte = f.doc.actif
c, err, _ = outil("layer_style", effects=[{"type": "stroke", "color": "#E8590C", "size": 8},
                                          {"type": "extrusion", "color": "#E8590C", "end_color": "#9C3600", "depth": 16},
                                          {"type": "drop_shadow", "distance": 10, "size": 16, "opacity": 45, "angle": 135}])
st = f.doc.calques[i_texte].style
ok(not err and st is not None and [e.type for e in st.effets] == ["contour", "extrusion", "ombre"]
   and st.effets[1].r("profondeur") == 16 and st.effets[2].r("global") is False, f"layer_style : 3 effets ({c[0]['text'][:60]})")
c, err, _ = outil("layer_style", add=True, effects=[{"type": "gradient_overlay", "colors": ["#FFE066", "#FF922B"]}])
ok(not err and len(f.doc.calques[i_texte].style.effets) == 4, "layer_style add : dégradé ajouté")
c, err, _ = outil("layer_style", effects=[{"type": "stroke", "position": "everywhere"}])
ok(err and "position" in c[0]["text"], "layer_style : valeur inconnue refusée")
c, err, _ = outil("layer_style", preset="nothing")
ok(err and "Titre 3D" in c[0]["text"] or "3D" in c[0]["text"], "layer_style : liste des styles tout prêts")
c, err, _ = outil("layer_style", clear=True)
ok(not err and f.doc.calques[i_texte].style is None, "layer_style clear")
c, err, _ = outil("draw_shape", type="rounded_rectangle", x=100, y=100, width=400, height=80, radius=40,
                  fill_color="#FFFFFF", outline_color="#E8590C", thickness=6)
fo = f.doc.calque_actif.forme
ok(not err and fo.genre == "arrondi" and fo.remplissage and fo.contour and abs(fo.params["arrondi"] - 50) < 0.01,
   f"draw_shape : rectangle arrondi, remplissage et contour ({c[0]['text'][:40]})")
c, err, _ = outil("draw_shape", type="star", x=10, y=10, width=60, height=60, sides=6, fill_color="#FF0000")
ok(not err and f.doc.calque_actif.forme.params["cotes"] == 6, "draw_shape : étoile à 6 branches")
svg_essai = Path(tempfile.gettempdir()) / "pixane-essai-titre.svg"
svg_essai.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="50" viewBox="0 0 100 50">'
                     '<rect x="5" y="5" width="90" height="40" rx="12" fill="#ff8800"/>'
                     '<circle cx="50" cy="25" r="15" fill="#2244ff"/></svg>', encoding="utf-8")
c, err, _ = outil("import_layer", file=str(svg_essai), width=200, x=400, y=200)
cs = f.doc.calque_actif
ok(not err and cs.forme is not None and cs.forme.svg and "vector" in c[0]["text"], f"import_layer SVG : calque vectoriel ({c[0]['text'][:50]})")
px = QColor(cs.image.pixel(400, 200))
ok(px.blue() > 200 and px.red() < 80, f"SVG dessiné à sa place (centre bleu : {px.name()})")
c, err, _ = outil("transform_layer", scale=400)
cs = f.doc.calque_actif
ok(not err and _cf.valide(cs) is not None and cs.forme.svg, f"SVG agrandi 4 fois : reste vectoriel ({c[0]['text'][:50] if c else ''})")
from pixane.document import image_entiere as _ie
_img, _x, _y = _ie(cs)
bord = [QColor(cs.image.pixel(x, 200)).alpha() for x in range(0, 800)]
nets = sum(1 for a, b in zip(bord, bord[1:]) if 30 < a < 225 and 30 < b < 225)
ok(nets <= 4, f"SVG agrandi : bords nets (pixels flous en suite : {nets})")
c, err, _ = outil("read_state")
ok('"svg"' in c[0]["text"], "read_state : calque de genre svg")
c, err, _ = outil("layer_style", effects=[{"type": "drop_shadow"}])
ok(not err, "style de calque sur un calque SVG")
projet = Path(tempfile.gettempdir()) / "pixane-essai-svg.piximg"
projet.unlink(missing_ok=True)
c, err, _ = outil("save_project", file=str(projet))
from pixane.document import Document as _Doc
relu = [k for k in _Doc.ouvrir(projet).calques if k.forme is not None and k.forme.svg]
ok(not err and relu and relu[0].forme.svg == svg_essai.read_bytes(), "projet .piximg : le SVG est gardé")
projet.unlink(missing_ok=True)
svg_essai.unlink(missing_ok=True)
c, err, _ = outil("close_image", discard=True)

# ---- case décochée : serveur arrêté, le relais le dit
QSettings("Pixane", "Pixane-essais-assistant").setValue(assistant.CLE, False)
f.assistant.mettre_a_jour()
ok(not f.assistant.serveur.en_marche() and not fichier.exists(), "case décochée : serveur arrêté, fichier effacé")
ok(not pastille.isVisible(), "case décochée : pastille cachée")
c, err, r = outil("read_state")
ok(r is not None and "error" in r and "Pixane Photo" in r["error"]["message"], "relais : Pixane absent expliqué")
relais.stdin.close()
relais.wait(10)
f.doc.modifie = False
for d in f.documents:
    d.modifie = False
QSettings("Pixane", "Pixane-essais-assistant").clear()
print("ERREURS :", ", ".join(erreurs) if erreurs else "aucune", flush=True)
f.close()
sys.exit(1 if erreurs else 0)
