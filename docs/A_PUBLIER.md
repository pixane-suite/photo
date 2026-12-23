# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.36.0** (19/12/2026, GitHub pixane-suite/photo v0.36.0, version normale, signée : pixane-maj.json + .sig).
Prochain installateur : **numéro supérieur à 0.36.0**, sinon la mise à jour ne sera pas proposée.

## Nouveautés

- **Effacer : halo d'un néon** pris tout seul dans la sélection (fond sombre ; un objet voisin reste dehors).
- **Agrandir une photo très granuleuse** : l'IA reçoit la photo débruitée (plus de formes inventées ni de taches
  floues dans le grain), grain remis dans l'ajout. **Upscale de toute l'image** (menu, Actions, lot) : débruitage
  avant, grain remis après, comme pour un calque.
- **Police semblable** : les polices Google épaisses (Raleway 800, Inter 800…) mieux retrouvées.

- **Ouvrir avec** : Pixane Photo proposé dans « Ouvrir avec » de l'Explorateur pour les images (JPG, PNG, SVG, PSD…),
  sans devenir le programme par défaut (case « .piximg » de l'installateur).

- **Ajouter une police…** (Fichier, et bouton + du panneau Texte) : .ttf, .otf, .ttc ou directement le .zip téléchargé.
- **Assistant IA : 16 outils de plus** (39 en tout). Il travaille calque par calque : transformer un calque (comme Ctrl+T),
  Upscale d'un seul calque remis aux proportions de l'image, taille de la zone de travail, modifier un texte (espacement
  des lettres, interligne, alignement), supprimer / monter / descendre / renommer un calque, importer une image comme
  calque, copier un calque vers une autre image, formes, polices installées, voir une zone à 100 % ou un calque seul. Et
  les outils IA du menu : Agrandir l'image (outpainting), Remplir, Modifier avec une consigne, Coloriser, Netteté,
  Sélectionner le ciel, Supprimer les personnes.
- **Assistant IA : il choisit lui-même parmi les propositions** des outils IA (Effacer, Récupérer le fond, Remplir,
  Agrandir, Modifier avec une consigne, Coloriser, Netteté, Upscale d'un calque) : il les voit toutes, vérifie à 100 %, garde la plus
  propre ou en demande d'autres / des variantes (outils view_proposal, pick_proposal, more_proposals,
  cancel_proposals ; « choose: user » pour laisser choisir l'utilisateur). Nouvelle règle de travail : les outils de
  Pixane Photo d'abord ; s'ils ne suffisent pas, ses propres moyens, résultat remis comme calque (annulable).

- **Assistant IA : enregistrer en projet et fermer une image** (save_project, close_image) pour traiter une série
  d'images ; vider une sélection (layer clear) ; il peut regarder l'image pendant un calcul de l'IA ; la fenêtre des
  propositions n'apparaît qu'une fois toutes prêtes (« l'assistant IA choisit ») ; ai_fill texture (continuer le fond
  sans poser d'objet) ; paramètres des filtres décrits (noms anglais acceptés) ; prévenu quand une police n'a pas la
  graisse demandée (Montserrat sans Bold).
- **Fond granuleux** (Effacer, Remplir) : grain d'à côté remis dans les propositions trop lisses, et proposition
  « Texture d'à côté (sans IA) ». Agrandir l'image : grain remis dans l'ajout.
- **Upscale** : petits textes agrandis nettement (plus redessinés par l'IA) ; image granuleuse débruitée avant, grain
  remis après.

- **Calque SVG vectoriel** : un SVG glissé sur la photo (ou importé par l'assistant) garde son dessin et reste net à
  toutes les tailles (Ctrl+T), avec style de calque ; gardé dans les projets .piximg.
- **Style de calque « Extrusion 3D »** (titres « 3D » de dessin animé) et style tout prêt « Titre 3D ».
- **Assistant IA : titres** : contour, ombre, fond arrondi, texte courbé ou sur une ligne (add_text / edit_text) ;
  nouvel outil layer_style (tous les styles de calque) ; draw_shape : rectangle arrondi (rayon), étoile, polygone,
  flèche, remplissage et contour de couleurs différentes ; import_layer d'un SVG en calque vectoriel.
- **Récupérer un lettrage…** (menu Calque, et outil de l'assistant IA) : un titre ou un logo de l'image devient un calque
  SVG net à toutes les tailles, à la même place ; sans IA, rien d'inventé.
- **Outil Marque** : entourer un défaut, avec une note, pour le montrer à l'assistant IA (rien n'est ajouté à l'image).
- **Aperçu en petit** (menu Fenêtre) : l'image à la taille d'une vignette (Emby, Plex, liste de vidéos, pochette).
- **Upscale : Part de l'original** (mélange avec l'agrandissement simple) ; taches de couleur inventées retirées.
- **Bord de bombe ou de fusain** (Filtres > Peinture) : contour irrégulier et gouttelettes pour un texte, un logo, un SVG.
- **Fond prolongé** proposé bien plus souvent (titre, cadre ou disque près du bord), grain sans motif répété, ni traînée
  ni lueur.

## Corrections

- **Agrandir** : une proposition où l'IA a collé une autre image à côté de la photo (au lieu de la prolonger) est écartée,
  ou marquée « imparfaite, à vérifier » s'il n'y a pas mieux.

- **Outil Déplacer** (souris, flèches, plusieurs calques) : un calque SVG, de forme, de pinceau ou un objet dynamique le
  reste (avant : il devenait une image et était flou à l'agrandissement suivant).
- **Aligner, Répartir pendant un Ctrl+T pas encore validé** : la transformation est gardée, et le calque reste vectoriel.
- **Assistant IA** : son relais ne bloque plus le dossier de travail (Windows refusait de le supprimer ou de le renommer).
- **Ctrl+T sur un calque SVG, de forme ou de pinceau** : l'aperçu est net dès que la souris est lâchée, comme le
  résultat validé (avant : flou et en escalier jusqu'à Entrée).
- **Ctrl+T pas encore validé** : si l'assistant IA (ou une autre commande) modifie l'image à ce moment-là, le calque
  n'est plus remplacé pour de bon par l'aperçu en pixels, même avec Annuler. L'assistant valide d'abord la transformation.
- **Assistant IA** : read_state signale une transformation en cours, et n'annonce plus « svg » un calque dont les pixels
  ont été changés.
- **Effacer, Remplir sur un fond lisse** : plus de liseré (fine ligne plus sombre ou plus claire) ni de cadre autour de la
  zone refaite par l'IA : là où l'IA déborde de la sélection, le fond d'origine est remis, et la marche de ton est
  mesurée en suivant la pente d'un dégradé.
- **Agrandir** : plus de « carré flou » à côté d'une photo coupée par le bord (la couleur de la photo n'est plus
  étalée dans l'ajout) ; « Fond prolongé » n'est plus proposé quand un objet touche le bord (il était étiré en
  traînée), et il ne recopie plus de morceaux d'objets sombres en miroir.
- **Lisse (sans IA)** : grain beaucoup trop fort quand un bout d'objet restait près de la sélection (le C d'un logo).
- **Double-clic sur un .piximg** avec Pixane Photo déjà ouvert : ouvert dans un nouvel onglet de la fenêtre ouverte, au
  lieu d'une deuxième session de Pixane Photo (signalé par Christophe).

- **Effacer, Remplir** : proposition **Lisse (sans IA)** sur un aplat, un dégradé ou un papier (taches brunes et carrés
  pixelisés de l'IA sur un dégradé numérique) ; **raccord de ton** de chaque proposition au bord de la zone (rectangle
  effacé plus sombre que l'extérieur).
- **Agrandir** : « Fond prolongé » aussi sur un fond presque uni (papier crème scanné), avec la matière du bord ; bord
  assombri par le scan corrigé ; l'assistant IA est prévenu de ne décrire que le décor (sinon des sosies, des bras).

- **Assistant IA, textes** : un nouveau texte part d'un style neutre, et plus du dernier style du panneau Texte (un
  espacement serré y collait les mots d'une police cursive : « MachineGunKelly's ») ; largeur des lettres (width_scale) ;
  read_state donne la police, la taille, l'espacement et la largeur des textes ; angle de l'extrusion mieux expliqué.
- **Agrandir, Remplir** : les négations de la description (« no people », « sans texte ») sont retirées : l'IA les lisait
  comme une demande (épis de maïs et personnage inventés dans un fond noir). « Fond prolongé » (sans IA) proposé aussi sur
  un bord sombre qui n'est pas uni.

- **Effacer une ligne de texte** : les lettres d'une ligne voisine à 1 ou 2 px ne sont plus mordues.

- **Assistant IA** : une demande envoyée pendant qu'une autre travaille (calcul de l'IA, fenêtre ouverte) reçoit tout
  de suite « Pixane Photo est occupé par… » au lieu de rester bloquée derrière (relais à plusieurs connexions).

- **Effacer / Récupérer le fond sur une photo noir et blanc** : ce que l'IA refait reste gris (un contour bleu-vert
  pouvait rester au bord de la zone, vu en 16 bits avec plusieurs rectangles).
- **Assistant IA** : Agrandir prolonge un calque qui ne couvre pas l'image (pochette carrée dans du 16:9) jusqu'aux
  bords, sans agrandir l'image (fill_canvas) ; avec du vide autour du calque, les marges demandées sont justes.
- **Assistant IA, textes** : plus jamais gras par défaut (une police Light + Bold sortait en gras) ; graisse précise
  (weight : light, medium… ou 100 à 900), graisses d'une police (list_fonts family), hauteur des capitales (cap_height),
  « size » expliquée (taille du corps).

- **Assistant IA** : une action IA longue (calcul puis choix de l'utilisateur) n'est plus abandonnée après 15 minutes ni
  relancée une deuxième fois ; l'assistant attend jusqu'à 1 heure.

- **Ctrl++ / Ctrl+-** zooment à l'endroit de la souris, comme la molette (avant : au milieu).
- **Zoom à la souris** dans la fenêtre de choix du résultat : toujours à l'endroit exact du curseur, même quand l'image est
  plus étroite que la zone (avant : ramenée au milieu).
- **Ouvrir Claude Code** : toujours dans le même dossier (réglable dans les Préférences), plus dans celui de la dernière
  image ouverte ; il retrouve ainsi sa mémoire et ses conversations.
- **Fichier réécrit par un autre programme** : Pixane prévient avant de l'écraser en enregistrant ; avec des changements en
  cours, « Non » est le choix proposé ; plus de rechargement d'un fichier encore en cours d'écriture ; un fichier illisible
  ne fait plus fermer la photo ; elle garde la place de son onglet.
- **« Modifié »** : revenir à l'état enregistré avec Annuler ou Rétablir enlève la marque.
- **SVG très détaillés** : les tracés de plus de 10 000 points environ n'étaient pas dessinés, sans message ; ils le sont.
- **Enregistrer** : nouvel essai automatique (2 secondes) quand Windows tient le fichier un instant (« Accès refusé »).
- **Assistant IA** : reload_image (recharger), cancel_proposals arrête aussi un calcul en cours, read_state dit où en est le
  calcul (busy) et si le fichier a changé (changed_on_disk), close_image dit quelle image est montrée, open_image ne dit plus
  « Could not open » pour l'image déjà montrée, erreur claire pour un SVG qui ne dessine rien.
