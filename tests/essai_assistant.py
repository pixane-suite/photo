"""Pilote par assistant IA (MCP) : serveur de Pixane Photo + vrai relais (relais_mcp.py lancé à part, comme par Claude).
Sans moteur IA. Réglages et fichier de connexion à part (PIXANE_REGLAGES, LOCALAPPDATA dans le dossier de sortie).
Usage : essai_assistant.py image dossier_sortie"""
import json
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
import numpy as np
from PySide6.QtCore import QSettings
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
