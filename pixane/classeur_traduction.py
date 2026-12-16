"""Fichier de traduction pour les traducteurs (comme TwinPanel et Pixane Video) : un classeur Excel .xlsx écrit et relu
ici, sans bibliothèque en plus (un zip avec quelques fichiers XML), qui s'ouvre dans Excel, LibreOffice ou Google Sheets
sans souci de séparateur ni d'accents. Trois colonnes : français, anglais, traduction ; le code de la langue est dans
l'en-tête de la troisième : « … (nl — Nederlands) ». Un fichier .json (texte français -> traduction) est accepté aussi.
"""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from . import langue
from .langue import tr

TAILLE_MAX = 64 * 1024 * 1024          # par partie du classeur, et pour un fichier .json
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PR = "http://schemas.openxmlformats.org/package/2006/relationships"
_INTERDITS = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]")


class ErreurClasseur(Exception):
    pass


def entete(code: str) -> str:
    """En-tête de la troisième colonne : « Traduction / Translation (nl — Nederlands) »."""
    return f"Traduction / Translation ({code} — {langue.nom(code)})"


def nom_propose(logiciel: str, code: str) -> str:
    return f"{logiciel.lower().replace(' ', '-')}-{code}.xlsx"


def code_de_l_entete(texte: str) -> str | None:
    m = re.search(r"\(([a-z]{2,3}(?:-[A-Z]{2})?)\b", texte or "")
    return m.group(1) if m and langue.code_valable(m.group(1)) else None


def _code_du_nom(chemin: Path) -> str | None:
    m = re.search(r"(?:^|[-_ .])([a-z]{2,3}(?:-[A-Z]{2})?)$", chemin.stem)
    return m.group(1) if m and langue.code_valable(m.group(1)) else None


def _echapper(t: str) -> str:
    t = _INTERDITS.sub("", t)
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def ecrire(chemin: Path, code: str, feuille: str, anglais: dict[str, str], existant: dict[str, str]) -> None:
    """Écrit le classeur : chaque texte anglais avec son français, et la traduction déjà faite s'il y en a une."""
    rangs = [["Français (texte d'origine)", "English (reference)", entete(code)]]
    rangs += [[fr, anglais[fr], existant.get(fr, "")] for fr in sorted(anglais)]
    x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n',
         f'<worksheet xmlns="{NS}">',
         # première ligne figée, pour garder les titres en vue
         '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" '
         'state="frozen"/></sheetView></sheetViews>'
         '<cols><col min="1" max="1" width="60" customWidth="1"/><col min="2" max="2" width="60" customWidth="1"/>'
         '<col min="3" max="3" width="70" customWidth="1"/></cols><sheetData>']
    for r, ligne in enumerate(rangs, 1):
        x.append(f'<row r="{r}">')
        for c, texte in enumerate(ligne):
            style = 1 if r == 1 else 2 if c == 2 else 0
            x.append(f'<c r="{"ABC"[c]}{r}" s="{style}" t="inlineStr"><is><t xml:space="preserve">'
                     f'{_echapper(texte)}</t></is></c>')
        x.append("</row>")
    x.append("</sheetData></worksheet>")
    tete = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tete +
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                   '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                   '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                   '</Types>')
        z.writestr("_rels/.rels", tete +
                   f'<Relationships xmlns="{NS_PR}"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
                   'officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml", tete +
                   f'<workbook xmlns="{NS}" xmlns:r="{NS_R}"><sheets><sheet name="{_echapper(feuille[:31])}" '
                   'sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", tete +
                   f'<Relationships xmlns="{NS_PR}">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
                   '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                   '</Relationships>')
        # styles : 0 normal (retour à la ligne), 1 en-tête gras sur fond gris, 2 colonne à remplir sur fond jaune pâle
        z.writestr("xl/styles.xml", tete +
                   f'<styleSheet xmlns="{NS}">'
                   '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/>'
                   '<name val="Calibri"/></font></fonts>'
                   '<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
                   '<fill><patternFill patternType="solid"><fgColor rgb="FFE7E6E6"/></patternFill></fill>'
                   '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF8DC"/></patternFill></fill></fills>'
                   '<borders count="1"><border/></borders>'
                   '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                   '<cellXfs count="3">'
                   '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
                   '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
                   '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
                   '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
                   '</styleSheet>')
        z.writestr("xl/worksheets/sheet1.xml", "".join(x))


def _partie(z: zipfile.ZipFile, nom: str) -> ET.Element | None:
    """Une partie du classeur, analysée ; None si absente. Refuse les DTD (entités) et les parties trop grosses."""
    try:
        info = z.getinfo(nom)
    except KeyError:
        return None
    if info.file_size > TAILLE_MAX:
        raise ErreurClasseur(tr("Ce fichier de traduction est trop gros."))
    donnees = z.read(info)
    if b"<!DOCTYPE" in donnees or b"<!ENTITY" in donnees:
        raise ErreurClasseur(tr("Ce fichier n'est pas un classeur Excel (.xlsx)."))
    try:
        return ET.fromstring(donnees)
    except ET.ParseError as e:
        raise ErreurClasseur(tr("Ce fichier n'est pas un classeur Excel (.xlsx).")) from e


def _texte(e: ET.Element) -> str:
    """Texte d'une cellule : toutes ses parties (texte mis en forme compris), sans les indications phonétiques."""
    morceaux = []

    def parcourir(n: ET.Element):
        for f in n:
            if f.tag == f"{{{NS}}}rPh":
                continue
            if f.tag == f"{{{NS}}}t":
                morceaux.append(f.text or "")
            else:
                parcourir(f)
    parcourir(e)
    return "".join(morceaux).replace("\r\n", "\n")


def _colonne(ref: str | None, suivante: int) -> int:
    """« C12 » -> 2 (colonnes comptées depuis 0) ; sans référence, la suivante."""
    m = re.match(r"([A-Za-z]+)", ref or "")
    if not m:
        return suivante
    col = 0
    for ch in m.group(1).upper():
        col = col * 26 + ord(ch) - ord("A") + 1
    return col - 1


def _lignes(chemin: Path) -> list[list[str]]:
    try:
        z = zipfile.ZipFile(chemin)
    except (OSError, zipfile.BadZipFile) as e:
        raise ErreurClasseur(tr("Ce fichier n'est pas un classeur Excel (.xlsx).")) from e
    with z:
        classeur = _partie(z, "xl/workbook.xml")
        if classeur is None:
            raise ErreurClasseur(tr("Ce fichier n'est pas un classeur Excel (.xlsx)."))
        feuille = classeur.find(f"{{{NS}}}sheets/{{{NS}}}sheet")
        if feuille is None:
            raise ErreurClasseur(tr("Ce classeur n'a aucune feuille."))
        ident = feuille.get(f"{{{NS_R}}}id")
        cible = "worksheets/sheet1.xml"
        rels = _partie(z, "xl/_rels/workbook.xml.rels")
        if rels is not None:
            for r in rels.iter(f"{{{NS_PR}}}Relationship"):
                if r.get("Id") == ident:
                    cible = r.get("Target") or cible
                    break
        feuille = _partie(z, cible[1:] if cible.startswith("/") else "xl/" + cible)
        if feuille is None:
            raise ErreurClasseur(tr("Ce classeur n'a aucune feuille."))
        s = _partie(z, "xl/sharedStrings.xml")
        partages = [_texte(si) for si in s.iter(f"{{{NS}}}si")] if s is not None else []
    rangs = []
    for row in feuille.iter(f"{{{NS}}}row"):
        cellules: list[str] = []
        for c in row.findall(f"{{{NS}}}c"):
            col = _colonne(c.get("r"), len(cellules))
            if not 0 <= col <= 16384:
                continue
            genre = c.get("t")
            v = c.find(f"{{{NS}}}v")
            if genre == "s":
                try:
                    i = int(v.text) if v is not None and v.text else -1
                except ValueError:
                    i = -1
                valeur = partages[i] if 0 <= i < len(partages) else ""
            elif genre == "inlineStr":
                e = c.find(f"{{{NS}}}is")
                valeur = _texte(e) if e is not None else ""
            else:
                valeur = v.text or "" if v is not None else ""
            while len(cellules) < col:
                cellules.append("")
            if len(cellules) == col:
                cellules.append(valeur)
            else:
                cellules[col] = valeur
        rangs.append(cellules)
    return rangs


def lire(chemin: Path) -> tuple[str | None, dict[str, str]]:
    """Relit un fichier de traduction (.xlsx ou .json), quelle que soit la façon dont Excel ou LibreOffice l'a
    enregistré (textes partagés, en ligne ou mis en forme, colonnes vides sautées) : son code de langue et ses
    traductions (pas encore nettoyées). ErreurClasseur si le fichier est illisible."""
    chemin = Path(chemin)
    if chemin.suffix.lower() == ".json":
        try:
            if chemin.stat().st_size > TAILLE_MAX:
                raise ErreurClasseur(tr("Ce fichier de traduction est trop gros."))
            d = json.loads(chemin.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise ErreurClasseur(str(e)) from e
        if not isinstance(d, dict):
            raise ErreurClasseur(tr("Ce fichier n'est pas un classeur Excel (.xlsx)."))
        return _code_du_nom(chemin), {k: v for k, v in d.items() if isinstance(k, str) and isinstance(v, str)}
    rangs = _lignes(chemin)
    code = code_de_l_entete(rangs[0][2]) if rangs and len(rangs[0]) > 2 else None
    textes = {l[0]: l[2] for l in rangs[1:] if len(l) > 2 and l[0] and l[2]}
    return code or _code_du_nom(chemin), textes
