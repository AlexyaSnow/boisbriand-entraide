# Analyse du debogage : verrou PostgreSQL

## Observation

La recette initiale du 4 decembre a echoue lors de
la deserialisation du type PostgreSQL void.

[Journal original extrait](preuves/prisma-erreur.md).

## Mecanisme

La fonction de verrouillage ne fournit pas une valeur
metier a exploiter. L'utilisation de `$queryRaw`
impose neanmoins le traitement d'un resultat.

La correction emploie `$executeRaw` pour cette
operation sans modifier les regles d'autorisation.

## Validation

Le commit `7c87ea7` contient le script
d'initialisation transactionnelle.

La [recette suivante](preuves/fondateur-validation.md)
confirme cinq controles :

- Confirmation obligatoire.
- Initialisation.
- Idempotence.
- Refus d'un second fondateur.
- Roles, sessions et audit.

## Interpretation critique

La correction est coherente avec le symptome observe.
Elle ne signifie pas que `$queryRaw` est toujours
inapproprie.

Les requetes de lecture conservent leur utilite.
La recette ne constitue pas une experience isolant
toutes les variables entre les deux executions.

## Apprentissage transferable

Le contrat de retour SQL appartient a l'interface
entre la base de donnees et l'ORM.

Il faut distinguer les operations dont le resultat
est exploite des operations executees pour leur effet.

Les tests sur PostgreSQL reel completent les tests
utilisant des dependances simulees.

## References techniques

- [Incident](../incidents/2026-12-04-prisma-verrou.md)
- [Script](../../scripts/initialiser-fondateur.cjs)
- [Integration RBAC](../../tests/integration/rbac-postgres.ts)
