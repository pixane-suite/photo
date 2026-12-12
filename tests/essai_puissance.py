"""Gardien du moteur : puissance minimum / normal / maximum, appliquée en direct. Faux moteur (pas ComfyUI), verrou, port
et dossier à part : le vrai moteur n'est jamais touché. Usage : essai_puissance.py dossier_sortie"""
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pixane"))
import gardien_moteur as g

d = Path(sys.argv[1]).resolve() / f"gardien-{os.getpid()}"
(d / "clients").mkdir(parents=True)
PORT, NOM = 8977, f"Essai{os.getpid()}"
(d / "faux.py").write_text('''
import http.server, threading, sys
def bruler():
    while True: sum(i*i for i in range(20000))
import multiprocessing
if __name__ == "__main__":
    for _ in range(int(sys.argv[2])): multiprocessing.Process(target=bruler, daemon=True).start()
    threading.Thread(target=bruler, daemon=True).start()
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"{}")
        def log_message(self, *a): pass
    http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
''', encoding="utf-8")
coeurs = os.cpu_count() or 4
python = getattr(sys, "_base_executable", sys.executable)
(d / "commande.json").write_text(json.dumps({"python": python, "dossier": str(d), "port": PORT, "journal": str(d / "m.log"),
                                             "arguments": ["faux.py", str(PORT), str(int(coeurs * 0.75))]}))
(d / "clients" / str(os.getpid())).write_text(f"{os.getpid()} {g.heure_creation(os.getpid())} essai")
erreurs = 0


def verifier(ok, texte):
    global erreurs
    print(("ok  " if ok else "ÉCHEC ") + texte, flush=True)
    erreurs += not ok


def choisir(niveau):
    (d / "puissance").write_text(niveau)
    time.sleep(2.5)


def famille(pid):
    p = g.parents()
    l = [pid]
    for x in l:
        l += [a for a, b in p.items() if b == x and a not in l]
    return l


def charge(pids, duree=2.5):
    a, t = sum(g.temps_processeur(p) for p in pids), time.time()
    time.sleep(duree)
    return (sum(g.temps_processeur(p) for p in pids) - a) / (time.time() - t) / coeurs * 100


def priorite(pid):
    h = g.k32.OpenProcess(0x1000, False, pid)
    v = g.k32.GetPriorityClass(h)
    g.k32.CloseHandle(h)
    return v


verifier(g.niveau_puissance(d) == ("minimum" if coeurs <= 4 else "normal"), "sans choix : selon le processeur")
choix = subprocess.Popen([python, str(Path(g.__file__)), str(d), NOM], creationflags=subprocess.CREATE_NO_WINDOW)
try:
    g.k32.GetPriorityClass.argtypes = [g.wintypes.HANDLE]
    debut = time.time()
    while not g.repond(PORT) and time.time() - debut < 20:
        time.sleep(0.3)
    time.sleep(2.5)
    moteur = g.programme_du_port(PORT)
    tous = famille(moteur)
    choisir("maximum")
    plein, pm = charge(tous), priorite(moteur)
    choisir("normal")
    pn = priorite(moteur)
    choisir("minimum")
    tours = []
    peu = charge(tous)
    for _ in range(10):
        t = time.time()
        tours.append(g.repond(PORT) and time.time() - t)
    print(f"maximum {plein:.0f} %, minimum {peu:.0f} % du processeur")
    verifier(pm == 0x20 and pn == 0x4000, "priorité : normale en maximum, plus basse en normal")
    verifier(plein > 55 and peu < 45, "minimum : processeur limité, en direct")
    verifier(all(tours), f"minimum : le moteur répond toujours (au pire {max(tours):.2f} s)")
    choisir("maximum")
    verifier(charge(tous) > 0.8 * plein, "retour en maximum : pleine vitesse")
    choisir("minimum")
    for p in (d / "clients").glob("*"):
        p.unlink()
    choix.wait(25)
    verifier(not g.repond(PORT) and all(g.heure_creation(p) is None for p in tous), "fermeture : rien ne reste")
finally:
    if choix.poll() is None:
        choix.kill()
print("\nTOUT EST BON" if not erreurs else f"\n{erreurs} ÉCHEC(S)")
sys.exit(bool(erreurs))
