"""« Ajouter une police… » : installe des polices TrueType / OpenType (.ttf, .otf, .ttc, ou un .zip qui en contient) pour le
compte Windows, sans droits d'administrateur (%LOCALAPPDATA%\\Microsoft\\Windows\\Fonts + registre, comme Windows). Elles
servent dans toute la Suite ; on les retire dans les Paramètres de Windows. Même règles que installation_polices.cpp de
Pixane Video et de Pixane Motion."""
from __future__ import annotations

import os
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from PySide6.QtGui import QFontDatabase, QRawFont

MAXI = 60 << 20          # octets par police (les polices chinoises ou japonaises sont grosses)
MAXI_LOT = 200
GENRES = (".ttf", ".otf", ".ttc", ".otc")
DEBUTS = (b"\x00\x01\x00\x00", b"OTTO", b"true", b"ttcf")


@dataclass
class Bilan:
    familles: list[str] = field(default_factory=list)    # prêtes (nouvelles ou déjà là)
    nouvelles: int = 0
    deja: int = 0
    refuses: int = 0


def _meme(f: Path, octets: bytes) -> bool:
    try:
        return f.stat().st_size == len(octets) and f.read_bytes() == octets
    except OSError:
        return False


def _une(nom: str, octets: bytes, essai: Path | None, b: Bilan) -> None:
    if not 100 < len(octets) <= MAXI or octets[:4] not in DEBUTS:
        b.refuses += 1
        return
    ident = QFontDatabase.addApplicationFontFromData(octets)     # Qt sait-il la lire ? et ses familles
    familles = QFontDatabase.applicationFontFamilies(ident) if ident >= 0 else []
    if ident >= 0:
        QFontDatabase.removeApplicationFont(ident)
    if not familles:
        b.refuses += 1
        return
    base = " ".join(re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", Path(nom).stem).split())[:100] or familles[0]
    fin = {b"ttcf": ".ttc", b"OTTO": ".otf"}.get(octets[:4], ".ttf")
    dossier = essai or Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"
    k, f = 1, dossier / (base + fin)
    la = essai is None and _meme(Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / (base + fin), octets)
    while not la and f.exists():                          # même nom pour une autre police : « nom (2) »
        la = _meme(f, octets)
        k += 1
        if not la:
            f = dossier / f"{base} ({k}){fin}"
    if la:
        b.deja += 1
        b.familles += familles
        return
    partiel = f.with_name(f.name + ".partiel")
    try:
        dossier.mkdir(parents=True, exist_ok=True)
        partiel.write_bytes(octets)
        partiel.replace(f)
    except OSError:
        partiel.unlink(missing_ok=True)
        b.refuses += 1
        return
    if essai is None:
        import ctypes
        import winreg
        titre = " & ".join(familles)
        brut = QRawFont(octets, 16)
        if len(familles) == 1 and brut.isValid() and brut.styleName():
            titre += " " + brut.styleName()
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows NT\CurrentVersion\Fonts") as cle:
            winreg.SetValueEx(cle, titre + (" (OpenType)" if fin == ".otf" else " (TrueType)"), 0, winreg.REG_SZ, str(f))
        ctypes.windll.gdi32.AddFontResourceW(str(f))
    b.nouvelles += 1
    b.familles += familles


def installer(fichiers, essai: Path | None = None) -> Bilan:
    """essai : dossier à la place de celui de Windows, sans rien inscrire (essais)."""
    b = Bilan()
    for chemin in map(Path, fichiers):
        try:
            if not zipfile.is_zipfile(chemin) or chemin.suffix.lower() in GENRES:
                _une(chemin.name, chemin.read_bytes() if chemin.stat().st_size <= MAXI else b"", essai, b)
                continue
            n = 0
            with zipfile.ZipFile(chemin) as z:
                for i in z.infolist():
                    nom = PurePosixPath(i.filename).name
                    # « ._x.ttf » : fichiers cachés des archives faites sur Mac
                    if i.is_dir() or nom.startswith(".") or Path(nom).suffix.lower() not in GENRES or n >= MAXI_LOT:
                        continue
                    n += 1
                    _une(nom, z.read(i) if i.file_size <= MAXI else b"", essai, b)
            if not n:
                b.refuses += 1
        except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError):     # absent, abîmé, avec mot de passe
            b.refuses += 1
    b.familles = sorted(set(b.familles), key=str.lower)
    if b.nouvelles and essai is None:                     # les autres programmes ouverts voient les nouvelles polices
        import ctypes
        ctypes.windll.user32.SendNotifyMessageW(0xFFFF, 0x001D, 0, 0)
    return b


def demander(fenetre) -> list[str]:
    """Choix des fichiers, installation, message dans la barre d'état ; renvoie les familles prêtes."""
    from PySide6.QtCore import QStandardPaths
    from PySide6.QtWidgets import QFileDialog

    from .langue import tr
    l, _f = QFileDialog.getOpenFileNames(fenetre, tr("Ajouter une police"),
                                         QStandardPaths.writableLocation(QStandardPaths.DownloadLocation),
                                         tr("Polices (*.ttf *.otf *.ttc *.otc *.zip)"))
    if not l:
        return []
    b = installer(l)
    fenetre.surveillance_polices.verifier()               # dans la liste des polices tout de suite
    t = []
    if b.familles:
        t.append(tr("Polices prêtes : {noms}.", noms=", ".join(b.familles[:6]) + ("…" if len(b.familles) > 6 else "")))
    if b.refuses:
        t.append(tr("Fichiers qui ne sont pas une police TrueType ou OpenType : {n}.", n=b.refuses))
    fenetre.statusBar().showMessage(" ".join(t), 12000)
    return b.familles
