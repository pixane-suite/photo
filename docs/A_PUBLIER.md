# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de chrypox, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.38.0** (26/12/2026, GitHub pixane-suite/photo v0.38.0, version normale, signée : pixane-maj.json + .sig).
Wiki ouvert le même jour (guide et questions, pages fabriquées par `outils/wiki.py`) ; README court.

## Nouveautés

- **Écran d'accueil** : les 100 derniers fichiers en vignettes (10 avant), à faire défiler ; les projets déjà rangés à côté complètent la liste.
  En haut, une ligne « Favoris et plus utilisés » (clic droit sur une vignette pour les favoris).
- **Fichier d'un autre logiciel** (.xcf, .ai, .psb, .abr, .atn…) ouvert ou glissé : un message explique quoi faire, à la place d'une erreur
  technique.
- Guide (Astuces), questions et astuce pendant les calculs, FR / EN : fichiers d'autres logiciels (Adobe, GIMP, Krita, DaVinci Resolve…) qui marchent ou non.

## Optimisations

- Écran d'accueil : les vignettes sont lues en arrière-plan, la fenêtre ne se fige plus sur un disque lent ou réseau.

## Corrections

- **Annuler un calcul IA** n'arrête plus que ce calcul : celui d'un autre logiciel de la Suite, sur le même moteur, continue. S'il est
  arrêté d'ailleurs, un message le dit (avant : « Erreur pendant le calcul. » sans explication).
- **Crash test** (27/12/2026 : un robot, tests/singe.py, clique et tape au hasard) ; défauts trouvés et corrigés :
- Image trop grande (Nouvelle image, Taille de l'image, Zone de travail) : un message, à la place d'une photo vide puis d'un plantage.
- Bouton « retour » de la souris pendant la fenêtre Style du calque, ou Ctrl+Z pendant un trait : ne dérègle plus la photo.
- Photos d'un ou deux pixels de haut ou de large : tous les filtres, la fluidité, l'échelle d'après le contenu, Nettoyer un document marchent.
- Double exposition, panorama, changer le fond : un fichier abîmé donne un message clair.
- Fermeture sans plantage caché ; sept commandes sans icône en ont une.
- La place de la fenêtre et des panneaux est gardée aussi après un arrêt brutal (elle ne l'était qu'à la fermeture normale).
- **Remplacer le ciel** : plus de double contour autour des personnes et des bâtiments (l'IA rend une image un peu zoomée : elle est remise
  exactement en face de la photo avant de poser le ciel).
- **Coloriser** : plus de liseré de couleur au bord des formes (arbres, ballon, personnes) ni de couleurs à côté de leur place (même cause).
- **Retouche du visage et Maquillage** : plus de halo clair autour de la tête ni de taches sur les vêtements (même cause).
- **Effacer un gros titre sur un dégradé** : plus de taches de couleur à la place des lettres, le fond se prolonge en douceur.
