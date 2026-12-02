"""Essai : mises à jour signées (vérification par Windows ; clé jetable faite pour l'essai, pas celle de la Suite)."""
import os, sys, tempfile
from pathlib import Path
os.environ["PIXANE_REGLAGES"] = "Pixane-essais"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pixane import mises_a_jour as m
from pixane import signature_maj as s
erreurs = []
def ok(c, t):
    print(("ok  " if c else "ERREUR ") + t)
    if not c: erreurs.append(t)

CLE = b"""-----BEGIN PUBLIC KEY-----
MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEBNvfygIrNUlJsQ0oYjdeARImN5Eo
JaU1ZnSNFb4dJykgiPWAf8sCOFLEIulcUYN4HjbGNhtO6VMsAt6iwcQFGw==
-----END PUBLIC KEY-----
"""
MANIFESTE = b"""{
  "produit": "Pixane Photo",
  "version": "9.9.9",
  "fichiers": [
    {
      "nom": "Pixane-Photo-Setup-9.9.9-64bits.exe",
      "taille": 17,
      "sha256": "b03a514017d7fd319c138a5f4d6ea9250aa6e50ce4d8df2a631478e721f82c65"
    }
  ]
}
"""
SIG = b"HfiiRXVuQUj4JoJnvoRjLtGssvDxAQI3hSPsw2f+YYvjdJos2NpuJZi6E1tJm1adXSvdNAZPJPpXiKwvwTQz8Q==\n"
NOM = "Pixane-Photo-Setup-9.9.9-64bits.exe"

ok(s.verifier(MANIFESTE, SIG, CLE), "signature juste : acceptée")
ok(not s.verifier(MANIFESTE.replace(b"9.9.9", b"9.9.8", 1), SIG, CLE), "manifeste modifié : refusé")
ok(not s.verifier(MANIFESTE, SIG.replace(b"H", b"G", 1), CLE), "signature modifiée : refusée")
ok(not s.verifier(MANIFESTE, SIG, b"pas une cle"), "clé illisible : refusée")
ok(s.fichier_du_manifeste(MANIFESTE, "Pixane Photo", "9.9.9", NOM)["taille"] == 17, "manifeste lu")
ok(s.fichier_du_manifeste(MANIFESTE, "Pixane Video", "9.9.9", NOM) is None, "manifeste d'un autre logiciel : refusé")

# avec la clé dans Pixane : une version non signée n'est pas installée seule ; signée : empreinte du manifeste
s.cle_publique = lambda: CLE
fichiers = [{"name": NOM, "size": 5, "digest": "sha256:" + "0" * 64, "browser_download_url": "d"}]
ok(m.installateur_de(fichiers) is None, "clé présente, version non signée : pas d'installation automatique")
with tempfile.TemporaryDirectory() as d:
    (Path(d) / "pixane-maj.json").write_bytes(MANIFESTE)
    (Path(d) / "pixane-maj.json.sig").write_bytes(SIG)
    url = (Path(d) / "pixane-maj.json").as_uri()
    inst = m.installateur_de(fichiers + [{"name": "pixane-maj.json", "browser_download_url": url},
                                         {"name": "pixane-maj.json.sig", "browser_download_url": url + ".sig"}])
    ok(inst is not None and inst["signature"].endswith(".sig"), "version signée trouvée")
    v = m.verifier_signature(inst)
    ok(v["taille"] == 17 and v["sha256"].startswith("b03a51"), "empreinte et taille prises dans le manifeste signé")
    (Path(d) / "pixane-maj.json.sig").write_bytes(SIG.replace(b"H", b"G", 1))
    try:
        m.verifier_signature(inst)
        ok(False, "fausse signature refusée")
    except OSError as e:
        ok("signature" in str(e).lower(), "fausse signature refusée : " + str(e))
print("ERREURS :", erreurs or "aucune")
