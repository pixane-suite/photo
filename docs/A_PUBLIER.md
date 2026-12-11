# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.30.0** (10/12/2026, GitHub pixane-suite/photo v0.30.0, version normale, signée : pixane-maj.json + .sig).
Les installateurs fabriqués depuis portent le numéro 0.31.0 avec la marque « essai » :
la 0.31.0 publiée sera proposée comme mise à jour à qui a un essai.

## Nouveautés

## Corrections

- **Moteur IA commun à la Suite** : Pixane Photo et Pixane Video partagent un seul moteur IA, tenu par un petit gardien.
  Fermer l'un des logiciels ne coupe plus le moteur à l'autre ; le moteur s'arrête quand le dernier logiciel Pixane se
  ferme, même s'il plante (avant, un moteur pouvait rester ouvert et occuper plusieurs Go de mémoire jusqu'au
  redémarrage du PC).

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
- [ ] **Signature** : après l'installateur, `signer-version.cmd` (dans D:\clone adobe premier, choix 2 = Photo) puis joindre
      `pixane-maj.json` et `pixane-maj.json.sig` (publication\installateur) à la release, avec l'installateur.
- [ ] Installateur, push, release GitHub, ligne au JOURNAL ; puis vider ce carnet.
