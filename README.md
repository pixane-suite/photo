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

## Guide

Ce qui suit est le guide complet. C'est le même texte que le fichier `docs\GUIDE.md` livré avec le programme et affiché dans sa fenêtre **Aide > Guide de Pixane Photo** (avec une recherche ; **F1** l'ouvre sur les raccourcis).

<!-- guide -->
## 1. La fenêtre

| Zone | Rôle |
|---|---|
| **Barre du haut** | Ouvrir, Enregistrer, Annuler / Rétablir, réglages de l'outil choisi (taille, Nouvelle / Ajouter / Retirer…), zoom |
| **Outils (à gauche)** | Main, Déplacer, outils de sélection, outils de retouche, Recadrer, Texte. Un petit triangle sur un bouton = plusieurs outils : **clic droit** (ou clic maintenu) pour choisir |
| **Panneau « Texte » (à gauche)** | Réglages du texte, visible avec l'outil Texte (voir chapitre 7) |
| **Onglets (au-dessus de la photo)** | Un onglet par photo ouverte (dès qu'il y en a deux) ; un point « • » marque une photo modifiée |
| **Règles** | En haut et à gauche de la photo, en pixels (Affichage > Règles, Ctrl+R) |
| **Photo (au centre)** | La photo ; la zone sélectionnée apparaît en rouge transparent |
| **Panneau « Intelligence artificielle » (à droite)** | Effacer, Remplir, Agrandir l'image, Upscale |
| **Panneau « Calques » (à droite, en dessous)** | Les calques de l'image (voir chapitre 6) ; onglet **Historique** à côté |
| **Barre d'état (en bas)** | Pastille **Moteur IA** (orange qui clignote : il démarre ; verte : prêt ; rouge : problème), occupation du PC, pastille **Assistant IA** (si elle est activée), taille de la photo |
| **Occupation du PC** | Au milieu en bas, quatre jauges mises à jour chaque seconde : processeur (**CPU**), carte graphique (**GPU**), mémoire vidéo (**VRAM**), mémoire (**RAM**). Vert jusqu'à 60 %, orange jusqu'à 85 %, rouge au-delà ; les chiffres en Go sont dans la bulle. Pour les masquer : **Affichage > Afficher l'occupation du PC** |

**Couleurs** : Pixane Photo prend la couleur d'accent choisie dans Windows (Paramètres > Personnalisation > Couleurs)
et suit le mode clair / sombre de Windows. Menu **Affichage > Thème** : *Comme Windows*, *Clair* ou *Sombre*.
Le bouton soleil / lune de la barre du haut bascule aussi entre clair et sombre.

**Langue** : Pixane Photo existe en **français** et en **anglais** (complets) ; d'autres langues, traduites par des
utilisateurs, s'ajoutent d'elles-mêmes à la liste avec leur part traduite (« Nederlands — 87 % ») : un texte qu'elles
n'ont pas encore s'affiche en anglais. Par défaut, il prend la langue de Windows s'il l'a, sinon l'anglais. Menu
**Affichage > Langue** (ou **Préférences > Affichage**) : *Comme Windows* ou une des langues ; Pixane Photo propose alors de redémarrer pour appliquer la langue (le moteur IA redémarre aussi,
environ 20 secondes). Les boutons standard (Oui / Non / Annuler, menu clic droit) suivent la même langue.
Les noms de calques déjà créés gardent leur langue d'origine. Guide en anglais : `docs\GUIDE_en.md` (affiché aussi
pour les autres langues, comme la licence).

**Traduire Pixane Photo dans votre langue**, sans savoir programmer : **Préférences > Affichage > Traduire Pixane
Photo dans une autre langue** (cliquez sur ce titre pour le déplier)
1. Choisissez votre langue, puis **Créer le fichier de traduction…** : un classeur Excel (.xlsx) à trois colonnes,
   Français, English et Traduction (sur fond jaune), qui s'ouvre aussi dans LibreOffice ou Google Sheets. Si la langue
   est déjà commencée, ce qui est fait est déjà dedans : vous complétez au lieu de repartir de zéro.
2. Remplissez la colonne **Traduction**. Gardez tels quels les repères entre accolades (**{n}**, **{nom}**…, remplacés
   par un nombre, un nom…) et le **&** qui souligne la lettre d'un menu ; laissez la première ligne comme elle est (elle
   garde le code de la langue, par exemple « (nl — Nederlands) »).
3. **Charger une traduction pour l'essayer…** : Pixane Photo relit le classeur, écarte les textes abîmés (un repère
   perdu, par exemple : il le dit), et propose de redémarrer. Votre langue s'affiche alors avec « (traduction en
   essai) », **sur ce PC seulement**. **Retirer les traductions en essai** revient aux langues livrées.
4. Envoyez le classeur en pièce jointe d'une **Issue** sur la page GitHub de Pixane Photo. Il sera ajouté dans une
   prochaine version, et vous figurerez d'office parmi les **aidants** (fenêtre « À propos » et page GitHub), sous le nom
   ou le pseudo que vous choisissez (jamais votre adresse e-mail). Un fichier à moitié rempli est utile aussi.
   Seul l'auteur ajoute les traductions au logiciel : la licence ne permet pas de diffuser une version modifiée sous un
   autre nom.

**Taille de l'interface** : menu **Affichage > Taille de l'interface** : de **75 %** (très compacte) à **200 %**.
Tout change ensemble : textes, icônes, boutons, panneaux. Ce pourcentage s'ajoute à la mise à l'échelle de
Windows : sur un petit écran de portable, choisissez 85 % ou 75 % pour gagner de la place ; sur un écran 4K,
125 % à 200 %. Pixane Photo propose de redémarrer pour l'appliquer (l'image ouverte est rouverte).
**Affichage > Taille des icônes des outils** (*Petites*, *Normales*, *Grandes*, *Très grandes*) change seulement la
barre des outils à gauche, tout de suite.

**Préférences** (menu **Édition > Préférences…**, Ctrl+,) : tous les réglages durables au même endroit : les
rubriques sont à gauche, la page choisie à droite (la fenêtre rouvre sur la dernière rubrique vue). Rien ne change avant
**OK** ; **Annuler** laisse tout comme avant. Les mêmes réglages restent dans les menus.
- **Affichage** : langue (avec **Traduire Pixane Photo dans une autre langue**, qui se déplie en dessous), thème,
  **police** et **taille du texte** (9 à 28 points ; police vide : Segoe UI, celle de Pixane), taille de l'interface,
  taille des icônes des outils, barre d'accès rapide, écart de la grille. La langue et la taille de l'interface changent
  au prochain démarrage (Pixane Photo propose de redémarrer) ; le reste, police et taille du texte comprises, tout de
  suite dans toutes les fenêtres. La police et la taille du texte changent les textes seulement ; la taille de
  l'interface agrandit tout (textes, icônes, boutons).
- **Fonctions installées** : *Recherche de police semblable*, *Orthographe et césure* et ses langues : les options
  choisies à l'installation, modifiables ici.
- **Intelligence artificielle** : *Mettre les résultats dans un nouveau calque*, *Agrandir l'image en pleine
  définition*, *Astuces pendant les calculs* ; **Puissance de l'IA** (*Minimum* : processeur et carte graphique limités, environ deux
  fois plus lent, le PC reste utilisable ; *Normal* : pleine vitesse, les autres logiciels passent d'abord ; *Maximum* : le
  plus rapide, les autres logiciels peuvent ramer ; le choix vaut aussi pour Pixane Video et change tout de suite, même
  pendant un calcul) ; **Mémoire du moteur IA** (automatique, normale ou réduite : la réduite
  est faite pour les PC avec 16 Go de mémoire vive) ; **Récupérer le fond** (version automatique, normale ou légère ; avec une carte graphique de 16 Go et plus, aussi
  **qualité maximale**, 22 Go de plus à télécharger, un peu plus lente) ;
  *Prévenir quand ce PC a peu de mémoire vive* ; le dossier du moteur IA et le bouton *Installer ou compléter le
  moteur IA…*. La mémoire et la version servent au prochain démarrage du moteur IA.
- **Enregistrement** : fréquence de la **copie de récupération** (toutes les 1, 3, 5 ou 10 minutes, ou jamais) et
  **dossier des images** proposé pour ouvrir et enregistrer ; **Annuler (Ctrl+Z)** : nombre d'étapes que l'on peut
  annuler par image (**100** au départ, de 10 à 1000 ; plus il y en a, plus Pixane garde de mémoire).
- **Mises à jour** : *Vérifier les mises à jour au démarrage*, et un bouton pour chercher tout de suite.

**Moteur IA** : au démarrage, Pixane Photo lance l'IA (ComfyUI) en arrière-plan, sans fenêtre. Comptez environ
20 secondes. La pastille en bas à gauche passe au vert quand le moteur est prêt ; les actions IA sont grisées avant.

### Panneaux, espaces de travail et confort
- **Panneaux déplaçables** : attrapez un panneau par son titre pour le poser sur un autre bord, le laisser flottant
  ou le ranger en onglet avec un autre ; la petite croix le ferme. Menu **Fenêtre** : chaque panneau se montre ou se
  cache ; *Verrouiller les panneaux* les fige. La disposition est retrouvée au prochain démarrage.
- **Espaces de travail** (Fenêtre > Espace de travail) : *Essentiel*, *Retouche photo* (IA, Calques, Info,
  Navigateur), *Peinture* (Calques, Nuancier, Navigateur) ; *Enregistrer l'espace actuel…* garde votre disposition
  sous un nom ; *Revenir à la disposition d'origine*.
- **Nouveaux panneaux** (menu Fenêtre) : **Navigateur** (toute la photo en vignette, le cadre rouge montre la partie
  visible : cliquez ou glissez pour vous y rendre, glissière de zoom) ; **Info** (sous la souris : position, couleur
  en RVB, TSV et hexadécimal ; taille de la sélection et de l'image) ; **Deuxième image** (une autre photo ouverte,
  à côté, pour comparer ; *Même zoom* lui fait suivre le zoom de la photo) ; **Aperçu en petit** (l'image à la taille
  où elle sera vue : vignette d'une médiathèque comme Emby ou Plex, liste de vidéos, pochette, ou une autre taille ;
  un nom d'artiste trop petit s'y voit tout de suite, et l'aperçu suit chaque changement).
- **Écran d'accueil** : sans photo ouverte, *Nouvelle image*, *Ouvrir*, *Depuis le presse-papiers* et les fichiers
  récents en vignettes (un clic l'ouvre).
- **Rechercher une commande** (Édition, **Ctrl+F**) : tapez quelques lettres (« flou », « pivoter droite »,
  « lasso ») ; toutes les commandes des menus et les outils qui correspondent ; Entrée lance la commande choisie.
- **Raccourcis clavier…** (Édition, Ctrl+Alt+K) : changez le raccourci de n'importe quelle commande ou outil. Un
  raccourci déjà pris est retiré à l'autre commande (un message le dit) ; *D'origine* et *Tout remettre d'origine*.
- **Plein écran** : F11 (Fenêtre > Plein écran).
- **Barre contextuelle** (Affichage > Barre contextuelle) : une petite barre sur la photo avec les actions utiles du
  moment. Sous la sélection : Effacer, Remplir, Modifier, Contour, Inverser, Désélectionner ; sans sélection :
  Sujet, Sans arrière-plan, Agrandir, Upscale.
- **Menu rapide** : **clic droit** sur la photo : une roue avec vos 8 derniers outils et, au milieu, vos dernières
  couleurs ; un clic choisit. Échap ou clic à côté ferme.
- **Taille du pinceau à la souris** : **Alt + clic droit** glissé : vers la droite / la gauche, la taille ; vers le
  haut / le bas, la dureté (le rond s'affiche avec ses valeurs).
- **Régler en glissant sur un nom** : partout, le nom posé juste avant une case à chiffres ou une glissière (Taille,
  Opacité, Dureté, Rayon…) se règle en glissant dessus à gauche ou à droite (Maj : plus vite, Ctrl : plus fin) ; le
  curseur devient une double flèche.
- **Fichier changé ailleurs** : si un autre programme modifie le fichier d'une photo ouverte, Pixane propose de la
  recharger (en prévenant si vos changements seraient perdus). Si vous gardez votre version, il vous prévient encore
  avant de remplacer le fichier en enregistrant.

---

## 2. Ouvrir et enregistrer

- **Fichier > Ouvrir** (Ctrl+O) : JPG, PNG, TIFF, WebP, **AVIF**, **SVG**, BMP, les images **HDR** **.exr** (OpenEXR) et **.hdr**
  (Radiance), et les fichiers à calques **.piximg**, **.ora** et **.psd** (Photoshop).
  La photo est redressée selon son orientation d'appareil.
- **Double-clic sur un fichier** (un .piximg dans l'Explorateur) quand Pixane Photo est déjà ouvert : il s'ouvre dans
  un nouvel onglet de la fenêtre ouverte, qui passe au premier plan (pas de deuxième Pixane Photo).
- **Ouvrir avec** : dans l'Explorateur, clic droit sur une image (JPG, PNG, SVG, PSD…) > Ouvrir avec > Pixane Photo
  (case de l'installateur qui associe les .piximg ; Pixane Photo ne devient pas le programme par défaut des images).
- **Fichiers RAW** des appareils photo (Canon .CR2 / .CR3, Nikon .NEF, Sony .ARW, .DNG, Fujifilm .RAF, Olympus
  .ORF, Panasonic .RW2, Pentax .PEF…) : ils s'ouvrent comme une photo, développés avec la balance des blancs de
  l'appareil (bibliothèque LibRaw) ; retouchez ensuite avec les réglages (Niveaux, Courbes, Balance…). Le RAW
  n'est jamais remplacé : **Enregistrer** propose un autre fichier (JPG, ou .piximg s'il y a des calques).
- **SVG** (.svg, .svgz : logos, icônes) : c'est un dessin vectoriel, net à toutes les tailles ; Pixane Photo demande **à
  quelle taille** l'ouvrir, puis il devient une image en pixels. **Glissé sur une photo**, il devient un **calque SVG
  vectoriel** dont le grand côté fait la moitié de la photo : le dessin est gardé tel quel dans le calque, et il est
  redessiné **net à toutes les tailles** (Ctrl+T pour l'agrandir, le tourner, le déplacer ; l'aperçu est net
  dès que la souris est lâchée, avant même de valider). On peut lui donner un style
  de calque (contour, ombre, extrusion 3D…). Il reste vectoriel dans un projet **.piximg** et dans un enregistrement en
  SVG ; *Pixelliser* en fait une image ordinaire (pour le peindre ou le gommer). **Enregistrer** ne remplace jamais le
  dessin d'origine.
- **Enregistrer** (Ctrl+S), **Enregistrer sous** (Ctrl+Maj+S) :
  - **.piximg** (projet Pixane Photo) : le format de Pixane Photo. Garde **tout** : calques (noms, ordre, visibilité, opacité,
    verrou), **textes modifiables** et **styles de calque modifiables**. Proposé d'office quand l'image a plusieurs calques ou un texte.
  - **.ora** (OpenRaster) : pour **partager avec Krita ou GIMP** (format ouvert). Garde les calques, mais les
    textes y deviennent des images.
  - Bon à savoir : un .piximg est construit comme un .ora ; renommé en .ora, il s'ouvre aussi dans Krita ou GIMP.
  - **.psd** (Photoshop) : pour **travailler avec Photoshop**. Garde les calques (noms, ordre, visibilité,
    opacité, verrou) ; les textes y deviennent des images. Une photo ouverte depuis un PSD est proposée en PSD.
  - **PSD ouverts dans Pixane Photo** : RVB ou niveaux de gris, 8 ou 16 bits, avec les calques, les **groupes**, les
    **masques de calque**, les **modes de fusion** et les **styles** (ombre portée et interne, lueurs, contour,
    biseau, incrustations couleur et dégradé), qui restent modifiables. Pixane Photo ne reproduit pas les calques de
    réglage de Photoshop, les masques d'écrêtage, ni les groupes en mode « traverser » (ouverts en mode Normal) :
    un message le signale à l'ouverture, car l'aspect peut alors différer. Un PSD en CMJN s'ouvre aplati (un seul
    calque). Les grands documents .psb ne sont pas pris en charge.
  - **PSD enregistrés par Pixane Photo** : calques, groupes, masques et modes de fusion sont gardés ; les styles sont mis
    dans les pixels ; un calque de réglage devient un calque d'image (le résultat du réglage).
  - **.svg** : les calques de **texte** et de **forme** deviennent des tracés vectoriels, nets à toute taille (les textes
    ne sont plus modifiables, mais la police n'est pas nécessaire pour les voir). Les **photos** y sont mises en images.
    Un mode de fusion, un style, un masque d'écrêtage, un groupe ou un calque de réglage est mis en image **avec tout
    ce qui est dessous**. Pour transformer une photo ou un logo en tracés : *Image > Vectoriser*.
  - **JPG** (qualité 95), **PNG**, **TIFF**, **WebP**, **AVIF** (très léger, garde la transparence) : l'image **à plat** (ce que vous voyez, calques fusionnés).
    Un message le rappelle si l'image a plusieurs calques.
  Les informations de l'appareil (EXIF) et le profil de couleur sont conservés.
- **Annuler** (Ctrl+Z) / **Rétablir** (Ctrl+Y ou Ctrl+Maj+Z) : chaque retouche et chaque sélection peut être annulée
  (30 étapes). Les boutons **retour** et **suivant** de la souris (sur le côté) font la même chose.
- **Pendant un travail pas encore validé** (Transformer, cadre d'Agrandir, Recadrer) : Annuler (ou le bouton retour)
  défait **le dernier geste** de ce travail (ex. la rotation, en gardant la taille) ; arrivé au début, il abandonne
  le travail. Rétablir (ou le bouton suivant) refait le geste défait.
- **Panneau Historique** (onglet à côté de « Calques ») : la liste des étapes. Un clic sur une étape revient à ce
  moment-là ; un clic sur une étape plus bas refait les suivantes. Une nouvelle retouche efface les étapes « en avance ».
- **Fichier > Fichiers récents** : les 10 dernières images ouvertes ou enregistrées (*Effacer la liste* pour la vider).
- **Plusieurs photos à la fois** : *Ouvrir* accepte plusieurs fichiers d'un coup (Ctrl+clic ou Maj+clic dans la
  fenêtre), et on peut en glisser plusieurs sur Pixane Photo. Chaque photo a son **onglet** et son propre **Annuler**
  (Ctrl+Z ne touche que la photo affichée). Changer de photo : clic sur l'onglet, **Ctrl+Tab** / **Ctrl+Maj+Tab**.
  **Fichier > Fermer la photo** (Ctrl+W, ou la croix de l'onglet) demande d'enregistrer si besoin. Rouvrir une photo
  déjà ouverte revient simplement à son onglet.
- **Enregistrement automatique** : toutes les 3 minutes, chaque photo modifiée est copiée (calques, textes, styles,
  masques compris) dans `%LOCALAPPDATA%\Pixane\recuperation`, sans ralentir le travail. Si Pixane Photo se ferme mal
  (plantage, coupure de courant), il propose au démarrage suivant de **rouvrir ces copies** ; elles s'ouvrent
  « à enregistrer », avec le nom du fichier d'origine. Les copies sont effacées quand la photo est enregistrée ou
  fermée, et quand Pixane Photo se ferme normalement.
- **En cas d'erreur** : si une commande échoue, Pixane Photo l'affiche et la note dans
  `%LOCALAPPDATA%\Pixane\erreurs.log` (utile pour signaler le problème).
- **Aide > Journal de fonctionnement…** (`%LOCALAPPDATA%\Pixane\logs`) : ce que fait Pixane Photo, jour par jour.
  Toujours actif, il note l'essentiel : démarrage et fermeture (version, Windows, langue, processeur, mémoire, cartes
  graphiques), photos ouvertes et enregistrées, mises à jour, chaque message d'erreur affiché, les erreurs et les
  opérations de l'IA qui échouent. Si Pixane Photo **plante**, ou si sa fenêtre **ne répond plus** pendant 10 secondes,
  il y écrit où en était chacun de ses fils de calcul. Gardé **60 jours et 50 Mo** au plus. **Rien de personnel**, même
  dans le fichier : chemins, adresses (web, courriel, IP), noms entre guillemets, noms de fichiers, nom de votre compte
  et du PC sont remplacés par `<chemin>`, `<adresse>`, `<nom>` ; une photo est désignée par un repère anonyme
  (« image #3fa2 »). **Rien n'est envoyé** tout seul. La fenêtre montre les lignes, la plus récente en haut, les
  **erreurs en rouge** et le détail en gris, avec des cases par partie (programme, images, IA, mises à jour), **Détail
  technique**, **Erreurs seulement**, une période (aujourd'hui, 7, 30 ou 60 jours) et une recherche (Ctrl+F) ; elle suit
  les nouvelles lignes en direct, et une ligne choisie s'affiche en entier en bas.
  - **Mode dépannage** (case en bas, jusqu'à la fermeture de Pixane Photo) : note aussi chaque commande avec sa touche,
    son menu ou son bouton, la réponse donnée aux questions, la durée de chaque opération longue, la taille des photos
    ouvertes (jamais leur nom), les blocages de la fenêtre de plus d'1,5 seconde, la mémoire toutes les 5 minutes et, à
    l'activation, l'environnement et les réglages enregistrés. Sur une journée, le détail s'arrête à 25 Mo.
  - **Signaler un bug…** : prépare une fiche, en français ou en anglais selon la langue du logiciel (résumé, étapes
    pour reproduire, résultat obtenu et attendu, fréquence, environnement, réglages, journal replié : les lignes
    affichées, sinon les 30 dernières minutes), la copie dans le presse-papiers et ouvre la page « New issue » de
    GitHub avec la fiche dedans (si elle est trop longue, collez la fiche complète avec Ctrl+V). Vous relisez et
    cliquez vous-même sur « Create » (compte GitHub gratuit ; une Issue est visible par tous) : rien n'est envoyé sans
    vous.
- **Où voir ce qui s'est passé ?** Aide > Journal de fonctionnement, case **Erreurs seulement**. **J'ai trouvé un
  bug** : allumez le mode dépannage, refaites ce qui provoque le problème, puis **Signaler un bug…**.
- **Aide > Préparer un rapport pour l'auteur…** : un fichier .zip sur le **Bureau**, avec ce que vous écrivez (ce qui
  s'est passé, votre avis), la description du PC (Windows, processeur, mémoire, cartes graphiques et pilotes, écrans,
  logiciels Pixane installés) et les journaux des 7 derniers jours : logiciels de la Suite, installateurs, moteur IA.
  Ni photo, ni vidéo, ni projet ; le nom de votre compte Windows et celui du PC sont remplacés. **Rien n'est envoyé** :
  ouvrez-le pour le lire, puis envoyez-le vous-même (courriel, messagerie, ou joint à une Issue sur GitHub).
- **Fichier > Exporter sous…** (Ctrl+Alt+Maj+W) : une copie **pour un envoi normal** (imprimeur, ami, clé USB) :
  pleine taille, pleine qualité, résolution, profil de couleur et informations de l'appareil photo gardés. JPEG, PNG
  (avec la transparence), TIFF, WebP, AVIF ou SVG. La photo ouverte ne change pas (elle reste à enregistrer si elle a été
  modifiée) ; Pixane Photo ne propose jamais d'écraser la photo d'origine et retient le dernier format choisi.
- **Fichier > Exporter pour le web…** (Ctrl+Alt+Maj+S) : une copie légère pour Internet, sans toucher à la photo.
  - **Format** : JPEG (photos), **WebP** (plus léger à qualité égale, garde la transparence), **AVIF** (souvent plus léger encore), PNG (sans perte).
  - **Réduire : plus grand côté** (par exemple 2048 px) ; jamais agrandie.
  - **Qualité** (30 à 100 ; 80 environ suffit pour le web).
  - Le **poids du fichier** s'affiche en direct.
  - Les informations de l'appareil (EXIF : modèle, date, parfois le lieu) sont **enlevées** par défaut (case pour
    les garder). Nom proposé : `<photo>_web.jpg`.
  - La **résolution** est toujours écrite (JPEG et PNG) : une image A4 réduite reste un A4 de 21 × 29,7 cm dans un
    traitement de texte ou à l'impression.
- **Fichier > Filigrane…** : un **texte** (« © votre nom ») ou un **logo** (PNG transparent conseillé) posé sur les
  images **exportées**. Réglages : police, gras, couleur, **place** (9 positions) ou **répété sur toute l'image**,
  taille (en % de la largeur), opacité, marge, angle, ombre douce ; aperçu sur l'image ouverte. Cochez **Ajouter le
  filigrane à chaque export** : il est alors ajouté par *Exporter sous*, *Exporter pour le web* et *Traitement par
  lot* (dans ces deux fenêtres, une case permet de l'enlever pour un export). La photo elle-même ne change jamais.
- **Fichier > Traitement par lot…** : le même travail sur **tout un dossier** de photos.
  - **Photos à traiter** (dossier d'origine, jamais modifié) et **Résultats dans** (un autre dossier).
  - Au choix : **Réduire** (plus grand côté), **Réglage automatique** (luminosité, contraste, température, comme
    le bouton Auto), **Upscale IA ×2** (RealESRGAN), **Supprimer l'arrière-plan** (résultats en PNG transparent),
    **Format** (garder, JPEG, WebP, AVIF, PNG) et qualité, **Ajouter au nom** (ex. `_web`).
  - Deux photos de même nom (`photo.jpg` et `photo.png`) : les résultats sont numérotés (`photo_web.jpg`,
    `photo_web_2.jpg`) ; une photo à traiter n'est jamais remplacée.
  - Une barre montre l'avancement ; **Arrêter** termine la photo en cours puis s'arrête. Une photo qui pose
    problème est signalée à la fin, les autres sont faites.
  - **Action** : une action enregistrée dans le panneau **Actions** (voir chapitre 9) est jouée sur chaque photo.
  - Les fichiers RAW du dossier sont traités aussi.
  - Sécurité : si les résultats iraient dans le même dossier sous le même nom, Pixane Photo refuse (les originaux
    seraient remplacés).
- **Fichier > Photo suivante du dossier / Photo précédente du dossier** (Ctrl+Alt+Page suivante / Page précédente) : ouvre
  la photo voisine dans le même dossier ; la photo actuelle est fermée si elle n'a pas changé. Pratique pour trier ou
  retoucher une série.
- **Fichier > Imprimer…** (Ctrl+P) : l'image visible (tous les calques), avec un **aperçu de la page**.
  - **Imprimante**, **Papier** (A4, A5, A3, Letter, 10 × 15, 13 × 18, 20 × 30 cm), **Orientation** (automatique :
    comme l'image), **Marges**, **Copies**.
  - **Taille** : *Remplir la page* (dans les marges), *Taille réelle* (d'après la résolution de l'image) ou
    *Largeur choisie* en cm.
  - Pixane Photo indique la taille sur la feuille et le nombre de points par pouce ; en dessous de 150, il prévient que
    l'impression risque d'être floue (IA > Upscale peut aider).
- **Fichier > Nouvelle image…** (Ctrl+N) : une image vide, comme dans Photoshop. Un **aperçu** montre la forme de
  la feuille, son fond et les repères (fond perdu, zone de sécurité).
  - **Formats tout prêts** (à gauche) : **pochettes** (CD, vinyle 33 et 45 tours, 3000 × 3000 px pour Spotify,
    Deezer, Apple Music), **livres** (poche, roman, Amazon KDP, livre numérique), **réseaux sociaux** (Instagram,
    Story, Facebook, YouTube, X), **impression** (A3, A4, A5, photos, affiches, carte de visite, flyer), **écran**
    (HD, Full HD, 4K). **Enregistrer ce format…** garde vos propres formats dans **Mes formats** (taille, unité, résolution, fond perdu, zone de sécurité, mode et fond) ; le dernier format
    utilisé est proposé la fois suivante.
  - **Largeur, hauteur et unité** : pixels, pouces, centimètres, millimètres, points ou picas (1 pouce = 2,54 cm
    = 72 points = 6 picas). Changer d'unité ne change pas l'image.
  - **Orientation** : Portrait ou Paysage échange largeur et hauteur.
  - **Résolution** (ppp, points par pouce) : **300** pour l'impression, **72** pour l'écran. Elle est **gardée dans
    le fichier** (.piximg, PSD, JPEG, PNG, TIFF) : un imprimeur verra la bonne taille.
  - **Mode** : couleurs RVB ou **niveaux de gris** (voir *Image > Mode*), et **8, 16 ou 32 bits par couche** :
    8 bits (16,7 millions de couleurs, comme le JPEG, le PNG et le web), 16 bits (dégradés et réglages sans
    cassures), 32 bits (HDR : couleurs plus claires que le blanc). Le dernier choix est retenu ; modifiable ensuite
    avec *Image > Mode*.
  - **Fond** : blanc, transparent, noir ou une couleur au choix.
  - **Fond perdu** (impression) : bande ajoutée tout autour, coupée par l'imprimeur (en général 3 mm) : le fond doit
    aller jusqu'au bord de l'image. **Zone de sécurité** : marge à l'intérieur du format fini où ne mettre rien
    d'important (texte, visage). Des **repères** sont posés tout seuls sur ces deux lignes.
  - En bas : la taille en pixels, la taille imprimée et la mémoire utilisée.
- **Fichier > Exporter pour l'impression (CMJN)…** : pour un imprimeur qui demande du CMJN (les quatre encres).
  Pixane Photo travaille en RVB et convertit au moment d'exporter, comme le conseillent les imprimeurs.
  - **Format** : TIFF (le plus sûr), PDF ou JPEG.
  - **Profil CMJN** : ceux installés dans Windows, rien à télécharger. Demandez celui de votre imprimeur ; en Europe,
    c'est souvent **Coated FOGRA39** (papier couché).
  - **Intention de rendu** : *Perceptive* pour les photos, *Colorimétrie relative* pour les logos et les aplats.
    **Compensation du point noir** : cochée, les ombres gardent leurs détails.
  - La **résolution** est notée dans le fichier ; la photo n'est pas modifiée (nom proposé : `<photo>_cmjn.tif`).
  - Avant d'exporter : **Affichage > Aperçu de l'impression (CMJN)** (Ctrl+Alt+Y) montre à l'écran les couleurs
    telles qu'elles sortiront (les bleus et les verts très vifs ternissent souvent). Le recliquer revient à l'écran
    normal ; l'image n'est jamais modifiée.
- **Fichier > Nouvelle image depuis le presse-papiers** (Ctrl+Alt+V) : ouvre l'image copiée (capture d'écran, autre
  logiciel…). **Ctrl+V** sans photo ouverte fait la même chose.

---

## 3. Se déplacer dans la photo

| Action | Comment |
|---|---|
| Zoomer (à l'endroit de la souris) | Molette, Ctrl++ / Ctrl+- ; boutons loupe : au milieu |
| Ajuster à la fenêtre | Ctrl+0 |
| Taille réelle (100 %) : un pixel de l'image = un pixel de l'écran | Ctrl+1 |
| Déplacer la vue | Outil **Main** (H), ou maintenir **Espace** et glisser, ou glisser avec le **bouton du milieu** |
| Déplacer **un calque** | Outil **Déplacer** (V) : seul le calque choisi bouge (la Main, elle, ne déplace que la vue) |
| **Loupe** | Outil **Loupe** (Z, rangé avec la Main) : clic = zoom ×2, **Alt**+clic = zoom ÷2 ; tirez un cadre pour zoomer exactement dessus |
| **Tourner la vue** | Outil **Rotation de la vue** (Maj+H, rangé avec la Main) : glissez pour tourner l'affichage comme une feuille sur la table (Maj : par 15°) ; double-clic : vue droite. Aussi **Affichage > Tourner la vue à gauche / à droite** (Ctrl+Alt+← / →) et **Vue droite**. **La photo ne change pas** : seul l'affichage tourne (pratique pour peindre un trait dans le bon sens) |
| **Comparer avant / après** | **Affichage > Comparer avant / après** (Ctrl+Alt+B) : un rideau sur la photo, à gauche la photo telle qu'à l'ouverture, à droite la photo actuelle ; glissez pour le déplacer. Rien n'est modifié. Échap ou Ctrl+Alt+B pour finir. Marche aussi **pendant un calcul** (bouton **Avant / après** de la fenêtre d'attente) |

### Règles, repères et grille (menu Affichage)
- **Règles** (Ctrl+R) : graduées en pixels de l'image, le 0 au coin haut-gauche de la photo ; un trait suit la
  souris.
- **Repères** : glissez depuis une règle vers la photo pour poser une ligne bleue (horizontale depuis la règle du
  haut, verticale depuis celle de gauche). Avec l'outil **Déplacer** (V), attrapez un repère pour le bouger (le
  curseur devient une double flèche au-dessus) ; tiré hors de la photo, il disparaît. *Nouveau repère…* le pose à une position exacte, *Effacer les repères* les enlève tous,
  Ctrl+; les cache ou les montre. Ils sont gardés dans le fichier .piximg.
- **Grille** (Ctrl+') : lignes régulières sur la photo ; *Taille de la grille…* règle l'écart (100 px par défaut).
- **Plans de travail** (Image > Plans de travail…) : des zones nommées de la même image (ex. « Instagram »,
  « Bannière »), d'après la sélection ou toute l'image, montrées en pointillés bleus ; *Exporter tous les plans…*
  les enregistre d'un coup, chacun dans son fichier (PNG, JPG ou WebP). Gardés dans le .piximg.
- **Règle** (outil rangé avec la Pipette) : glissez d'un point à un autre (Maj : par pas de 15°) ; la longueur, l'angle
  et les écarts en x et y s'affichent dans la barre du haut. **Redresser** tourne la photo pour que cette ligne
  devienne horizontale (ou verticale si elle en est plus proche) et recadre les coins vides : tracez la règle le
  long d'un horizon penché, puis Redresser. Échap ou *Effacer* enlève la règle.
- **Marque** (outil rangé avec la Pipette) : glissez un cadre autour d'un défaut pour le **montrer à l'assistant IA**.
  Cliquez sur une marque pour écrire une note (« tache rose », « lettre abîmée ») ; Alt+clic l'enlève ; *Affichage >
  Effacer les marques* les enlève toutes. L'assistant en reçoit la place exacte et la note. Les marques ne changent pas
  l'image : elles ne sont ni exportées ni enregistrées dans le fichier.
- **Magnétisme** (Ctrl+Maj+;, coché par défaut) : la sélection rectangle, le dégradé et les formes s'accrochent aux
  repères, aux bords de la photo et à la grille (si elle est affichée), à moins de 8 pixels d'écran.

---

## 4. Sélectionner (dire à l'IA où travailler)

La zone sélectionnée apparaît en **rouge transparent**. Il n'est pas nécessaire d'« entourer » un objet :
on peut simplement **peindre dessus**.

Les outils de sélection sont rangés sous **deux boutons** de la barre de gauche (petit triangle) : les outils
« à la main » et les outils « automatiques ». **Clic droit** sur le bouton, ou clic maintenu, pour choisir ; ou
directement leur touche.

| Outil | Touche | Usage |
|---|---|---|
| **Rectangle** | M | Sélection rectangulaire |
| **Sélection elliptique** | | Ellipse ou cercle (même fonctionnement que le rectangle) |
| **Lasso** | L | **Libre** : tracer un contour à main levée, bouton appuyé ; la forme est fermée automatiquement. **Par points** (choix dans la barre, retenu) : un clic par point ; clic sur le premier point, double-clic ou Entrée pour fermer, Retour arrière enlève le dernier point, Échap annule |
| **Lasso magnétique** | | Cliquez au bord de l'objet, puis suivez ce bord : le trait **se colle** au contour tout seul. Clic = point d'ancrage (posés aussi automatiquement) ; double-clic, Entrée ou clic sur le départ pour fermer ; Retour arrière enlève le dernier ancrage ; Échap abandonne |
| **Pinceau de sélection** | B | Peindre la zone. Idéal pour un objet, un texte, un fil… |
| **Gomme de sélection** | E | Retirer de la sélection en peignant |
| **Sélection d'objet** (IA) | O | Tirer un cadre autour d'un objet, ou cliquer dessus : l'IA le détoure |
| **Sélection rapide** (IA) | Q | Peindre grossièrement sur l'objet : l'IA trouve ses contours |
| **Baguette magique** | W | Un clic sur une couleur : toute la zone de couleur proche (sans IA) |
| **Sélection de texte** | Y | Un cadre autour d'un texte : les lettres seules, traits fins compris (sans IA) |

- **Rectangle, ellipse et lassos**, comme dans Photoshop : une nouvelle sélection **remplace** l'ancienne. Maintenir **Maj** en
  commençant le tracé **ajoute** à la sélection, **Alt** **retire**. Un simple clic sans tracer **désélectionne**.
  Les pastilles **Nouvelle / Ajouter / Retirer** de la barre du haut choisissent le mode sans touche.
- **Pinceau de sélection** : il ajoute toujours à la sélection ; pastille **Retirer** ou **Alt** maintenu : il retire
  (comme la gomme de sélection).
- **Taille du pinceau** : curseur « Taille » de la barre du haut, ou touches `[` et `]`.
- Menu **Sélection** : *Tout sélectionner* (Ctrl+A), *Désélectionner* (Ctrl+D), *Inverser* (Ctrl+Maj+I).
- **Flèches du clavier** (avec un outil de sélection : rectangle, lasso, pinceau de sélection, baguette, sélection
  rapide ou d'objet) : la sélection bouge de **1 pixel** (Maj : **10 pixels**). Seul le contour bouge, pas l'image ;
  un seul Ctrl+Z annule tous les appuis.
- **Sélection > Modifier la sélection** : *Agrandir…* ou *Réduire…* d'un nombre de pixels, *Adoucir les bords…*
  (bord progressif, utile pour les réglages de l'image).
- **Masque rapide** (Sélection > Masque rapide, **Maj+Q**) : la sélection se peint avec le pinceau de couleur ou le
  crayon : **blanc** sélectionne, **noir** retire, gris sélectionne à moitié ; la goutte d'eau adoucit son bord. Un
  bandeau rouge rappelle le mode ; Maj+Q pour finir. Le calque n'est pas touché.
- **Sélection > Sélectionner le sujet (IA)** (Ctrl+Alt+S) : l'IA trouve le sujet principal (personne, animal,
  objet) et le sélectionne. Voir chapitre 5, « Sujet et arrière-plan ».

### Sélection d'objet et sélection rapide (IA)
Elles utilisent le modèle **SAM 3.1** de Meta (1,6 Go, installé avec le moteur IA). L'IA comprend l'**objet entier**
(une personne, une voiture, un meuble…), même quand ses couleurs varient, et suit ses vrais contours. Environ une
seconde par demande (quelques secondes la première fois).
- **Sélection d'objet (O)** : tirer un **cadre** autour de l'objet, ou **cliquer** dessus. Comme le rectangle : la
  nouvelle sélection remplace l'ancienne ; **Maj** ajoute, **Alt** retire (ou les pastilles Nouvelle / Ajouter /
  Retirer).
- **Sélection rapide (Q)** : **peindre** grossièrement sur l'objet (dessus, ou en
  suivant son contour). Comme dans Photoshop, chaque trait trouve **son** objet, qui s'**ajoute** à la sélection : un
  trait sur un titre puis un trait autour d'une personne donnent le titre + la personne entière. Des points verts
  montrent ce que l'IA doit garder. **Alt + peindre** sur une partie à enlever (points rouges) : l'IA corrige les
  objets déjà trouvés. Une sélection vidée (Ctrl+D) ou changée par un autre outil fait repartir de zéro ; **Échap**
  aussi.
- Ctrl+Z annule chaque étape. Le résultat se règle ensuite avec *Modifier la sélection* (agrandir, adoucir…).

### Sélection de texte (Y)
Pour prendre un **texte** (titre de pochette, lettres manuscrites, texte en dégradé ou à contour) sans le fond, même
quand une couleur proche le touche. Sans IA, en moins d'une seconde. Dans le groupe de la baguette (clic droit sur
son bouton) ou touche **Y**.
1. **Tirer un cadre autour du texte**, en laissant un peu de fond tout autour : Pixane Photo regarde ce qui touche le bord
   du cadre (le fond) et sélectionne ce qui s'en distingue (les lettres). Les traits très fins et les bords des
   lettres sont pris en douceur (sélection progressive). Rien n'est pris hors du cadre.
2. **Corriger d'un clic**, dans ce cadre :
   - **Alt + clic** sur un morceau pris en trop (un bout de photo) : il est enlevé ;
   - **Maj + clic** sur un morceau oublié : il est ajouté ;
   - avec **Ctrl** en plus : toute cette couleur du cadre (pratique pour des franges ou des taches nombreuses).
3. **Maj + cadre** : ajoute un autre texte ; **Alt + cadre** : retire le texte de ce cadre.
- **Lettres pleines** (case) : l'intérieur des lettres est pris aussi (motifs dans une lettre, intérieur des O et
  des A). Pratique pour effacer ou déplacer un texte. Sans la case, seuls les petits trous (grain d'un JPEG) sont
  bouchés.
- **Avec la lueur** (case) : la lueur autour des lettres (néon, lueur externe) est prise aussi, **avec sa transparence**
  (forte près des lettres, puis de plus en plus légère). **Copier** (Ctrl+C) la donne sans le décor qui était derrière :
  collé sur une autre image, le texte garde un vrai halo. Effacer, Remplir, Modifier et Récupérer le fond prennent
  toute la zone de la lueur ; Effacer et Récupérer le fond la trouvent même sans la case.
- Conseils : un cadre qui coupe un peu les lettres d'un côté n'est pas grave. Si le fond derrière le texte est une
  photo chargée, un cadre bien serré aide ; une partie de photo entièrement dans le cadre se retire par Alt + clic.
- Ctrl+Z annule le dernier cadre ou la dernière correction.

### Trouver une police semblable
Quelle police a servi pour ce titre ? Pixane Photo cherche parmi **les polices installées sur le PC** celles qui
ressemblent le plus (sans Internet, rien n'est téléchargé).
1. Sélectionnez les lettres avec la **Sélection de texte (Y)** (un bloc plein ne marche pas : il faut les lettres
   seules).
2. **Sélection > Trouver une police semblable…**, ou le bouton **Police semblable…** dans la barre de l'outil.
3. En haut de la fenêtre, **les lettres prises** sont montrées **en noir sur blanc**, quelle que soit leur couleur
   (un texte blanc se voit aussi) : vérifiez qu'elles sont complètes.
4. **Les lettres** : Windows les **lit tout seul** (lecture de texte intégrée à Windows 10 et 11, rien n'est
   téléchargé) et remplit la case en quelques secondes. **Vérifiez-les** : elles doivent être exactement celles de
   l'image, dans le même ordre, avec les majuscules (séparez les lignes par « / ») ; corrigez ou tapez-les si besoin.
   Puis **Chercher**. Quelques secondes (plus il y a de polices installées, plus c'est long).
   - Si le nombre de lettres tapées ne correspond pas à l'image, Pixane Photo le dit (la comparaison est alors moins
     précise) ;
   - si l'image est en majuscules et que vous avez tapé des minuscules, il cherche aussi en majuscules et le dit.
5. Les polices les plus proches s'affichent d'abord, écrites avec vos lettres, avec leur ressemblance en %.
   La comparaison se fait **lettre par lettre** : l'espacement entre les lettres (souvent agrandi sur les pochettes,
   « C O L D P L A Y ») ne compte pas, et un texte gras retrouve aussi sa police.
   - **Appliquer au texte choisi** : si le calque choisi est un texte de Pixane Photo, il prend cette police ;
   - **Créer un texte avec cette police** : nouveau calque de texte à la place des lettres, avec leur couleur (les
     lettres de l'image restent : effacez-les ensuite si besoin) ;
   - **Copier le nom** de la police.
- **Option** (case à l'installation, ou **Affichage > Recherche de police semblable**) : pour aller vite, Pixane Photo
  prépare **une seule fois** la liste de vos polices, en arrière-plan, une minute après le démarrage. La durée dépend
  du **nombre de polices installées** : environ 1 min 20 (et 15 Mo) pour 1 200 polices.
  Décochée : la fonction est cachée, rien ne tourne en fond, et cette liste est effacée.
- **Ajouter une police** : **Fichier > Ajouter une police…**, ou le bouton **+** à côté de la liste. Choisissez un ou plusieurs
  fichiers .ttf, .otf ou .ttc, ou directement le **.zip** téléchargé. La police est installée pour votre compte Windows : elle sert
  aussi dans les autres logiciels, et se retire dans **Paramètres de Windows > Personnalisation > Polices**.
- **Police installée pendant que Pixane Photo est ouvert** : elle apparaît tout de suite dans la liste des polices
  (message dans la barre du bas), sans redémarrer.
- **Polices gratuites Google Fonts** (option, décochée d'office : case à l'installation, ou **Affichage > Polices
  gratuites Google Fonts**, ou Édition > Préférences) : la recherche compare aussi les **polices gratuites de Google
  Fonts** (environ 1 960 familles, licences libres, surtout OFL : usage commercial compris).
  - Une seule fois, en arrière-plan : Pixane Photo télécharge le style normal et les styles gras de chacune (**environ 200 Mo**, depuis
    Fontsource : api.fontsource.org et cdn.jsdelivr.net) dans `%LOCALAPPDATA%\Pixane\polices-google`, puis prépare
    leur liste (quelques minutes). Elles ne sont **pas installées** dans Windows : elles servent à comparer.
  - Les titres **très gras** (Montserrat Black, Poppins Bold…) et penchés sont reconnus dans leur vrai style : pendant la
    recherche, Pixane Photo télécharge les quelques styles qui lui manquent (environ 50 Ko chacun).
  - Les **meilleures polices à télécharger** ont toujours leur place dans la liste (jusqu'à 4).
  - Dans les résultats, une police Google pas installée est marquée **« gratuite, pas installée (Google Fonts,
    licence) »**. **Télécharger et installer** : tous ses styles (gras, italique…) sont installés dans Windows pour
    ton compte (sans droits d'administrateur), utilisables tout de suite dans Pixane Photo et tes autres programmes.
    *Créer un texte* ou *Appliquer* avec une police Google l'installe d'abord.
  - **Mise à jour** : toute seule tous les 30 jours (nouvelles polices et polices modifiées téléchargées, polices
    retirées de Google Fonts effacées), ou tout de suite avec **Édition > Préférences > Fonctions installées >
    Mettre à jour les polices Google maintenant**.
  - Décochée : le dossier des polices Google est effacé (les polices installées restent installées).

### Baguette magique (W)
Un clic sur une couleur sélectionne la zone de couleur proche. Sans IA, instantané.
- **Régler en glissant** : après le clic, **garder le bouton appuyé et glisser à droite** (plus large) **ou à gauche**
  (plus étroit) : la sélection suit en direct. La tolérance trouvée reste pour le clic suivant.
- **Tolérance** (0 à 255, 32 par défaut) : écart de couleur accepté. Les couleurs sont comparées comme l'œil les
  voit, et la couleur de départ est prise sur 3 × 3 pixels : le bruit d'une photo gêne moins.
- **Contiguë** (coché) : seulement la zone touchée ; décoché : toutes les couleurs proches de l'image.
- **Bords doux** (coché) : bord progressif, sans escalier.
- **Boucher les trous** : ajoute ce qui est entièrement entouré (oiseaux dans un ciel, reflets sur un objet…).
- **Image visible** ou **Calque choisi** : sur quoi les couleurs sont comparées.
- Maj ajoute, Alt retire, comme le rectangle.

### Plage de couleurs (menu Sélection)
Sélectionne **tous les points d'une couleur**, dans toute l'image (la baguette ne prend que les voisins).
- **Clic** dans l'aperçu sur la couleur voulue ; **Maj+clic** : ajouter une couleur ; **Alt+clic** : en retirer une.
- **Tolérance** : jusqu'où les couleurs voisines sont prises (bords doux). Un rouge plus sombre (à l'ombre) compte
  comme du rouge.
- L'aperçu montre la **sélection** (blanc = pris) ou l'**image** ; la sélection est aussi montrée sur la photo.
- *Inverser* : tout sauf ces couleurs. **Sélection** : nouvelle, ajouter à la sélection ou en retirer.

### Améliorer le contour (Ctrl+Alt+R, menu Sélection)
Pour une sélection grossière autour de **cheveux, poils, feuillage ou bords flous** (par exemple après *Sélectionner
le sujet* ou un lasso rapide) : Pixane Photo recalcule le bord d'après les couleurs de la photo.
- **Rayon** : largeur de la bande recalculée autour du bord. Augmentez-le jusqu'à ce que les mèches apparaissent ;
  hors de cette bande, rien ne change.
- **Lissage** : adoucit un bord irrégulier. **Contraste du bord** : bord plus net. **Décaler le bord** : négatif le
  rentre (enlève un liseré de l'ancien fond), positif le sort.
- **Voir** : le sujet **sur noir**, **sur blanc**, le masque en **noir et blanc**, ou la sélection en rouge.
  Choisissez un fond qui contraste avec l'ancien fond pour bien juger les bords.
- **Résultat** : une **nouvelle sélection**, ou le **masque du calque choisi** (le fond est alors caché sans être
  effacé, voir *Masques de calque*).
Une seule étape dans Annuler. Le calcul prend une à trois secondes sur une grande photo.

### Couper, copier, coller, supprimer (menu Édition)
Ils agissent sur le **calque choisi** dans le panneau Calques :
- **Copier** (Ctrl+C) : copie ce qui est sélectionné (tout le calque s'il n'y a pas de sélection). La copie garde sa
  transparence ; on peut aussi la coller dans un autre logiciel.
- **Couper** (Ctrl+X) : copie, puis efface la zone sélectionnée (elle devient transparente).
- **Coller** (Ctrl+V) : met l'image copiée dans un **nouveau calque**, à **la même place** si elle vient de Pixane Photo,
  au centre si elle vient d'ailleurs (capture d'écran, autre logiciel…). Bougez-la ensuite avec l'outil Déplacer (V).
  Pour l'agrandir ou la réduire : **Ctrl+T** (voir *Transformer le calque*).
  - L'image garde toujours **sa taille réelle** (une image de 2048 px collée dans une photo de 1027 px reste en
    2048 px). Ce qui dépasse de la feuille est gardé dans le calque (cadre en pointillés autour, voir *Pixels hors de
    la feuille*) ; pour la réduire : **Ctrl+T**.
- **Glisser une image** (fichier depuis l'Explorateur, ou image depuis un navigateur) **sur la photo ouverte** : elle
  arrive dans un **nouveau calque**, à sa taille réelle, centrée là où vous lâchez. Un projet (.piximg, .psd, .ora),
  ou un fichier lâché hors de la photo, s'ouvre dans son propre onglet.
- **Supprimer la sélection** (Suppr) : efface la zone sélectionnée du calque (transparente).

Un calque **verrouillé** est protégé ; un **texte** coupé ou supprimé devient une image. Ctrl+Z annule tout.

Les autres outils : **Déplacer** (V) bouge le contenu du **calque choisi** (un texte déplacé reste modifiable ; ce qui
sort de la feuille est gardé, on peut le faire revenir ; refusé sur un calque verrouillé).
- **Flèches du clavier** (outil Déplacer) : poussent le calque choisi (ou le texte) de **1 px**, **10 px** avec Maj.
  Touche tenue : une seule étape dans Annuler. Elles marchent aussi juste après un clic dans le panneau Calques, et
  poussent le cadre de Transformer (Ctrl+T) en cours.
- Un **cadre à poignées** entoure ce qu'il y a sur le calque (ou seulement la partie sélectionnée, s'il y a une
  sélection) : **glisser au milieu** déplace ; **un coin** change la taille en gardant les proportions (Maj : libre) ;
  **un milieu de côté**, seulement la largeur ou la hauteur ; **juste à l'extérieur d'un coin** (curseur en croix),
  on tourne. Dès qu'une poignée est touchée, c'est le mode *Transformer* (comme Ctrl+T) : **Entrée** pour garder,
  **Échap** pour annuler.
- **Qualité** : le calque est redimensionné comme dans Photoshop, chaque pixel tenant compte
  de tous ceux qu'il remplace : une image réduite (même beaucoup, par exemple après un Upscale) reste propre, sans
  traits hachés ni grain. Sans rotation, le calque est posé sur des pixels entiers : un simple déplacement ne le
  floute jamais. Pendant le geste, l'aperçu est rapide ; **dès que la souris est lâchée**, le calque est en pleine
  qualité, même si l'on passe à autre chose sans valider. Même qualité pour *Image > Taille de l'image* et pour
  l'Upscale (calque ramené à sa taille, autres calques agrandis). Un simple déplacement ne change aucun pixel.
- **Aucune perte en réduisant puis en réagrandissant** (comme un *objet dynamique* de Photoshop, sans rien à faire) :
  chaque calque garde sa **meilleure version** (par exemple celle d'après un Upscale). Réduire, valider, faire autre
  chose, enregistrer, rouvrir le projet… puis réagrandir : Pixane Photo repart de cette meilleure version, l'image revient
  **telle qu'elle était, pixel pour pixel**, jusqu'à sa taille d'origine. Valable avec Déplacer (poignées), Ctrl+T,
  *Image > Taille de l'image*, pivoter, retourner, recadrer, aligner. Elle est enregistrée dans le projet **.piximg**
  (qui grossit un peu).
  - Si l'on **modifie les pixels** du calque (pinceau, gomme, IA, filtre…), la version modifiée devient la nouvelle
    référence (l'ancienne effacerait le travail).
  - Agrandir **au-delà** de la meilleure version rend l'image plus douce : ces pixels n'ont jamais existé (pour
    cela, l'Upscale).
  - Transformer seulement une **partie sélectionnée** du calque : la version actuelle devient la référence.
  - Dans Ctrl+T, les pourcentages sont comptés par rapport à la meilleure version (100 % = sa taille d'origine).
- La case **Afficher le cadre de transformation** (en haut) le cache s'il gêne. Pas de cadre sur un calque vide,
  verrouillé ou caché.
- **Calque de texte** : le même cadre (outils Déplacer et Texte, ou Ctrl+T) change la taille du texte comme celle d'une
  image ; la **taille de la police** suit et le texte reste **modifiable**.

La **Gomme de calque** (G) efface **pour de vrai** les
pixels du calque choisi (voir chapitre 6) ; elle est rangée avec le pinceau de couleur et le tampon.

**Conseil (texte, cursive, objet fin)** : couvrez bien chaque lettre, bords compris, avec un pinceau un peu plus large
que le trait ; n'oubliez pas l'ombre ou le contour s'il y en a. Pixane Photo élargit déjà un peu la zone (environ 16 px)
pour attraper les bords flous.

---

## 5. Les actions IA

Chaque action propose **plusieurs résultats** : on choisit le meilleur, comme dans Photoshop.
Le résultat gardé va **dans le calque choisi** (celui surligné dans le panneau Calques) : il en fait partie et le
suit quand on le déplace, le transforme ou change sa taille. Ctrl+Z revient en arrière. L'IA travaille **sur le
calque choisi, et seulement lui**, même si d'autres calques sont visibles : choisissez donc le calque de la photo
avant de lancer.
- Le résultat **ne sort pas de la sélection** : l'IA retouche un peu autour pour le raccord, mais Pixane Photo ne garde
  que l'intérieur, plus un fondu de quelques pixels, pour qu'aucun bord ne se voie.
- Les zones **transparentes** (fond transparent, logo détouré, texte seul) **restent transparentes** : aucun noir
  n'est ajouté, ni dans les propositions ni dans le résultat (Upscale aussi). Pour que l'IA voie bien ce qu'il y a
  dessus, Pixane Photo lui montre ces zones sur un fond uni qui contraste (sombre derrière un texte blanc, blanc derrière
  un logo foncé), puis retire ce fond du résultat, bords des lettres compris.
- Il va dans un **nouveau calque** (« Effacer 1 », « Remplir 2 »…) quand le calque choisi ne peut pas le recevoir
  (texte, groupe, calque de réglage, calque caché ou verrouillé). Un message le dit en bas.
- **IA > Mettre les résultats dans un nouveau calque** (à cocher) : chaque résultat va dans un nouveau calque,
  comme avant ; pratique pour comparer avec l'original en masquant le calque.
- **Ce que l'IA regarde** : les pixels du **calque choisi**, seuls. Un texte ou une autre photo posés au-dessus ne
  sont ni vus ni recopiés. Si le calque choisi n'est pas une image (texte, groupe, réglage) ou s'il est presque vide
  autour de la sélection (nouveau calque au-dessus d'une photo), l'IA regarde l'image visible.
- **Trous transparents** (par exemple les lettres d'un texte coupé dans une pochette) : avec **Effacer** et
  **Remplir**, les trous qui sont dans la sélection et entourés par l'image sont **remplis**, opaques, avec ce qui
  les entoure. Le transparent qui continue hors de la sélection (autour d'une photo détourée, au-delà du bord
  d'une pochette) reste transparent.

### Fenêtre de choix du résultat
- Cliquez sur une vignette pour la voir en grand.
- **Zoomer pour voir les détails** : **molette** (le zoom se fait sous la souris), **glisser** pour se déplacer,
  **double-clic** pour passer de l'image entière à la taille réelle (100 %) et revenir. Boutons **Ajuster** et
  **100 %** en bas ; touches **+** / **-**, **0** (ajuster) et **1** (100 %). Le zoom est affiché en bas à gauche.
- Les **autres aperçus d'image** se zooment aussi (choix des éléments de Récupérer le fond, filigrane, impression,
  redresser, zone de travail, document, collage…) : **molette** pour zoomer sous la souris, **glisser** pour se
  déplacer, **double-clic** pour revenir à l'image entière. Un simple clic garde son effet (cocher un élément).
- Le zoom et l'endroit regardé **restent les mêmes** quand on passe d'une vignette à l'autre ou qu'on maintient
  « voir l'original » : on compare exactement le même détail (même après un Upscale, où l'original est plus petit).
- **Maintenir pour voir l'original** : tant que le bouton est enfoncé, la photo d'avant s'affiche.
- **Autres propositions** : relance l'IA pour de nouvelles versions (elles s'ajoutent aux précédentes). Elles
  repartent toujours de **l'image d'origine** : la vignette choisie ne sert pas de point de départ.
- **Partir de celle-ci** (Effacer, Remplir, Agrandir) : quand une proposition est **presque bonne**, choisissez-la
  puis cliquez ici. L'IA repart de cette proposition, sur la même zone, et ne la refait qu'en partie : elle garde
  la forme générale et change les détails. La glissière **Proche ↔ Libre** règle combien elle peut changer
  (Proche : petites retouches, presque la même image ; Libre : la même idée, retravaillée davantage ; au milieu par
  défaut, puis votre dernier réglage). Les variantes s'ajoutent aux vignettes (« Variante de 2 »…) : on peut
  toujours revenir à une proposition d'avant, ou repartir d'une variante. Même durée qu'une proposition (environ
  1 min chacune). Un gros défaut de forme (objet mal placé) ne se corrige qu'en poussant vers **Libre**.
- **Mélanger…** : quand une proposition est réussie à gauche et une autre à droite, ou qu'un seul endroit est raté. Choisissez
  **Partir de** et **Prendre dans**, puis une **moitié**, ou tirez un **cadre** sur l'image. Le mélange devient une
  proposition de plus, tout de suite, sans nouveau calcul. Après *Agrandir l'image*, mélanger la gauche et la droite ne laisse
  aucun raccord : la photo d'origine, au milieu, est la même partout. **Fondu** règle la douceur du passage.
- **Garder ce résultat** : applique la version choisie (annulable par Ctrl+Z). La sélection (pinceau, lasso,
  rectangle) disparaît alors ; Ctrl+Z la fait revenir avec la photo d'avant.

### Pendant le calcul
Une fenêtre affiche l'étape en cours, une **barre de progression**, le temps écoulé et le **temps restant estimé**.
**Annuler** arrête le calcul. **L'image reste consultable** : roulette (ou Ctrl++ / Ctrl+-) pour zoomer, glisser pour la
déplacer ; les outils qui la modifient attendent la fin. Le bouton **Avant / après** de cette fenêtre (ou Ctrl+Alt+B) compare
la photo telle qu'à l'ouverture et la photo actuelle : tirez le trait blanc, Échap pour finir. Il montre ce qui est déjà fait, pas
le résultat en cours de calcul ; il est grisé tant que la photo n'a pas changé. Un rappel y est écrit en petit (l'IA n'est pas magique, on avance par petites retouches), suivi d'**astuces** qui
changent toutes les 10 secondes, celles de l'action en cours d'abord. Pour ne plus les voir : Édition > Préférences >
Intelligence artificielle, *Astuces pendant les calculs*.

**L'IA de Pixane Photo travaille sur votre ordinateur, pas en ligne dans le cloud.** Un service payant, qui calcule sur de gros serveurs, sera souvent plus rapide : un peu d'attente, c'est le compromis que Pixane vous propose. En échange, c'est gratuit et vos photos restent chez vous. Plus votre ordinateur est puissant, surtout la **carte graphique** et sa mémoire, plus le travail va vite et meilleur peut être le résultat (l'IA peut alors utiliser une version de meilleure qualité).

### Effacer (Maj+E)
Enlève ce qui est peint en rouge et reconstruit le fond.
- **Un objet, une personne, un véhicule** : si **Récupérer le fond** est installé, Effacer prend sa méthode
  (Qwen-Image-Edit). Elle redessine ce que l'objet cachait, sans mettre un autre objet à la place, et garde les objets
  voisins. Si une partie de ce que vous avez choisi est encore là (le cheval d'une cavalière), elle est enlevée à son
  tour : comptez alors environ 9 minutes. 2 propositions, 4 à 7 minutes en tout sinon (carte graphique 8 Go).
- **Sinon** (Récupérer le fond pas installé, PC avec peu de mémoire, ombre ou bord ajouté par l'analyse, fond propre,
  image avec des trous transparents), deux méthodes combinées : **LaMa** (rapide, efface proprement) puis une finition
  par **Flux Fill** (plus réaliste). Résultats proposés : 2 versions Flux + la version « LaMa seul », environ
  2 minutes.
- Marche aussi sur une sélection fine (lettres prises à la baguette magique) : tout pixel touché par la sélection est
  effacé, même sur un bord adouci.
- **Texte posé sur une image** (titre, nom, panneau sélectionné, par exemple avec la Sélection de texte) : si
  **Récupérer le fond** est installé, Pixane Photo **bouche d'abord les lettres** avec les couleurs qui les entourent,
  puis l'IA (Qwen-Image-Edit) **repeint ces taches** pour que la robe, le rideau, le décor… soient continués : il ne
  reste ni lettres ni fantôme. 2 propositions, environ 2 minutes chacune. Sur un fond propre (uni, dégradé), c'est
  la méthode ci-dessous qui sert, avec sa proposition « Fond uni (sans IA) ».
- **Seulement les lettres** : quand la sélection est surtout du texte, Effacer demande ce qu'il faut refaire. **Seulement les
  lettres** (montrées en orange sur la photo) ne refait que les pixels des lettres, en quelques secondes ; le reste de la photo ne change pas. À prendre pour un
  titre fin posé sur un vêtement, de la dentelle, des cheveux ou un visage (sinon l'IA réinvente ce qu'il y a derrière). Sur de
  grosses lettres, un léger flou peut rester : prenez alors **Toute la zone**. La question n'est pas posée sur un fond propre.
- **Fond propre** (uni, dégradé doux, avec ou sans grain) : une proposition **Fond uni (sans IA)** s'ajoute, en
  premier. Pixane Photo prolonge lui-même le fond, avec son grain, et enlève le **halo** autour des lettres : aucune
  trace. Les propositions de l'IA sont aussi ramenées à la couleur du fond. L'outil **Supprimer** (J) fait pareil.
- **Analyse avant d'effacer** : Pixane Photo regarde autour de la zone peinte. S'il trouve **l'ombre de l'objet**
  (montrée en violet : sinon une tache sombre resterait) ou un **bord de l'objet oublié** (en orange : l'IA le
  redessinerait), il les propose, cochés ; décochez ce que vous ne voulez pas, puis **Effacer**. La zone agrandie
  est une étape d'Annuler. « Ne plus analyser » : réglable dans Édition > Préférences > Intelligence artificielle.
- **Fond granuleux** (papier aquarelle, pellicule, photo bruitée) : le grain d'à côté est remis dans chaque proposition
  trop lisse, et une proposition **Texture d'à côté (sans IA)** est ajoutée (Effacer et Remplir) : les couleurs du
  pourtour prolongées en douceur, et la texture prise juste à côté. Elle n'invente aucun objet. Sur une ligne de texte,
  les lettres d'une ligne voisine très proche ne sont plus mordues. Seul le grain est repris : jamais un visage, des lettres
  ou un contour voisins.
- **Aplat, dégradé, papier** (logo ou texte posé sur un fond lisse) : une proposition **Lisse (sans IA)** est ajoutée
  (Effacer et Remplir). La zone est remplie par la surface la plus douce qui rejoint exactement le tour de la
  sélection, puis le grain d'à côté est remis : ni tache, ni carré, ni marche de ton. C'est souvent la meilleure.
- **Raccord de ton** : sur un tel fond, chaque proposition dont le ton ne rejoint pas celui d'à côté (zone un peu plus
  sombre ou plus claire, qui dessine un trait au bord) est corrigée en douceur, sans perdre son détail. Pour un objet
  lumineux (néon), prenez tout son halo dans la sélection. Là où l'IA déborde un peu de la sélection, le fond d'origine
  est remis : pas de liseré autour de la zone.
- **Halo d'un néon** : sur un fond sombre, le halo d'un objet lumineux qui dépasse de la sélection y est ajouté tout
  seul avant le calcul (visible ; Ctrl+Z l'enlève). Seule la lueur douce est prise : un objet voisin (aile, main,
  tissu) reste en dehors.

### Remplir (Maj+R)
Redessine la zone peinte en rouge.
- **Sans texte** (recommandé) : l'IA invente ce qui va bien avec le reste de la photo. Elle part du fond nettoyé
  par LaMa : même près d'un titre, elle ne réinvente pas de lettres. Si la zone coupe un titre, les morceaux de
  lettres pris dans la zone sont d'abord bouchés avec les couleurs voisines (pas de faux mots) ; le reste du titre
  ne change pas. Pareil pour **Effacer**.
- **Vérification de chaque proposition** (Effacer, et Remplir sans texte) : si l'IA a quand même écrit de faux mots
  dans la zone, ou dessiné un personnage à la place de ce qu'on efface, Pixane les repère et les fait refaire par
  LaMa (qui n'invente ni lettres ni personnes). Quelques secondes de plus, seulement quand il y a quelque chose à
  refaire ; rien ne change hors de la zone.
- **Avec un texte** (champ « Texte facultatif », en anglais de préférence) : décrit ce qu'on veut voir à la place.
- 3 propositions, environ 1 minute chacune.

### Modifier avec une consigne (Maj+M)
Change la zone sélectionnée d'après ce que tu écris, en gardant le style de l'image : « remplace le texte « brûler
le feu » par « Flamme » », « change la couleur du pull en rouge », « remplace la tasse par un verre », « enlève les
lunettes »… (modèle **Flux Kontext**, à ajouter dans Installer le moteur IA).
- Sélectionne la zone (pinceau, lasso, sélection d'objet…), puis **Modifier** (carte du panneau IA ou menu IA).
  Sans sélection : toute l'image.
- Écris la consigne. **Exemples** : choisis-en un, il est inséré ; remplace les « … ».
- **Entre guillemets** (« … » ou "…") : un texte à écrire tel quel (il n'est jamais traduit).
- **Important : l'IA ne comprend bien que l'anglais.** Une consigne en français, en polonais ou dans une autre
  langue, envoyée sans traduction, marche mal : l'IA devine, et le résultat est souvent au hasard (rien ne change,
  le texte est recopié au lieu d'être remplacé, ou remplacé deux fois…). Deux solutions, au choix :
  - installer le **traducteur** (français → anglais, 290 Mo, sur ton PC, rien n'est envoyé sur Internet) : tu
    écris en français, **Traduire** montre la phrase anglaise, que tu peux corriger ;
  - ou écrire la consigne **directement en anglais** (seule solution pour les autres langues pour l'instant).

  Si ta consigne n'a pas l'air d'être en anglais et n'est pas traduite, Pixane Photo te prévient au clic sur Modifier ;
  tu choisis : **Installer le traducteur…**, **Corriger**, ou **Envoyer quand même**.
- Écris dans les guillemets le texte **exactement comme sur l'image** (accents, majuscules) : « Brûler le Feu »,
  pas « bruler le feu ».
- Le traducteur s'installe par le
  **programme d'installation de Pixane Photo** (page « Traducteur des consignes »), par le bouton « Installer le
  traducteur… », ou par sa case dans **IA > Installer le moteur IA** (fenêtre « Installer »
  ou « Compléter le moteur IA » si ComfyUI était déjà là) : cochée tant qu'il n'est pas installé, grisée ensuite.
  **Dossier du traducteur… Changer…** : tu choisis où le ranger (par défaut,
  `%LOCALAPPDATA%\Pixane\traducteur`). Pas dans le dossier où Pixane Photo est
  installé (D:\Programmes\Pixane\Pixane Photo…) : il est remplacé à chaque mise à jour, Pixane Photo le refuse.
- Le traducteur démarre en arrière-plan dès l'ouverture de la fenêtre (une dizaine de secondes, le temps que tu écrives), puis il reste prêt jusqu'à la fermeture de Pixane Photo : chaque traduction est alors presque immédiate.
- L'IA travaille sur un morceau autour de la sélection (plus de détail qu'avec toute l'image) ; le résultat n'est
  gardé que dans la sélection et là où il change vraiment : le reste garde ses pixels d'origine.
- **Calque avec de la transparence** (texte, logo sans fond) : l'IA voit ce calque seul, et le résultat garde un
  fond transparent. Sinon, elle voit l'image visible et le résultat est opaque.
- Propositions : 1 à 4, environ 2 à 3 minutes chacune sur une RTX 3060 Ti (la fenêtre affiche la durée mesurée sur ton PC). Les écritures très travaillées sont bien imitées, mais un
  peu moins fines que l'original ; les accents et les longs textes sont parfois mal écrits : demande d'autres
  propositions.

### Agrandir l'image (Maj+A)
Étend la photo au-delà de ses bords : l'IA invente la suite du décor.

Deux cadres apparaissent sur la photo :

| Cadre | Aspect | Rôle |
|---|---|---|
| **Cadre d'agrandissement** | pointillés blancs, **poignées carrées** couleur d'accent | Tirez-le **vers l'extérieur** : la zone ajoutée s'affiche en damier gris |
| **Cadre « bord abîmé »** | pointillés **rouges**, **poignées rondes** rouges | Tirez-le **vers l'intérieur** : la bande hachurée rouge est un bord abîmé (liseré, trait, flou, coin déchiré…) qui sera **jeté puis redessiné** par l'IA |

- Quand les deux cadres sont l'un sur l'autre (au départ), le **sens du geste** décide : vers l'extérieur = agrandir,
  vers l'intérieur = bord abîmé.
- **Maj** en tirant : le côté opposé bouge pareil (agrandir à gauche et à droite en même temps, par exemple).
- **Détection automatique** : à l'ouverture, Pixane Photo repère les bords abîmés et place déjà le cadre rouge dessus :
  liserés clairs ou foncés, **cadre** ou bordure d'une autre couleur, **bord flou**, bande unie (barre de miniature,
  bord d'une capture d'écran), jusqu'à 4 % du côté. Vous pouvez l'ajuster ou le remettre à 0.
- **Barre en haut de la photo** :
  - ligne **Agrandir** : ce qui est ajouté de chaque côté, en % de la photo (0 à 200 %) ;
  - ligne **Bord abîmé** : la bande à refaire de chaque côté, en pixels ;
  - **taille finale** de l'image ;
  - **Lancer** (ou Entrée) / **Annuler** (ou Échap) ;
  - ligne **Description** (facultative) : ce que l'IA doit ajouter, par exemple « foule, fumée, ciel nuageux ».
    Vide, l'IA devine d'après l'image et peut inventer des objets ou des personnages hors sujet ; une description
    la guide (sans tout empêcher : « foule » peut amener un personnage au premier plan). En français ou en anglais
    (traduite sur ce PC si le traducteur est installé). **Décrire (IA)** : l'IA regarde la photo et écrit elle-même
    la description (en anglais : genre d'image, style, scène, fond, lumière, couleurs), que tu peux corriger avant
    de lancer ; quelques secondes. Ce bouton demande le modèle **Qwen3.5 2B** (4,2 Go, Apache-2.0), facultatif :
    case dans l'installateur et dans *IA > Installer le moteur IA* ; sans lui, le bouton propose de l'installer.
  Les cases et les cadres se suivent : modifier l'un met l'autre à jour.
- **Taille finale** = photo d'origine + agrandissement. Le bord abîmé ne réduit pas l'image : il est remplacé.
- **Image entourée de vide** (ex. une photo carrée collée dans une image plus large, avec du transparent à gauche et
  à droite, ou en haut et en bas) : le cadre part de **la photo elle-même** (le pointillé montre le bord de
  l'image). **Tu choisis la taille** : tire le cadre dans le vide, juste un peu ou jusqu'au bord de l'image (il s'y
  arrête tout seul, comme un aimant), ou au-delà pour agrandir l'image. L'IA prolonge la photo dans le cadre ; le
  reste du vide reste transparent. Le cadre part de la photo **du calque choisi** : ce qu'il y a dans les autres
  calques ne compte pas (choisis donc le calque de la photo collée). Les traits fins isolés ne comptent pas non plus. Les **ronds rouges** (bord abîmé) marchent aussi : tire-les vers l'intérieur pour faire redessiner un bord douteux de la photo. Le bord à demi transparent d'une photo collée puis réduite est toujours redessiné (pas de liseré clair à la jonction). Les trous transparents à l'intérieur
  de la photo restent transparents.
- Le raccord entre la photo et l'ajout est fait par Pixane Photo : la photo d'origine est gardée **au pixel près**, avec un
  fondu progressif et un accord des couleurs, pour qu'aucune ligne ne soit visible. Dans les **fonds unis** (ciel,
  mur, fond sombre), l'ajout est remis au niveau de la photo jusqu'au bord : pas de partie plus claire ni de bandes
  (« effet fantôme »), et les légers **tourbillons** que l'IA laisse parfois dans ces fonds sont lissés (le grain
  fin et ce qui est vraiment dessiné, comme une étoile, sont gardés). Ce raccord est refait après *Pleine définition*.
  La couture ne suit pas une ligne droite : elle passe là où la photo et l'ajout se ressemblent le plus. La **matière**
  (herbe, tissu, sable, mur…) de l'ajout est amenée à la même force que celle de la photo.
- **Pas de personnage inventé** : chaque proposition est vérifiée (sélection d'objet SAM 3.1, quelques secondes) ; si l'IA
  a ajouté quelqu'un, l'endroit est redessiné sans lui, puis ce qui reste (ou tout l'ajout si presque tout le monde revient ;
  une à trois minutes par reprise, selon la carte) ; à côté d'une foule, l'IA peint d'abord le décor sans voir les gens de la photo, puis finit
  seulement ceux que le bord coupe ; une proposition qui en garde quand même est écartée s'il y en a d'autres. Sont gardés : les personnages
  de la photo, ceux que son bord coupait (ils sont continués), et une **foule** déjà présente (elle est continuée ; pas un
  **groupe** qui pose, et pas si votre **Description** ne parle que du décor : personne n'est alors ajouté).
  Sans SAM 3.1 installé : pas de vérification.
- **Durée des vérifications** : les propositions sont d'abord toutes vérifiées, et les bonnes sont gardées tout de suite. Les
  autres sont corrigées pendant une durée limitée : environ 3 minutes s'il y a déjà une bonne proposition, 10 sinon (plus
  sur un PC lent). Le bouton **Voir ce qui est prêt** (fenêtre d'attente) arrête ces corrections et montre ce qui est
  prêt ; une proposition marquée *non vérifiée* ou *imparfaite* est à regarder de près.
- **Pas d'autre image collée à côté** : devant une pochette (titre, dessin), il arrive que l'IA ne prolonge pas la photo et
  dessine à côté une image sans rapport, avec une coupure nette. Ce côté est alors refait tout seul (une à deux minutes) :
  l'IA ne voit plus que la photo près du bord, avec votre **Description** ou, sinon, la matière du bord décrite sur votre PC.
  Les bords déjà dans la photo (drapeau, mur) et la silhouette d'une personne qu'il continue ne comptent pas. Si une autre
  image revient, la proposition est écartée ; si toutes sont ainsi, la première est montrée, marquée « imparfaite, à
  vérifier » : essayez alors *Fond prolongé* s'il est proposé, une description du décor, ou un ajout plus petit.
- **Fond seul (sans IA)** (bouton de la barre) : continue seulement le fond, par calcul : fond uni, dégradé, lumière d'un mur, papier,
  avec le grain de la photo. Quelques secondes, rien n'est inventé, et le moteur IA n'est pas nécessaire. Si un sujet touche le bord
  à prolonger, Pixane Photo le dit et ne fait rien : prenez **Lancer** (avec l'IA), ou n'agrandissez que les autres côtés.
- **Garder la teinte du bord** (case dans la barre, décochée à chaque ouverture) : la lumière et les couleurs de l'ajout
  restent proches de celles du bord de la photo, au lieu de s'assombrir ou de changer de teinte en s'éloignant. Utile pour un
  sol, un mur, du papier, de la fumée ; à laisser décochée pour un ciel ou une scène dont les couleurs changent. Un côté
  refait parce qu'une autre image y était collée est toujours accordé ainsi.
- **Accepter des personnages** (case dans la barre, décochée à chaque ouverture) : cochez-la pour laisser l'IA libre ; rien
  n'est alors vérifié. Elle **se coche toute seule** quand la **Description** demande des personnages (« un homme au
  loin », « une foule »…) ; vous pouvez la décocher. La case n'empêche pas l'IA d'en dessiner : c'est la vérification qui
  les retire, et elle peut en manquer un.
- **Nombre de propositions** (dans la barre, 3 au départ, retenu) : avec **1**, le résultat arrive bien plus vite ; *Autres
  propositions* en calcule ensuite une autre si elle ne convient pas.
- Environ 1 minute par proposition (2 à 3 minutes en *Pleine définition* sur une image de 2 millions de pixels,
  mesuré avec une RTX 3060 Ti). Sur une grande photo, l'IA calcule l'ajout en plus petit : il est ensuite
  agrandi par **RealESRGAN** (quelques secondes), dosé pour avoir **la netteté de la photo**, ni plus ni moins.
- **Fond prolongé** : quand les bords à agrandir sont **unis** (fond de pochette, ciel lisse, dégradé), une
  proposition de plus, faite **sans IA**, s'ajoute aux autres : Pixane Photo continue lui-même le fond de la photo,
  ligne par ligne, avec le même grain. Aucun raccord ni tourbillon visible, et c'est instantané. Elle n'apparaît pas
  si un objet touche le bord (il serait étiré) ; un titre, un cadre ou un disque **près** du bord ne l'empêche pas. Exception : sur un **bord
  sombre** (pochette de nuit, fond noir granuleux) ou **presque uni** (papier d'une pochette scannée), elle est
  proposée aussi (sauf si un objet touche ce bord) : l'IA y invente volontiers des objets ou un autre papier. La matière du bord (relief du papier, grain)
  y est reprise **sans motif qui se répète**, le ton s'adoucit en s'éloignant de la photo (pas de traînée), et un bord assombri ou éclairci par le scan est ramené au ton pris un peu plus à l'intérieur.
- **Photo très granuleuse** : l'IA reçoit la photo débruitée (sinon elle invente des formes dans le grain et laisse des
  taches floues) ; la photo elle-même ne change pas, et le grain est remis dans la partie ajoutée.
- **Description** : décrivez seulement le **décor** à prolonger (couleurs, matière, lumière). Ne nommez jamais une
  personne ou un objet déjà sur la photo : l'IA en ajoute des copies sur les côtés. Laisser vide est souvent le mieux.
- **Description** : décrivez seulement ce qui doit être là. Une négation (« sans personne », « no people ») est retirée
  avant le calcul : l'IA ne sait pas la lire et y voyait une demande de personnages.
- **Texte de la photo** (titre, nom d'une pochette) : il est caché à l'IA pendant le calcul, puis remis tel quel.
  L'IA ne le prolonge plus en faux mots dans l'ajout ; si elle en écrit quand même dans l'ajout, ils sont repérés et
  refaits (comme pour Effacer). Une proposition où l'IA a posé la photo dans un cadre (bord noir ou blanc) au lieu de
  la prolonger n'est montrée que s'il n'y en a pas d'autre. *Partir de celle-ci* et *Pleine définition* ne la concernent pas
  (elle est déjà à la vraie taille).
- **Pleine définition** (case dans la barre, cochée par défaut) : l'IA dessine l'ajout **directement à la taille de la
  photo**, jusqu'à 2 millions de pixels (1920 × 1088), avec une carte d'au moins 8 Go. Sans la case : sur une image
  réduite à 1 million de pixels, plus rapide mais moins fin. Si l'image agrandie est beaucoup plus grande (environ 5
  millions de pixels et plus), une fois la proposition choisie, l'ajout est en plus **redessiné à la
  vraie taille**, par morceaux de 1024 px, en gardant sa forme, et reçoit le **même grain** que la photo. Plus long : environ 30 s à 1 min par morceau (la fenêtre d'attente montre « Morceau 2
  sur 6 » et le temps restant). **Annuler** pendant ce travail garde la proposition telle quelle. Sans effet sur une
  petite photo (déjà travaillée à sa vraie taille).
- **Conseils** pour un ajout réaliste : agrandir par petites étapes (20 à 30 % à la fois) plutôt que 100 % d'un
  coup ; comparer les propositions (« Autres propositions ») ; marquer en bord abîmé un liseré ou un cadre.
- **Calques** : tous les calques sont décalés sur la nouvelle toile ; l'ajout et le bord refait vont dans le
  calque choisi (en général la photo), ou dans un calque « Agrandir 1 » avec l'option *nouveau calque*.
- Si la photo contient du texte, l'IA invente parfois des lettres sans sens dans l'ajout : utilisez
  « Autres propositions ».

### Upscale (Maj+U)
Augmente la définition (nombre de pixels) de la photo.

| Réglage | Valeurs | Effet |
|---|---|---|
| **Net** | par défaut | RealESRGAN agrandit, puis **Flux redessine les détails** morceau par morceau. Plus lent (environ 20 à 30 s par morceau de 1024 px) mais net |
| **Rapide** | | RealESRGAN seul : quelques secondes, mais peut donner un aspect lissé (« plastique ») |
| **Facteur** | ×1,5 à ×4 (×2 par défaut) | Combien de fois plus grand |
| **Force** (mode Net) | 0,10 à 0,60 (0,35 par défaut) | Liberté laissée à Flux : bas = fidèle à l'original, haut = plus de détails inventés |
| **Part de l'original** | 0 à 100 (0 par défaut) | L'original simplement agrandi est mêlé au résultat de l'IA : 20 à 40 donne un rendu plus naturel, avec moins de petits détails inventés (visages) |
| **Protéger les petits visages** | Coché par défaut | Un petit visage (moins de 240 px de haut environ) garde les traits et les couleurs de la photo, d'autant plus qu'il est petit : l'IA lui changeait la bouche ou les yeux. Demande SAM 3.1 (sinon la case n'est pas montrée) |

**Comment régler la force** (mode Net) : RealESRGAN agrandit d'abord (fidèle mais un peu lisse), puis Flux repasse
dessus pour redessiner les détails ; la force règle l'importance de ce 2e passage.
- **0,10 à 0,25** (léger) : très fidèle, peu de détails ajoutés. Pour les **visages, textes, logos**, qui doivent
  rester exacts.
- **0,35** (par défaut) : bon équilibre, conseillé dans la plupart des cas.
- **0,45 à 0,60** (fort) : beaucoup de détails, mais l'IA en **invente** (un visage ou un texte peut changer un
  peu). Pour les **paysages, la végétation, les tissus**, qui manquent de matière.

La fenêtre le rappelle sous la case Force (bulle d'aide plus complète au survol).

**Rien d'inventé dans les aplats** (mode Net) : sans consigne, Flux a tendance à « voir » des choses dans une zone
unie (fond de pochette, ciel lisse) et y ajoute taches, textes fantômes ou dessins. Pixane Photo ne garde donc son travail
que là où l'image d'origine a vraiment du détail (traits, texte, matière d'une photo) ; les aplats sont repris de
l'image d'origine simplement agrandie, et les couleurs restent celles de l'origine. Rien à régler : c'est automatique.

**Image graphique** (pochette, logo, affiche : surtout des aplats) : Pixane Photo le reconnaît et propose d'office la force
**0,25**, car sur du texte Flux peut changer une lettre (vu en essai : « fig. 5 » devenu « ftp. 5 »). Pour un graphisme
très simple, le mode **Rapide** suffit souvent.

**Taches de couleur inventées** : si l'IA pose une petite tache d'une teinte que l'original n'a pas à cet endroit,
sa couleur est ramenée toute seule à celle de l'original. Un défaut déjà présent dans l'original (bloc JPEG au bord d'une
lèvre) devient, lui, plus net avec le reste : *Part de l'original* l'adoucit.

La fenêtre indique la taille finale avant de lancer ; pendant le calcul, la progression compte les morceaux.

**Que faut-il traiter ?** (en haut de la fenêtre ; le dernier choix est retenu)
- **Toute l'image** : l'image entière et tous ses calques grandissent (ex. 1000 × 1000 -> 2000 × 2000). Une photo
  d'un seul calque est simplement remplacée par le résultat. Avec plusieurs calques (ou l'option *nouveau calque*),
  tous les calques sont agrandis (lissage simple) et le résultat de l'IA arrive, complet, sur un calque « Upscale 1 »
  au-dessus.
- **Le calque choisi, plus net** : il garde sa taille et sa place, l'IA le redessine plus net (ex. une petite photo
  collée puis agrandie avec Ctrl+T, devenue floue). L'image entière ne change pas.
- **Le calque choisi, agrandi** : seul ce calque grandit (ex. photo collée de 400 × 400 -> 800 × 800, au même
  endroit) ; **l'image entière garde sa taille** (ex. 1000 × 1000) et les autres calques ne bougent pas. Ce qui
  dépasse de l'image est caché mais gardé (on le ramène en déplaçant le calque).

Pour le calque choisi : seul son contenu est envoyé à l'IA, et autour, le calque reste transparent. Avec l'option
*nouveau calque*, le résultat arrive dans un calque au-dessus et l'original reste. Un calque verrouillé est refusé.

**Petits textes et grain** : les petites lignes de texte (moins de 28 px de haut) sont agrandies nettement, sans être
redessinées par l'IA, qui pouvait les rendre illisibles. Une image très granuleuse est d'abord débruitée, puis un grain de
même force est remis sur le résultat : l'IA ne grossit plus le grain en taches (toute l'image ou un calque, aussi dans
les Actions et le traitement par lot). Agrandir l'image remet aussi le grain
de la photo dans la partie ajoutée.

### Sujet et arrière-plan
Modèle **BiRefNet** (MIT, 444 Mo, installé avec le moteur IA ; s'il manque, menu **IA > Installer le moteur IA…**
l'ajoute). Quelques secondes.
- **Supprimer l'arrière-plan** (Maj+B, panneau IA ou menu IA) : le fond du **calque choisi** devient transparent,
  le sujet reste. Enregistrez en PNG, PSD ou .piximg pour garder la transparence. Ctrl+Z annule.
- **Sélectionner le sujet** (Ctrl+Alt+S, menu Sélection) : sélectionne le sujet sans rien effacer, par exemple
  pour le régler (Ctrl+U), ou *Inverser* (Ctrl+Maj+I) pour travailler le fond.

### Créer une image d'après un texte (menu IA)
Décrivez l'image (sujet, couleurs, lumière, style) : **Flux Schnell** la crée, environ **30 secondes** par
proposition. Exemples de consignes dans la liste (fond abstrait, paysage, texture, illustration, portrait) ; comme
pour *Modifier avec une consigne*, une consigne en français peut être traduite en anglais sur votre PC.
- **Résultat** : *Nouvelle image* (formats carré pour une pochette ou les réseaux sociaux, 4:3, 3:4, 16:9, 9:16) ou
  *Nouveau calque dans l'image ouverte*, à sa taille (par exemple un fond derrière un détourage).
- Marche aussi **sans image ouverte** : une nouvelle image est créée.
- Dans la fenêtre de choix, **Partir de celle-ci** donne des variantes de la proposition choisie.
- L'IA écrit mal les textes : ajoutez-les ensuite avec l'outil Texte.
- Modèle Flux Schnell (Apache-2.0), installé avec le moteur IA (case *Flux Schnell*).

### Remplacer un texte (menu IA)
Pour changer un mot d'une pochette en gardant le même style.
1. Entourez le texte avec l'outil **Sélection de texte** (Y).
2. **IA > Remplacer un texte…** : Windows lit les lettres, et Pixane Photo cherche aussitôt la police la plus
   proche (vérifiez les lettres lues, corrigez-les si besoin).
3. Tapez le **nouveau texte** (« / » pour passer à la ligne), choisissez la police dans la liste si la première ne
   convient pas, puis **Effacer et remplacer**.
4. L'IA efface l'ancien texte (zone un peu élargie pour que le bord des lettres parte aussi ; fenêtre habituelle
   des propositions), puis le nouveau texte est posé **à la même place et à la même hauteur**, dans sa couleur, en
   **calque Texte modifiable**.

### Récupérer le fond (Maj+F, menu IA)
Enlève un objet ou une personne et **retrouve ce qu'il cachait** : le banc, le mur, le trottoir, l'herbe… sont
continués naturellement, avec leurs lignes et leur lumière. Pour les grandes zones (une personne, une poubelle, une
voiture), c'est plus réaliste qu'**Effacer**.
- Peignez ou sélectionnez l'objet (un peu large, c'est mieux), puis **IA > Récupérer le fond**.
- L'IA regarde d'abord ce qui est entouré et le **nomme** (Qwen3.5), puis **Qwen-Image-Edit** refait le décor
  autour (2 propositions).
- Pixane Photo remet ensuite le résultat **exactement en place** (l'IA décale parfois l'image de quelques pixels),
  enlève **l'ombre** que l'objet laissait au sol, repose le **grain** de la photo et ne change **rien en dehors** de
  la zone.
- Durée indicative : 1 à 2 minutes par proposition (carte graphique 8 Go).

**Sans sélection : l'IA trouve, vous choisissez.** Si rien n'est sélectionné, l'IA repère tout ce qui pourrait
être enlevé : le **texte** écrit sur l'image (titres, noms, panneaux), les **personnes**, le **sujet principal** (même s'il n'a
pas de nom : une voiture de salon, un voilier) et plus de 110 sortes d'**objets** (véhicules, bateaux, avions,
animaux, poubelles, panneaux, poteaux, lampadaires, câbles, grues, parapluies, valises, drapeaux, logos, meubles…).
Une fenêtre les montre sur l'image et dans une liste ; ce qui est **coché** (en rouge) sera enlevé. Au départ, seuls
le **texte**, les **personnes**, les **véhicules**, les **animaux** et le **chantier** sont cochés ; les autres objets
trouvés (poteaux, lampadaires, meubles, valises…) sont proposés **sans être cochés** : un lampadaire fait souvent
partie du décor. L'IA donne une note de confiance à chaque objet : les douteux ne sont pas proposés, et ceux dont elle
n'est pas tout à fait sûre sont proposés sans être cochés. Si ce qui est coché couvre presque toute l'image, Pixane
Photo prévient avant le calcul : il reste trop peu de décor pour deviner le fond. Une proposition où il reste quelque
chose est marquée « imparfaite, à vérifier » :
- **Garder seulement le fond** coche tout, personne principale comprise : pour une pochette, une affiche ou une
  photo de studio dont on ne veut que le décor ;
- **Je choisis** décoche tout : cliquez ensuite dans l'image (ou dans la liste) sur ce qu'il faut enlever, par
  exemple le touriste ou la voiture d'un paysage. Un nouveau clic décoche ;
- **Enlever ce qui est coché** : l'IA reconstruit le fond derrière ; ce qui n'est pas coché est **protégé** et ne
  bouge pas. Un objet tenu par une personne enlevée (guitare, sac, parapluie) part avec elle. Si l'IA a gardé (ou
  redessiné) une personne ou un objet coché, Pixane Photo le voit et refait un essai tout seul (un peu plus long) ; s'il reste encore, ou si un morceau
  de la personne a été redessiné (une main), il est effacé à partir des alentours. Un petit objet coché, long et fin
  (un arc, une flèche, un bâton), que l'IA aurait laissé tel quel est effacé de la même façon. Quand ce qui reste est
  grand (une personne entière), l'effacement laisserait une tache floue : la proposition n'est alors montrée que s'il
  n'y en a pas de propre ;
- **Texte sur un panneau ou une étiquette de couleur unie** : les lettres sont effacées avec la couleur du panneau, sans
  IA ; sa forme et son cadre ne changent pas ;
- **Lueur autour des lettres** (néon) : elle est ajoutée toute seule à ce qui part, ici comme dans Effacer ; la lueur des
  lettres voisines pas choisies reste ;
- **Texte sur une couleur unie** (un bandeau, un petit panneau, un fond blanc) : Pixane Photo prolonge la couleur sous
  les lettres, sans IA ; le panneau reste intact. Si tout ce qui est coché est dans ce cas, le résultat est posé tout de
  suite, sans fenêtre de propositions (Ctrl+Z pour annuler) ;
- **Seulement sélectionner** : ce qui est coché devient la sélection, à compléter si l'IA a oublié quelque chose,
  puis relancez Récupérer le fond.
- **Le repérage prend du temps** : l'IA cherche chaque sorte d'élément **l'une après l'autre** (plus de 110 sortes :
  personnes, véhicules, animaux, objets de la rue, meubles…), plus le texte et le sujet principal. Comptez **2 à 3
  minutes** avant que la fenêtre de choix s'ouvre (la fenêtre d'attente le rappelle), puis 1 à 2 minutes par
  proposition. C'est le prix pour ne rien oublier ; avec une sélection, ce repérage est sauté.
- **Ce qu'une personne tient** (guitare, sac, téléphone, bouteille…) et qui la touche est enlevé avec elle, pour ne
  pas rester à flotter seul. Les meubles, le tapis, la télévision restent.
- **Élément par élément** : les éléments éloignés les uns des autres sont refaits chacun dans leur propre morceau
  d'image, plus détaillé, puis remis à leur place. Le fond refait est donc plus net, surtout sur une petite image ou
  quand il y a beaucoup de choses à enlever ; le calcul est un peu plus long (une passe par groupe d'éléments).
- Quand le texte **est** le dessin (lettres décorées sur fond blanc, logo), sélectionnez plutôt le texte et
  utilisez **Effacer**. De petites lettres isolées et très espacées peuvent ne pas être trouvées.
- Le repérage du texte (PP-OCRv4, 4,7 Mo, licence Apache-2.0) est téléchargé automatiquement à la première
  utilisation (il est partagé avec Pixane Video).

- Module facultatif d'environ **26 Go** (licence Apache-2.0), à ajouter par **IA > Installer le moteur IA** (case
  « Récupérer le fond ») ; 32 Go de mémoire vive conseillés. Avec 16 Go, choisissez la **version légère** (case sous
  « Récupérer le fond » à l'installation, ou Édition > Préférences > Intelligence artificielle). Avec une carte graphique de 16 Go et plus, la **qualité
  maximale** se choisit au même endroit, puis *Installer ou compléter le moteur IA…* la télécharge. Le mode sans sélection utilise aussi **SAM 3.1** (déjà
  dans le moteur IA).

### Supprimer les personnes (menu IA)
L'IA (**SAM 3.1**) trouve **chaque personne** de la photo. Une fenêtre les montre : les personnes **cochées** (en
rouge) seront effacées ; **cliquez sur une personne** dans l'image (ou sur sa case) pour la cocher ou la décocher.
Au départ, tout est coché sauf le **sujet principal** (la personne nettement plus grande que les autres).
- **Effacer les personnes cochées** : elles sont sélectionnées (avec une petite marge pour les ombres et les
  cheveux), puis **Récupérer le fond** (ou **Effacer** s'il n'est pas installé) reconstruit le fond derrière elles
  (fenêtre de choix du résultat habituelle). Les personnes **gardées** ne sont pas touchées du tout, même collées
  à une personne effacée.
- **Seulement sélectionner** : pour compléter la sélection, par exemple une personne oubliée par l'IA (outil
  **Sélection d'objet**, Maj + clic), avant de lancer **IA > Effacer**.

### Retouche portrait (menu IA)
L'IA (**SAM 3.1**) trouve le visage, le cou, les yeux, les sourcils, les lèvres et les dents (quelques secondes),
puis une fenêtre de réglage s'ouvre, avec **aperçu en direct** sur la photo :
- **Lisser la peau** : atténue boutons, rougeurs et petites rides ; les contours (nez, yeux), les cils et les mèches
  de cheveux restent nets.
- **Garder le grain de la peau** : remet le grain et les pores, pour éviter l'effet « plastique » (80 % au départ :
  la peau reste naturelle).
- **Éclaircir les yeux** : plus d'éclat et de netteté dans les yeux.
- **Blanchir les dents** : moins jaunes, un peu plus claires.
S'applique au calque choisi (dans la sélection s'il y en a une) ; tous les visages trouvés sont retouchés.

### Réduire le bruit, Netteté, Restaurer une vieille photo (menu IA)
Ces trois actions travaillent sur l'image visible ; s'il y a une **sélection**, le résultat ne change que
l'intérieur. Comme les autres actions IA, le résultat va dans le calque choisi (Ctrl+Z annule).
- **Réduire le bruit (IA)** : enlève le grain (photo de nuit, téléphone) et les défauts de compression JPEG en
  gardant les détails. Modèle **SCUNet** (Apache-2.0, 72 Mo). Quelques secondes. Deux propositions : **Naturel**
  (proposée d'abord : un peu du grain d'origine est gardé, la peau ne devient pas lisse comme de la cire) et
  **Bruit réduit** (tout le bruit enlevé).
- **Netteté (IA)** : rend un flou léger plus net (contours, textes, détails) : la photo est agrandie ×4 par
  RealESRGAN, qui la nettoie, puis ramenée à sa taille ; Pixane Photo accentue ensuite doucement les contours
  (sans halo et sans faire ressortir le bruit). Sur une photo très texturée, le filtre *Netteté* (menu Filtres)
  peut être préférable. 15 à 20 secondes.
- **Restaurer une vieille photo…** : l'IA **redessine** toute la photo en enlevant rayures, taches, poussières,
  plis et grain, et en rendant le contraste et les visages plus nets. La photo garde **exactement sa taille et ses
  proportions**.
  - **Restaurer** garde les **couleurs d'origine** : une photo noir et blanc ou sépia le reste, une photo en couleur
    garde ses couleurs. L'IA ne fournit que la lumière et les détails ; Pixane Photo remet ensuite la teinte de
    l'original.
  - **Restaurer et coloriser** met en plus des couleurs naturelles à une photo en noir et blanc ou sépia.
  - Le résultat arrive dans un calque **« Restaurée »** (ou **« Restaurée et colorisée »**), et *Enregistrer sous*
    comme *Exporter pour le web* proposent un nom qui le dit : `photo_restauree.jpg`, `photo_restauree_colorisee.jpg`
    (sans accents, pour que le nom passe partout : sites web, autres logiciels, pièces jointes).
   Deux propositions, environ **2 minutes chacune** ;
  *Autres propositions* en redemande. L'IA peut changer de petits détails (traits d'un visage, lettres) :
  comparez bien avec l'original (œil du calque). Modèle **Flux Kontext dev** (11,9 Go, licence FLUX.1 [dev], usage
  **non commercial**), facultatif : case *Flux Kontext* dans **IA > Installer le moteur IA…**.

### Ciel, couleurs, lumière, profondeur (IA)
- **Sélection > Sélectionner le ciel (IA)** : l'IA (SAM 3.1) trouve le ciel et le sélectionne, bord un peu élargi et
  adouci pour que la ligne d'horizon se raccorde. Pixane Photo affine ensuite le bord d'après les couleurs : le ciel vu
  entre les branches d'un arbre nu est sélectionné aussi (et, avec *Remplacer le ciel*, les branches gardent leur
  couleur). Ensuite, tous les outils marchent sur cette sélection (réglages,
  Remplir…). Quelques secondes.
- **IA > Remplacer le ciel…** : choisissez le nouveau ciel sur des **vignettes d'exemple** (ciel bleu avec quelques nuages, grands nuages, coucher
  de soleil, ciel d'orage, nuit étoilée, aube). Pixane Photo sélectionne le ciel (nuages compris), Flux Kontext redessine
  la photo avec ce ciel, et **seul le ciel** en est gardé : le reste garde ses pixels d'origine. Deux propositions,
  environ 2 minutes chacune. Au bord d'un toit ou d'un arbre, l'IA peut laisser un petit reste décalé : choisissez la
  meilleure proposition, ou retouchez (tampon, Effacer). Le ciel reste sélectionné : pour l'harmoniser, un réglage de
  couleur sur le reste de la photo (Sélection > Inverser) aide souvent.
- **IA > Coloriser** : met des couleurs naturelles à une photo en noir et blanc (sans la restaurer) ; avec une
  sélection, seulement dedans. Flux Kontext, deux propositions, environ 2 minutes chacune. L'IA ne fournit que la
  **couleur** : la lumière et les détails restent ceux de la photo (aucun visage ni détail changé), et la couleur
  est posée sur toute l'image.
- **Sélectionner le ciel**, **Remplacer le ciel** : un titre posé sur le ciel (pochette) n'en fait pas partie : il reste net et entier, et le creux de ses lettres (O, A…) prend le nouveau ciel.
- **IA > Changer la lumière…** : lumière dorée de fin de journée, lumière douce de studio, lumière marquée venant
  de la gauche ou de la droite, contre-jour, nuit éclairée par des lampadaires, néons colorés, temps couvert ; une
  vignette d'exemple pour chacune (double-clic : choisir et lancer). Avec une sélection, seulement dedans. Flux
  Kontext redessine la photo avec cette lumière, en gardant les personnes et les objets. Comparez bien : l'IA peut
  changer de petits détails. Une proposition où l'IA a recomposé l'image (recadrée, titre perdu) est écartée
  d'office, pour Coloriser aussi.
- **Filtres > Flou selon la profondeur (IA)…** : comme le flou d'arrière-plan d'un appareil photo. L'IA calcule la
  distance de chaque point (quelques secondes) ; une fenêtre montre cette carte (clair = proche, foncé = loin) :
  **cliquez sur ce qui doit rester net** (au départ : ce qui est le plus proche). **Flou** règle la force, **Zone
  nette** la profondeur gardée nette autour du point. **Garder net tout le sujet** (cochée au départ) : le
  détourage rattrape ce que la carte met à tort au loin, par exemple une veste grise devant un mur gris. **Ne pas
  flouter ce qui est plus proche que le point net** : utile seulement quand vous cliquez sur quelque chose au loin
  (sinon rien n'est devant, la case ne change rien). Les **titres posés sur la photo** (pochette) restent nets. **Si l'IA se trompe** : choisissez *Pinceau : garder net* ou *Pinceau : rendre flou* et peignez sur la carte
  (vert = net, rouge = flou ; *Taille du pinceau* ; *Effacer les coups de pinceau*). Aperçu en direct sur la photo ; s'applique au calque choisi (dans la sélection s'il y en a une). Modèle
  **Depth Anything 3 Small** (137 Mo, Apache-2.0), facultatif : case *Flou selon la profondeur* à l'installation de
  Pixane Photo, ou dans **IA > Installer le moteur IA…**.

### Piloter Pixane Photo par un assistant IA

Un assistant IA (Claude Code, Claude Desktop ou un autre logiciel compatible **MCP**) peut retoucher la photo à votre
place : « éclaircis un peu la photo, recadre-la en carré autour du visage, ajoute le texte Joyeux anniversaire en
haut, puis enregistre-la en JPEG sur le bureau ».

**Quels assistants ?** Pas seulement Claude : Pixane Photo utilise **MCP**, un protocole ouvert.

| Assistant | Branchement à Pixane Photo |
|---|---|
| **Claude Code**, **Claude Desktop** (Anthropic) | en un clic |
| **Codex** (OpenAI), **Gemini CLI** (Google), **LM Studio** (IA sur votre PC) | en un clic aussi ; réglages faits d'après leur documentation, pas encore essayés en situation réelle |
| **Cursor**, **VS Code** avec GitHub Copilot | à la main, avec **Copier le texte d'installation** ; compatibles d'après leur documentation, pas encore essayés avec Pixane Photo |
| Autre logiciel qui accepte un serveur MCP local (« stdio ») | à la main, de la même façon |

Un assistant utilisé seulement dans le navigateur (le site de ChatGPT, par exemple) ne peut pas se brancher directement :
Pixane Photo n'est accessible que depuis votre ordinateur.

Pour **Codex**, **Gemini CLI** et **LM Studio** : boutons **Brancher à…** dans les Préférences, puis relancez l'assistant. Le
reste de sa configuration est gardé, avec une copie terminée par `.avant-pixane`. Dans LM Studio, activez ensuite
`pixane-photo` dans les outils de la conversation, avec un modèle qui sait utiliser des outils.

- **Le plus simple : IA > Ouvrir Claude Code (piloter Pixane Photo)**. Claude Code s'ouvre dans un terminal, déjà branché :
  décrivez la retouche voulue. S'il n'est pas installé, Pixane Photo propose sa page d'installation.
  Il s'ouvre toujours dans le même dossier, quelle que soit l'image ouverte, et y retrouve sa mémoire et ses conversations :
  *Documents\Pixane Photo*, ou celui choisi dans **Préférences > Intelligence artificielle > Dossier de Claude Code**.
- **Brancher une fois pour toutes** : **Préférences > Intelligence artificielle**, boutons **Brancher à Claude Code** et
  **Brancher à Claude Desktop** (puis relancez l'assistant). La case **Laisser un assistant IA piloter Pixane Photo** se
  coche en même temps ; décochez-la pour tout couper. L'installateur le propose aussi (case *Brancher Pixane Photo aux
  assistants IA*). Pour un autre assistant compatible MCP : **Copier le texte d'installation** et suivez-le.
- La pastille **Assistant IA**, en bas à droite, montre l'état : grise (non connecté), orange qui clignote (connexion),
  verte (connecté, avec son nom et l'heure de sa dernière action dans la bulle), rouge (problème expliqué dans la bulle).
- Pixane Photo doit être ouvert. Le branchement ne marche que **sur cet ordinateur** et il est protégé par une clé
  tirée au hasard. Pixane Photo n'envoie rien sur Internet ; ce que vous dites à l'assistant suit les règles de
  l'assistant que vous avez choisi.
- L'assistant peut : lire l'image (taille, calques, sélection), la **regarder**, ouvrir une image ou en créer une,
  sélectionner (tout, rectangle, ellipse, inverser), recadrer, changer la taille, tourner, retourner, appliquer les
  **réglages** et les **filtres**, ajouter et régler des calques, ajouter un **texte**, utiliser les outils IA sans
  fenêtre (sélectionner le sujet, supprimer l'arrière-plan, Upscale, réduire le bruit), annuler et exporter une
  copie. Pour **Effacer**, **Récupérer le fond**, **Remplir**, **Agrandir l'image**, **Modifier avec une consigne**,
  **Coloriser**, **Netteté** et l'**Upscale d'un calque**, la fenêtre des propositions s'ouvre et **l'assistant choisit lui-même** : il regarde
  toutes les propositions, vérifie les détails à 100 %, garde la plus propre, ou en demande d'autres (ou des variantes
  d'une proposition). Si vous lui dites « c'est moi qui choisis », il vous laisse choisir dans la fenêtre.
- **Sa façon de travailler** : il utilise **d'abord les outils de Pixane Photo** et regarde le résultat. Si ce n'est
  toujours pas assez propre, il peut faire mieux par ses propres moyens sur votre PC (Claude Code, par exemple, avec un
  petit programme), puis il remet le résultat dans l'image **comme un calque** : il reste annulable (Ctrl+Z) et il vous
  dit ce qu'il a fait. Il ne touche jamais à vos fichiers d'origine.
- **Pour une série d'images** (un dossier de pochettes, par exemple), il peut **enregistrer chaque résultat en projet**
  Pixane Photo (.piximg : calques et textes gardés modifiables) puis **fermer l'image** avant de passer à la suivante.
  Il ne remplace jamais un fichier qui existe déjà sans que vous le lui demandiez.
- Pendant qu'un calcul de l'IA tourne, il peut toujours **regarder** l'image et son état. La fenêtre des propositions
  n'apparaît qu'une fois toutes les propositions prêtes, avec « l'assistant IA choisit » dans son titre : vous n'avez
  rien à y faire.
- Pendant qu'il travaille (et 10 minutes après), la question « Fichier modifié… Le recharger ? » attend : elle ne le
  bloque plus en votre absence. Avec deux fenêtres de Pixane Photo, il pilote la dernière ouverte ; si vous la fermez, il
  retrouve l'autre tout seul.
- Il peut **mélanger** plusieurs propositions (la gauche de l'une, la droite de l'autre, une zone d'une troisième).
- **Montrez-lui un défaut** avec l'outil **Marque** : il en lit la place et votre note, le corrige, puis enlève la marque.
- Il peut **continuer un fond sans IA**, voir une **vue qui amplifie les raccords** presque invisibles, poser une **version plus nette**
  de la même photo sur une version large mais molle (place, échelle et couleurs réglées toutes seules), et trouver les **polices les
  plus proches** des lettres d'un titre.
- Il peut **récupérer un titre** de l'image en calque vectoriel, et regarder l'image **à la taille d'une vignette**.
- Il peut **arrêter un calcul de l'IA** en cours, et **recharger** une image dont le fichier a été réécrit par un autre
  programme. Il n'enregistre jamais par-dessus un tel fichier sans vous le demander ou l'avoir rechargé.
- Si la police demandée n'a pas la graisse voulue sur votre PC (par exemple Montserrat installée sans fichier
  « Bold »), il en est prévenu et choisit une graisse qui existe.
- **Titres nets à toutes les tailles** : il peut donner au texte un contour, une ombre, un fond arrondi (bandeau), le
  courber ou le poser sur une ligne (diagonale, vague) ; poser un **style de calque** sur n'importe quel calque
  (contour, ombre, **extrusion 3D**, lueur, biseau, dégradé, styles tout prêts) ; dessiner un **rectangle arrondi**
  avec un remplissage et un contour de couleurs différentes, une étoile ou un polygone ; importer un **SVG en calque
  vectoriel**. Tout reste modifiable, et vous pouvez ensuite agrandir ces calques (Ctrl+T) sans perdre de netteté.
- Pour les textes, il connaît les **graisses** de chaque police (Light, Regular, Medium, Bold…) et peut viser une
  **hauteur des capitales** précise. Pour une pochette carrée posée dans une image 16:9, il peut **prolonger le calque
  jusqu'aux bords** sans changer la taille de l'image.
- Il travaille aussi **calque par calque** : transformer un calque (taille, place, rotation, miroir, comme Ctrl+T ;
  « tout visible » ou « remplir l'image »), faire un **Upscale d'un seul calque** puis le remettre aux proportions de
  l'image, changer la **taille de la zone de travail** sans étirer, **modifier un texte** existant (police, taille,
  couleur, espacement des lettres, interligne, alignement), supprimer, monter, descendre ou renommer un calque,
  **importer une image** comme calque, **copier un calque** vers une autre image ouverte, dessiner une ligne, un
  rectangle ou une ellipse, voir une **zone à 100 %** ou un calque seul. Il connaît la liste de vos polices.
- **Tout reste sous votre contrôle** : chaque changement va dans l'historique (Ctrl+Z) et dans le panneau
  **Changements de l'assistant**. **Garder** les accepte tous ; **Tout refuser** remet l'image comme elle était
  avant le premier changement (Ctrl+Y les retrouve si vous changez d'avis).

---

## 6. Les calques

Une image peut avoir plusieurs **calques**, empilés comme des feuilles transparentes : celui du haut passe
devant. Une photo ouverte a un seul calque, « Arrière-plan ».

### Pixels hors de la feuille

Comme dans Photoshop, un calque peut être **plus grand que la feuille** : une image collée en taille réelle, un
élément poussé au bord avec Déplacer ou agrandi avec Ctrl+T. Ce qui dépasse **ne se voit pas, mais n'est jamais
coupé** : on peut le ramener, le réduire, le réafficher.
- **Déplacer**, **Transformer (Ctrl+T)**, le cadre à poignées, **Taille de la zone de travail**, **Taille de
  l'image**, les **rotations** et **miroirs** travaillent sur le calque entier. Le cadre à poignées montre aussi
  ce qui dépasse.
- **Fusionner** (Ctrl+E) des calques de tailles différentes garde la taille du plus grand : ce qui dépasse de chacun
  est réuni, rien n'est coupé.
- Le **pinceau**, la **gomme**, les **filtres** et l'IA ne changent que ce qui est dans la feuille ; la partie
  dehors reste telle quelle.
- **Image > Tout faire apparaître** : la feuille s'agrandit juste assez pour montrer tout ce qui dépasse
  (Ctrl+Z pour revenir).
- Enregistré en **.piximg**, **PSD** et **ORA** (Photoshop, Krita et GIMP le relisent). JPEG, PNG… n'enregistrent
  que la feuille. **Recadrer** et **Aplatir** suppriment ce qui dépasse.

### Le panneau Calques
| Élément | Rôle |
|---|---|
| **Liste** | Le calque du haut est en haut. Cliquez sur un calque pour le choisir (il est surligné) |
| **Œil** | Afficher / masquer le calque (pratique pour comparer avant / après une retouche IA) |
| **Vignette** | Aperçu du calque, à la forme de l'image ; le damier gris montre les parties transparentes |
| **Nom** | Double-clic sur le nom pour renommer ; double-clic ailleurs sur la ligne : style du calque |
| **Opacité** | Transparence du calque choisi, de 0 % (invisible) à 100 % ; affichée sous le nom quand < 100 % |
| **Cadenas** (à droite du nom) | Verrouille le calque pour le protéger : il ne peut plus être gommé, supprimé ni fusionné, et son opacité est bloquée ; Aplatir est désactivé tant qu'un calque est verrouillé. Les actions IA sont refusées avec un message : Effacer et Remplir si le calque choisi est verrouillé, Agrandir et Upscale de toute l'image si un calque quelconque est verrouillé (ils changent la taille de tous les calques), Upscale du calque si ce calque est verrouillé. On peut toujours le masquer, le renommer et le monter / descendre. Le cadenas ouvert est discret, le cadenas fermé bien visible. Le verrou est gardé dans les fichiers .piximg et .ora |
| **Glisser un calque** | Changer sa place dans la pile à la souris : prenez la ligne (sur le nom) et glissez-la vers le haut ou le bas ; un **trait orange** montre où il ira. Lâché juste sous un calque d'un groupe ouvert, il entre dans le groupe ; un groupe bouge avec ses calques. Une seule étape dans Annuler |
| **Mode de fusion** (liste en haut du panneau) | Comment le calque se mélange à ce qui est dessous (voir plus bas) |
| **Vignette du masque** (à droite de la vignette) | Le masque du calque, s'il en a un. Clic : on peint le masque (cadre orange) ; clic sur la vignette du calque : on repeint les pixels. Maj+clic : désactiver / réactiver le masque (barré en rouge) |
| **Ctrl+clic** sur un calque | L'ajoute aux calques choisis (ou l'en retire) : on peut en choisir plusieurs, ils sont surlignés en bleu |
| **Maj+clic** sur un calque | Choisit tous les calques entre le calque actif et celui-ci |
| **Clic droit** | Menu du calque : renommer, dupliquer, supprimer, fusionner, aplatir, grouper, style, masque, afficher / masquer, verrouiller, nouveau calque. Avec plusieurs calques choisis : **Fusionner les calques choisis**, les supprimer, les afficher ou les masquer |

### Les boutons (de gauche à droite)
| Bouton | Action |
|---|---|
| **Nouveau calque** | Ajoute un calque vide au-dessus du calque choisi (Ctrl+Maj+N) |
| **Nouveau groupe** | Crée un dossier de calques (Ctrl+G met les calques choisis dans un groupe) |
| **Masque** | Ajoute un masque au calque choisi (d'après la sélection s'il y en a une) |
| **Réglage** | Menu : nouveau calque de réglage (Niveaux, Courbes, Balance, Noir et blanc, Vibrance, Réglages de l'image) |
| **Dupliquer** | Copie le calque choisi (Ctrl+J) ; un groupe est copié avec ses calques |
| **fx** | Style du calque (voir plus bas) |
| **Monter / Descendre** | Change la place du calque dans la pile ; entre dans un groupe ouvert, en sort au bord ; un groupe bouge avec ses calques |
| **Fusionner** (Ctrl+E) | Plusieurs calques choisis : les réunit en un seul (à la place du plus haut, avec son nom). Un seul : le réunit avec celui du dessous (opacité, masque et mode appliqués). Refusé pour un calque verrouillé, un groupe ou un calque de réglage |
| **Aplatir** | Réunit tous les calques visibles en un seul « Arrière-plan » |
| **Supprimer** | Supprime le calque choisi, ou tous les calques choisis (un groupe : avec ses calques) |

### Modes de fusion
Les mêmes que Photoshop, rangés par familles : **Normal** ; **Obscurcir**, **Produit**, **Densité couleur +** (ce qui
assombrit) ; **Éclaircir**, **Superposition**, **Densité couleur −**, **Densité linéaire − (Ajout)** (ce qui éclaircit) ;
**Incrustation**, **Lumière tamisée**, **Lumière crue** (contraste) ; **Différence**, **Exclusion** ; **Teinte**,
**Saturation**, **Couleur**, **Luminosité**. Exemples : *Produit* pour une ombre ou une texture sombre, *Superposition*
pour une lueur, *Incrustation* pour une texture de papier, *Couleur* pour teinter. Gardés dans les fichiers .piximg,
.ora et .psd.

### Masques de calque
Un masque **cache une partie du calque sans l'effacer** : noir = caché, blanc = visible, gris = à moitié. On peut
toujours revenir en arrière en repeignant en blanc.
- **Calque > Masque de calque** : *Ajouter : tout visible*, *Ajouter : montrer la sélection*, *Ajouter : cacher la
  sélection* ; *Peindre le masque / les pixels* (Ctrl+\) ; *Désactiver le masque* ; *Inverser le masque* ; *Masque
  vers sélection* ; *Appliquer le masque* (mis dans les pixels) ; *Supprimer le masque*.
- **Peindre le masque** : choisissez-le (clic sur sa vignette), puis le **pinceau de couleur** (en noir, il cache ;
  en blanc, il montre ; en gris, à moitié), la **gomme de calque** (cache), le **dégradé** (fondu progressif, par
  exemple pour fondre deux photos) ou le pot de peinture. Les réglages et filtres s'appliquent aussi au masque.
- Exemple : *Supprimer l'arrière-plan* puis un masque plutôt qu'une gomme : un bout de sujet coupé par erreur se
  récupère en peignant en blanc.
- Les masques suivent le calque (Ctrl+T, recadrer, taille de l'image, Upscale) et sont gardés en .piximg, .ora et .psd.

### Groupes
Un **groupe** range plusieurs calques dans un dossier : on peut les masquer, les déplacer, les dupliquer ou les
supprimer d'un coup, et donner au groupe une opacité, un mode de fusion et un masque qui valent pour tout son contenu.
- **Ctrl+G** (Calque > Grouper les calques) : met les calques choisis (Ctrl+clic ou Maj+clic dans le panneau) dans
  un même nouveau groupe, placé à l'endroit du plus haut ; ils gardent leur ordre. Un groupe choisi y entre avec tout
  son contenu. Avec un seul calque choisi : ce calque seul. **Ctrl+Maj+G** : défait le groupe (les calques restent).
- **Déplacer un groupe** : choisissez le groupe, puis l'outil Déplacer (V), à la souris ou aux flèches : tous ses
  calques bougent ensemble (une seule étape d'Annuler). De même pour plusieurs calques choisis (Ctrl+clic).
- **Cadres en pointillés** : chaque **texte** (même entièrement dans l'image) et chaque calque qui **dépasse de
  l'image** (image, forme…) a un cadre qui montre où il est, avec n'importe quel outil, même quand il n'est pas
  choisi : gris pour les autres calques, en couleur pour le calque choisi.
- **Calque > Pixelliser** (aussi au clic droit) : *Texte*, *Forme, pinceau, remplissage*, *Style du calque* (les
  effets deviennent des pixels), *Objet dynamique* (sa meilleure version et ses filtres modifiables sont oubliés) ou *Calque entier* (tout à la
  fois). Le calque devient une image ordinaire ; Annuler revient en arrière.
- La flèche à gauche du groupe le **replie** ou le **déplie**. Les calques d'un groupe sont décalés vers la droite.
- Monter / Descendre fait entrer un calque dans un groupe ouvert, ou l'en fait sortir.

### Barre d'accès rapide
Une 2e ligne de boutons sous la barre du haut, toujours là quel que soit l'outil : Transformer (Ctrl+T), pivoter
l'image de 90° à gauche / à droite, retourner l'image entière, Grouper / Dégrouper, retourner le calque (symétries),
Aligner (6) et Répartir (2). La bulle de chaque bouton dit ce qu'il fait. **Affichage > Barre d'accès rapide** la
masque ou la remet (masquée : Aligner et Répartir reviennent dans la barre de l'outil Déplacer).

**À son goût** : **Affichage > Personnaliser la barre d'accès rapide…** (ou clic droit sur la barre) : à gauche toutes
les commandes des menus, à droite celles de la barre dans l'ordre. **Ajouter →** (ou double-clic) y met la commande
choisie, **← Retirer** l'enlève, **Monter / Descendre** change sa place, **Ajouter un séparateur** sépare des groupes,
**Par défaut** remet la barre d'origine. Le choix est gardé, même en changeant de langue. Chaque commande a sa propre
icône : la barre ne montre que les icônes, le nom s'affiche en passant la souris dessus.

### Aligner, répartir, retourner les calques
Dans le menu **Calque** et dans la **barre d'accès rapide**. Pixane Photo prend ce que les calques contiennent vraiment (sans le vide transparent autour). Un groupe choisi
bouge comme un seul bloc ; les calques verrouillés ne bougent pas ; un seul Ctrl+Z annule.
- **Aligner** : bords gauches, centres horizontaux, bords droits, bords hauts, centres verticaux, bords bas.
  **Plusieurs calques choisis** : ils s'alignent entre eux (ex. « bords gauches » : sur celui qui est le plus à
  gauche). **Un seul calque** : il s'aligne sur la **sélection** s'il y en a une, sinon sur **l'image** (ex. centres
  horizontaux + centres verticaux = centré dans l'image).
- **Répartir** (3 calques choisis ou plus) : horizontalement ou verticalement, le premier et le dernier restent en
  place ; les autres sont placés pour que l'espace entre deux voisins soit le même partout.
- **Retourner le calque** : symétrie horizontale (gauche ↔ droite) ou verticale (haut ↔ bas). Un seul calque : il se
  retourne sur place (s'il y a une sélection : seulement la partie sélectionnée). Plusieurs calques ou un groupe : ils
  se retournent ensemble, comme un seul dessin. Un texte retourné devient une image. (Image > Retourner retourne
  toute l'image, tous les calques.)

### Calques de réglage
Un **calque de réglage** applique un réglage (Niveaux, Courbes, Balance des couleurs, Noir et blanc, Vibrance,
Réglages de l'image) à **tout ce qui est dessous**, sans toucher aux pixels : on peut le modifier (double-clic
dessus, ou **Calque > Modifier le réglage…**), le masquer (œil), baisser son opacité ou le supprimer à tout moment.
- **Calque > Nouveau calque de réglage**, ou le bouton **Réglage** du panneau. S'il y a une sélection, elle devient
  le masque du calque de réglage (le réglage ne s'applique que là).
- Dans un groupe, il ne règle que les calques du groupe placés dessous.
- Gardé tel quel en .piximg ; en .ora et .psd, il devient un calque d'image (le résultat).

### Calques de remplissage
**Calque > Nouveau calque de remplissage** (ou le bouton **Réglage** du panneau Calques, en haut de la liste) : un
calque qui couvre toute la feuille d'une **couleur unie**, d'un **dégradé** ou d'un **motif**, et qui reste
**modifiable** (double-clic dessus).
- **Dégradé** : style linéaire, radial, angulaire, réfléchi ou losange ; **Angle**, **Échelle**, **Inverser**. Au
  départ : de la couleur de peinture au blanc.
- **Motif** : un motif de la bibliothèque, à l'échelle voulue.
- S'il y a une sélection, elle devient le **masque** du calque (le remplissage ne se voit que là).
- Il est redessiné quand la feuille change de taille (taille de l'image, zone de travail, recadrer…) ; gardé en
  .piximg ; en .ora et .psd, il devient un calque d'image. *Convertir en image* (clic droit) le fige.

### Harmoniser un collage (Calque > Harmoniser avec l'arrière-plan…)
Un objet collé d'une autre photo jure souvent : lumière plus froide, noirs moins profonds… Choisissez son calque
(l'objet détouré, avec de la transparence autour, posé au-dessus de la photo) : il prend la lumière de la photo
qui l'entoure.
- **Lumière (noirs et blancs)** : mêmes noirs et mêmes blancs que la photo autour.
- **Couleur de la lumière** : même teinte de lumière (mesurée sur les parties claires : une chemise rouge posée
  sur de l'herbe ne devient pas verte).
- **Adoucir le bord** : bord plus doux, vers l'intérieur de l'objet.
Aperçu en direct, une étape dans Annuler.

### Style du calque : ombres, contour, lueur, relief… (Ctrl+Alt+F)
Des **effets ajoutés au calque**, toujours modifiables : les pixels du calque ne sont pas touchés. Pour l'ouvrir :
**double-clic** sur un calque (ailleurs que sur son nom), bouton **fx** du panneau, ou menu **Calque > Style du
calque…**. La photo montre le résultat en direct ; **OK** garde le style (une seule étape dans Annuler),
**Annuler** remet tout comme avant.

| Effet | Ce qu'il fait |
|---|---|
| **Ombre portée** | Ombre décalée sous le calque. Case **Ombre réaliste** : nette près de l'objet, de plus en plus floue en s'éloignant, comme une vraie ombre |
| **Ombre interne** | Ombre à l'intérieur des bords (effet creusé) |
| **Lueur externe / interne** | Halo de couleur autour du calque, ou depuis ses bords (ou son centre) vers l'intérieur |
| **Contour** | Trait autour du calque : à l'extérieur, au centre ou à l'intérieur, épaisseur au choix |
| **Biseau et relief** | Donne du volume : biseau interne, externe ou estampage ; vers le haut ou le bas ; hauteur de la lumière |
| **Incrustation couleur** | Recouvre le calque d'une couleur (modes Normal, Produit, Écran, Incrustation) |
| **Incrustation dégradé** | Recouvre le calque d'un dégradé linéaire ou radial, angle et échelle au choix ; un clic sur le dégradé ouvre l'éditeur de dégradé (plusieurs couleurs, opacité) |
| **Incrustation de motif** | Recouvre le calque d'un motif de la bibliothèque, répété (mode, opacité, échelle de 10 à 1000 %) |
| **Ombre au sol** | Pour un objet détouré : ombre couchée sur le sol, en perspective, nette au pied et floue au bout. **Tirez le point rond sur la photo** pour choisir sa direction et sa longueur |
| **Extrusion 3D** | Volume plein derrière le calque, pour les titres « 3D » de dessin animé : profondeur, direction, couleur près des lettres et couleur au fond (dégradé de l'une à l'autre). Case **Partir du contour** : le volume suit aussi le contour extérieur |
| **Matière 3D** | Lettres ou formes en **pierre, marbre, métal brossé, or, bois, rouille** ou **sang** : relief, bord arrondi, usure des bords, épaisseur, lumière. Calculé par Pixane Photo, sans IA. **Taille des détails** : environ un tiers de la hauteur des lettres. **Variante** : un autre dessin de la même matière. **Teinte** : une autre couleur, avec les mêmes détails |

- **Styles tout prêts** (en haut) : Ombre douce, Ombre réaliste, Ombre au sol, Autocollant, Contour noir, Contour
  seul, Néon, Or, Chrome, Relief, Gravé, Feu, Bonbon, Verre, Ombre longue, Contour double, Arc-en-ciel, Glitch,
  Rétro 80, Argent, Glace, Bande dessinée, Texte 3D, Texte 3D doré, Pierre, Marbre, Métal, Or massif, Bois, Rouille, Sang, Titre 3D (contour, extrusion et ombre). Les vignettes sont calculées **sur votre calque**. Un
  clic l'essaie, puis chaque effet reste réglable.
- **Dernier style retenu** : sur un calque sans style, la fenêtre s'ouvre avec le dernier style validé par OK (**Tout
  enlever** : repartir de zéro ; **Annuler** : rien ne change). Un effet ajouté reprend ses derniers réglages.
- **Plusieurs fois le même effet** (deux contours, trois ombres…) : bouton ⧉. Le premier de la liste passe devant.
  ▲ / ▼ changent l'ordre, ✕ supprime, la case à cocher éteint un effet sans le perdre.
- **Remplissage** : opacité du contenu seul, les effets restent. À 0 % : il ne reste que le contour ou l'ombre
  (texte en contour, verre…).
- **Lumière commune** (cochée par défaut) : tous les calques ont la même lumière ; changer son angle sur un calque
  le change partout.
- **Enregistrer ce style…** : il rejoint les styles tout prêts (clic droit dessus pour le supprimer).
- Les effets **suivent le calque** : Ctrl+T, Taille de l'image et Upscale les agrandissent ou les réduisent avec lui.
  Ils suivent aussi un texte modifié ou un calque déplacé.
- Menu **Calque** : **Copier le style** / **Coller le style** (sur un autre calque), **Enlever le style**, **Mettre
  le style dans les pixels** (pour gommer ou peindre le calque avec ses effets).
- **Copier la matière d'un logo** (chrome, or, craie, feu…) : tracez un cadre autour du logo, ou sélectionnez sa forme, ou
  choisissez son calque détouré, puis **Calque > Copier la matière d'un logo** : la sélection montre ce qui a été pris (à
  corriger au pinceau de sélection puis à recopier si besoin). Choisissez ensuite votre calque de texte ou de forme, même dans
  une autre image, puis **Calque > Coller la matière sur ce calque**. Les **vrais pixels du logo** sont replacés sur vos
  lettres, en suivant les bords, le relief et la hauteur (le reflet d'un chrome reste à sa place), sans IA, en quelques
  secondes. Le résultat est un nouveau calque ; le vôtre est gardé, caché dessous. Meilleur avec un grand logo net et des
  lettres d'épaisseur proche.
- Enregistrement : en **.piximg**, les styles restent modifiables. En **.psd** et **.ora**, ils sont mis dans les pixels
  (visibles dans Photoshop, Krita, GIMP, mais plus modifiables). Les styles d'un PSD ouvert sont repris et restent modifiables (voir chapitre 2).
- Fusionner ou aplatir met aussi les effets dans les pixels.

### Gomme de calque (G)
Efface les pixels du **calque choisi** avec le pinceau rond (taille : curseur « Taille » ou `[` `]`).
Exemple : une retouche IA réussie sauf sur un bord → choisissez son calque et gommez ce bord ; la photo
d'origine réapparaît dessous. Les zones effacées d'un calque seul apparaissent en damier.
À ne pas confondre avec la **Gomme de sélection** (E), qui ne touche qu'au rouge de la sélection.
Sur un calque verrouillé, la gomme ne fait rien et un message en bas de la fenêtre l'indique.

Toutes les actions sur les calques s'annulent avec Ctrl+Z (changer de calque choisi ne compte pas).

---

## 7. Le texte

Outil **Texte** (touche **T**, icône « T » dans la barre d'outils). Le panneau **Texte** s'ouvre à gauche.

### Écrire, déplacer, tourner
- **Largeur du panneau Texte** : tirez son bord droit à la souris pour l'élargir ; la largeur est retenue.
- **Cliquer sur la photo** : un nouveau texte « Texte » apparaît à cet endroit, sur **son propre calque**.
  Tapez directement : le mot proposé est remplacé. La case du panneau accepte plusieurs lignes (Entrée).
- **Cliquer sur un texte existant** : il est choisi et ses réglages s'affichent ; on peut le modifier à tout
  moment, même après avoir enregistré en **.piximg** et rouvert.
- **Double-clic** sur un texte de la photo (avec n'importe quel outil) ou sur un **calque de texte** (hors de son
  nom) : l'outil Texte s'ouvre sur ce texte, prêt à être tapé. Le style (fx) d'un calque de texte reste au bouton
  **fx** du panneau Calques.
- **Clic posé par erreur** : **Ctrl+Z** retire le nouveau texte (tant qu'on n'a rien tapé ; sinon il annule d'abord
  la frappe).
- Le texte s'applique **au fur et à mesure** : rien à valider.
- **Choisir des lettres sur la photo** : glissez sur les lettres du texte (comme dans la case du panneau) ;
  **double-clic** sur un mot : le mot entier. Les lettres choisies sont surlignées et se règlent comme dans la case.
- **Déplacer le texte** : glissez son **bord en pointillés**, ou **Ctrl + glisser** n'importe où sur le texte (aussi
  avec l'outil Déplacer, V).
- **Poignée ronde** au-dessus du cadre : tourner le texte (**Maj** : par pas de 15°), ou case *Rotation*.
- Le nom du calque suit la première ligne du texte (tant qu'on ne l'a pas renommé à la main).
- Sans texte choisi, les réglages du panneau servent pour le **prochain** texte ; Pixane Photo retient aussi le
  dernier style utilisé (police, couleur, effets…). La taille du nouveau texte est calculée d'après la photo.

### Réglages du panneau
| Réglage | Effet |
|---|---|
| **Police** | Toutes les polices installées dans Windows. La liste montre chaque police **avec le début de votre texte** (ou de la partie sélectionnée dans la case), sinon « Aa Bb Cc 123 ». En passant la souris sur une police, **le texte de la photo la prend tout de suite** pour voir le résultat ; liste fermée sans choisir : il revient comme avant. Au-dessus : **Style** (Toutes, Avec empattements, Sans empattements, Manuscrites, Fantaisie, Chasse fixe : seulement les polices de ce style, lu dans chaque police ; quelques polices de fantaisie peuvent être mal rangées) et **Liste** (Petite, Moyenne, Grande : taille de la liste et de l'aperçu), retenus |
| **Taille** | Hauteur des lettres, en pixels de la photo |
| **Couleur** (pastille) | Couleur des lettres, avec la transparence (canal alpha). Pendant le choix, **le texte de la photo montre la couleur** ; Annuler la remet comme avant (de même pour le contour, l'ombre et le fond) |
| **G / I / S / B** | Gras, italique, souligné, barré |
| **Alignement** | À gauche, centré, à droite (pour plusieurs lignes), **justifié** (texte en cadre : lignes étirées jusqu'aux deux bords) |
| **Lettres** | Espace ajouté entre les lettres, en % de la taille (négatif = lettres serrées) |
| **Lignes** | Écart entre les lignes, × la taille des lettres |
| **Rotation** | Angle en degrés |
| **Courbe** | Texte en arc : positif = en voûte, négatif = en creux, 360° = cercle complet |
| **Largeur / Hauteur** | Étirer ou tasser les lettres (100 % = normal) |
| **Casse** | Comme tapé, TOUT EN MAJUSCULES, tout en minuscules, Petites capitales, Première Lettre En Majuscule (le texte tapé ne change pas : on peut revenir) |
| **Position** | Normale, **exposant** (m², 1er) ou **indice** (H₂O) : lettres plus petites, montées ou descendues |
| **Ligne de base** | Monter (positif) ou descendre (négatif) des lettres, en % de la taille |
| **Crénage** | *De la police* : espaces corrigés entre certaines paires (AV, To…) ; *Aucun* : espaces bruts |
| **Ici** | Crénage à la main entre les deux lettres autour du curseur, en millièmes de la taille (aussi **Alt+flèches** dans la case, **Ctrl+Alt+flèches** : 5 fois plus) |
| **Ligatures, Fractions, Chiffres anciens** | Options de la police (OpenType) : fi/fl liés, 1/2 → ½, chiffres de hauteurs variées. Sans effet si la police ne les a pas |
| **Bords lissés** | Décoché : bords nets pixel par pixel (pour le pixel art ou les petits textes) |
| **Renforcer les bords** | 0 à 100 % : lettres plus nettes et un peu plus fortes, sans crénelage (surtout pour les petits textes) |
| **Texte vertical** | Lettres les unes sous les autres ; chaque ligne devient une colonne (de droite à gauche) |
| **Texte en cadre** | Les lignes se coupent toutes seules à la **largeur du cadre** ; **hauteur du cadre** : ce qui dépasse est caché (0 = auto : selon le texte) |
| **Retrait / Entre paragraphes** | Alinéa de la première ligne de chaque paragraphe ; espace ajouté entre les paragraphes (% de la taille) |
| **Déformation** | Comme « Déformer le texte » de Photoshop : Arc, Arc inférieur / supérieur, Arche, Renflement, Drapeau, Vague, Poisson, Montée, Œil de poisson, Gonflement, Compression, Torsion. **Force** : -100 à 100 % ; **Distorsion horiz. / vert.** : effet de perspective |
| **Contour** | Trait autour des lettres : couleur et épaisseur |
| **Ombre portée** | Couleur, distance, direction (0° = vers la droite, 90° = vers le bas) et flou |
| **Fond** | Rectangle coloré derrière le texte : couleur, marge et arrondi des coins |

Les tailles des effets (épaisseur, distance, flou, marge, arrondi) sont en **% de la taille des lettres** :
ils restent proportionnés quand on change la taille du texte.
**Transparence** du texte entier : curseur **Opacité** du panneau Calques.

### Changer seulement certaines lettres
**Sélectionnez des lettres dans la case du panneau** (à la souris ou Maj+flèches) : elles sont **surlignées sur
la photo**, et police, taille, couleur, gras,
italique, souligné, barré, lettres, largeur, hauteur, casse, position et ligne de base ne changent **que pour elles**
(une phrase sous la case le rappelle). Exemple : un mot en rouge, un « 2 » en indice.
Sans sélection, un réglage change **tout le texte**, lettres à style propre comprises. Les lettres tapées ensuite
prennent le style de celle qui les précède.

### Texte sur un tracé, glyphes, styles
- **Texte sur un tracé** : bouton **Dessiner un tracé** (partie Disposition), puis glissez sur la photo : le texte
  suit la ligne dessinée (elle est lissée). **Départ** : où le texte commence le long du tracé ; **Retirer** : le
  texte redevient droit. Le tracé suit le texte quand on le déplace ou le tourne ; il se voit en pointillés.
- **Glyphes** (bouton **Ω** à côté de la taille) : tous les caractères de la police (symboles, flèches, lettres
  accentuées, ½, ©, émojis…). Un clic insère le caractère à la place du curseur ; les derniers utilisés restent en
  haut. Recherche par nom anglais (*arrow*, *heart*, *euro*) ou par code (*U+2192*).
- **Styles de texte** (en bas du panneau) : **Copier** retient la police, la couleur, les effets et les réglages du
  texte ; **Coller** les donne à un autre texte (son texte et sa place ne changent pas). **+** enregistre le style
  sous un nom ; il reste dans la liste pour les prochaines fois (en choisir un l'applique) ; **−** en supprime un.

### Orthographe, césure, rechercher et remplacer
- **Orthographe** : dans la case du panneau Texte, les mots mal écrits sont **soulignés en rouge**. **Clic droit**
  sur un mot souligné : les suggestions (accents oubliés, lettres inversées, en trop, oubliées, mots collés),
  *Ignorer* (jusqu'à la fermeture de Pixane Photo) ou *Ajouter au dictionnaire* (gardé pour toujours).
- **Langue** (partie Paragraphe) : la langue du texte, pour l'orthographe et la césure ; *Langue de Pixane Photo* par
  défaut. Français et anglais.
- **Césure** (texte en cadre) : les mots longs sont coupés en fin de ligne, avec un tiret, selon les règles de la
  langue. En justifié, une ligne d'un seul mot reste à gauche (ses lettres ne sont pas écartées).
- **Option** (case à l'installation, avec le choix des langues, ou **Affichage > Orthographe et césure**) :
  décochée, rien n'est souligné ni coupé. **Affichage > Langues de l'orthographe…** : cocher ou décocher une
  langue ; une langue non installée est téléchargée après accord (dictionnaire de LibreOffice : français 1,4 Mo,
  anglais 0,6 Mo), dans %LOCALAPPDATA%\Pixane\dictionnaires.
- **Rechercher et remplacer** (**Ctrl+H**, menu Édition) : dans tous les textes de l'image. *Suivant* choisit le
  texte et sélectionne le mot dans le panneau ; *Remplacer*, *Tout remplacer* (une seule étape d'Annuler) ;
  *Respecter les majuscules*, *Mot entier*. Les lettres à style propre gardent leur style. Les textes verrouillés
  ne sont pas modifiés.

### Objet dynamique : filtres et réglages modifiables
Pour pouvoir changer un filtre ou un réglage **après coup** sans abîmer la photo :
1. Choisissez le calque, puis **Calque > Objet dynamique > Convertir en objet dynamique** (rien ne change à
   l'écran ; dans Calques, le calque est marqué « objet dynamique »).
2. Utilisez **Image > Réglages** et **Filtres** comme d'habitude, sans sélection : chacun s'ajoute à la liste du
   calque au lieu de changer ses pixels.
3. **Calque > Objet dynamique > Filtres modifiables…** montre la liste, dans l'ordre où ils s'appliquent :
   - **décocher** cache un filtre (la photo se recalcule tout de suite) ;
   - **double-clic** ou **Modifier…** rouvre ses réglages avec leurs valeurs, aperçu de tout l'objet en direct ;
   - **Monter / Descendre** change l'ordre ; **Supprimer** l'enlève.
   Chaque changement est une étape d'Annuler.

Déplacé, redimensionné, tourné, retourné ou l'image agrandie : ce sont les **pixels d'origine** qui suivent (sans
perte, même réduits puis réagrandis), puis les filtres sont recalculés. Avec une **sélection**, Pixane Photo demande :
*Oui* = sur tout le calque (modifiable), *Non* = dans la sélection seulement (le calque devient une image). Un coup
de pinceau, la gomme ou l'IA en font aussi une image ordinaire (un message le dit ; Ctrl+Z pour revenir) ; **Calque >
Objet dynamique > Convertir en image** aussi. L'objet dynamique est gardé dans le fichier **.piximg**.

### Une photo dans les lettres (masque d'écrêtage)
Comme dans Photoshop : posez la photo (ou une texture, un dégradé…) **sur un calque juste au-dessus du texte**, puis
**Ctrl+Alt+G** (menu Calque > *Masque d'écrêtage*, ou clic droit sur le calque). La photo ne se voit plus que
**dans les lettres** ; le texte reste modifiable (texte, police, taille…) et la photo peut être déplacée. Dans le
panneau Calques, le calque écrêté est décalé avec une flèche ↳. Ctrl+Alt+G encore une fois : retiré. Marche aussi
avec n'importe quel calque (pas seulement un texte). Gardé en .piximg et .psd ; en .ora, il est mis dans les pixels.

### Bon à savoir
- Toutes les modifications s'annulent avec Ctrl+Z ; une saisie de plusieurs lettres s'annule d'un seul coup.
- **Agrandir** et **Upscale** gardent les textes modifiables : ils sont décalés ou redessinés nets à la nouvelle taille.
- La **Gomme de calque** sur un texte le transforme en image (un message le signale ; Ctrl+Z pour revenir).
  **Fusionner** ou **Aplatir** aussi.
- Un texte sur un calque **verrouillé** ne peut être ni déplacé ni modifié.
- Pour garder les textes modifiables, enregistrez en **.piximg** (dans un .ora, ils deviennent des images).

---

## 8. Recadrer, peindre, retoucher

Les outils de retouche à la main, comme dans Photoshop. Tout s'annule par **Ctrl+Z** ; un calque **verrouillé**
est protégé. Les outils d'un même bouton (petit triangle) se choisissent par **clic droit** sur le bouton.

### Recadrer (C)
1. Tirez un cadre sur la photo : la partie gardée reste claire, le reste est assombri, une grille des tiers aide à
   placer le sujet. La taille du résultat s'affiche sous le cadre.
2. Ajustez-le : les **poignées** (coins et milieux des côtés) changent sa taille, glisser **dans** le cadre le
   déplace. Le cadre ne sort jamais de la photo (pour l'agrandir, voir *Agrandir l'image*).
3. **Proportions** (barre du haut) : *Libre*, *Comme la photo*, 1:1, 4:3, 3:2, 16:9, et les mêmes en hauteur.
4. **Entrée**, double-clic dans le cadre ou bouton **Recadrer** : c'est fait. **Échap** ou **Annuler** : le cadre
   disparaît sans rien changer. Ce qui est hors du cadre est supprimé, même ce qui dépassait déjà de la feuille
   (comme dans Photoshop).

Tous les calques sont recadrés ensemble ; les textes restent modifiables. Menu **Sélection > Recadrer à la
sélection** : garde le plus petit rectangle qui contient la sélection.

### Pinceau de couleur (P)
Peint sur le **calque choisi** dans le panneau Calques (astuce : un calque vide au-dessus de la photo permet de
corriger sans toucher à la photo).
- **Couleur** : pastille de la barre du haut. **Alt+clic** sur la photo prend la couleur à cet endroit (pipette).
- **Taille** (ou `[` et `]`), **Opacité** (100 % couvre tout, moins laisse voir dessous) et **Dureté** (100 % bord
  net, 0 % bord très doux).
- Repasser au même endroit pendant un même coup ne fonce pas la couleur ; un nouveau coup, si.

#### Nuancier
Le panneau **NUANCIER** (onglet à côté de l'Historique) : **un clic** sur une couleur en fait la couleur de
peinture. De haut en bas :
- **Cercle de couleurs** : l'anneau choisit la teinte, le carré au centre la saturation (de gauche à droite) et la
  clarté (de haut en bas). Le code (#RRVVBB) est affiché dessous ; **+ Ajouter au nuancier** la range dans *Mes
  couleurs*.
- **Harmonies et nuances** : 9 nuances de la couleur de peinture (du foncé au clair), sa complémentaire, ses couleurs
  analogues, triade, complémentaires proches et carré. Elles changent avec la couleur choisie.
- **Couleurs de l'image** : les couleurs principales de la photo ouverte, mises à jour quand elle change. Pratique
  pour accorder un texte à la pochette. **Tout ajouter** les range dans *Mes couleurs*.
- Clic droit sur une couleur d'un groupe : **Ajouter à « Mes couleurs »**. Chaque groupe se replie en cliquant sur
  son titre.
- **Mes couleurs** : vos couleurs enregistrées. **+** ajoute la couleur de peinture ; **−** retire la couleur choisie ; clic droit : *Renommer*, *Retirer*.
- **…** : **Importer** un nuancier Photoshop (.aco) ou GIMP (.gpl), **Exporter** en .aco (pour Photoshop),
  **Remettre les couleurs de départ**.
- Les couleurs du nuancier se retrouvent aussi dans « Couleurs personnalisées » des fenêtres de choix de couleur.

#### Calque de pinceau modifiable
Case **Calque modifiable** dans la barre du haut (décochée au départ). Cochée, le premier coup de pinceau crée un
**calque de pinceau** au-dessus du calque choisi (la photo n'est pas touchée), et les coups suivants y vont aussi.
Ce calque garde le **tracé** de chaque coup, pas seulement ses pixels :
- **même plus tard**, choisissez-le dans le panneau Calques avec le pinceau de couleur : la barre du haut montre ses
  réglages ; changer la **couleur**, la **taille**, l'**opacité**, la **dureté**, la **rotation** (↻) ou la
  **forme du pinceau** (et ses Réglages…) **redessine tous ses traits**. Chaque changement s'annule avec Ctrl+Z ;
- le **déplacer**, le transformer (Ctrl+T, sans sélection), pivoter ou retourner l'image, changer sa taille,
  recadrer, Agrandir, Upscale : il **reste modifiable** (les traits sont redessinés nets) ;
- un calque de pinceau a **un seul réglage pour tous ses traits** : pour une autre couleur à garder à part, choisissez
  un autre calque (ou la photo) avant de peindre, un nouveau calque de pinceau sera créé ;
- la **gomme**, un filtre, l'IA, le pot de peinture… en font un calque d'image ordinaire (un message le dit ; Ctrl+Z
  pour revenir). Clic droit sur le calque > **Convertir en image** le fait aussi ;
- il est gardé dans les fichiers **.piximg** ; dans un PSD, PNG, JPG… il est enregistré comme une image. Dans le
  panneau Calques, il est marqué « pinceau modifiable ».
Case décochée : on peint directement sur le calque choisi, comme avant.

### Pinceaux à forme : la bibliothèque (comme Photoshop, Krita)
Le pinceau de couleur (et les masques), la **gomme de calque** et le **pinceau de sélection** peuvent prendre une
**forme** : craie, crayon, herbe, feuilles, aquarelle, éclaboussures… Chaque outil garde son propre choix.
- **Pour peindre normalement** : le **Pinceau de couleur** (touche **P** ; il partage son bouton avec la gomme de
  calque, le dégradé et le pot de peinture : clic droit sur le bouton pour le choisir). La touche B est le pinceau
  *de sélection*, qui ne peint pas.
- **Pinceau** (barre du haut) : ouvre la bibliothèque. À gauche les groupes, à droite les vignettes ; double-clic pour
  choisir. **Rond simple** revient au pinceau rond habituel (sa dureté se règle dans la barre du haut).
- **Taille** : jusqu'à **5000 px** (glissière progressive, ou tape la valeur ; touches [ et ]). **Rotation** : la case
  **↻** à côté de Pinceau (flèches : 15° par cran, ou tape l'angle).
- Dans la bibliothèque, la glissière **Vignettes** agrandit les vignettes ; à droite, un **grand aperçu** de l'élément
  choisi (les motifs à leur taille réelle, pour voir leur grain).
- Les groupes, dans l'ordre :
  - **Styles prêts** : un clic choisit la forme **et** ses réglages : Crayon, Fusain, Craie, Encre (plume), Feutre,
    Calligraphie, Aquarelle, Peinture à l'huile, Couteau à peindre, Pinceau sec, Aérographe, Bombe, Feuillage,
    Herbe, Étoiles et paillettes, Nuages et fumée, Éclaboussures. On peut ensuite les ajuster avec **Réglages…** ;
    choisir un autre pinceau après un style remet les réglages de départ ;
  - **Simples** : les pinceaux de tous les jours : rond dur, rond doux, aérographe, carré, plat, biseau ;
  - puis les pinceaux de Krita **par familles** : Crayon et fusain, Peinture, Nature, Effets, Textures, Formes ;
  - enfin les fichiers que tu as ajoutés.
- **Livrés avec Pixane Photo** : 235 pinceaux et 87 motifs (ressources de Krita, licence CC-0), plus les pinceaux simples
  et les styles prêts.
- **Ajouter des fichiers…** : pinceaux de Photoshop (**.abr**), de GIMP et Krita (**.gbr**, **.gih**), paquets
  Krita (**.bundle**), ou une simple image (le noir peint ; une image en couleur garde ses couleurs). Chaque fichier
  devient un groupe ; **Retirer ce groupe** l'enlève. Les pinceaux sont rangés dans Pixane Photo : l'original peut être
  déplacé ou supprimé.
- **Rangement** : chaque pinceau et chaque motif ajouté est rangé à part, **à sa taille d'origine et sans perte de
  qualité** (PNG), avec sa vignette. Pixane Photo n'ouvre que le pinceau dont on se sert : même un .abr de plus d'un Go
  s'ouvre **sans attente** (bibliothèque, réglages du pinceau, démarrage), et prend moins de place (1,7 Go → 0,86
  Go pour un gros .abr). L'ajout d'un très gros fichier prend le temps de le ranger (environ 3 minutes pour 1,7 Go).
- Les pinceaux ajoutés **avec une version précédente** sont rangés ainsi **une seule fois**, en arrière-plan, au
  premier démarrage (message dans la barre d'état) ; Pixane Photo reste utilisable pendant ce temps.
- Un pinceau « animé » (.gih : herbe, feuilles…) a plusieurs formes qui alternent pendant le trait.
- **Réglages…** (un point « • » s'affiche quand un réglage est changé), avec un aperçu du trait :
  - **Forme** : espacement entre les touches, angle (ou « l'angle suit le trait », comme une plume), rondeur ;
  - **Dispersion** : les touches s'écartent du trait, plusieurs à la fois, taille, angle et rondeur au hasard ;
  - **Texture** : un motif creuse le trait (craie sur papier à grain) ; échelle, force, inverser ;
  - **Double pinceau** : une deuxième forme découpe la première ;
  - **Couleur** : teinte, saturation, luminosité qui varient à chaque touche, mélange avec le blanc ;
  - **Transfert** : flux (à moins de 100 %, les touches s'ajoutent, comme un aérographe), variations ;
  - **Tablette** : avec un stylet, la pression change la taille (et, au choix, l'opacité ou le flux).
- Avec un stylet de tablette graphique, même le pinceau rond suit la pression.

### Tampon (S)
Recopie une partie de la photo sur une autre : pour effacer un petit défaut à la main, dupliquer une texture…
1. **Alt+clic** sur l'endroit à copier (une croix le marque).
2. Peignez là où il doit être recopié : la croix suit, à la même distance.
3. Les coups suivants gardent ce même décalage (comme l'option « Aligné » de Photoshop). Un nouvel Alt+clic choisit
   un autre endroit.

Le tampon copie la photo **telle qu'on la voit** (tous les calques visibles) et peint sur le calque choisi. Taille,
opacité et dureté comme le pinceau.

### Motifs : pot de peinture, Remplir, Tampon de motif, Incrustation de motif
Les **87 motifs** livrés (papier, toile, bois, pierre…) et ceux que tu ajoutes dans la bibliothèque (Photoshop
**.pat**, GIMP, Krita, ou une simple image) servent à quatre endroits. Le motif est **répété** à partir du coin haut
gauche de l'image : deux remplissages avec le même motif se raccordent sans couture. **Échelle** : 100 % = taille
réelle (de 10 à 1000 %).
- **Pot de peinture** : dans la barre du haut, la liste à côté de *Tous les calques* passe de **Couleur** à
  **Motif** ; la vignette du motif apparaît (clic : choisir un autre motif) avec son échelle.
- **Édition > Remplir avec un motif…** : couvre le calque choisi d'un motif (seulement dans la **sélection** s'il y
  en a une) ; motif, échelle et opacité au choix. Ctrl+Z pour revenir.
- **Tampon de motif** (dans le groupe du Tampon : clic droit sur son bouton) : on **peint** avec le motif, à la
  taille, l'opacité et la dureté du pinceau. Pas besoin d'Alt+clic.
- **Style du calque > Incrustation de motif** : le calque (un texte par exemple) prend le motif, sans toucher à ses
  pixels ; modifiable à tout moment.

### Supprimer (J, IA)
Peignez sur un petit défaut (fil électrique, tache, bouton, poussière) : **au lâcher**, il disparaît (LaMa). Comme
pour *Effacer*, le résultat va **directement dans le calque choisi**. Avec l'option du menu IA « Mettre les
résultats dans un nouveau calque », il va dans un calque « Suppressions », réutilisé pour les coups suivants. Pour un gros objet, préférez
*Effacer* (Maj+E), qui propose plusieurs résultats.

> **Astuce** : utilisez une image de **très bonne qualité** et travaillez par **petites zones**, l'une après
> l'autre. Plus l'image est de bonne qualité, plus la suppression respecte l'image d'origine.

### Effacer d'un clic (IA)
Dans le même groupe que *Supprimer*. **Cliquez sur l'objet** à enlever (ou tirez un cadre autour) : l'IA
(**SAM 3.1**) le détoure, la zone est un peu élargie (bord flou, cheveux), puis **Effacer** se lance, avec
l'analyse de l'ombre et la fenêtre des propositions. Ctrl+Z revient en arrière étape par étape.

### Yeux rouges
Dans le même groupe que *Supprimer*. **Cliquez au milieu de l'œil rouge** (ou tirez un cadre autour) : la pupille
rougie par le flash redevient sombre ; le reflet blanc, l'iris et la peau ne changent pas. Sans IA, immédiat, dans
le calque choisi.

### Pinceau correcteur (R)
Comme le tampon, mais la copie **prend la lumière et la couleur d'autour** : idéal pour une ride, une tache sur la
peau, une rayure sur un ciel dégradé.
1. **Alt+clic** sur une zone saine.
2. Peignez sur le défaut : pendant le geste, la copie brute s'affiche ; **au lâcher**, elle est raccordée aux
   alentours.

### Dégradé (D)
Glissez du début à la fin du dégradé (**Maj** : horizontal, vertical ou à 45°). Barre du haut : **Linéaire** ou
**Radial**, puis l'**aperçu du dégradé** : un clic dessus ouvre l'**éditeur de dégradé** (comme dans Photoshop).
Dans la sélection s'il y en a une. Pendant que vous tirez, le résultat se voit **en direct** sur le calque ;
il est posé quand vous lâchez la souris (Ctrl+Z pour revenir).
- Sur un **calque de texte**, le dégradé se pose **sur les lettres seules**, comme style « Incrustation dégradé » :
  le texte reste modifiable, et un nouveau dégradé remplace le précédent. Le sens et la longueur du glissé
  donnent l'angle et l'échelle ; pour les retoucher : **Calque > Style du calque**.
- **Garder la transparence** (case de la barre du haut) : sur un calque image, le dégradé ne se pose que sur ce
  qui est déjà peint (un objet détouré, un dessin) ; le vide autour reste vide.
- Sur un **masque** (vignette du masque choisie dans le panneau Calques ; la barre du haut affiche alors
  **« → dans le masque »**), le dégradé ne colore pas : il rend le calque plus ou moins transparent, pour un fondu
  progressif (par exemple pour mélanger deux photos). Les couleurs y deviennent des gris, et la partie
  transparente du dégradé devient le gris opposé à la couleur de peinture (blanc pour une couleur foncée). Pour
  colorer, cliquez d'abord sur la vignette du calque.
- L'éditeur règle le **prochain** dégradé : ouvrez-le avant de tirer. Dans la fenêtre Style du calque, au
  contraire, chaque réglage de l'éditeur se voit tout de suite sur le calque (Annuler remet l'ancien).

**Éditeur de dégradé** :
- En haut, les **dégradés tout prêts** (couleur de peinture vers transparent, noir vers blanc, arc-en-ciel, or,
  chrome, cuivre, feu, ciel…) et ceux que vous avez enregistrés : un clic en charge un.
- La **barre** montre le dégradé (le damier = transparent). **Sous la barre**, les points de **couleur** ; **au-dessus**,
  les points d'**opacité** (noir = opaque, blanc = transparent).
- **Ajouter une couleur** : clic sous la barre, à l'endroit voulu ; le nouveau point prend la couleur qui s'y trouve.
  **Double-clic** sur le point (ou clic sur la case « Couleur ») pour choisir sa couleur. La case **Couleur de
  peinture** fait suivre au point la couleur de peinture du moment (petit « P » dans le point).
- **Ajouter un point d'opacité** : clic au-dessus de la barre, puis réglez son **Opacité** en bas.
- **Déplacer** un point : glissez-le, ou tapez sa **Position** en %. **Retirer** : tirez-le loin de la barre, touche
  **Suppr** ou bouton **Supprimer** (il reste toujours au moins deux points de chaque sorte).
- Les petits **losanges** à côté du point choisi règlent le **milieu** du passage entre deux points : plus près d'un
  point, le passage se fait plus vite de son côté.
- **Inverser** met le dégradé à l'envers. **Enregistrer dans la liste…** garde votre dégradé (avec un nom) ;
  **Retirer de la liste** l'enlève.
- Le dégradé choisi est gardé d'une séance à l'autre.

### Pot de peinture (K)
**À quoi il sert** : remplir d'un seul clic une zone de couleur unie, sans la peindre à la main. Par exemple :
changer la couleur d'un fond uni ou d'un bandeau, remplir l'intérieur d'une lettre ou d'une forme, colorer une zone
d'un dessin au trait, ou remplir une sélection.

**Comment** : choisissez la couleur (pastille de la barre du haut, ou **Alt+clic** sur la photo pour la prendre),
puis cliquez dans la zone : elle se remplit jusqu'à ce que la couleur change.
- **Tous les calques** (case de la barre du haut) : où le pot cherche la zone à remplir.
  - **Décochée** (par défaut, comme dans Photoshop) : dans le **calque choisi** seulement. Sur un calque vide, un
    clic remplit **tout le calque**, quoi qu'il y ait sur les autres calques.
  - **Cochée** : dans l'**image visible** (tous les calques ensemble). Utile pour colorier un dessin dont les traits
    sont sur un autre calque : le remplissage s'arrête aux traits. Attention : il s'arrête aussi aux bords de tout ce
    qu'on voit, même venant d'un autre calque ; si l'on supprime ou déplace ensuite ce calque, un « trou » apparaît
    dans le remplissage.
- **Tolérance** (barre du haut) : à 0, seule la couleur exacte est remplie ; plus haut, le remplissage déborde sur
  des teintes voisines (utile pour un fond légèrement dégradé ou une photo JPEG).
- S'il y a une **sélection**, il reste dedans. Il peint sur le calque choisi (astuce : un calque vide au-dessus
  permet de revenir en arrière facilement).

### Pinceaux de retouche : Densité, Éponge, Goutte d'eau, Netteté, Doigt, Historique
Deux familles dans la barre d'outils (clic droit ou clic maintenu pour choisir), comme Photoshop. Ils changent les
pixels du **calque choisi**, sous le pinceau ; **Force** (barre du haut) dit combien, la taille et la dureté se
règlent comme pour le pinceau. Repasser au même endroit pendant un même coup ne renforce pas l'effet ; un nouveau
coup, si. Chaque coup est une étape d'Annuler.

| Outil | Ce qu'il fait |
|---|---|
| **Densité −** | Éclaircit. **Tons** : *Ombres*, *Tons moyens* ou *Hautes lumières* (seuls ces tons bougent : éclaircir les ombres d'un visage sans brûler le front) |
| **Densité +** | Assombrit, avec le même choix de tons (foncer un ciel, un bord) |
| **Éponge** | **Désaturer** : ternit les couleurs (jusqu'au gris) ; **Saturer** : les ravive |
| **Goutte d'eau** | Floute (un fond, un grain de peau, une imperfection). Sur un **masque**, adoucit son bord |
| **Netteté** | Rend plus nets les détails (yeux, lettres) ; à petite force, sinon du grain apparaît |
| **Doigt** | Étale la couleur dans le sens du geste, comme de la peinture fraîche ; la force dit jusqu'où elle s'étale |
| **Pinceau d'historique** | Repeint l'**instantané** : au départ, la photo telle qu'à l'ouverture. Pour annuler un effet seulement à certains endroits. **Prendre un instantané** (barre du haut) garde l'état actuel. Il est rangé sous le Tampon, et aussi en bas du panneau **Historique** (bouton *Pinceau d'historique*) |

### Pipette, crayon, pinceau mélangeur, symétrie
- **Pipette** (I) : clic (ou glisser) sur la photo, la couleur devient celle du pinceau. Barre du haut :
  **Échantillon** (1 pixel, ou la moyenne d'un carré de 3 à 31 pixels, utile sur une photo avec du grain) et
  **Calque choisi seulement** (sinon : l'image telle qu'on la voit). Avec le pinceau, Alt+clic fait la même chose.
- **Crayon** (N, rangé avec le pinceau de couleur) : trait **net**, pixel par pixel, sans bord adouci ; pour le
  pixel art ou une retouche au pixel près (taille 1 à quelques pixels).
- **Pinceau mélangeur** (rangé avec le pinceau de couleur) : le pinceau arrive chargé de sa couleur, qui se **mêle**
  à celle de la toile et s'épuise peu à peu, comme une vraie peinture. **Mélange** (barre du haut) : part de la toile
  reprise à chaque touche (0 % : surtout la couleur du pinceau, 100 % : surtout celle de la toile).
- **Symétrie** (petit bouton miroir de la barre du haut, avec le pinceau, le crayon, le mélangeur et les pinceaux de
  retouche) : chaque trait est aussi peint en miroir, **gauche ↔ droite**, **haut ↔ bas** ou **les deux** (4 traits),
  autour du milieu de l'image. Pour un logo, un mandala, un visage.

### Pièce et Déplacer un objet (IA)
- **Pièce** (rangé avec le Pinceau correcteur) : entourez le défaut (ou gardez votre sélection), puis glissez-le sur
  une **partie saine** de la photo : elle vient le remplacer, raccordée à la lumière et aux couleurs autour (comme
  l'outil Pièce de Photoshop). Une seule étape d'Annuler.
- **Déplacer un objet (IA)** (rangé avec Déplacer) : sélectionnez l'objet (sélection d'objet, lasso…), puis glissez-le
  à sa nouvelle place. L'IA **reconstruit le fond** à sa place d'origine (propositions au choix, comme Effacer), puis
  l'objet est posé à sa nouvelle place, dans un **nouveau calque** (vous pouvez encore l'ajuster avec Déplacer).

### Fluidité (Filtres > Fluidité…, Ctrl+Maj+X)
Pour modeler l'image au pinceau, comme la Fluidité de Photoshop : affiner une silhouette, allonger une lettre, gonfler
un détail. Une fenêtre s'ouvre avec le calque choisi ; on peint dessus avec un des outils :

| Outil | Ce qu'il fait |
|---|---|
| **Pousser** | L'image suit le geste (déplacer un contour, allonger) |
| **Gonfler** | Agrandit ce qui est sous le pinceau ; garder le bouton appuyé ou repasser pour renforcer |
| **Contracter** | Rétrécit ce qui est sous le pinceau |
| **Tourbillon** | Fait tourner ce qui est sous le pinceau |
| **Reconstruire** | Revient peu à peu à l'image d'origine là où l'on peint |

**Taille** (en pixels de la photo) et **Pression** se règlent à gauche. **Défaire le dernier geste** et **Tout
reconstruire** permettent de revenir en arrière avant d'appliquer. L'aperçu est réduit pour rester rapide, mais le
résultat est calculé en pleine définition à la fin, sans flou. Avec une sélection, seule la zone sélectionnée change.
Toute la Fluidité est une seule étape d'Annuler.

### Formes (U)
Glissez pour dessiner un **rectangle**, un **rectangle arrondi**, une **ellipse**, une **étoile**, un **polygone**,
une **ligne** ou une **flèche** (**Maj** : carré, cercle, ligne droite).
- **Par points** : un clic par point ; clic sur le premier point (ou **Entrée**) pour fermer ; **Échap** annule.
- **Main levée** : dessinez le tour comme avec le lasso, la forme se ferme au relâchement.

**Côtés** : nombre de branches de l'étoile ou
de côtés du polygone ; **Creux** : profondeur des branches de l'étoile (petit = branches fines) ; **Arrondi** : rayon des
coins du rectangle arrondi (0 % = coins vifs). Barre du haut : **Remplissage** et **Contour** (cases, chacun avec sa couleur : clic sur la
couleur pour la changer) et l'**épaisseur** du contour.

Chaque forme va dans un **calque de forme** (« forme modifiable » dans Calques), comme dans Photoshop : choisissez ce
calque avec l'outil Formes ou la Plume, et la barre du haut montre ses réglages ; les changer redessine la forme (une
étape d'Annuler). Déplacée, redimensionnée, tournée (Ctrl+T), ou l'image agrandie : la forme est redessinée nette et
reste modifiable ; elle est gardée dans le fichier .piximg.

**Modifier une forme déjà faite** (outil Formes ou Plume, son calque choisi) :
- **Côtés, Creux, Arrondi** : changez-les dans la barre du haut, la forme se redessine à la même place (même après
  un déplacement ou une rotation). Valable pour les formes dessinées d'un glissé, tant que leurs points n'ont pas été
  déplacés à la main (elles deviennent alors des formes libres).
- **Tirer un point** pour le déplacer, ou une **poignée** pour changer la courbe.
- **Clic sur le contour** : un **point de plus** à cet endroit (la forme ne bouge pas), que l'on peut tirer tout de suite.
- **Ctrl+clic sur un point**, ou **Suppr** après l'avoir touché : le point est **enlevé** (il en faut au moins 3, ou 2
  pour un trait).
- **Alt+clic sur un point** : un **angle** devient une **courbe** douce, et l'inverse.
Chaque modification est une étape d'Annuler. La gomme, un filtre ou l'IA en font une image ordinaire
(un message le dit ; Ctrl+Z pour revenir) ; Calque > clic droit > **Convertir en image** aussi.

### Plume (A)
Pour dessiner des formes libres, en lignes droites et en courbes, point par point (comme la Plume de Photoshop) :
- **clic** : un point d'angle ; **cliquer-glisser** : un point en courbe (on tire ses poignées) ; **Maj** : à 45° ;
- **clic sur le premier point** : le tracé se ferme ; **Entrée** ou **double-clic** : il reste ouvert (un trait) ;
- **Retour arrière** retire le dernier point, **Échap** abandonne le tracé.

**Mode** (barre du haut) : **Forme** (le tracé devient un calque de forme, avec le remplissage et le contour de la
barre) ou **Sélection** (le tracé fermé devient la sélection ; Maj en finissant : ajoutée, Alt : retirée).

Avec un calque de forme choisi, la Plume montre ses points : tirez un **point** pour le déplacer, ou une **poignée**
pour changer la courbe (l'autre poignée suit ; **Alt** : la poignée bouge seule et fait un angle). Clic sur le
contour, Ctrl+clic, Suppr et Alt+clic sur un point : comme avec l'outil Formes (voir plus haut).

Un **texte** retouché au pinceau ou au tampon devient une image (un message le rappelle ; Ctrl+Z pour revenir).
Les groupes et calques de réglage n'ont pas de pixels : un message invite à choisir un calque d'image ou un masque.

### Créer : collage, panorama, GIF, photo d'identité, vectoriser…
- **Fichier > Nouveau collage de photos…** : ajoutez vos photos (glissez les vignettes pour changer l'ordre), le
  nombre de colonnes, la taille, l'espace entre les photos, les coins arrondis et la couleur du fond. Chaque photo
  remplit sa case et arrive **dans son propre calque** (à déplacer ou transformer ensuite).
- **Fichier > Assembler un panorama…** : choisissez des photos prises du même endroit en tournant, qui se chevauchent
  d'environ un tiers. Pixane les raccorde et coupe les bords vides ; le panorama s'ouvre en nouvelle image.
- **Fichier > Exporter un GIF animé…** : chaque calque coché devient une image de l'animation (du bas vers le haut),
  avec la durée de chaque image, la largeur, *En boucle* et *Aller-retour*.
- **Image > Photo d'identité…** : choisissez le format (35 × 45 mm pour la Belgique et la France, 2 × 2 pouces
  pour les États-Unis…), puis **cliquez sur le haut de la tête** (cheveux compris) **et sur le menton** : le cadre
  rouge suit les règles du format (taille de la tête, marge au-dessus). *Trouver la tête (IA)* pose les deux points
  pour vous (SAM 3.1, quelques secondes) ; glissez un point pour le corriger. Résultat : une photo, ou une **planche 10 × 15 cm** remplie de
  copies avec traits de coupe, à 300 dpi : imprimez-la à 100 %, sans « ajuster à la page ».
- **Image > Vectoriser…** : le calque (un logo, un dessin, un texte scanné) devient des formes vectorielles, en
  couleurs ou en noir et blanc, plus ou moins détaillées, avec un aperçu. OK le pose dans un nouveau calque ;
  *Enregistrer le SVG…* garde le fichier vectoriel (il s'agrandit sans flou, pour une découpe ou une impression).
- **Calque > Récupérer un lettrage…** : entourez un titre ou un logo de l'image avec une sélection (en gardant un peu de
  fond autour) : ses lettres deviennent un **calque vectoriel**, à la même place, net à toutes les tailles (Ctrl+T), que
  l'on peut recolorer ou habiller d'un style de calque. Sans IA : le tracé est celui de l'image, rien n'est inventé.
  Réglages, avec aperçu : couleur des lettres (trouvée toute seule), teintes acceptées (lettres usées ou en dégradé),
  épaisseur, lissage (image très compressée), taches à enlever. Idéal pour des lettres d'une seule couleur ; un contour
  ou une ombre d'une autre couleur se récupère à part, en choisissant sa couleur. L'image dessous ne change pas : pour
  enlever l'ancien titre, utilisez *Effacer*.
- **Édition > Coller en perspective…** (point de fuite) : copiez une image (Ctrl+C), puis tirez ses 4 coins sur une
  surface vue de biais (mur, écran, affiche, façade) ; Entrée : l'image s'y pose en suivant la perspective, dans un
  nouveau calque.
- **Calque > Double exposition…** : une deuxième photo (ouverte ou un fichier) apparaît **dans la silhouette** du
  sujet : la sélection (Sélection > Sélectionner le sujet, par exemple) ou, sans sélection, les zones sombres d'une
  silhouette sur fond clair. Nouveau calque en mode Superposition, avec un masque : peignez le masque ou changez le
  mode et l'opacité pour ajuster.
- **Styles « Texte 3D » et « Texte 3D doré »** (Style du calque) : une épaisseur en relief derrière les lettres.
- **Instantanés** (panneau Historique) : *Nouvel instantané…* garde l'état de l'image sous un nom (« Avant
  couleurs »…) ; un double-clic y revient (Ctrl+Z annule ce retour). Ils durent tant que l'image est ouverte.
- **IA > Retouche du visage (IA)…** : cochez *Sourire naturel*, *Yeux bien ouverts*, *Regard vers l'objectif*,
  *Peau plus lisse*, *Sans cernes*, *Plus jeune*, *Plus âgé*, *Dents plus blanches*. **IA > Maquillage (IA)…** :
  *Maquillage naturel*, *Rouge à lèvres*, *Fard à paupières* (avec une couleur), *Eye-liner et mascara*, *Blush*,
  *Maquillage de soirée*. La personne, la pose, le fond et le **teint de la peau** restent les mêmes (seules les
  couleurs du maquillage sont posées ; une photo en noir et blanc le reste) ; avec une sélection, seule cette zone
  change. Même moteur que *Modifier avec une consigne* (Flux Kontext, environ 1 minute par proposition).

### Visages, fond, vêtements, cadrage, document, marionnette
- **IA > Restaurer les visages flous (IA)…** : l'IA trouve chaque visage, le redresse et le refait net avec
  **GFPGAN** (vieille photo, photo floue ou trop petite), puis le remet en place, bords fondus. Curseur *Force* :
  100 % = le visage refait, moins = mélangé avec la photo (plus naturel ; GFPGAN peut changer un peu la couleur des
  yeux). Seuls les visages **vus de face** (les deux yeux visibles) sont refaits : un profil est laissé tel quel
  (GFPGAN y inventait une barbe et des yeux). Un visage que l'IA ne refait pas fidèlement (trop petit, trop flou, ou
  une tache floue prise pour un visage) est aussi laissé tel quel : elle y aurait inventé des yeux et une bouche. Modèle GFPGAN v1.4 (349 Mo, Apache-2.0), case *Restaurer les visages flous* à l'installation du moteur IA.
- **IA > Fluidité des visages (IA)…** : curseurs *Yeux plus grands*, *Visage plus fin*, *Nez plus fin*, *Sourire*,
  *Bouche plus large* (à gauche du milieu : l'inverse), avec l'aperçu en direct, pour tous les visages de la photo.
- **IA > Changer les vêtements (IA)…** : T-shirt, chemise, costume et cravate, veste en cuir, pull, robe de soirée,
  tenue de sport ou seulement la couleur, avec une couleur au choix ; la personne, la pose et le fond restent.
  Flux Kontext, environ 1 minute par proposition.
- **IA > Nouveau fond (IA)…** : le sujet reste, le fond est refait par l'IA d'après un choix (studio blanc, gris ou
  noir, plage, ville la nuit, forêt, bureau flou, coucher de soleil, montagnes, scène de concert, néons, briques)
  ou votre description ; plusieurs propositions comme *Remplir*. Ou *Une autre photo* : elle devient le fond, et le
  sujet va dans son propre calque avec un masque (*Calque > Harmoniser avec l'arrière-plan* accorde ses couleurs).
  Un titre posé sur la photo (pochette) part avec l'ancien fond : il n'est pas pris pour le sujet (plus de faux
  mots).
- **Image > Recadrage conseillé (IA)…** : l'IA trouve le sujet et propose des cadrages (règle des tiers, sujet
  centré, carré, portrait 4:5, paysage 16:9) en vignettes ; double-clic pour recadrer, Ctrl+Z pour revenir.
- **Image > Nettoyer un document photographié…** : une feuille, un ticket, une page photographiés de biais sont
  trouvés, redressés (vus de face), et leur fond devient blanc et uni (ombres enlevées) ; en couleurs, en gris ou en
  noir et blanc. Le résultat s'ouvre en nouvelle image.
- **Édition > Déformation de la marionnette…** : posez des épingles d'un clic sur le calque (sur ce qui doit rester
  en place et sur ce qui doit bouger), puis glissez-en une pour plier le sujet (un bras, une jambe, un texte) ; clic
  droit : retirer une épingle. Marche le mieux sur un sujet détouré, dans son propre calque.

---

## 9. Réglages de l'image

Menu **Image > Réglages de l'image…** (Ctrl+U) : corriger la lumière, les couleurs et la netteté.

| Réglage | De … à | Effet |
|---|---|---|
| **Luminosité** | -100 à +100 | Éclaircit ou assombrit, en gardant le noir et le blanc |
| **Contraste** | -100 à +100 | Écarte ou rapproche les clairs et les sombres |
| **Saturation** | -100 à +100 | Couleurs plus vives ou plus ternes ; -100 = noir et blanc |
| **Teinte** | -180° à +180° | Fait tourner toutes les couleurs (le rouge devient orange, vert…) |
| **Température** | -100 à +100 | Plus chaud (orangé) ou plus froid (bleuté) |
| **Netteté** | 0 à 200 % | Renforce les détails |

- Le réglage s'applique au **calque choisi** dans le panneau Calques ; s'il y a une **sélection**, seulement à
  l'intérieur (avec ses bords doux). La fenêtre le rappelle en haut.
- **Aperçu sur la photo** : on voit le résultat en direct en bougeant les curseurs (sur une grande photo, il
  arrive après une fraction de seconde). Décochez pour comparer avec l'original.
- **Réinitialiser** remet tout à zéro, **Appliquer** garde le résultat, **Annuler** (ou Échap) laisse la photo
  comme avant. Après Appliquer, Ctrl+Z annule le réglage.
- **Auto** : propose d'office une luminosité, un contraste et une température (d'après la photo, ou la sélection) ;
  les curseurs restent ajustables ensuite.
- Un calque **verrouillé** est protégé ; un **texte** réglé devient une image.

### Niveaux, Courbes, Balance, Noir et blanc, Vibrance… (menu Image > Réglages)
Comme dans Photoshop, avec aperçu en direct et histogramme. Ils changent les pixels du **calque choisi** (dans la
sélection s'il y en a une). Pour pouvoir y revenir plus tard, utilisez plutôt un **calque de réglage** (chapitre 6).

| Réglage | Raccourci | Ce qu'il fait |
|---|---|---|
| **Niveaux** | Ctrl+L | Point noir, gris (gamma) et blanc d'entrée, noir et blanc de sortie ; par canal (RVB, rouge, vert, bleu). **Auto** cale le noir et le blanc sur la photo |
| **Courbes** | Ctrl+M | Courbe de tons : clic pour ajouter un point, glisser pour le bouger, clic droit pour l'enlever ; par canal. Une courbe en S donne du contraste |
| **Balance des couleurs** | Ctrl+B | Pousse les **Ombres**, **Tons moyens** ou **Hautes lumières** vers Cyan–Rouge, Magenta–Vert, Jaune–Bleu ; *Préserver la luminosité* |
| **Noir et blanc** | Ctrl+Alt+Maj+B | Passe en noir et blanc en choisissant la clarté de chaque couleur (rouges, jaunes, verts, cyans, bleus, magentas) ; **Virage** : teinte le gris (sépia…) |
| **Vibrance** | — | Ravive surtout les couleurs ternes en ménageant celles déjà vives (la peau) ; **Saturation** : toutes les couleurs autant |
| **Remplacer la couleur** | — | Cliquez la couleur à changer dans l'aperçu (Maj+clic : en ajouter une, Alt+clic : en retirer une), réglez la **Tolérance**, puis la **Teinte**, la **Saturation** et la **Clarté** : seuls ces points changent, plis et ombres gardés (un pull rouge devient bleu) |
| **Couleurs d'une autre image** | — | Votre photo prend l'**ambiance de couleurs** d'une image de référence : une autre photo ouverte (liste) ou un fichier (**Fichier…**). **Force** et **Lumière de la référence** (0 % : seules les couleurs changent ; 100 % : la lumière aussi) |
| **Filtre photo** | — | Comme un filtre de couleur devant l'objectif : réchauffant, refroidissant, sépia… ou une couleur au choix ; **Densité** ; *Garder la luminosité* |
| **Mélangeur de couches** | — | Chaque couleur de sortie (rouge, vert, bleu) est faite d'une part de rouge, de vert, de bleu et d'une constante ; **Monochrome** : noir et blanc sur mesure |
| **Courbe de transfert de dégradé** | — | Les tons sombres prennent la couleur de gauche d'un dégradé, les clairs celle de droite (« duotone », effets d'affiche) ; *Inverser* |
| **Négatif** | Ctrl+I | Inverse les couleurs |
| **Seuil** | — | Noir ou blanc selon la clarté (effet tampon, pochoir) |
| **Postérisation** | — | Garde peu de nuances par couleur : aplats comme une affiche |

Tous existent aussi en **calque de réglage** (Calque > Nouveau calque de réglage), modifiables à tout moment.

### Filtres (menu Filtres)
**Flou gaussien**, **Flou de mouvement** (angle, distance), **Flou radial** (*Rotation* : les points tournent autour
du centre ; *Zoom* : ils filent vers le centre ; quantité, centre en %), **Flou de l'objectif** (comme un vrai objectif :
chaque point devient un petit disque ; les points très clairs deviennent des **reflets ronds** : réglez leur force et
leur seuil), **Flou de surface** (lisse la peau ou un ciel en gardant les bords nets ; *Seuil* : à partir de quel écart
de couleur un bord est gardé), **Réduction du bruit** (force, garder les détails, bruit
de couleur), **Netteté** (quantité, rayon, seuil : le masque flou de Photoshop), **Vignette** (assombrir ou
éclaircir les bords : force, taille du centre, douceur, rond), **Correction de l'objectif** (*Déformation* :
redresse les lignes courbées en tonneau ou en coussin, l'image est agrandie juste assez pour ne laisser aucun coin
vide ; *Vignetage* : éclaircit les coins sombres ; *Franges de couleur* : enlève les liserés rouges ou cyan sur les
bords ; réglage à la main, sans profil d'appareil), **Ajouter du grain** (*Quantité* ; *Taille du grain* : de 1, grain
fin d'un capteur, à 10, gros grain d'une pellicule ; *Grain de couleur* : 0 % = grain gris, 100 % = grain coloré ;
*Moins dans les clairs et les sombres* : comme sur une vraie photo, les blancs et les noirs restent propres ; pratique
aussi pour qu'une zone retouchée ou refaite par l'IA ait le même grain que le reste), **Adoucir les bords du calque**
(*Largeur* en pixels : le contour de ce qui est visible dans le calque, par exemple une personne détourée ou un objet
collé, devient progressif ; il s'adoucit vers l'intérieur, l'objet ne grossit pas et ne prend pas de halo ; avec une
sélection, seul le bord compris dedans est adouci. Pour adoucir le bord d'une *sélection* avant un travail : Sélection >
Modifier la sélection > Adoucir les bords). Même fonctionnement que les réglages : aperçu en
direct, calque choisi, dans la sélection s'il y en a une, une étape dans Annuler. Ils marchent aussi sur un masque.

**Effets créatifs** (en bas du menu Filtres, même fonctionnement) :
- **Rétro** : **Demi-teinte (pop art)** (points d'imprimerie, en noir et blanc ou en quatre encres CMJN ; taille des
  points, angle), **Cassette VHS** (couleurs décalées, lignes de balayage, bruit), **Pellicule ancienne** (couleurs
  passées vers le sépia, grain, rayures et poussières), **Pixel art** (taille des pixels, nombre de couleurs).
- **Peinture** : **Aquarelle** (aplats doux, grain du papier), **Peinture à l'huile** (taille de la touche, relief),
  **Croquis au crayon** (gris ou crayons de couleur), **Bande dessinée** (quelques teintes et contours noirs),
  **Bord de bombe ou de fusain** (sur un calque transparent : texte, logo, forme : le contour devient irrégulier, avec
  des gouttelettes autour ; largeur du bord, quantité et distance des gouttelettes ; *Variante* change le hasard. Un
  texte ou un SVG devient alors une image : dupliquez d'abord le calque pour garder l'original modifiable).
- **Lumière** : **Reflet d'objectif** (place de la source en %, taille, force), **Rayons de soleil** (les parties
  claires sont étirées depuis la source ; seuil, longueur), **Fuites de lumière** (taches de couleur venues d'un bord ;
  couleur, côté, variante).
- **Effet miniature** : une bande nette (hauteur et largeur réglables), le reste flou et les couleurs plus vives : la
  scène ressemble à une maquette.
- **Bordure et cadre** : Polaroid, cadre simple, coins arrondis (transparents), bords déchirés, passe-partout,
  pellicule ; épaisseur et couleur (blanc, noir, crème). La taille de l'image ne change pas.

### Actions (panneau ACTIONS)
Comme dans Photoshop : **enregistrer** une suite d'opérations, puis la **rejouer** d'un clic sur d'autres photos.
- **● Enregistrer** : donnez un nom, puis faites votre travail : les **réglages** (Image > Réglages), les
  **filtres**, la **taille de l'image** (gardée en pourcentage si les proportions ne changent pas : elle marche sur
  des photos de toutes tailles), les **rotations** et les **retournements** s'ajoutent à l'action. **■ Arrêter**
  termine.
- S'enregistrent aussi : la **sélection** (*Tout sélectionner*, *Désélectionner*, *Inverser*), les **calques**
  (*Nouveau*, *Dupliquer*, *Fusionner avec celui du dessous*, *Aplatir*) et des **outils IA** : *Sélectionner le
  sujet*, *Supprimer l'arrière-plan*, *Upscale* de toute l'image et *Réduire le bruit*. Exemple : Sélectionner le
  sujet, puis un flou après Inverser la sélection = un fond flou sur chaque photo. Les outils IA prennent la
  première proposition et ont besoin du moteur IA prêt (une fenêtre montre l'avancement, Annuler l'arrête sans rien
  changer). Les **coups de pinceau** ne s'enregistrent pas : ils dépendent de chaque photo.
- **▶ Jouer** (ou double-clic) : l'action se rejoue sur la photo ouverte, sans fenêtre, avec les mêmes réglages ;
  **une seule étape** dans Annuler.
- **…** : *Renommer*, *Supprimer l'action ou l'étape*, *Exporter* / *Importer* les actions (.json, pour les
  garder ou les partager).
- **Fichier > Traitement par lot** : choisissez une action pour la jouer sur **tout un dossier**.

---

## 10. Menu Image : taille, rotation, transformer

- **Mode** : **Couleurs RVB** ou **Niveaux de gris**. En niveaux de gris, l'image est montrée et enregistrée en gris
  (JPEG, PNG, TIFF en vrai gris) ; les calques gardent leurs couleurs, pour revenir en RVB sans rien perdre.
- **8, 16 ou 32 bits par couche** (*Image > Mode*, comme Photoshop) : en 8 bits, chaque couleur a 256 nuances ; en
  **16 bits**, 65 536 ; en **32 bits (HDR)**, des nombres à virgule (voir plus bas). Utile pour les retouches fortes (niveaux, courbes, éclaircir une photo sombre), les
  **dégradés** et les ciels : pas de **cassures** (marches visibles) même après plusieurs réglages. Le titre de la
  fenêtre indique **(16 bits)**. Ctrl+Z annule le changement.
  - **Ouvert en 16 bits d'office** : les PNG, TIFF et PSD 16 bits, et les **photos RAW** (développées en 16 bits).
  - **Enregistré en 16 bits** : .piximg, PSD, TIFF, PNG. Le JPEG, le WebP et le BMP n'ont que 8 bits : l'image y est
    enregistrée en 8 bits, avec le **tramage** (voir plus bas).
  - **Calculé en 16 bits** : la fusion des calques (modes de fusion, calques de réglage, masques), tous les
    **réglages** (Réglages de l'image, Niveaux, Courbes, Balance…), les **filtres** (flous, netteté, bruit,
    vignette), le **Dégradé** et les calques de remplissage, la taille de l'image, pivoter, miroir, redresser,
    transformer, recadrer, Agrandir.
  - **Les pinceaux travaillent dans la profondeur de l'image** : pinceau, gomme, tampon de duplication, pinceau
    d'historique, Densité − / +, Éponge, Goutte d'eau, Netteté et Doigt (en 16 bits, sans arrondi à 256 nuances).
  - Les autres outils (pot de peinture, texte, IA…) travaillent en 8 bits, **seulement là où ils changent
    l'image** : le reste du calque garde ses 16 bits. L'IA rend toujours un résultat en 8 bits, posé seulement dans
    la zone traitée. La *mise à l'échelle d'après le contenu* repasse tout le calque en 8 bits de précision.
  - Une image 16 bits prend **deux fois plus de mémoire**, et les filtres sont un peu plus lents.
- **32 bits par couche (HDR)** (*Image > Mode > 32 bits par couche (HDR)*) : pour les photos **HDR** (plusieurs
  expositions réunies, rendus 3D). Une couleur peut être **plus claire que le blanc** : le soleil, une lampe ou un
  ciel très lumineux gardent leur détail, et on peut baisser l'exposition après coup sans rien perdre. Le titre de
  la fenêtre indique **(32 bits)**.
  - **Ouvert en 32 bits d'office** : les **.exr** (OpenEXR), **.hdr** (Radiance) et **TIFF 32 bits**.
  - **Enregistré en 32 bits** : .piximg, EXR, HDR, TIFF. Le PSD et le PNG sont enregistrés en 16 bits, le JPEG en
    8 bits : ce qui est plus clair que le blanc y devient blanc (passez d'abord en 16 ou 8 bits avec le *Virage
    HDR* pour choisir comment le ramener).
  - **Calculé en 32 bits**, sans couper au blanc : la fusion des calques, les calques de réglage, les réglages, les
    filtres, le Dégradé, les calques de remplissage, la taille, la géométrie, et les pinceaux (le **tampon** recopie
    aussi les zones plus claires que le blanc). Un réglage traite une couleur trop claire en gardant son éclat.
  - **Affichage > Exposition 32 bits…** : rend l'aperçu à l'écran plus clair ou plus sombre (en diaphs) pour
    regarder les zones plus claires que le blanc. L'image et ses exports ne changent pas.
  - **Virage HDR** : en passant une image 32 bits en 16 ou 8 bits, une fenêtre s'ouvre si l'image a des couleurs
    plus claires que le blanc : **Exposition** (baisser pour retrouver le ciel), **Gamma** (tons moyens), et
    **Compresser les hautes lumières** (tout est ramené en douceur sous le blanc, rien n'est coupé). Un aperçu montre
    le résultat.
  - Une image 32 bits prend **quatre fois plus de mémoire** qu'en 8 bits.
- **Tramage vers 8 bits** (*Image > Mode*, coché par défaut) : quand une image 16 ou 32 bits est montrée à l'écran,
  exportée en JPEG / WebP, ou repassée en 8 bits, un très léger grain invisible est ajouté pour que les dégradés ne
  montrent pas de marches (comme le « tramage » de Photoshop). Décochez-le pour un passage en 8 bits sans grain.
- **Taille de la zone de travail…** (Ctrl+Alt+C) : agrandit la feuille **sans étirer l'image** (par exemple pour
  ajouter un fond perdu ou une bande pour un titre), ou la rogne.
  - Nouvelle **largeur** et **hauteur** en pixels, pouces, cm, mm, points, picas ou **pourcentage** ; **Relative**
    : on tape ce qu'on ajoute (ex. +200 px).
  - **Ancrage** : où reste l'image (au centre, en haut à gauche…) ; les flèches montrent où la feuille s'agrandit.
  - **Aperçu** : la nouvelle feuille, la couleur ajoutée et l'image à sa place ; ce qui sera rogné est montré pâle,
    entouré d'un pointillé rouge.
  - **Couleur ajoutée** sur le calque du bas : blanc, transparent, noir ou une couleur au choix.
  - Les textes restent modifiables, les repères suivent ; Ctrl+Z annule. Ce qui dépassait de la feuille
    réapparaît s'il entre dans la nouvelle feuille.
- **Tout faire apparaître** : la feuille s'agrandit pour montrer tous les pixels qui dépassent des calques.
- **Taille de l'image…** (Ctrl+Alt+I) : en pixels ou en %, proportions gardées (case à décocher), boutons rapides
  (par exemple 1920 px pour l'écran et Internet). Sans IA : pour agrandir avec plus de détails, préférez Upscale.
  **Aperçu** : le centre de l'image à 100 %, avant (à gauche) et après (à droite), pour juger la netteté.
- **Mise à l'échelle d'après le contenu…** : changer les **proportions** (un carré en 16:9, un paysage en 4:5…)
  **sans écraser le sujet** : ce sont surtout les zones sans détails (ciel, mur, fond uni) qui s'étirent ou se
  tassent.
  - **Largeur**, **Hauteur**, ou un **format** rapide (1:1, 4:3, 3:2, 16:9, 3:4, 4:5, 9:16 : le plus grand côté
    est gardé).
  - **Protéger la sélection** : sélectionnez d'abord le sujet (Sélection > Sélectionner le sujet) : il n'est pas
    déformé du tout.
  - **Protection du contenu** : 0 % = étirement ordinaire, 100 % = seules les zones sans détails changent.
  - **Aperçu** du résultat. Tous les calques suivent, masques et sélection aussi ; les textes, formes et traits de
    pinceau deviennent des images (Ctrl+Z pour revenir).
- **Pivoter** de 90° à droite, à gauche ou de 180°, **Retourner** horizontalement ou verticalement : toute l'image,
  tous les calques, sans perte. Les textes retournés deviennent des images ; pivotés, ils restent modifiables.
- **Pivoter selon un angle…** : toute l'image tourne de l'angle tapé, **au degré près** (ou au dixième),
  de -359,9° à +359,9° (positif : sens des aiguilles d'une montre). La feuille s'agrandit pour tout garder, les coins
  sont transparents.
- **Redresser…** : tourner d'un petit angle (-45° à +45°) avec une grille pour aligner l'horizon ou un mur.
  *Recadrer pour enlever les coins vides* (coché par défaut) ; décoché, l'image s'agrandit et les coins sont
  transparents.
- **Recadrage en perspective** : pour une **façade, un tableau, un document, un écran photographié de biais**.
  Tirez les **4 coins** sur les bords de l'objet (une grille en perspective aide à suivre ses lignes ; dedans : tout
  déplacer), puis **Entrée**, double-clic ou **Recadrer** : l'objet devient un **rectangle droit** qui remplit
  l'image (largeur et hauteur de ses plus longs bords). Les textes deviennent des images. Échap : annuler ; Ctrl+Z
  pendant le réglage remet le coin d'avant.
- **Édition > Transformer le calque** (Ctrl+T) : un cadre entoure le **calque choisi**. Pour agrandir, réduire ou
  tourner **un seul élément** du calque, **sélectionnez-le d'abord** (rectangle, lasso, baguette…) : le cadre
  n'entoure que lui, le reste du calque ne bouge pas, sa place d'origine devient transparente.
  - **coin** : taille, proportions gardées (Maj : libre) ; **bord** : largeur ou hauteur seule ;
  - **dedans** : déplacer ; **dehors** (le curseur devient une flèche ronde) : tourner, **degré par degré**
    (Maj : par 15°) ;
  - la barre du haut montre **Largeur**, **Hauteur** (en %) et **Angle** (en degrés) dans des cases où l'on peut
    **taper la valeur exacte** (flèches : 1° ; Maj+flèches : 10°) ; **Entrée**, double-clic ou **Valider** pour garder,
    **Échap** ou **Annuler** pour revenir. Changer d'outil valide aussi.
  - **Mode** (barre du haut, ou **Édition > Transformation**) :
    - **Libre** : ci-dessus. **Ctrl+coin** : ce coin bouge seul (on passe en *Distordre*).
    - **Perspective** : un coin tiré entraîne le coin voisin **en miroir** (tiré vers le bas, le bord rétrécit ;
      tiré de côté, il s'élargit) : comme une façade vue de biais.
    - **Distordre** : chaque coin bouge seul, pour **poser une image sur un écran, une boîte, un mur, une
      pochette en 3D** ; un milieu de bord déplace tout ce bord.
    - **Déformation** : une **grille de 16 points** (des cercles pour les poignées, des carrés aux coins) : tirez-les
      pour courber, gonfler, plier l'image (drapeau, tasse, page qui ondule). Un coin emmène ses deux poignées.
    - Dans ces trois modes, **dedans** = déplacer, **dehors** = tourner toute la forme ; Ctrl+Z défait le dernier
      geste. Les cases Largeur / Hauteur / Angle sont grisées.
  Un texte transformé devient une image (pour garder un texte modifiable, utilisez l'outil Texte).

Tout s'annule par Ctrl+Z.

---

## 11. Astuces

Des conseils pour obtenir de meilleurs résultats. Ce chapitre s'ouvre aussi par **Aide > Astuces**.

### Intelligence artificielle
- **L'IA n'est pas magique** : c'est petite retouche après petite retouche que l'on obtient un bon résultat. Travaillez
  par petites zones, gardez la meilleure proposition, puis recommencez dessus.
- **Outil Supprimer (IA)** : utilisez une image de **très bonne qualité** et travaillez par **petites zones**, l'une
  après l'autre. Plus l'image est de bonne qualité, plus la suppression respecte l'image d'origine.
- **Effacer** : peignez **un peu plus large** que l'objet, ombre comprise. L'analyse avant d'effacer propose de
  l'ajouter quand elle la trouve.
- **Gros objet** : préférez *Effacer* (Maj+E), qui propose plusieurs résultats ; *Supprimer* (J) est fait pour les
  petits défauts (fil, tache, poussière).
- **Résultat décevant** : relancez, ou choisissez une autre proposition dans la fenêtre des résultats ; l'IA ne
  donne jamais deux fois la même chose.
- **L'IA écrit mal les textes** : ajoutez-les ensuite avec l'outil Texte.

### Sélection
- **Baguette magique** : après le clic, glissez la souris à droite ou à gauche pour régler la tolérance en direct.
- **Lasso par points** (barre du Lasso) : pratique pour les objets aux bords droits (fenêtre, panneau, écran).
- **Maj** ajoute à la sélection, **Alt** en retire, pendant le tracé.

### Texte
- **Double-clic** sur un texte de la photo ou sur son calque : il s'ouvre pour être modifié.
- **Glisser sur les lettres** de la photo les choisit ; **Ctrl + glisser** (ou le bord du cadre) déplace le texte.
- **Trouver une police semblable** : entourez le texte de la photo bien serré ; cochez *Polices gratuites Google
  Fonts* pour chercher aussi parmi près de 2 000 polices gratuites.

### Calques et retouche
- **Peindre ou retoucher sans abîmer la photo** : ajoutez un calque vide au-dessus et travaillez dessus ; vous
  pourrez le gommer ou le supprimer à tout moment.
- **Déplacer plusieurs calques ensemble** : groupez-les (Ctrl+G), choisissez le groupe, puis l'outil Déplacer (V).
- **Ombre portée** (style de calque) : tirez le point rond sur la photo pour placer le bout de l'ombre.
- **Travail fin** (dégradés, réglages poussés) : passez l'image en **16 bits** (Image > Mode) ou créez-la
  directement en 16 bits.

## 12. Raccourcis

| Touche | Action |
|---|---|
| H, V, M, L, B, E, G, T | Main, Déplacer, Rectangle, Lasso, Pinceau, Gomme de sélection, Gomme de calque, Texte |
| C, P, S | Recadrer, Pinceau de couleur, Tampon |
| J, R, D, K, U | Supprimer (IA), Pinceau correcteur, Dégradé, Pot de peinture, Formes |
| Alt+clic | (Pinceau de couleur, Pot de peinture) prendre une couleur ; (Tampon, Pinceau correcteur) endroit à copier |
| `[` / `]` | Pinceau plus petit / plus grand |
| Espace (maintenu) | Déplacer la vue |
| Maj / Alt (en commençant un rectangle ou un lasso) | Ajouter / Retirer |
| Alt (maintenu, pinceau de sélection) | Retirer le temps d'un geste |
| Maj+E, Maj+R, Maj+A, Maj+U | Effacer, Remplir, Agrandir, Upscale |
| Maj+F | Récupérer le fond |
| Ctrl+Z, Ctrl+Y | Annuler, Rétablir |
| Ctrl+A, Ctrl+D, Ctrl+Maj+I | Tout sélectionner, Désélectionner, Inverser |
| Ctrl+X, Ctrl+C, Ctrl+V, Suppr | Couper, Copier, Coller (nouveau calque), Supprimer la sélection |
| Ctrl+U | Réglages de l'image |
| Ctrl+L, Ctrl+M, Ctrl+B, Ctrl+Alt+Maj+B | Niveaux, Courbes, Balance des couleurs, Noir et blanc |
| Ctrl+I | Négatif |
| Ctrl+G, Ctrl+Maj+G | Grouper, Dégrouper |
| Ctrl+Alt+G | Masque d'écrêtage (le calque ne se voit que dans celui du dessous) |
| Ctrl+H | Rechercher et remplacer dans les textes |
| Ctrl+\ | Peindre le masque / les pixels du calque |
| Ctrl+Alt+R | Améliorer le contour |
| Ctrl+R, Ctrl+', Ctrl+;, Ctrl+Maj+; | Règles, Grille, Repères, Magnétisme |
| Ctrl+W, Ctrl+Tab, Ctrl+Maj+Tab | Fermer la photo, Photo suivante, Photo précédente (parmi les photos ouvertes) |
| Ctrl+Alt+Page suivante, Ctrl+Alt+Page précédente | Photo suivante, photo précédente **du dossier** |
| Ctrl+F | Rechercher une commande |
| Ctrl+Alt+K | Changer les raccourcis clavier |
| Maj+H | Rotation de la vue |
| Ctrl+Maj+X | Fluidité |
| Ctrl+Alt+Maj+S, Ctrl+Alt+Maj+W | Exporter pour le web, Exporter sous |
| Ctrl+P | Imprimer |
| Flèches (Maj : x10) | Bouger la sélection (outils de sélection) |
| Ctrl+N, Ctrl+Alt+V | Nouvelle image, Nouvelle image depuis le presse-papiers |
| Ctrl+Alt+I, Ctrl+Alt+C | Taille de l'image, Taille de la zone de travail |
| Ctrl+Alt+Y | Aperçu de l'impression (CMJN) |
| Ctrl+Alt+B | Comparer avant / après |
| Ctrl+T | Transformer le calque (Entrée valider, Échap annuler) |
| Ctrl+Alt+F | Style du calque |
| Ctrl+Maj+N, Ctrl+J | Nouveau calque, Dupliquer le calque |
| Ctrl+Alt+S, Maj+B | Sélectionner le sujet, Supprimer l'arrière-plan (IA) |
| O, Q, W, Y | Sélection d'objet (IA), Sélection rapide (IA), Baguette magique, Sélection de texte |
| Glisser après un clic de baguette | Régler la tolérance en direct |
| Clic droit sur un outil à petit triangle | Choisir un autre outil du groupe |
| Ctrl+0, Ctrl+1 | Ajuster, 100 % |
| Entrée / Échap | (Agrandir) Lancer / Annuler ; (Recadrer) Valider / Annuler |
| Maj (en tournant un texte) | Rotation par pas de 15° |
| Ctrl+O, Ctrl+S, Ctrl+Maj+S | Ouvrir, Enregistrer, Enregistrer sous |
| Ctrl+E | Fusionner les calques |
| Maj+M | Modifier avec une consigne (IA) |
| Maj+Q | Masque rapide |
| Ctrl++, Ctrl+- | Zoom avant, Zoom arrière |
| Ctrl+Alt+←, Ctrl+Alt+→ | Tourner la vue à gauche, à droite (15°) |
| Ctrl+, | Préférences |
| Ctrl+Q | Quitter |
| F1 | Guide, ouvert sur les raccourcis (menu Aide > Guide de Pixane Photo : tout le guide, avec une recherche) |

---

## 13. Matériel et licences

**Installation** : lancer `Pixane-Photo-Setup-<version>-64bits.exe`.
1. Langue de l'installation (ce sera aussi la langue de Pixane Photo, modifiable ensuite dans Affichage > Langue).
2. Pour moi seulement (par défaut, sans droits administrateur) ou pour tous les utilisateurs.
3. Dossier d'installation : par défaut `…\Pixane\Pixane Photo` (le dossier `Pixane` réunit les logiciels de la
   Suite Pixane). Une installation plus ancienne (`…\Pixane`) y est déplacée d'elle-même : réglages, projets,
   moteur IA et raccourcis sont gardés.
4. **Vérification du PC** : carte graphique NVIDIA et sa mémoire (8 Go conseillés), place libre, moteur IA
   (ComfyUI) trouvé ou non. Si ComfyUI est installé ailleurs, bouton **Parcourir…** pour indiquer son dossier.
   Sans ComfyUI, Pixane Photo ouvre, retouche (calques, texte) et enregistre, mais les actions IA ne marchent pas.
5. **Moteur IA** (seulement si ComfyUI n'est pas trouvé) : liste de ce qui sera téléchargé, avec taille, site et
   licence (21,5 Go à télécharger, environ 31 Go sur le disque) ; dossier du moteur (par défaut
   `%LOCALAPPDATA%\Pixane\moteur`) ; case facultative **Flux Schnell** pour « Upscale net » (11,8 Go de plus) ;
   case **J'accepte la licence FLUX.1 [dev]** (usage non commercial) obligatoire pour installer le moteur.
   On peut aussi décocher : Pixane Photo s'installe sans moteur.
6. Options : icône sur le Bureau ; ouvrir les fichiers .piximg avec Pixane Photo ; **taille de l'interface**
   (normale, compacte 85 %, grande 125 %, très grande 150 % ; ne remplace pas un choix déjà fait dans Pixane Photo).
7. À la fin, la fenêtre **Installer le moteur IA** télécharge et installe tout (ComfyUI portable, ses extensions,
   les modèles). Elle montre l'avancement, la vitesse et le temps restant. **Arrêter** est possible à tout moment :
   le téléchargement reprendra plus tard là où il s'était arrêté (même après une coupure). Chaque fichier est
   vérifié (empreinte SHA-256).

La même fenêtre s'ouvre par le menu **IA > Installer le moteur IA…** (par exemple pour ajouter Flux Schnell plus
tard, ou **Flux Kontext** — 11,9 Go, facultatif — pour *Restaurer une vieille photo*), et Pixane Photo la propose au démarrage s'il ne trouve pas de moteur. Si un ComfyUI installé autrement est déjà
là (ComfyUI Desktop, ComfyUI portable…), Pixane Photo l'utilise tel quel : au démarrage, il demande à ComfyUI ce qu'il a
déjà et, s'il manque des extensions ou des modèles, propose la fenêtre **Compléter le moteur IA** (aussi par
**IA > Installer le moteur IA…**). Elle liste **seulement ce qui manque** (taille, licence, source, dossier) et le
range dans les dossiers de ce ComfyUI, même un dossier de modèles partagé, sans rien remplacer ni effacer. Flux
Schnell et Flux Kontext s'y ajoutent en option. Si de nouvelles extensions sont ajoutées à ComfyUI Desktop ouvert,
fermez-le puis rouvrez-le pour qu'il les charge. Un ComfyUI trop ancien pour une fonction (par exemple la
sélection d'objet) est signalé : Pixane Photo ne le met pas à jour lui-même.

**Mises à jour du moteur IA** : les versions de ComfyUI, des extensions et des modèles sont choisies et essayées
avec chaque version de Pixane Photo ; rien ne change tout seul. Quand une nouvelle version de Pixane Photo demande d'autres
versions, Pixane Photo le propose une fois au démarrage (liste et taille à télécharger), et la fenêtre **Installer le
moteur IA** montre l'état de chaque élément (*à jour*, *nouvelle version*) avec le bouton **Mettre à jour**.
Seul ce qui a changé est téléchargé. ComfyUI est remplacé en gardant ses modèles, ses extensions et ses réglages ;
un ancien modèle remplacé est effacé. Le moteur est arrêté pendant la mise à jour et relancé après. Un ComfyUI
installé autrement (par exemple ComfyUI Desktop) se met à jour de son côté : Pixane Photo n'y touche pas.

**Aide > Rechercher une mise à jour…** (ou au démarrage, si *Vérifier les mises à jour au démarrage* est coché) : quand une nouvelle version existe, une fenêtre montre **ce qui change** (nouveautés, corrections) dans toutes les versions que vous n'avez pas encore ; **Télécharger et installer** fait tout seul : Pixane Photo télécharge la nouvelle version, vérifie qu'elle porte la **signature de l'auteur** de la Suite Pixane et que le fichier est complet et intact (sinon rien n'est installé), demande d'enregistrer les images modifiées, se ferme, s'installe sans questions **dans le même dossier** (réglages gardés) et se rouvre. **Voir sur GitHub** ouvre la page de la version, pour installer à la main. Après une mise à jour, si la nouvelle version apporte des **options qui demandent un téléchargement** (un modèle d'IA, des polices…), la fenêtre **Nouvelles options disponibles** les montre une fois (ce qu'elles font, taille, licence) : cochez celles que vous voulez, ou *Pas maintenant* (elles restent dans Préférences et IA > Installer le moteur IA). Une nouvelle version s'installe aussi par-dessus l'ancienne avec l'installateur (réglages gardés). Désinstaller : Paramètres de Windows >
Applications. Le désinstalleur pose deux questions (réponse « Non » par défaut) :
- supprimer aussi le **moteur IA installé par Pixane Photo** (ComfyUI, extensions, modèles) ? Un ComfyUI installé
  autrement, par exemple ComfyUI Desktop, n'est jamais touché ;
- supprimer aussi les **réglages** (langue, thème, dernier dossier, style de texte, dossier du moteur) et les
  journaux ?

**Licences et matériel d'essai** :
- Pixane Photo : Licence Pixane 1.3, © 2026 Georges Christophe (chrypox) : gratuit, modifiable et partageable,
  nom de l'auteur obligatoire, aucune vente (ni de Pixane Photo ni d'une version modifiée) ; fichier `LICENSE`.
  Éléments tiers : `docs\LICENCES_TIERS.md`.
- Testé sur une carte graphique NVIDIA de 8 Go (RTX 3060 Ti). Les durées indiquées viennent de ce PC.
- Modèles utilisés : Flux.1 Fill dev (**usage non commercial** ; version GGUF Q8 si installé par Pixane Photo, même
  qualité), Flux.1 Kontext dev (**usage non commercial**, facultatif), Flux.1 Schnell (Apache-2.0), LaMa
  (Apache-2.0), RealESRGAN x4plus (BSD-3), SCUNet (Apache-2.0), BiRefNet (MIT), SAM 3.1 (SAM License de Meta).
- Moteur : ComfyUI (GPL-3.0) et ses extensions Inpaint nodes, Inpaint Crop and Stitch, Ultimate SD Upscale
  (GPL-3.0), ComfyUI-GGUF (Apache-2.0).
<!-- /guide -->

## Questions fréquentes

### Mes photos sont-elles envoyées sur Internet ?
Non. L'IA tourne sur votre PC. Internet ne sert qu'une fois, pour télécharger le moteur IA et les modèles.

### Pourquoi l'IA est-elle lente ?
Les modèles d'IA sont gros (Flux Fill : 12 Go). Sur une carte de 8 Go, comptez environ une minute par proposition. Pixane Photo ne traite que la zone autour de la sélection, pas toute la photo, pour aller plus vite.

### J'ai une carte AMD ou Intel. Est-ce que ça marche ?
Pixane Photo s'ouvre et retouche (calques, texte, recadrage…), mais les actions IA demandent une carte NVIDIA.

### J'ai déjà ComfyUI. Faut-il tout retélécharger ?
Non : l'installateur le cherche, et le bouton **Parcourir…** permet d'indiquer son dossier. Pixane Photo l'utilise alors tel quel et ne propose de télécharger que ce qui lui manque (extensions, modèles), dans les dossiers de ce ComfyUI, sans rien remplacer.

### Comment changer la langue ?
Menu **Affichage > Langue**. Pixane Photo redémarre pour l'appliquer.

### Comment traduire Pixane Photo dans ma langue ?
**Préférences > Affichage > Traduire … dans une autre langue** (partie qui se déplie) : créez le classeur de traduction, remplissez la colonne
« Traduction » (Excel, LibreOffice ou Google Sheets), chargez-le pour l'essayer, puis envoyez-le en pièce jointe d'une
[Issue](../../issues/new). Il sera ajouté dans une prochaine version et vous figurerez parmi les aidants. Détails dans le
guide (partie « Langue » de la fenêtre).

### Puis-je l'utiliser au travail ?
Oui, gratuitement, aussi en entreprise. Il est seulement interdit de le vendre, le louer ou l'intégrer dans une offre payante. Attention : le modèle **Flux Fill** (Effacer, Remplir, Agrandir) est sous licence non commerciale ; vérifiez qu'elle convient à votre usage.

### Comment le désinstaller ?
Paramètres de Windows > Applications > Pixane Photo. Le désinstalleur demande s'il faut aussi supprimer le moteur IA et les réglages.

## Aidants

Merci aux personnes qui aident Pixane Photo. Chaque personne dont la traduction est ajoutée y figure d'office.

<!-- aidants -->
*Personne pour l'instant : envie de traduire Pixane Photo dans votre langue ? Voir
[Comment traduire Pixane Photo dans ma langue ?](#comment-traduire-pixane-photo-dans-ma-langue-)*
<!-- /aidants -->

## Développer

Il faut Python 3.11 et [uv](https://github.com/astral-sh/uv).

- `uv venv` puis `uv pip install -e .` : prépare l'environnement.
- `Pixane Photo.bat` (ou `.venv\Scripts\python -m pixane photo.jpg`) : lance Pixane Photo.
- `construire-installateur.bat` : fabrique l'installateur (il faut [Inno Setup 7](https://jrsoftware.org/isdl.php)).
- `tests\essai_*.py` : essais automatiques (ils ne touchent pas à vos réglages).
- `outils\readme.py` : recopie le guide (`docs\GUIDE.md`, `docs\GUIDE_en.md`) dans les README.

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
