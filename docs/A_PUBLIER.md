# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.27.0** (24/11/2026, GitHub pixane-suite/photo v0.27.0, version normale).
Les installateurs fabriqués depuis porteront le numéro 0.28.0 (non publiés), comme demandé par Christophe le 24/11/2026.

## Nouveautés

- **Mises à jour en un clic** : « Télécharger et installer » télécharge la nouvelle version, la vérifie (empreinte sha256 de GitHub), ferme Pixane, l'installe sans questions dans le même dossier (réglages : langue, polices, orthographe gardés) et le rouvre ; « Voir sur GitHub » pour le faire à la main. Fenêtre **Nouvelles options disponibles** après une mise à jour (options qui demandent un téléchargement, montrées une fois).
- **Écran d'accueil** : les fichiers récents .piximg, .ora, PSD et RAW ont maintenant leur vignette ; les PSD enregistrés par Pixane Photo contiennent une vignette, comme ceux de Photoshop.

## Corrections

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
