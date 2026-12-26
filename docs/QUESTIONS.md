## Mes photos sont-elles envoyées sur Internet ?
Non. L'IA tourne sur votre PC. Internet ne sert qu'une fois, pour télécharger le moteur IA et les modèles.

## Pourquoi l'IA est-elle lente ?
Les modèles d'IA sont gros (Flux Fill : 12 Go). Sur une carte de 8 Go, comptez environ une minute par proposition. Pixane Photo ne traite que la zone autour de la sélection, pas toute la photo, pour aller plus vite.

## J'ai une carte AMD ou Intel. Est-ce que ça marche ?
Pixane Photo s'ouvre et retouche (calques, texte, recadrage…), mais les actions IA demandent une carte NVIDIA.

## J'ai déjà ComfyUI. Faut-il tout retélécharger ?
Non : l'installateur le cherche, et le bouton **Parcourir…** permet d'indiquer son dossier. Pixane Photo l'utilise alors tel quel et ne propose de télécharger que ce qui lui manque (extensions, modèles), dans les dossiers de ce ComfyUI, sans rien remplacer.

## Puis-je utiliser mes fichiers et plugins d'autres logiciels (Photoshop, GIMP, Krita…) ?
En partie. Oui pour les images .psd (avec leurs calques), les pinceaux .abr, les motifs .pat et les nuanciers .aco. Non pour les actions .atn, les filtres
.8bf, les scripts et les fichiers .ai ou .psb. De GIMP et Krita : les images .ora, pinceaux,
motifs et palettes. La liste complète est dans le guide, partie [Fichiers d'autres logiciels](#fichiers-dautres-logiciels--ce-qui-marche-ce-qui-ne-marche-pas).

## Comment changer la langue ?
Menu **Affichage > Langue**. Pixane Photo redémarre pour l'appliquer.

## Comment traduire Pixane Photo dans ma langue ?
**Préférences > Affichage > Traduire … dans une autre langue** (partie qui se déplie) : créez le classeur de traduction, remplissez la colonne
« Traduction » (Excel, LibreOffice ou Google Sheets), chargez-le pour l'essayer, puis envoyez-le en pièce jointe d'une
[Issue](../../issues/new). Il sera ajouté dans une prochaine version et vous figurerez parmi les aidants. Détails dans le
guide (partie « Langue » de la fenêtre).

## Puis-je l'utiliser au travail ?
Oui, gratuitement, aussi en entreprise. Il est seulement interdit de le vendre, le louer ou l'intégrer dans une offre payante. Attention : le modèle **Flux Fill** (Effacer, Remplir, Agrandir) est sous licence non commerciale ; vérifiez qu'elle convient à votre usage.

## Comment le désinstaller ?
Paramètres de Windows > Applications > Pixane Photo. Le désinstalleur demande s'il faut aussi supprimer le moteur IA et les réglages.
