# Optimisation de la page d'accueil

Date : 3 décembre 2026.

## Objectifs

Réduire le poids des ressources et la latence potentielle
du rendu serveur, sans modifier les fonctionnalités.

## Polices

| Police | Avant | Après |
|---|---:|---:|
| DM Sans | 88628 octets | 52300 octets |
| Fraunces | 195372 octets | 58600 octets |
| Total | 284000 octets | 110900 octets |

Réduction totale : 173100 octets, soit 60,95 %.

Les axes typographiques inutilisés ont été réduits
avec FontTools. Les tables Unicode et l'ordre des glyphes
ont été conservés.

Les fichiers TTF originaux et les licences SIL OFL 1.1
restent disponibles dans le dépôt.

## Rendu serveur

- Parallélisation de la langue et de l'authentification.
- Parallélisation des groupes de requêtes indépendants.
- Conservation de la dépendance entre le comptage
  des annonces et leur pagination.
- Conservation des fonctions métier et des traitements
  d'erreurs existants.
- Retrait de la directive client du composant Vignette.

## Résultats expérimentaux

- 54 tests unitaires réussis sur 54.
- 12 suites de tests réussies.
- Validation Prisma réussie.
- Validation TypeScript réussie.
- Compilation Next.js réussie en 45 secondes.
- 11 pages statiques générées.
- JavaScript propre à l'accueil : 5,67 vers 5,47 ko.
- First Load JS affiché : 111 ko dans les deux versions.
- Rendu visuel contrôlé dans le navigateur.
- Aucune erreur React 418 visible lors du contrôle
  de la console Chrome sur la préproduction.

## Limites

Les résultats ne constituent pas une preuve de gain LCP
ni une validation exhaustive des fonctionnalités.

La parallélisation peut augmenter la concurrence
des requêtes PostgreSQL.

Les avertissements du navigateur concernant les champs
de formulaire et la CSP restent à examiner.

Une température CPU de 74 degrés Celsius a été observée
après compilation. Aucun incident critique n'a été signalé.

La préproduction n'a pas été déployée publiquement
au moment de cette rédaction.
