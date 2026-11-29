# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.28.0** (29/11/2026, GitHub pixane-suite/photo v0.28.0, version normale).
Les installateurs fabriqués depuis portent le numéro 0.29.0 avec la marque « essai » (demandée par Christophe le 29/11/2026) :
la 0.29.0 publiée sera proposée comme mise à jour à qui a un essai.

## Nouveautés

- **Agrandir l'image** : pas de personnage inventé (sauf foule déjà dans la photo), avec la case « Accepter des personnages » ; herbe et matières dessinées avec autant de détail que la photo ; couture invisible qui suit la matière ; en *Pleine définition*, l'ajout est dessiné directement à la taille de la photo (jusqu'à 2 millions de pixels).
- **Installation du moteur et des modules IA** : on prévient que la qualité et la vitesse dépendent du matériel.
- **Rappel sur l'IA** (« L'IA n'est pas magique… ») dans Aide > Astuces et dans la fenêtre de calcul ; phrase déjà mise dans les README (français, anglais).

## Corrections

- **Agrandir l'image** : fines lignes répétées (trame de l'IA) retirées ; herbe lointaine plus effacée par l'agrandissement.

- **Agrandir l'image** : l'herbe et les autres matières sombres de l'ajout étaient effacées (aplat lisse) ; elles sont gardées, et l'ajout reprend la force de matière de la photo.

## À mettre à jour le jour de la publication

- [ ] Numéro de version (`pixane\__init__.py`) selon la règle A.B.C., et **ESSAI = False** (le fichier publié ne doit pas
      avoir « essai » dans son nom). Juste après la publication : numéro suivant et ESSAI = True.
- [ ] README.md et README.en.md, liste « Ce que Pixane sait faire » (écrite à la main).
- [ ] Recopier le guide dans les README : `.venv\Scripts\python outils\readme.py`.
- [ ] FEUILLE_DE_ROUTE : ligne « Dernière version d'essai ».
- [ ] Issue n°1 « Feuille de route » sur GitHub (`gh issue edit 1 -R pixane-suite/photo`) : Ajouté récemment, En
      cours, Prévu.
- [ ] Notes de version (« ## Nouveautés », « ## Corrections ») à partir des listes ci-dessus, sans pied « Generated
      with Claude Code ».
- [ ] Installateur, push, release GitHub, ligne au JOURNAL ; puis vider ce carnet.
