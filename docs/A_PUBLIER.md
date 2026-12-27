# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de chrypox, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.38.0** (26/12/2026, GitHub pixane-suite/photo v0.38.0, version normale, signée : pixane-maj.json + .sig).
Wiki ouvert le même jour (guide et questions, pages fabriquées par `outils/wiki.py`) ; README court.

## Nouveautés

- **Fichier d'un autre logiciel** (.xcf, .ai, .psb, .abr, .atn…) ouvert ou glissé : un message explique quoi faire, à la place d'une erreur
  technique.
- Guide (Astuces), questions et astuce pendant les calculs, FR / EN : fichiers d'autres logiciels (Adobe, GIMP, Krita, DaVinci Resolve…) qui marchent ou non.

## Optimisations

(rien pour l'instant)

## Corrections

- **Crash test** (27/12/2026 : un robot, tests/singe.py, clique et tape au hasard) ; défauts trouvés et corrigés :
- Image trop grande (Nouvelle image, Taille de l'image, Zone de travail) : un message, à la place d'une photo vide puis d'un plantage.
- Bouton « retour » de la souris pendant la fenêtre Style du calque, ou Ctrl+Z pendant un trait : ne dérègle plus la photo.
- Photos d'un ou deux pixels de haut ou de large : tous les filtres, la fluidité, l'échelle d'après le contenu, Nettoyer un document marchent.
- Double exposition, panorama, changer le fond : un fichier abîmé donne un message clair.
- Fermeture sans plantage caché ; sept commandes sans icône en ont une.
- La place de la fenêtre et des panneaux est gardée aussi après un arrêt brutal (elle ne l'était qu'à la fermeture normale).
