# Invariants metier : conception et validation

La vision du produit limite volontairement les
interactions a un echange associe a un item.

La securite ne doit pas dependre uniquement
de l'interface utilisateur.

| Invariant ou objectif | Couche | Ressource |
|---|---|---|
| Un echange par annonce et jeton unique | Persistance | [Schema](../../prisma/schema.prisma) |
| Liste fermee des lieux | Domaine | [ADR 002](../adr/002-liste-fermee-lieux.md) |
| Validation des lieux | Domaine | [Tests](../../tests/points.test.ts) |
| Acces reserve aux participants | Autorisation | [Tests](../../tests/autorisation.test.ts) |
| Moderation reversible | Service | [Tests](../../tests/moderation.test.ts) |
| Atomicite administrative | Transaction | [Rollback](preuves/atomicite-rbac.md) |
| Unicite du fondateur | Transaction | [Recette](preuves/fondateur-validation.md) |
| Gestion de la concurrence | Integration | [Preuves](preuves/integration-rbac.md) |

## Analyse de conception

Une contrainte d'unicite protege la cardinalite
meme en presence de requetes concurrentes.

Une verification d'autorisation doit tenir compte
de l'identite et de l'etat courant des acteurs.

Ces mecanismes sont complementaires : une contrainte
relationnelle ne suffit pas a prouver la confidentialite
d'une conversation.

## Limites

Les fichiers de tests constituent des points
d'inspection, non une preuve exhaustive.

La liste fermee est une validation applicative,
pas une table SQL.

La verification physique des cameras et des horaires
ne decoule pas des tests logiciels.

Le processus historique de cloture avec arbitrage
administratif et delai de sept jours reste a verifier
avant de le declarer implemente.
