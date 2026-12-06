# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.29.0** (29/11/2026, GitHub pixane-suite/photo v0.29.0, version normale).
Les installateurs fabriqués depuis portent le numéro 0.30.0 avec la marque « essai » (demandée par Christophe le 29/11/2026) :
la 0.30.0 publiée sera proposée comme mise à jour à qui a un essai.

## Nouveautés

- Mises à jour signées : une nouvelle version ne s'installe toute seule que si elle porte la signature de l'auteur de la Suite Pixane (pixane-maj.json + .sig, vérifiés par Windows).
- **Récupérer le fond** (Maj+F, menu IA) : enlève un objet ou une personne et retrouve ce qu'il cachait (Qwen-Image-Edit-2511, module facultatif de 26 Go, Apache-2.0) ; remis exactement en place, ombre au sol enlevée, grain de la photo reposé. « Supprimer les personnes » s'en sert quand il est installé.

## Corrections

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
