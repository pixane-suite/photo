<p align="center"><img src="installateur/images/logo-159.png" alt="Pixane Photo" width="128"></p>

# Pixane Photo

**Français** · [English](README.en.md)

Fait partie de la **[Suite Pixane](https://github.com/pixane-suite)** : des logiciels gratuits qui se ressemblent et partagent le même moteur IA. Pixane Photo s'appelait simplement « Pixane » jusqu'à la version 0.22.0.

Éditeur photo gratuit pour Windows, avec de la retouche par intelligence artificielle **qui tourne entièrement sur votre PC**. Interface en français et en anglais.

**Pour qui ?** Pixane Photo est pensé pour celles et ceux qui débutent en retouche photo, ou qui en ont peu l'expérience : les outils vont à l'essentiel, l'IA se charge du travail difficile et l'aide explique chaque réglage pas à pas. Pixane Photo n'a pas la prétention de remplacer des programmes comme Photoshop, GIMP ou Krita, qui restent la référence pour un travail poussé : il veut rendre la retouche accessible à tous.

> **Aucune IA en ligne.** Pixane Photo n'envoie jamais vos photos sur Internet : toutes les actions IA tournent sur votre ordinateur, avec des modèles installés sur votre disque. Pas de compte, pas d'abonnement, pas de limite. Internet sert seulement à télécharger le moteur IA une fois ; ensuite, Pixane Photo marche même sans connexion.
>
> **L'IA de Pixane Photo travaille sur votre ordinateur, pas en ligne dans le cloud.** Un service payant, qui calcule sur de gros serveurs, sera souvent plus rapide : un peu d'attente, c'est le compromis que Pixane vous propose. En échange, c'est gratuit et vos photos restent chez vous. Plus votre ordinateur est puissant, surtout la **carte graphique** et sa mémoire, plus le travail va vite et meilleur peut être le résultat (l'IA peut alors utiliser une version de meilleure qualité). Voir [Configuration](#configuration).
>
> **L'IA n'est pas magique** : c'est petite retouche après petite retouche que l'on obtient un bon résultat.

## Ce que Pixane Photo sait faire

**Retouche par IA** (plusieurs propositions à chaque fois : vous choisissez la meilleure, comme dans Photoshop ; l'IA travaille sur le calque choisi, et lui seul ; le résultat y va, sans déborder de la sélection, ou dans un nouveau calque si vous préférez ; Annuler remet tout comme avant)
- **Effacer** un objet : on peint dessus, l'IA le fait disparaître et reconstruit le fond ; pour un titre, **« Seulement les lettres »** : le vêtement ou le visage derrière n'est pas réinventé
- **Remplir** une zone : l'IA invente ce qui va le mieux à cet endroit (avec ou sans texte)
- **Agrandir l'image** au-delà de ses bords (outpaint) : l'IA prolonge le décor, à la taille de la photo, raccordé sans couture visible et sans personnage inventé (case pour en accepter) ; elle refait aussi les bords abîmés (liseré, cadre, bord flou, détectés d'office) ; pour un fond uni, une proposition « Fond prolongé » sans IA ; une **description** facultative guide ce qui est ajouté (l'IA peut l'écrire elle-même) ; 1 à 3 propositions au choix, **mélanger** deux propositions, ou **Fond seul** sans IA
- **Upscale** : augmenter la définition (×1,5 à ×4), en version rapide ou plus nette (détails redessinés) ; petits visages protégés
- **Partir de celle-ci** : une proposition presque bonne ? L'IA en fait des variantes (réglage Proche ↔ Libre), au lieu de tout recommencer
- **Supprimer** (J) : un coup de pinceau sur un petit défaut (fil, tache, poussière), il disparaît au lâcher ; **Effacer d'un clic** : un clic sur un objet suffit
- **Fond propre** (uni, dégradé, grain) : effacé **sans aucune trace**, halo des lettres compris, avec la proposition « Fond uni » sans IA
- **Déplacer un objet** : l'IA refait le fond derrière lui ; **Remplacer un texte** de la photo par un autre, dans une police semblable
- **Supprimer l'arrière-plan** et **Sélectionner le sujet** en un clic
- **Réduire le bruit** (grain, défauts JPEG) et **Netteté** (flou léger)
- **Restaurer une vieille photo** (rayures, taches, plis, grain), en gardant ses couleurs ou en la **colorisant**
- **Modifier avec une consigne** : on sélectionne, on écrit « remplace le texte « X » par « Y » », « change la couleur de… » : l'IA le fait dans le style de l'image (fond transparent gardé pour un texte ou un logo) ; consignes en français avec le **traducteur** facultatif, qui tourne sur le PC (traduction en moins d'une seconde)
- **Créer une image d'après un texte** (Flux Schnell) : nouvelle image ou nouveau calque, 5 formats
- **Ciel** : sélectionner, remplacer (6 ciels, bord affiné entre les branches) ; **Coloriser** ; **Changer la lumière** (8 lumières) ; choix sur des vignettes d'exemple
- **Flou selon la profondeur** : un clic sur ce qui reste net, pinceaux pour corriger l'IA
- **Supprimer les personnes** (l'IA les trouve, vous cochez celles à effacer), **Retouche portrait** (peau lissée en gardant le grain, yeux, dents)
- **Récupérer le fond** (Qwen-Image-Edit, module facultatif) : enlève un objet ou une personne et retrouve ce qu'il cachait, ombre au sol comprise ; **sans sélection** : l'IA repère le texte, les personnes et les objets, vous cochez ce qu'il faut enlever
- **Visages** : **restaurer les visages flous** (GFPGAN), **fluidité des visages** (yeux, visage, nez, sourire), **retouche du visage** (sourire, regard, âge…) et **maquillage**
- **Changer les vêtements**, **nouveau fond** (12 décors ou votre description, ou une autre photo), **recadrage conseillé** (règle des tiers, carré, 4:5, 16:9)
- Durée de chaque calcul **mesurée sur votre PC** et affichée ; **avant / après** utilisable pendant le calcul

**Sélection**
- Rectangle, ellipse, lasso (libre, par points, **magnétique**), pinceau et gomme de sélection ; ajouter / retirer avec Maj / Alt ; **masque rapide** (Maj+Q)
- **Sélection d'objet** et **sélection rapide** par IA (SAM 3.1), **baguette magique** réglable en glissant, **sélection de texte** (un cadre autour d'un titre : les lettres seules, traits fins compris)
- **Améliorer le contour** pour les cheveux, poils et bords flous ; agrandir, réduire, adoucir, inverser
- **Plage de couleurs** ; **Plume** (tracés en lignes et en courbes, vers une sélection ou une forme)

**Calques, comme dans Photoshop**
- Visibilité, opacité, verrou, ordre (boutons ou **glisser à la souris**), fusion, aplatir, pixelliser ; **chercher un calque** par son nom
- Plusieurs calques choisis à la fois (Ctrl+clic, Maj+clic) ; **aligner**, **répartir**, retourner, grouper, depuis la **barre d'accès rapide**
- Les pixels qui dépassent de la feuille sont gardés (**Tout faire apparaître**)
- **17 modes de fusion**, **masques de calque**, **masque d'écrêtage** (une photo dans les lettres d'un texte), **groupes**, **calques de réglage** et **calques de remplissage** (couleur, dégradé, motif) modifiables à tout moment
- **Harmoniser avec l'arrière-plan** : un objet collé prend la lumière de la photo
- **Styles de calque** non destructifs : ombre portée (dont ombre réaliste), ombre au sol en perspective, ombre interne, lueurs, contours multiples, biseau, incrustations couleur, dégradé (plusieurs couleurs) et motif ; 24 styles tout prêts (dont **texte 3D**), styles enregistrés ; **extrusion 3D** ; **Matière 3D** (pierre, métal, or, bois…)
- **Objet dynamique** : réglages et filtres modifiables après coup sur un calque, pixels d'origine gardés quand on le déplace, l'agrandit ou le tourne

**Outils**
- Recadrer, pinceau de couleur, **crayon**, **pinceau mélangeur**, peinture en **symétrie**, tampon, **pinceau correcteur**, **outil Pièce**, **yeux rouges**, gomme de calque, déplacer (aussi aux flèches du clavier)
- **Pipette**, **loupe**, **règle** (avec Redresser), **rotation de la vue** ; **déformation de la marionnette**
- **Pinceaux à forme** comme dans Photoshop et Krita : 235 pinceaux et 87 motifs livrés, **17 styles prêts** (crayon, fusain, aquarelle, huile, bombe…), import des pinceaux Photoshop (.abr), GIMP et Krita ; taille jusqu'à 5000 px, rotation, réglages complets (espacement, angle, dispersion, texture, double pinceau…) et **pression de la tablette**
- **Dégradé à plusieurs couleurs** avec un **éditeur comme Photoshop** (points de couleur et d'opacité, dégradés tout prêts et enregistrés), vu **en direct** pendant qu'on le tire ; sur un texte, il se pose sur les lettres (le texte reste modifiable)
- **Motifs** : pot de peinture, Remplir avec un motif, **tampon de motif**, style Incrustation de motif (motifs Photoshop .pat, GIMP, Krita, images)
- **Pot de peinture**, **formes modifiables** (rectangle, ellipse, ligne, flèche, étoile, polygone, **par points**, **main levée**) ; côtés, creux de l'étoile, arrondi et points **modifiables après coup**
- **Calque de pinceau modifiable** : couleur, taille, opacité, forme du pinceau changées après coup, tous les traits sont redessinés
- **Pinceaux de retouche** : Densité − / +, Éponge, Goutte d'eau, Netteté, Doigt, Pinceau d'historique
- **Texte modifiable, comme dans Photoshop** : police, taille, couleur, contour, ombre, fond, rotation, crénage, casse, exposant, ligatures, texte en cadre (justifié, césure), texte vertical, **déformation** (arc, drapeau, vague…), **texte sur un tracé**, **style par lettre**, glyphes, styles de texte
- **Orthographe** (français, anglais) et **rechercher / remplacer** dans les textes ; **ajouter une police** (.ttf, .otf ou .zip)
- **Récupérer un lettrage** : un titre ou un logo de l'image devient un calque vectoriel net à toutes les tailles ; **calques SVG** gardés vectoriels ; **copier la matière d'un logo** (chrome, or, craie…) sur un autre texte, sans IA
- **Marque** : entourer un défaut, avec une note, pour le montrer à l'assistant IA
- **Trouver une police semblable** : on sélectionne les lettres d'un titre, Windows lit les lettres, Pixane Photo cherche parmi les polices installées (et, si vous le voulez, 1 960 polices gratuites Google Fonts) celles qui lui ressemblent le plus
- Règles, repères, grille et magnétisme ; panneau **Nuancier** (.aco Photoshop, .gpl GIMP)

**Réglages et filtres**
- Réglages de l'image avec bouton **Auto** (luminosité, contraste, saturation, teinte, température, netteté)
- **Niveaux**, **Courbes**, **Balance des couleurs**, **Noir et blanc** (avec virage sépia), **Vibrance**, **Filtre photo**, **Mélangeur de couches**, **Courbe de transfert de dégradé**, **Remplacer la couleur**, Négatif, Seuil, Postérisation
- Filtres : flou gaussien, flou de mouvement, **flou radial**, **flou de l'objectif**, **flou de surface**, réduction du bruit, netteté, vignette, **Fluidité**, **correction de l'objectif**, **ajouter du grain**, **adoucir les bords du calque**
- **Effets créatifs** : rétro (demi-teinte, VHS, pellicule, pixel art), peinture (aquarelle, huile, crayon, bande dessinée, **bord de bombe**), lumière (reflet d'objectif, rayons, fuites de lumière), effet miniature, bordures et cadres ; **couleurs d'une autre image**
- Taille de l'image, **taille de la zone de travail**, pivoter, retourner, redresser, **mise à l'échelle d'après le contenu** (changer les proportions sans écraser le sujet) ; transformer un calque (taille, rotation, **perspective**, **distordre**, **déformation**), **sans perte** en réduisant puis réagrandissant (comme un objet dynamique) ; **recadrage en perspective**
- **Actions** : enregistrer une suite de réglages et de filtres, la rejouer d'un clic, aussi sur tout un dossier ; elles enregistrent aussi la sélection, les calques et des outils IA
- Mode **couleurs RVB** ou **niveaux de gris**
- **16 bits par couche** (65 536 nuances par couleur : dégradés et réglages forts sans cassures), avec **tramage** au retour en 8 bits ; **32 bits par couche (HDR)** : couleurs plus claires que le blanc, exposition de l'aperçu, **Virage HDR** ; les pinceaux travaillent dans la profondeur de l'image

**Créer**
- **Collage de photos**, **panorama**, **GIF animé** (un calque = une image), **photo d'identité** (formats officiels, planche 10 × 15 cm), **vectoriser** (SVG)
- **Coller en perspective** (sur un mur, un écran), **double exposition**, **nettoyer un document photographié** (redressé, fond blanc), **plans de travail** exportés d'un coup, **filigrane** à l'export

**Fichiers**
- **Nouvelle image** avec 34 formats tout prêts (pochettes CD et vinyle, Spotify, livres, Amazon KDP, réseaux sociaux, A4, affiches…), unités (px, cm, mm, pouces, points, picas), résolution, **fond perdu** et **zone de sécurité** pour l'impression
- **Exporter pour l'impression en CMJN** (TIFF, PDF, JPEG ; profils de Windows comme Coated FOGRA39) et **aperçu à l'écran** des couleurs imprimées
- JPG, PNG, TIFF, WebP, **AVIF**, **SVG** (ouvrir net à la taille voulue ; enregistrer textes et formes en tracés), BMP, **RAW des appareils photo** (Canon, Nikon, Sony, DNG, Fujifilm…, développés en 16 bits) ; PNG, TIFF et PSD en **16 bits** ; images **HDR** **.exr** (OpenEXR), **.hdr** et TIFF en **32 bits** ; **PSD** (Photoshop) avec calques, groupes, masques, modes et styles ; `.piximg` (projet Pixane Photo, tout reste modifiable) et `.ora` (Krita, GIMP)
- **Plusieurs photos ouvertes** dans des onglets, chacune avec son Annuler
- **Enregistrement automatique** et récupération après un plantage
- **Exporter pour le web** (JPEG, WebP, AVIF, PNG ; taille, qualité, poids affiché, informations personnelles enlevées)
- **Traitement par lot** d'un dossier entier (réduire, réglage auto, upscale IA, arrière-plan, format, action enregistrée)
- **Imprimer** (Ctrl+P) : papier, orientation, taille réelle ou remplir la page, aperçu
- **Nouvelle image depuis le presse-papiers** ; **Exporter sous** (une copie dans un autre format, la photo ouverte ne change pas)
- Annuler / Rétablir (100 étapes, réglable) avec panneau Historique et **instantanés** nommés (aussi avec les boutons retour / suivant de la souris) ; fichiers récents ; **photo suivante / précédente du dossier**

**Confort**
- Interface en **français** et en **anglais** (langue de Windows par défaut), **traduisible par chacun dans sa langue** (classeur Excel à remplir, essayé tout de suite) ; **police et taille du texte** au choix
- **Piloter Pixane Photo par un assistant IA** (**Claude, Codex, Gemini CLI, LM Studio** branchés en un clic ; **Cursor, VS Code avec Copilot** et autres assistants compatibles MCP, à la main) : il regarde la photo et la retouche, chaque changement peut être gardé ou refusé ; **IA > Ouvrir Claude Code** l'ouvre déjà branché
- **Occupation du PC** (processeur, carte graphique, mémoires) en bas de la fenêtre
- **Barre d'accès rapide personnalisable** ; aperçus des fenêtres **zoomables** ; **journal de fonctionnement** sans rien de personnel et **Signaler un bug** (fiche GitHub préparée, rien n'est envoyé tout seul) ; réglages adaptés aux **PC de 16 Go**
- **Taille de l'interface** réglable de 75 % à 200 % (petits écrans, écrans 4K), aussi dans l'installateur ; taille des icônes des outils
- Thème clair ou sombre, couleur d'accent de Windows ; guide intégré avec recherche (F1) ; **Préférences** (Ctrl+,)
- **Panneaux déplaçables** et **espaces de travail**, panneaux **Navigateur**, **Info**, **Deuxième image** et **Aperçu en petit** (taille d'une vignette), écran d'accueil, **plein écran** (F11)
- **Rechercher une commande** (Ctrl+F), **raccourcis clavier** personnalisables, **barre contextuelle**, **menu rapide** (clic droit), réglage en glissant sur un nom, **comparer avant / après**
- **Mises à jour en un clic** (sur demande ou au démarrage) : téléchargées, vérifiées, installées dans le même dossier ; **signées par l'auteur** et vérifiées avant d'être installées
- Installateur qui vérifie le PC et télécharge lui-même le moteur IA (ComfyUI et les modèles), avec reprise après coupure ; avec un ComfyUI déjà installé, seulement ce qui lui manque

![Pixane Photo : texte en arc sur un paysage, panneau Intelligence artificielle à droite](docs/screenshots/pixane-2k-fr.png)

## Configuration

| | Minimum | Conseillé |
|---|---|---|
| **Système** | Windows 10 ou 11, 64 bits | Windows 11, 64 bits |
| **Carte graphique** | NVIDIA, **8 Go** de mémoire (par exemple RTX 3060 Ti, 3070, 4060) | NVIDIA RTX, **12 Go ou plus** (par exemple RTX 3060 12 Go, 4070, 4080, 4090) |
| **Mémoire vive** | 16 Go (les actions Flux sont alors lentes) | **32 Go** |
| **Disque** | 35 Go libres pour le moteur IA | 60 Go libres (avec les options), sur un SSD |
| **Processeur** | 4 cœurs récent | 6 cœurs ou plus |

Pixane Photo a été testé sur une **RTX 3060 Ti (8 Go) avec 32 Go de mémoire vive** ; le minimum est une estimation. **Sans carte NVIDIA**, Pixane Photo s'ouvre et retouche normalement (calques, texte, réglages, filtres, export…), mais les actions IA ne marchent pas.

**Durées mesurées sur ce PC d'essai** (une carte plus puissante va plus vite) :

| Action | Durée |
|---|---|
| Sélection d'objet, sélection rapide | environ 1 seconde |
| Supprimer l'arrière-plan, Supprimer (J), Réduire le bruit | quelques secondes |
| Netteté (IA) | 15 à 20 secondes |
| Remplir, Agrandir l'image | environ 1 minute par proposition |
| Effacer | environ 2 minutes (4 à 7 avec la méthode de Récupérer le fond) |
| Upscale net | 20 à 30 secondes par morceau de 1024 px |
| Restaurer une vieille photo | environ 2 minutes par proposition |
| Modifier avec une consigne | 2 à 3 minutes par proposition |

## Télécharger

**[Pixane Photo pour Windows](../../releases/latest)** (installateur 64 bits, `Pixane-Photo-Setup-<version>-64bits.exe`).

L'installateur vérifie la carte graphique et la place libre, puis propose de télécharger le moteur IA depuis les sites officiels (GitHub, Hugging Face) : **21,5 Go**, environ 31 Go sur le disque. Deux options facultatives : **Flux Schnell** pour « Upscale net » (11,8 Go) et **Flux Kontext** pour « Restaurer une vieille photo » et « Modifier avec une consigne » (11,9 Go), avec le **traducteur** français → anglais (290 Mo, Apache-2.0). Les modèles Flux Fill et Flux Kontext sont sous licence **FLUX.1 [dev] non commerciale** : il faut l'accepter pour les installer.

**ComfyUI déjà installé ?** Pixane Photo l'utilise tel quel : pas de second ComfyUI, rien n'est retéléchargé en double. Au premier démarrage, Pixane Photo regarde ce qui lui manque (extensions, modèles d'IA) et propose de télécharger **seulement ça**, avec la liste, la taille et la licence de chaque élément. Tout est rangé dans les dossiers de votre ComfyUI (même un dossier de modèles partagé), sans rien remplacer ni effacer. S'il a déjà tout, rien n'est téléchargé.

> **Message « Windows a protégé votre ordinateur » :** Pixane Photo est gratuit et n'est pas signé, car un certificat de signature est payant chaque année. Windows affiche donc ce message tant que le programme n'est pas assez connu. Cliquez sur **Informations complémentaires**, puis sur **Exécuter quand même**. Vérifiez que le fichier vient bien de cette page ; son empreinte SHA-256 est donnée avec chaque version.

Pour demander une fonction ou signaler un problème : ouvrez une [« Issue »](../../issues) sur la page GitHub de Pixane Photo ; pour une question, les [Discussions](../../discussions). Voir [`CONTRIBUTING.md`](CONTRIBUTING.md).

## À l'origine de ce projet (Pourquoi et comment ?)

J'utilisais Photoshop et j'appréciais beaucoup son IA générative : effacer un objet, remplir une zone, agrandir une image… Elle réussissait presque à chaque fois. Mais je ne voulais plus payer l'abonnement.

J'ai essayé les solutions gratuites, comme Krita avec son extension d'IA : les résultats étaient très aléatoires, l'inverse de ce que j'avais connu. J'ai donc créé **Pixane Photo**, d'abord pour mon usage personnel : un éditeur simple, avec des réglages de l'IA choisis et testés pour réussir au premier essai, qui tourne entièrement sur le PC.

### Une totale transparence avec vous :

Je tiens à être 100 % honnête avec tout le monde : **je ne suis pas programmeur et je ne parle pas d'autre langue que le français**.

> **« Je ne suis pas développeur : c'est une IA qui a tapé l'essentiel du code, moi j'ai donné les idées. Si ça ne vous convient pas, à vous de vibe coder la vôtre ! »**

Pour mener à bien **Pixane Photo**, je me suis fait aider par l'intelligence artificielle **Claude Code** : elle m'a accompagné tout au long du projet, pour transformer mes idées en programme et pour préparer la version anglaise, afin que le logiciel soit accessible au plus grand nombre.

Le programme est partagé ici tel quel, de bon cœur, dans le seul but d'être utile. Il est entièrement gratuit, mais comme vous pourrez le lire dans la section Licence ci-dessous, il reste protégé pour garantir qu'il ne soit jamais commercialisé.

Bienvenue à tous les futurs utilisateurs de Pixane Photo !

## Aide : guide et questions

Toute l'aide est dans le **[wiki de Pixane Photo](../../wiki/Home)** :

- **Guide** : [Avant de commencer, configuration](../../wiki/Avant-de-commencer) · [La fenêtre](../../wiki/Fenetre) · [Ouvrir et enregistrer](../../wiki/Ouvrir-et-enregistrer) · [Se déplacer dans la photo](../../wiki/Se-deplacer) · [Sélectionner](../../wiki/Selectionner) · [Les actions IA](../../wiki/Actions-IA) · [Les calques](../../wiki/Calques) · [Le texte](../../wiki/Texte) · [Recadrer, peindre, retoucher](../../wiki/Recadrer-peindre-retoucher) · [Réglages de l'image](../../wiki/Reglages) · [Taille, rotation, transformer](../../wiki/Menu-Image) · [Astuces](../../wiki/Astuces) · [Raccourcis clavier](../../wiki/Raccourcis) · [Matériel et licences](../../wiki/Materiel-et-licences) ;
- **[Questions fréquentes](../../wiki/Questions-frequentes)**.

Le même guide est dans le logiciel, avec une recherche : **Aide > Guide de Pixane Photo**.

## Aidants

Merci aux personnes qui aident Pixane Photo. Chaque personne dont la traduction est ajoutée y figure d'office.

<!-- aidants -->
*Personne pour l'instant : envie de traduire Pixane Photo dans votre langue ? Voir
[Comment traduire Pixane Photo dans ma langue ?](../../wiki/Questions-frequentes#comment-traduire-pixane-photo-dans-ma-langue-)*
<!-- /aidants -->

## Développer

Il faut Python 3.11 et [uv](https://github.com/astral-sh/uv).

- `uv venv` puis `uv pip install -e .` : prépare l'environnement.
- `Pixane Photo.bat` (ou `.venv\Scripts\python -m pixane photo.jpg`) : lance Pixane Photo.
- `construire-installateur.bat` : fabrique l'installateur (il faut [Inno Setup 7](https://jrsoftware.org/isdl.php)).
- `tests\essai_*.py` : essais automatiques (ils ne touchent pas à vos réglages).
- `outils\wiki.py <dossier>` : fabrique les pages du wiki depuis `docs`.

| Dossier | Rôle |
|---|---|
| `pixane` | Le programme (PySide6) : fenêtre, canevas, calques, texte, recettes d'IA, liaison avec ComfyUI |
| `installateur` | Installateur Inno Setup |
| `docs` | Guides, feuille de route, licences des éléments tiers |
| `tests` | Essais automatiques |

## Licence

![Licence Pixane : gratuit, non commercial, modifiable](logo/licence/licence-pixane.png)

Pixane Photo est publié sous la **Licence Pixane 1.3**, commune à tous les logiciels de la Suite Pixane — © 2026 Georges Christophe (chrypox). Le texte complet, seul à faire foi, est dans le fichier [`LICENSE`](LICENSE) (traduction anglaise : [`LICENSE.en.txt`](LICENSE.en.txt)). En résumé :

- **Gratuit** : utilisation libre et gratuite, aussi en entreprise et en interne ; interdit de le vendre, le louer ou l'intégrer dans une offre payante.
- **Partage** : copie et partage gratuits, avec la licence et le nom de l'auteur.
- **Modifications permises** : chacun peut modifier Pixane Photo, publier sa version modifiée (« fork ») ou réutiliser son code, à condition de garder le nom de l'auteur, d'indiquer que la version est modifiée, et de la publier sous la même licence : elle reste donc gratuite et non commerciale.
- **Corrections** : proposées par une « Issue » (ticket) ou une demande de fusion ; l'auteur les intègre, en créditant leur auteur.
- **Droits d'autrui** : un élément qui ne respecterait pas une licence ou vos droits ? Écrivez à admin@chrypox.be.

Le moteur IA (ComfyUI) et les modèles d'IA ne sont pas inclus dans Pixane Photo : ils restent sous leur propre licence, et le modèle **Flux.1 Fill [dev]** est sous licence non commerciale. Liste complète : [`docs/LICENCES_TIERS.md`](docs/LICENCES_TIERS.md).

**Règle de conduite** : [CODE_OF_CONDUCT.md](https://github.com/pixane-suite/.github/blob/main/CODE_OF_CONDUCT.md) · **Sécurité** (signaler une faille) : [SECURITY.md](https://github.com/pixane-suite/.github/blob/main/SECURITY.md) — communes à toute la Suite Pixane.
