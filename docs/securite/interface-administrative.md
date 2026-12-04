# Interface administrative

Maquette approuvee le 4 decembre 2026.

## Navigation

- Vue generale : statistiques agregees.
- Membres : recherche, pagination, roles et statut.
- Annonces : moderation reversible.
- Audit : consultation en lecture seule.

## Confidentialite

Les intervenants accedent aux statistiques et a la moderation.
Les administrateurs disposent aussi de la gestion des membres.
Le journal global est reserve au super administrateur.

Les mutations utilisent les services administratifs existants,
qui verifient les permissions cote serveur et exigent un motif.

Aucun acces aux conversations privees.
Aucune suppression physique des annonces.
Aucune mutation directe de la base depuis les composants.

## Limites

La validation visuelle et les parcours authentifies restent a effectuer.
La configuration generale ne dispose pas encore de formulaire.
