"""Fabrique les pages du wiki GitHub de Pixane Photo à partir des fichiers du dépôt (rien n'est écrit deux fois) :
guide (docs/GUIDE.md, GUIDE_en.md) et questions fréquentes (docs/QUESTIONS.md, QUESTIONS_en.md). Même principe que Pixane Video.
Usage : .venv\\Scripts\\python outils\\wiki.py <dossier du wiki> [dossier de l'aperçu HTML]
Rien n'est envoyé : publier = « git push » dans le dossier du wiki."""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DEPOT = "https://github.com/pixane-suite/photo"
LOGO = "https://raw.githubusercontent.com/pixane-suite/photo/main/installateur/images/logo-159.png"


def logo(taille: int, lien: str) -> str:
    return f'<p align="center"><a href="{lien}"><img src="{LOGO}" alt="Pixane Photo" width="{taille}"></a></p>\n\n'


# une page par chapitre du guide, dans l'ordre : nom fr, titre fr, nom en, titre en
PAGES = [
    ("Avant-de-commencer", "Avant de commencer, configuration", "Before-you-start", "Before you start, requirements"),
    ("Fenetre", "La fenêtre", "Window", "The window"),
    ("Ouvrir-et-enregistrer", "Ouvrir et enregistrer", "Opening-and-saving", "Opening and saving"),
    ("Se-deplacer", "Se déplacer dans la photo", "Moving-around", "Moving around the photo"),
    ("Selectionner", "Sélectionner", "Selecting", "Selecting"),
    ("Actions-IA", "Les actions IA", "AI-actions", "AI actions"),
    ("Calques", "Les calques", "Layers", "Layers"),
    ("Texte", "Le texte", "Text", "Text"),
    ("Recadrer-peindre-retoucher", "Recadrer, peindre, retoucher", "Crop-paint-retouch", "Crop, paint, retouch"),
    ("Reglages", "Réglages de l'image", "Adjustments", "Image adjustments"),
    ("Menu-Image", "Taille, rotation, transformer", "Image-menu", "Size, rotation, transform"),
    ("Astuces", "Astuces", "Tips", "Tips"),
    ("Raccourcis", "Raccourcis clavier", "Shortcuts", "Keyboard shortcuts"),
    ("Materiel-et-licences", "Matériel et licences", "Hardware-and-licences", "Hardware and licences"),
]
T = {
    "fr": dict(accueil="Home", guide="Guide", fichier="GUIDE.md", questions="QUESTIONS.md", faq="Questions-frequentes",
               titre_faq="Questions fréquentes", sommaire="Dans cette page", prec="Précédent", suiv="Suivant",
               telecharger="Télécharger", langue="Français", autre="[English version](Home-English)",
               intro="Bienvenue dans l'aide de **Pixane Photo**, éditeur photo gratuit pour Windows, avec une IA qui tourne sur votre PC.",
               debut="Première fois ? Commencez par **[{}]({})**.",
               note="Le même guide est dans le logiciel : **Aide > Guide de Pixane Photo**, avec une recherche."),
    "en": dict(accueil="Home-English", guide="Guide", fichier="GUIDE_en.md", questions="QUESTIONS_en.md",
               faq="Frequently-asked-questions", titre_faq="Frequently asked questions", sommaire="On this page",
               prec="Previous", suiv="Next", telecharger="Download", langue="English", autre="[Version française](Home)",
               intro="Welcome to the help of **Pixane Photo**, free photo editor for Windows, with an AI that runs on your PC.",
               debut="First time? Start with **[{}]({})**.",
               note="The same guide is in the program: **Help > Pixane Photo guide**, with a search."),
}


def lire(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8").replace("\r\n", "\n")


def ancre(titre: str) -> str:
    """Ancre donnée par GitHub à un titre."""
    t = re.sub(r"[*`]", "", titre).strip().lower()
    return re.sub(r"[^\w\- ]", "", t).replace(" ", "-")


def titres(texte: str):
    code = False
    for ligne in texte.split("\n"):
        if ligne.startswith("```"):
            code = not code
        m = None if code else re.match(r"(#{1,4}) (.+)", ligne)
        if m:
            yield len(m[1]), m[2]


def fabriquer() -> dict[str, str]:
    pages: dict[str, str] = {}
    menu = []
    for langue, k in (("fr", 0), ("en", 2)):
        t = T[langue]
        ch = re.split(r"(?m)^(?=## )", lire(RACINE / "docs" / t["fichier"]))[1:]
        if len(ch) != len(PAGES):
            sys.exit(f"{t['fichier']} : {len(ch)} chapitres, {len(PAGES)} dans PAGES : compléter PAGES")
        pour_qui = re.search(r"(?m)^\*\*(?:Pour qui|Who is it for).+$", lire(RACINE / "docs" / t["fichier"]))[0]
        noms = [(p[k], p[k + 1]) for p in PAGES]
        for i, (nom, _titre) in enumerate(noms):
            corps = re.sub(r"\n+---\s*$", "", ch[i].rstrip())
            som = "\n".join(f"- [{x}](#{ancre(x)})" for n, x in titres(corps) if n == 3)
            liens = [f"← {t['prec']} : [{noms[i - 1][1]}]({noms[i - 1][0]})"] if i else []
            liens.append(f"[{t['guide']}]({t['accueil']})")
            if i + 1 < len(noms):
                liens.append(f"{t['suiv']} : [{noms[i + 1][1]}]({noms[i + 1][0]}) →")
            pages[nom] = ((f"**{t['sommaire']}**\n\n{som}\n\n---\n\n" if som.count("\n") else "") + corps
                          + "\n\n---\n\n" + " · ".join(liens) + "\n")
        pages[t["faq"]] = re.sub(r"\]\(\.\./\.\./(\w)", rf"]({DEPOT}/\1", lire(RACINE / "docs" / t["questions"]))
        ou = {ancre(x): nom for nom, _titre in noms for _n, x in titres(pages[nom])}     # partie du guide -> page
        pages[t["faq"]] = re.sub(r"\]\(#([^)]+)\)", lambda m: f"]({ou[m[1]]}#{m[1]})" if m[1] in ou else m[0], pages[t["faq"]])
        guide = "\n".join(f"- [{titre}]({nom})" for nom, titre in noms)
        pages[t["accueil"]] = (
            logo(128, DEPOT) + f"{t['intro']} {t['autre']}\n\n{pour_qui}\n\n{t['debut'].format(noms[0][1], noms[0][0])}\n\n## {t['guide']}\n\n{guide}\n\n"
            f"## {t['titre_faq']}\n\n[{t['titre_faq']}]({t['faq']})\n\n---\n\n{t['note']}\n\n"
            f"[{t['telecharger']}]({DEPOT}/releases) · [GitHub]({DEPOT})\n")
        menu.append(f"**[{t['langue']}]({t['accueil']})**\n\n- [{t['titre_faq']}]({t['faq']})\n\n"
                    f"<details{' open' if langue == 'fr' else ''}><summary>{t['guide']}</summary>\n\n{guide}\n\n</details>\n")
    pages["_Sidebar"] = logo(72, DEPOT + "/wiki") + "\n---\n\n".join(menu)
    pages["_Footer"] = f"[Pixane Photo]({DEPOT}) · Suite Pixane · © 2026 Georges Christophe (chrypox)\n"
    return pages


def verifier(pages: dict[str, str]) -> list[str]:
    """Chaque lien interne mène à une page et à une partie qui existent."""
    fautes = [] if (RACINE / "installateur/images/logo-159.png").is_file() else ["logo absent"]
    ancres = {n: {ancre(x) for _k, x in titres(t)} for n, t in pages.items()}
    for nom, texte in pages.items():
        for lien in re.findall(r"\]\(([^)\s]+)\)", texte):
            if not lien.startswith(("http", "mailto")):
                page, _d, a = lien.partition("#")
                if (page or nom) not in pages or (a and a not in ancres[page or nom]):
                    fautes.append(f"{nom} : lien cassé {lien}")
    return fautes


def apercu(pages: dict[str, str], dossier: Path) -> None:
    """Pages HTML à ouvrir sur le PC, proches de l'allure de GitHub."""
    from PySide6.QtGui import QGuiApplication, QTextDocument
    app = QGuiApplication.instance() or QGuiApplication([])        # noqa: F841 (gardée en vie)
    dossier.mkdir(parents=True, exist_ok=True)

    def html(texte: str) -> str:
        # le logo (HTML) est mis à part : Qt perd le texte qui suit un bloc HTML
        m = re.match(r'<p align="center">.*?</p>\n', texte)
        haut, texte = (m[0], texte[m.end():]) if m else ("", texte)
        d = QTextDocument()
        d.setMarkdown(re.sub(r"</?(details|summary)[^>]*>", "", texte), QTextDocument.MarkdownDialectGitHub)
        h = re.search(r"<body[^>]*>(.*)</body>", d.toHtml(), re.S)[1]
        h = re.sub(r' style="[^"]*"', "", h)
        haut = haut.replace(LOGO, (RACINE / "installateur/images/logo-159.png").as_uri())
        h = re.sub(r"<(h[1-4])>(.*?)</\1>", lambda m: f'<{m[1]} id="{ancre(re.sub("<[^>]+>", "", m[2]))}">{m[2]}</{m[1]}>', h, flags=re.S)
        return haut + re.sub(r'href="(?!http|file|mailto|#)([^"#]+)', r'href="\1.html', h)

    style = ("body{font:16px/1.55 'Segoe UI',sans-serif;margin:0;color:#1f2328}main{max-width:900px;padding:24px 32px}"
             "nav{width:270px;padding:24px;border-left:1px solid #d1d9e0;font-size:14px}.p{display:flex;max-width:1280px;margin:auto}"
             "img{max-width:100%}table{border-collapse:collapse}td,th{border:1px solid #d1d9e0;padding:6px 12px}a{color:#0969da}"
             "h1,h2{border-bottom:1px solid #d1d9e0;padding-bottom:6px}code{background:#eff1f3;padding:2px 5px}")
    cote = html(pages["_Sidebar"])
    for nom, texte in pages.items():
        if not nom.startswith("_"):
            titre = "" if re.search(r"(?m)^# ", texte) else f"<h1>{nom.replace('-', ' ')}</h1>"
            (dossier / f"{nom}.html").write_text(
                f"<!doctype html><meta charset=utf-8><title>{nom.replace('-', ' ')}</title><style>{style}</style><div class=p><main>{titre}"
                f"{html(texte)}</main><nav>{cote}</nav></div>", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sortie = Path(sys.argv[1])
    sortie.mkdir(parents=True, exist_ok=True)
    pages = fabriquer()
    fautes = verifier(pages)
    print("\n".join(fautes) or "liens et images : tous bons")
    for ancien in sortie.glob("*.md"):
        if ancien.stem not in pages:
            print("page qui n'est pas fabriquée ici (laissée) :", ancien.name)
    for nom, texte in pages.items():
        (sortie / f"{nom}.md").write_text(texte, encoding="utf-8", newline="\n")
    print(len(pages), "pages dans", sortie)
    if len(sys.argv) > 2:
        apercu(pages, Path(sys.argv[2]))
    sys.exit(1 if fautes else 0)
