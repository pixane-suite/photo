# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.35.0** (16/12/2026, GitHub pixane-suite/photo v0.35.0, version normale, signée : pixane-maj.json + .sig).
Installateur 0.36.0 refait le 19/12/2026, **pas encore publié** (accord et signature de Christophe à demander).
Prochain installateur : **numéro supérieur à 0.35.0**, sinon la mise à jour ne sera pas proposée.

## Nouveautés

- **Piloter Pixane Photo par un assistant IA** (Claude Code, Claude Desktop, MCP) : case dans Préférences > Intelligence artificielle (décochée au départ), « Copier le texte d'installation » ; 25 outils (lire et regarder l'image, sélection, recadrer, taille, rotation, réglages, filtres, calques, texte, outils IA, annuler, exporter) ; panneau « Changements de l'assistant » avec Garder / Tout refuser. Seulement sur cet ordinateur, avec une clé tirée au hasard.
- **Effacer / Récupérer le fond plus rapide à l'écran** : la première proposition s'affiche dès qu'elle est prête (environ 2 minutes au lieu de 4 sur une carte de 8 Go), la suivante se calcule pendant qu'on regarde.
- **Qualité maximale** de Récupérer le fond / Effacer (Qwen-Image-Edit Q8, 22 Go) : proposée dans les Préférences seulement avec une carte graphique de 16 Go et plus ; jamais choisie en automatique.

- **Assistant IA branché en un clic** : IA > Ouvrir Claude Code (déjà branché), Préférences > Brancher à Claude Code / à Claude Desktop, case « Brancher aux assistants IA » dans l'installateur.
- Pastilles **Moteur IA** et **Assistant IA** colorées en entier : grise (non connecté), orange qui clignote (démarrage, connexion), verte (prêt / connecté), rouge (problème).
- **Occupation du PC** au milieu de la barre du bas : jauges en couleur CPU, GPU, VRAM, RAM (Affichage > Afficher l'occupation du PC).
- **Codex, Gemini CLI et LM Studio branchés en un clic** (Préférences > IA, et case de l'installateur), en plus de Claude Code et
  Claude Desktop ; README et guide : liste des assistants qui peuvent piloter le logiciel.

## Corrections

- Mise à jour automatique : un assistant IA resté ouvert ne la bloque plus.

- Effacer une personne sur un cheval, un vélo, une moto… : les deux sont enlevés dès le premier passage (le cheval restait, un second calcul était nécessaire : 7 à 8 minutes au lieu de 2).
- Fond refait : plus de fines rayures dans le grain (le grain d'un bardage ou d'un mur à rainures était recopié sur le sable ou le sol).
- Qwen-Image-Edit : la consigne négative, inutile, n'est plus calculée (environ 10 s de gagnées par Effacer).
