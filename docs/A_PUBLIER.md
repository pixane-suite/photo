# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.31.0** (11/12/2026, GitHub pixane-suite/photo v0.31.0, version normale, signée : pixane-maj.json + .sig).
Les installateurs fabriqués depuis portent le numéro 0.32.0, sans la marque « essai » (demande de Christophe, 12 et
13/12/2026) : **publier sous un numéro supérieur (0.32.1)**, sinon la mise à jour ne sera pas proposée sur son PC.

## Nouveautés

- **Regarder l'image pendant un calcul** : zoom et déplacement possibles, la fenêtre d'attente se met dans un coin.
- **Réduire / agrandir / fermer** sur les fenêtres de travail (propositions, réglages, filtres, listes).
- **Sélection de texte, case « Avec la lueur »** : la lueur autour des lettres est prise dans la sélection avec sa transparence, même très large
  ou faible ; copiée sans le décor derrière, elle garde un vrai halo sur une autre image.
- **Puissance de l'IA** (Préférences) : minimum, normal ou maximum, au choix, avec avertissement ; commune à la Suite,
  change tout de suite.

## Corrections

- **Effacer un objet : plus d'objet inventé à la place** (un autre vélo, un autre fauteuil) ni de fantôme : quand Récupérer
  le fond est installé, Effacer prend sa méthode. Les objets voisins restent ; si un des objets choisis est resté, il est
  enlevé à son tour. Plus long (4 à 7 minutes, environ 9 dans ce cas). Rien ne change sans ce module ou sur un PC avec peu de mémoire.
- **Récupérer le fond : façade ou rue couverte d'enseignes** : plus de grandes plaques grises ni de rayures ; moins de faux
  mots à la place des textes enlevés. Des restes et des zones floues sont encore possibles quand il y a beaucoup d'enseignes.
- **Récupérer le fond : grand titre d'affiche** : plus de tache unie à sa place.
- **Récupérer le fond : objet voisin coupé net** (panneau rond, bandeau, assiette) ou pris pour une ombre (autre fauteuil,
  serviettes) : il reste entier.
- **Récupérer le fond : morceaux oubliés entre les personnes enlevées**, couture visible et lignes coupées au bord.
- **Récupérer le fond : petits points dans un ciel ou du sable** : un oiseau ou un caillou n'est plus recopié avec le grain.
- **Récupérer le fond : photo en noir et blanc** : la partie refaite n'est plus teintée.
- **Effacer, Remplir sans texte, Déplacer un objet : fond refait bien plus net**. Une trace floue restait à la place de
  l'objet, surtout s'il était fin (poteau, roue) ; pavés, herbe et murs gardent maintenant leur matière.
- **Récupérer le fond : panneaux et étiquettes gardés intacts** : un texte écrit sur un panneau de couleur unie est effacé
  avec la couleur du panneau, sans IA ; le panneau garde sa forme exacte (l'IA le redessinait de travers).
- **Récupérer le fond : morceau de titre oublié** quand un autre texte, juste à côté, était sur un fond uni.
- **Récupérer le fond : personne au premier plan vraiment enlevée**. Avec des passants derrière, l'IA enlevait les passants
  et gardait la personne ; elle était alors effacée par un remplissage flou. Le décor est maintenant refait par l'IA.
- **Récupérer le fond : beau résultat rejeté par erreur**. Le bord de la zone refaite, ou un objet sombre enlevé devant un
  fond sombre, passait pour un élément encore là : calcul refait, fond flou, une seule proposition. Environ un tiers de
  temps en moins sur ces photos.
- **Récupérer le fond : lignes tordues** près d'un petit morceau oublié au milieu de ce qu'on enlève (barre, trace).
- **Récupérer le fond : partie refaite granuleuse ou adoucie** : la matière d'un feuillage ou du goudron était prise pour le
  grain de la photo et posée sur des surfaces lisses (panneau, barrière) ; les bords refaits restent maintenant nets.
- **Récupérer le fond : symbole sur un panneau** effacé avec la couleur du panneau, comme les lettres.
- **Récupérer le fond : panneau, lampadaire ou tableau non coché** abîmé par l'IA : cette proposition est écartée s'il y en
  a une meilleure.
- **Récupérer le fond sans sélection : liste d'éléments plus juste** : la note de confiance de l'IA est prise en compte ; les
  objets qui n'existent pas (avion, bateau, chariot élévateur…) ne sont plus cochés, ni le plus souvent proposés ; chaque
  élément garde son nom le plus sûr. Avertissement avant le calcul si presque toute l'image est cochée, et mention
  « imparfaite, à vérifier » quand aucune proposition n'est propre.
- **Fusionner des calques de tailles différentes** : le résultat garde la taille du plus grand ; ce qui dépasse de la
  feuille n'est plus coupé (fusion avec le calque du dessous ou de plusieurs calques choisis).
- **Effacer, Remplir, Agrandir : plus de faux mots ni de personnage inventé** : chaque proposition est relue ; des
  lettres écrites par l'IA dans la zone (quand elle coupe un titre : « CHU9987 ») ou dans l'ajout d'Agrandir, et un
  personnage dessiné à la place de ce qu'on efface, sont refaits par LaMa ; rien ne change hors de la zone.
- **Récupérer le fond sans sélection** : une personne que l'IA garde même au 2e tirage (une danseuse), ou un morceau
  d'elle redessiné à sa place (la main d'un archer), est effacé en dernier recours par LaMa, sur le morceau seulement ;
  de même pour un petit objet coché laissé tel quel (l'arc et la flèche de l'archer).
- **PC à court de mémoire pendant un gros calcul** : avant de charger Flux ou Qwen, Pixane Photo vérifie la mémoire
  libre ; si elle manque, il vide le moteur commun (modèles laissés par un autre logiciel ou une session précédente)
  puis fait une courte pause ; si le moteur calcule pour Pixane Video ouvert en même temps, Photo attend la fin.
- **Texte repéré** (Récupérer le fond, Effacer sur un texte, Agrandir) : un petit « mot » vu sur un objet net (les clés
  d'une guitare sous un titre) n'est plus pris en entier.
- **Récupérer le fond : texte sur une couleur unie** (même un petit panneau) : la couleur est prolongée sous les lettres,
  sans IA ; plus de léger contour, d'ombre pâle oubliée ni de bavure sur le panneau voisin
  quand une personne est enlevée d'un fond uni. Si tout ce qui est coché est dans ce cas, le résultat est posé tout de
  suite, sans charger le gros modèle (Ctrl+Z pour annuler).
- **Agrandir : photo posée dans un cadre** (bord noir ou blanc inventé par l'IA) : proposition écartée s'il y en a
  une autre.
- **Effacer, Récupérer le fond : lueur autour des lettres** (néon, lueur externe) : sa largeur est mesurée et elle part
  avec les lettres choisies, même pour un titre stylisé ; celle des lettres voisines pas choisies reste.
- **Agrandir : titres près du bord coupés** : le haut d'un titre n'est plus pris pour un bord abîmé à redessiner ; un vrai
  cadre ou un bord flou est toujours proposé.
- **Mémoire rendue après un calcul** : quand il reste moins de 8 Go libres, le moteur IA vide ses modèles une demi-minute
  après le dernier calcul (ils gardaient plus de 20 Go).
- **Texte aux lettres très espacées** (« g o n n a », un sous-titre fin) : mieux repéré ; les lettres isolées de la
  même couleur et de la même taille, sur le même fond, sont prises avec le mot.
- **Plantage possible en fermant une fenêtre** : le réglage « glisser sur un nom » lisait des noms déjà détruits.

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
