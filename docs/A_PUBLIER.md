# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.29.0** (29/11/2026, GitHub pixane-suite/photo v0.29.0, version normale).
Les installateurs fabriqués depuis portent le numéro 0.30.0 avec la marque « essai » (demandée par Christophe le 29/11/2026) :
la 0.30.0 publiée sera proposée comme mise à jour à qui a un essai.

## Nouveautés
- **Barre d'accès rapide personnalisable** (Affichage > Personnaliser la barre d'accès rapide…, ou clic droit) : ajouter les commandes les plus utilisées, les ranger, séparateurs, retour par défaut (même principe dans Pixane Video et Motion) ; une icône pour chaque commande des menus (218 dessinées), la barre ne montre que les icônes, le nom s'affiche en passant la souris dessus.
- Journal de bord de la Suite (Aide > Ouvrir le dossier des journaux) : ce que fait le logiciel, ses erreurs, et en cas de plantage ou de fenêtre figée, où il en était ; un fichier par jour, gardé 14 jours, rien n'est envoyé.

- Mises à jour signées : une nouvelle version ne s'installe toute seule que si elle porte la signature de l'auteur de la Suite Pixane (pixane-maj.json + .sig, vérifiés par Windows).
- **Récupérer le fond** (Maj+F, menu IA) : enlève un objet ou une personne et retrouve ce qu'il cachait (Qwen-Image-Edit-2511, module facultatif de 26 Go, Apache-2.0) ; remis exactement en place, ombre au sol enlevée, grain de la photo reposé. « Supprimer les personnes » s'en sert quand il est installé.
- **Récupérer le fond sans sélection** : l'IA repère le texte (titres, noms), les personnes et les objets ; une fenêtre les montre et l'on coche ce qu'il faut enlever (« Garder seulement le fond » : tout, personne principale comprise ; « Je choisis » : un clic sur chaque chose à enlever, pour un paysage) ; ce qui n'est pas coché est protégé. Repérage du texte PP-OCRv4 (4,7 Mo, Apache-2.0) téléchargé à la première utilisation.
- **Effacer sur du texte** posé sur une image : si Récupérer le fond est installé, les lettres sont bouchées avec les couleurs voisines puis Qwen-Image-Edit repeint les taches (plus de lettres ni de fantôme).
- **Récupérer le fond sans sélection** : le sujet principal est toujours proposé, et le dictionnaire des objets cherchés passe de 15 à 118 mots (véhicules, bateaux, animaux, mobilier urbain, plage, Noël, meubles non cochés au départ…) ; la fenêtre d'attente prévient que ce repérage prend 2 à 3 minutes.
- **Aperçus zoomables** : les aperçus d'image des fenêtres (choix des éléments, filigrane, impression, redresser, document…) se zooment à la molette, se déplacent en glissant, double-clic pour l'image entière.
- **PC avec 16 Go de mémoire vive** : sous 24 Go, le moteur IA démarre en mode « mémoire réduite », l'installation propose la version légère de Qwen-Image-Edit pour Récupérer le fond (Q3_K_M, 5 Go de moins) et un message prévient avant Récupérer le fond que le calcul peut être long ; réglages dans Édition > Préférences > Intelligence artificielle (mémoire, version, prévenir) et case dans l'installateur.
- **Modifier une forme déjà faite** (outil Formes ou Plume) : côtés, creux de l'étoile et arrondi des coins changés après coup (la forme reste à sa place) ; clic sur le contour pour ajouter un point, Ctrl+clic ou Suppr pour en enlever un, Alt+clic pour passer un point d'angle en courbe ou l'inverse ; l'outil Formes tire aussi les points.
- **Objet dynamique** (Calque > Objet dynamique) : réglages et filtres modifiables après coup sur un calque (cacher, rouvrir avec leurs valeurs, changer l'ordre, supprimer) ; les pixels d'origine suivent sans perte quand on déplace, redimensionne ou tourne ; gardé dans le .piximg.
- **Actions plus complètes** : elles enregistrent aussi la sélection (tout, désélectionner, inverser), les calques (nouveau, dupliquer, fusionner, aplatir) et des outils IA (sélectionner le sujet, supprimer l'arrière-plan, Upscale, réduire le bruit), rejoués aussi dans le Traitement par lot.

## Corrections

- Grande série d'essais sur 43 pochettes et vignettes (08/12/2026), tous les outils IA :
  - Agrandir : un titre près du bord n'est plus prolongé en faux mots dans l'ajout (le texte est caché à l'IA puis remis tel quel) ; la couture ne passe plus dans les lettres ; « Fond prolongé » est proposé même avec un titre près du bord.
  - Effacer, Remplir (sans texte) : une zone qui coupe un titre ne fait plus inventer de faux mots (les morceaux de lettres sont bouchés avant l'IA).
  - Coloriser : la couleur est posée sur toute l'image (seul le visage était colorisé, le reste restait gris) ; la lumière et les détails restent ceux de la photo ; tons de peau naturels demandés (une joue devenait verte).
  - Changer la lumière : le résultat choisi est posé en entier ; une proposition où l'IA a recomposé l'image (recadrée, titre perdu) est écartée, pour Coloriser aussi.
  - Sélectionner / Remplacer le ciel : un titre posé sur le ciel n'est plus pris (entier ou à moitié) ; le creux de ses lettres prend le nouveau ciel.
  - Supprimer les personnes : une consigne par personne envoyée à l'IA (un groupe de 4 restait en place et le décor changeait derrière lui).
  - Retouche portrait : peau plus naturelle au réglage de départ (pores et grain gardés, plus d'effet cireux).
  - Flou selon la profondeur : les titres posés sur la photo restent nets (ils étaient floutés avec le décor).
  - Restaurer les visages flous : un visage de profil, ou que l'IA ne refait pas fidèlement (tache floue, musicien flou au fond), est laissé tel quel (GFPGAN y inventait des yeux, une bouche, une barbe pailletée).
  - Nouveau fond : un titre posé sur la photo part avec l'ancien fond (des morceaux restaient, complétés en faux mots) ; plus de main ou de bras inventé qui flotte dans le nouveau fond.
  - Retouche du visage, « Sourire naturel » : un sourire discret (c'était un grand sourire de publicité, qui changeait un peu le visage).
  - Maquillage et Retouche du visage : le teint de la peau est gardé (une peau foncée devenait très claire) ; seules les couleurs du maquillage sont posées ; une photo en noir et blanc reste en noir et blanc (l'IA colorisait la peau).
  - Récupérer le fond sans sélection : un titre réuni par l'IA avec un morceau de décor (pris pour un « tram ») n'est plus proposé comme objet (le bord du cadre de la photo ondulait).
  - Récupérer le fond sans sélection : un titre pris par l'IA pour un objet (« Bryan » vu comme un véhicule) est quand même enlevé (il restait tel quel).
  - Récupérer le fond et Supprimer les personnes : une personne ou un objet coché que l'IA a gardé (ou redessiné à sa place) est repéré dans le résultat, et un autre essai est fait automatiquement.
  - Récupérer le fond : un grand objet tenu (une guitare en travers) est enlevé avec la personne (il restait flotter seul).
  - Récupérer le fond sans sélection : ce qui prolonge une personne (ailes, flèches, accessoires vus par le détourage) part avec elle (des morceaux restaient flotter).
  - Récupérer le fond sans sélection : un texte posé sur un fond uni (noir, blanc, aplat) est remplacé par le fond prolongé, sans IA (l'IA y inventait de faux mots ou des photos).
  - Remplir (IA) : l'espace vide entre deux images d'un même calque, sélectionné, est maintenant rempli (il restait transparent).
  - Réduire le bruit : proposition « Naturel » en premier (un peu du grain gardé : plus de peau cireuse).
  - Netteté (IA) : la photo devient vraiment plus nette (avant, RealESRGAN la nettoyait sans gagner de détail).
- Mémoire : le moteur IA décharge les gros modèles quand on passe de l'un à l'autre (Effacer puis Récupérer le fond, par exemple) ; avant, il les gardait tous et un PC de 32 Go pouvait saturer.
- Supprimer les personnes : les personnes gardées ne sont plus touchées (ni ombre ni fondu), même collées à une personne effacée.
- Effacer sur du texte : plus de voile rose ni de liseré à la place des lettres ; sélection un peu élargie pour prendre le bord adouci des lettres.
- Lettres sombres à contour clair ou à ombre claire (grands titres) : les lettres sont prises en entier, même quand le contour est coupé par endroits ou que la lettre est ouverte (C).
- Récupérer le fond : l'ombre au sol n'est plus cherchée autour du texte (un fond coloré derrière un titre était effacé).
- Récupérer le fond : un reste de l'objet au bord de la zone ne teinte plus le fond refait.
- Récupérer le fond sans sélection : les éléments éloignés sont refaits chacun dans leur propre morceau d'image (plus net, surtout sur une petite image) ; plusieurs personnes enlevées d'un coup (Qwen n'en enlevait qu'une) ; un objet tenu (guitare, sac…) part avec la personne ; seuls texte, personnes, véhicules, animaux et chantier sont cochés au départ ; les objets non cochés ne découpent plus la zone refaite (contours et restes) ; le cadre d'un logo ne laisse plus de rectangle ; la neige fine n'est plus refaite en gros tirets ; le même mot repéré deux fois n'est plus proposé deux fois. L'ombre ou le reflet trouvé avec un objet est enlevé en entier (le bas du reflet d'un bateau restait) ; un cadre blanc uni autour de la photo reste propre ; un petit objet à côté (affiche) n'est plus rogné. Le reflet d'un bateau (ou l'ombre d'un véhicule) que la recherche ne voyait pas est trouvé sous lui ; au bord de la zone, le fond refait est recalé sur la photo (vagues, planches) et fondu en proportion de la taille de l'image : plus de coupure nette. Le fond refait garde le piqué et le grain de la photo (plus de fond trop doux sur une petite image, plus de texture « vermiculée ») ; un texte posé sur un faux objet (lettres prises pour une barrière ou un avion) est bien enlevé ; une affiche ou un cadre posé à côté reste intact. Une proposition où l'IA a laissé une tache floue à la place du texte enlevé est refaite automatiquement une fois.
- Moteur IA : un calcul fini pouvait être annoncé « arrêté sans résultat » (le résultat n'était pas encore rangé).
- Récupérer le fond sans sélection : un titre en lettres fantaisie pris pour une personne était gardé ; une voiture contenant un reflet pris pour une personne n'était pas proposée ; la silhouette d'un bateau lue comme du texte était redessinée ; un texte posé sur une personne gardée reste enlevé.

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
