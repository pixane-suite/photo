"""Essais des langues traduites par les utilisateurs (comme TwinPanel et Pixane Video) : codes, repères {nom},
nettoyage, classeur .xlsx écrit puis relu, classeur « réenregistré par Excel ou LibreOffice » (textes partagés, mis en
forme, colonnes sautées), DTD refusée, traduction en essai (dossier à part), texte absent -> anglais, aidants.
Usage : python tests/essai_traduction.py   (réglages et dossier d'essai à part : « Pixane-essais-traduction »)"""
import json
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

os.environ["PIXANE_REGLAGES"] = "Pixane-essais-traduction"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pixane import aidants, classeur_traduction as classeur, langue  # noqa: E402

erreurs = 0


def verifier(ok, quoi):
    global erreurs
    if not ok:
        erreurs += 1
        print("ERREUR :", quoi)


en = langue.anglais()
verifier(len(en) > 1000, "anglais chargé")
for c in ("nl", "de", "pt-BR", "zh-TW", "es-MX"):
    verifier(langue.code_valable(c), c)
for c in ("", "NL", "nl-br", "xx", "../nl", "C:", "nl/../de", "zz-ZZ", "english"):
    verifier(not langue.code_valable(c), repr(c))
verifier(langue.nom("nl") == "Nederlands" and langue.nom("de") == "Deutsch", "noms des langues")
a_traduire = [l["code"] for l in langue.langues_a_traduire()]
verifier(len(a_traduire) > 100 and "nl" in a_traduire and "fr" not in a_traduire and "en" not in a_traduire,
         "langues à traduire")

# repères
verifier(langue.memes_reperes("{n} fichier(s)", "{n} bestand(en)"), "repère {n}")
verifier(langue.memes_reperes("{a} sur {b}", "{b} van {a}"), "repères inversés")
verifier(langue.memes_reperes("{x:.1f} Mo", "{x:.2f} MB"), "repère avec format")
verifier(not langue.memes_reperes("{a} sur {b}", "{a} van"), "repère perdu")
verifier(not langue.memes_reperes("{a}", "{a} {c}"), "repère en trop")
verifier(not langue.memes_reperes("{a}", "{a"), "accolade mal formée")
verifier(not langue.memes_reperes("Texte", "Tekst }"), "accolade seule")
verifier(langue.memes_reperes("Garder {{n}} tel quel", "Houd {{n}} zo"), "accolades doublées")

# nettoyage
avec_espace = next(k for k in en if k.startswith(" ") and "{" not in k)
avec_repere = next(k for k in en if "{n}" in k and k.count("{") == 1)
propre = langue.nettoyer({avec_espace: "vertaald", avec_repere: "zonder", "texte inconnu du logiciel": "x",
                          "Annuler": "   "})
verifier(propre == {avec_espace: " vertaald"}, f"nettoyage : {propre}")

with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    # classeur écrit puis relu
    x = t / "pixane-photo-nl.xlsx"
    classeur.ecrire(x, "nl", "Pixane Photo", en, {avec_repere: '{n} <ok> & "zo"\x01'})
    code, textes = classeur.lire(x)
    verifier(code == "nl", "code relu dans l'en-tête")
    verifier(textes == {avec_repere: '{n} <ok> & "zo"'}, f"traduction relue : {textes}")
    verifier(classeur.code_de_l_entete("Traduction / Translation (pt-BR — Português)") == "pt-BR", "code pt-BR")
    with zipfile.ZipFile(x) as z:
        verifier("xl/styles.xml" in z.namelist() and b'state="frozen"' in z.read("xl/worksheets/sheet1.xml"),
                 "ligne figée et styles")

    # classeur « réenregistré » : textes partagés, texte mis en forme et phonétique, colonne B sautée, texte en ligne
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    y = t / "enregistre.xlsx"
    with zipfile.ZipFile(y, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {ns} xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
                   'relationships"><sheets><sheet name="Feuil1" sheetId="1" r:id="rId7"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                   'relationships"><Relationship Id="rId7" Type="x" Target="/xl/worksheets/feuille.xml"/></Relationships>')
        z.writestr("xl/sharedStrings.xml", f'<sst {ns}><si><t>en-tête</t></si><si><t>Traduction (de — Deutsch)</t></si>'
                   '<si><r><rPr><b/></rPr><t>Abbre</t></r><r><t xml:space="preserve">chen</t></r>'
                   '<rPh><t>ignoré</t></rPh></si></sst>')
        z.writestr("xl/worksheets/feuille.xml", f'<worksheet {ns}><sheetData>'
                   '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c></row>'
                   '<row r="2"><c r="A2" t="inlineStr"><is><t>Annuler</t></is></c><c r="C2" t="s"><v>2</v></c></row>'
                   '<row r="3"><c r="A3" t="inlineStr"><is><t>vide</t></is></c></row></sheetData></worksheet>')
    verifier(classeur.lire(y) == ("de", {"Annuler": "Abbrechen"}), f"classeur réenregistré : {classeur.lire(y)}")

    # DTD refusée, fichier absent
    z_ = t / "dtd.xlsx"
    with zipfile.ZipFile(z_, "w") as z:
        z.writestr("xl/workbook.xml", f'<!DOCTYPE w [<!ENTITY a "aaaa">]><workbook {ns}><sheets/></workbook>')
    for f in (z_, t / "absent.xlsx"):
        try:
            classeur.lire(f)
            verifier(False, f"refusé : {f.name}")
        except classeur.ErreurClasseur:
            pass

    # .json accepté, code pris dans le nom
    j = t / "pixane-photo-de.json"
    j.write_text(json.dumps({"Annuler": "Abbrechen"}), encoding="utf-8")
    verifier(classeur.lire(j) == ("de", {"Annuler": "Abbrechen"}), "fichier .json")

# traduction en essai : listée avec sa part, choisie, texte absent -> anglais
shutil.rmtree(langue.dossier_essais(), ignore_errors=True)
langue.dossier_essais().mkdir(parents=True)
langue.fichier_essai("nl").write_text(json.dumps({"Annuler": "Annuleren"}), encoding="utf-8")
(langue.dossier_essais() / "..%2Fx.json").write_text("{}", encoding="utf-8")
nl = [l for l in langue.disponibles() if l["code"] == "nl"]
verifier(nl and nl[0]["essai"] and langue.libelle(nl[0]).startswith("Nederlands — 0 %"), f"essai listé : {nl}")
verifier(langue.codes() == ["fr", "en", "nl"], f"fichier au nom douteux ignoré : {langue.codes()}")
verifier(langue.choisir("nl") == "nl", "langue choisie")
verifier(langue.tr("Annuler") == "Annuleren", "texte traduit")
autre = next(k for k, v in en.items() if k != "Annuler" and "|" not in k and "{" not in k and k != v)
verifier(langue.tr(autre) == en[autre], "texte absent en anglais")
verifier(langue.tr("texte que personne ne connaît") == "texte que personne ne connaît", "texte inconnu en français")
shutil.rmtree(langue.dossier_essais(), ignore_errors=True)
verifier(langue.choisir("nl") in ("fr", "en"), "langue retirée : retour à une langue livrée")
langue.choisir("fr")

# aidants
verifier("Traduire" in aidants.texte_a_propos([]), "invitation")
verifier("Pseudo (traduction : Deutsch)" in aidants.texte_a_propos([dict(nom="Pseudo", langue="de")]), "remerciement")

print(f"{erreurs} erreur(s)")
sys.exit(1 if erreurs else 0)
