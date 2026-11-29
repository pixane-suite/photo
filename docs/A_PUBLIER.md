# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.27.0** (24/11/2026, GitHub pixane-suite/photo v0.27.0, version normale).
Les installateurs fabriqués depuis porteront le numéro 0.28.0 (non publiés), comme demandé par Christophe le 24/11/2026.

## Nouveautés

- **Mises à jour en un clic** : « Télécharger et installer » télécharge la nouvelle version, la vérifie (empreinte sha256 de GitHub), ferme Pixane, l'installe sans questions dans le même dossier (réglages : langue, polices, orthographe gardés) et le rouvre ; « Voir sur GitHub » pour le faire à la main. Fenêtre **Nouvelles options disponibles** après une mise à jour (options qui demandent un téléchargement, montrées une fois).
- **Écran d'accueil** : les fichiers récents .piximg, .ora, PSD et RAW ont maintenant leur vignette ; les PSD enregistrés par Pixane Photo contiennent une vignette, comme ceux de Photoshop.
- **Texte** : un bloc de texte se redimensionne comme une image (poignées avec les outils Déplacer et Texte, ou Ctrl+T) ; la taille de la police suit et il reste modifiable.
- **Formes** : « Par points » (un clic par point) et « Main levée » (comme le lasso) ; le résultat est un calque de forme modifiable.
- **Effacer sur un fond propre** (uni, dégradé, grain) : proposition « Fond uni (sans IA) », sans trace, halo des lettres compris ; résultats de l'IA ramenés à la couleur du fond ; pareil avec l'outil Supprimer (J).
- **L'IA travaille sur le calque choisi, et lui seul**, même si d'autres calques sont visibles.
- **AVIF** : ouvrir, enregistrer, exporter (aussi pour le web et par lot).
- **SVG** : ouvrir (à la taille choisie, net ; aussi en le glissant sur une photo) et enregistrer (textes et formes en tracés vectoriels, photos en images). L'original n'est jamais remplacé.

## Corrections

- **Agrandir** : l'ajout était plus flou que la photo (calculé en petit puis étiré) ; il est maintenant agrandi par RealESRGAN, dosé sur la netteté de la photo.
- **Affichage** : avec une interface réduite ou agrandie (85 %, 125 %…), la photo était affichée moins nette que le fichier enregistré ; 100 % = 1 pixel de l'image pour 1 pixel de l'écran.
- **Netteté (IA)** et autres actions IA dans un nouveau calque : plus de trous de pixels dans le résultat.
- **Ligne de sélection** (et cadres) bien visible sur un fond très clair.
- Plantages corrigés : polices semblables en ligne, plusieurs actions de menu, panneaux de la retouche du visage, Créer.

## À mettre à jour le jour de la publication

- [ ] Numéro de version (`pixane\__init__.py`) selon la règle A.B.C.
- [ ] README.md et README.en.md, liste « Ce que Pixane sait faire » (écrite à la main).
- [ ] Recopier le guide dans les README : `.venv\Scripts\python outils\readme.py`.
- [ ] FEUILLE_DE_ROUTE : ligne « Dernière version d'essai ».
- [ ] Issue n°1 « Feuille de route » sur GitHub (`gh issue edit 1 -R pixane-suite/photo`) : Ajouté récemment, En
      cours, Prévu.
- [ ] Notes de version (« ## Nouveautés », « ## Corrections ») à partir des listes ci-dessus, sans pied « Generated
      with Claude Code ».
- [ ] Installateur, push, release GitHub, ligne au JOURNAL ; puis vider ce carnet.
