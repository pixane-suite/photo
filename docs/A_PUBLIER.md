# À publier — changements depuis la dernière publication

Carnet tenu à chaque modification (consigne de Christophe, 11/11/2026) : on ne publie que quand il le dit, après
plusieurs modifications. Ce jour-là, tout ce qui est listé ici sert à mettre à jour le README, les notes de version,
etc. ; puis le carnet est vidé (en gardant la « Dernière publication » à jour).

**Dernière publication : 0.34.0** (15/12/2026, GitHub pixane-suite/photo v0.34.0, version normale, signée : pixane-maj.json + .sig).
Prochain installateur : **numéro supérieur à 0.34.0**, sinon la mise à jour ne sera pas proposée.

## Nouveautés

## Corrections

- **Exporter pour le web** et **Traitement par lot** écrivent la résolution (JPEG, PNG) : une image A4 garde sa vraie
  taille (21 × 29,7 cm) dans Word, Nextcloud, LibreOffice ou à l'impression ; une image réduite garde la même taille
  imprimée. / **Export for web** and **Batch processing** write the resolution (JPEG, PNG): an A4 image keeps its real
  size (21 × 29.7 cm) in Word, Nextcloud, LibreOffice or when printed; a shrunk image keeps the same printed size.
- **Nouvelle image avec fond perdu** : taille juste au pixel près (A4 + 3 mm : 2551 × 3579 px au lieu de 2550 × 3578).
  / **New image with bleed**: exact size to the pixel (A4 + 3 mm: 2551 × 3579 px instead of 2550 × 3578).
- **Exporter pour le web en JPEG** : ne s'arrête plus sur une photo très détaillée (« broken data stream »).
  / **Export for web as JPEG**: no longer fails on a very detailed photo ("broken data stream").
