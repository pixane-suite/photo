# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.36.0** (19/12/2026, GitHub pixane-suite/photo v0.36.0, version normale, signée : pixane-maj.json + .sig).
Prochain installateur : **numéro supérieur à 0.36.0**, sinon la mise à jour ne sera pas proposée.

## Nouveautés

- **Ajouter une police…** (Fichier, et bouton + du panneau Texte) : .ttf, .otf, .ttc ou directement le .zip téléchargé.
- **Assistant IA : 16 outils de plus** (39 en tout). Il travaille calque par calque : transformer un calque (comme Ctrl+T),
  Upscale d'un seul calque remis aux proportions de l'image, taille de la zone de travail, modifier un texte (espacement
  des lettres, interligne, alignement), supprimer / monter / descendre / renommer un calque, importer une image comme
  calque, copier un calque vers une autre image, formes, polices installées, voir une zone à 100 % ou un calque seul. Et
  les outils IA du menu : Agrandir l'image (outpainting), Remplir, Modifier avec une consigne, Coloriser, Netteté,
  Sélectionner le ciel, Supprimer les personnes (fenêtre des propositions : c'est l'utilisateur qui choisit).

## Corrections

- **Assistant IA** : une action IA longue (calcul puis choix de l'utilisateur) n'est plus abandonnée après 15 minutes ni
  relancée une deuxième fois ; l'assistant attend jusqu'à 1 heure.

- **Ctrl++ / Ctrl+-** zooment à l'endroit de la souris, comme la molette (avant : au milieu).
- **Zoom à la souris** dans la fenêtre de choix du résultat : toujours à l'endroit exact du curseur, même quand l'image est
  plus étroite que la zone (avant : ramenée au milieu).
