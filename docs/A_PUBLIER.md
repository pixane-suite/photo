# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de chrypox, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.37.0** (23/12/2026, GitHub pixane-suite/photo v0.37.0, version normale, signée : pixane-maj.json + .sig).
Installateur normal **0.38.0** fabriqué le 25/12/2026 (pas signé, pas publié) : publication après les tests de chrypox.

**À faire avec la 0.38.0 (rappel demandé par chrypox, 25/12/2026)** : ouvrir le wiki de Pixane Photo (l'activer, chrypox crée
la 1re page, pages de `outils/wiki.py`, puis README court).

## Nouveautés

- README, guide, À propos, astuce pendant les calculs : l'IA travaille sur l'ordinateur, pas en ligne ; plus lent qu'un service payant, mais gratuit et privé.
- **Mélanger…** (fenêtre des propositions) : la gauche d'une proposition et la droite d'une autre, ou un cadre repris dans une
  autre, sans nouveau calcul. Assistant IA : outil mix_proposals.
- Style de calque **Matière 3D** : pierre, marbre, métal brossé, or, bois, rouille, sang (relief, usure, épaisseur, lumière,
  teinte), sans IA ; 7 styles tout prêts. Assistant IA : effet « material ».
- Assistant IA : outil close_message (fermer un simple message ; les vraies questions restent pour l'utilisateur).
- Agrandir : case **Garder la teinte du bord** (sol, mur, papier, fumée : l'ajout ne s'assombrit plus en s'éloignant). Assistant IA :
  keep_edge_tone.
- **Avant / après pendant un calcul** : bouton dans la fenêtre d'attente (ou Ctrl+Alt+B), sans attendre la fin.
- Upscale : case **Protéger les petits visages** (traits et couleurs de la photo gardés ; cochée d'office ; Actions et lot aussi).
  Assistant IA : protect_faces.
- Assistant IA : sélection par la forme exacte (select : text, color, mask), pour effacer un titre sans toucher à ce qui est
  entre les lettres ; cancel_proposals avec keep_ready.
- Agrandir : bouton **Fond seul (sans IA)** : fond uni, dégradé, mur ou papier continué par calcul, en quelques secondes, sans moteur
  IA. Assistant IA : ai_outpaint, without_ai.
- Assistant IA : view_image avec seams (raccords amplifiés), add_sharp_version (version nette posée sur une version large de la même
  photo), find_fonts (polices proches d'un lettrage).
- **Effacer un titre : « Seulement les lettres »** : quand la sélection est du texte, Effacer propose de ne refaire que les lettres
  (montrées en orange), en quelques secondes, sans réinventer le vêtement ou le visage derrière.
- **Copier la matière d'un logo** (menu Calque) : chrome, or, craie, feu… les vrais pixels d'un logo sont replacés sur votre texte ou votre
  forme, même d'une image à l'autre, sans IA. Assistant IA : copy_material.
- Agrandir : **Nombre de propositions** (1 à 3) dans la barre. Assistant IA : ai_outpaint, proposals.
- Assistant IA : ai_erase avec exact : seules les lettres choisies sont refaites, en quelques secondes, sans réinventer le
  vêtement ou la dentelle derrière un titre.

## Optimisations

- **Agrandir trop long** (22 minutes sur une pochette) : les bonnes propositions sont gardées d'abord, la correction des autres est
  limitée dans le temps ; bouton **Voir ce qui est prêt** dans la fenêtre d'attente.

- **Agrandir avec une seule proposition** : l'IA ne dessine qu'une image au lieu de trois ; « Autres propositions » en ajoute une.
- **Lettres effacées bien plus nettes** (Seulement les lettres, ai_erase exact) : la réparation se fait par petits morceaux à la vraie
  taille, et le détourage suit chaque lettre au lieu de prendre le fond entre elles.

## Corrections

- **Taches floues** dans la pierre, l'herbe ou la mer après Agrandir, Effacer ou Remplir (faux mot vu dans la matière) : la matière d'à côté
  y est remise.
- Agrandir : dans une matière (mer, herbe, sable), l'ajout prend maintenant le même ton que la photo (raccord plus sombre ou plus
  clair visible d'un côté).
- Assistant IA, sélection d'un titre (select, text) : titre tout blanc ou tout noir sur un fond presque de la même teinte (dentelle
  blanche) : toutes les lettres sont prises.
- **Fond prolongé** : le dégradé de la photo (lumière d'un mur, vignettage) continue dans l'ajout et s'amortit, au lieu de s'arrêter
  net au bord ; le bord d'une photo au dégradé naturel n'est plus retouché comme un bord de scan.

- Guide FR / EN : Photo suivante / précédente du dossier expliquées, autres raccourcis ajoutés ; Nuancier complet en anglais.
- Guide FR / EN, chapitre Raccourcis : raccourcis oubliés ajoutés (Ctrl+Q, Ctrl+Alt+← / →, Ctrl+E, Maj+M, Maj+Q, Ctrl+virgule…).
- **Trouver une police semblable** (polices Google) : les épaisseurs rares (Light, ExtraBold…) sont mieux reconnues, sans rien
  télécharger de plus pour le tri (Exo 2 ExtraBold et Josefin Sans Light restaient souvent hors de la liste).
- **Petits carrés flous** après Effacer, Remplir ou Agrandir : la réparation d'un faux mot ou d'un personnage inventé se
  faisait sur l'image entière réduite à 256 px ; maintenant sur le morceau autour, à la vraie finesse.
- Agrandir : écrire « no people » ou « sans personnage » **coupait** la vérification des personnages ; un groupe de musiciens
  était pris pour une foule à continuer ; une description qui ne parle que du décor n'ajoute plus personne à une foule.
- Assistant IA : la question « Fichier modifié » ne le bloque plus ; avec deux Pixane Photo ouverts, fermer l'un ne coupe
  plus la liaison avec l'autre.
- Agrandir : de **bonnes propositions étaient écartées** à tort (bord d'un drapeau ou épaule d'une personne pris pour une
  image collée) ; elles sont maintenant montrées.
- Agrandir à côté d'une **foule** ou d'un groupe : l'IA n'en dessine presque plus une deuxième (elle peint le décor sans voir les
  gens, puis finit seulement ceux que le bord coupe) ; plus de **taches floues** à la place des personnages retirés.
- **Contours et visages fantômes** gravés dans la partie refaite (Agrandir, Effacer, Remplir) : en remettant le grain de la photo,
  Pixane Photo recopiait aussi les contours voisins (visage, lettres, chaussure) ; seul le vrai grain est repris maintenant.
- Agrandir : le bord d'une photo prise pour du texte n'est plus repeint en **tache floue** (et de bonnes propositions ne sont plus
  écartées pour cette raison).
- Agrandir une **pochette avec titre** : quand l'IA colle une autre image à côté au lieu de prolonger, ce côté est refait tout
  seul, l'IA ne voyant que la photo près du bord (sol, mur, papier vraiment continués).
