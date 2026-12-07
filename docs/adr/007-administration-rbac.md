# ADR 007 — Administration et controle des acces RBAC

## Statut

Proposee — validation progressive avant deploiement.

## Contexte

L'administration repose actuellement sur ADMIN_EMAILS.
Le projet doit permettre une delegation des responsabilites
sans donner acces a l'infrastructure ni aux conversations privees.

## Criteres de decision

1. Moindre privilege et refus par defaut.
2. Confidentialite des echanges.
3. Prevention des escalades de privileges.
4. Revocation effective des autorisations.
5. Tracabilite administrative.
6. Maintenabilite et simplicite.

## Alternatives

- Liste de courriels : simple, mais delegation limitee.
- Service RBAC externe : flexible, mais dependance supplementaire.
- RBAC natif PostgreSQL : roles persistants et audit transactionnel.

## Decision proposee

RBAC natif avec quatre roles :
MEMBRE, INTERVENANT, ADMIN et SUPER_ADMIN.

Les permissions sont explicites et controlees cote serveur.
Les comptes suspendus ne peuvent effectuer d'action protegee.
Les roles ne donnent aucun acces implicite aux echanges prives.

Le compte fondateur sera initialise par une procedure explicite
et verifiee, jamais par une promotion automatique a la connexion.

Les operations sensibles devront etre transactionnelles.
Le dernier Super Admin actif doit etre protege.

## Consequences

Migration additive du schema.
Tests unitaires, integration et concurrence necessaires.
Remplacement progressif du mecanisme ADMIN_EMAILS.
Aucune modification de production avant validation.

## Conditions de revision

- Besoin de permissions propres a plusieurs organismes.
- Exigences supplementaires de conformite.
- Delegation plus fine que les quatre roles.
- Evolution du modele de confidentialite.

## Actualisation du 4 décembre 2026

Statut actuel : accepté, implémenté et déployé.

La proposition initiale est conservée pour documenter
l'évolution de la décision.

Le RBAC repose sur des rôles applicatifs persistés
dans PostgreSQL, et non sur des rôles de connexion
PostgreSQL distincts pour chaque utilisateur.

La branche feat/administration-rbac a été fusionnée
par la Pull Request 23 après réussite de deux contrôles CI.

Version déployée : b3210ca.

Validations :

- 289 tests automatisés réussis lors de la dernière régression.
- 14 migrations PostgreSQL appliquées.
- Recette des permissions sur PostgreSQL isolé.
- Contrôles de confidentialité dans Chromium.
- Validation du rollback transactionnel.
- Initialisation idempotente du fondateur.
- Connexion et tableau de bord administratif validés
  en production.

Les soumissions exhaustives des formulaires administratifs
dans le navigateur restent à compléter.

Le fondateur est protégé contre les modifications
de rôle et les suspensions depuis l'interface.

## Analyse architecturale complémentaire — 2026-12-05

### Problématique : préservation des invariants

Le modèle d'autorisation doit rester cohérent lorsque
des utilisateurs ou des administrateurs effectuent
des opérations concurrentes.

### Comparaison qualitative des alternatives

| Critère | Liste de courriels | RBAC externe | RBAC applicatif |
|---|---|---|---|
| Délégation | Limitée | Configurable | Quatre rôles explicites |
| Dépendance externe | Faible | Supplémentaire | Infrastructure existante |
| Audit métier | À construire | Intégration nécessaire | Intégré aux opérations |
| Atomicité avec les données | À construire | Coordination nécessaire | Transactions PostgreSQL |
| Maintenance | Simple initialement | Selon le fournisseur | Politique et tests internes |

### Propriétés de sécurité

| Propriété | Exigence | Preuve disponible |
|---|---|---|
| Moindre privilège | Refuser les opérations interdites | Intégration RBAC |
| Atomicité | Annuler une opération interrompue | Recette de rollback |
| Idempotence | Ne pas dupliquer une initialisation | Recette fondateur |
| Unicité | Refuser un second fondateur | Recette fondateur |
| Concurrence | Préserver la cohérence des opérations | Intégration RBAC |
| Réversibilité | Restaurer une annonce masquée | Intégration RBAC |

### Analyse transactionnelle

Une vérification d'autorisation effectuée uniquement
avant une transaction peut devenir obsolète si l'état
de l'utilisateur change avant l'écriture.

Les transactions et les mécanismes de verrouillage
réduisent ce risque dans les opérations couvertes.

L'audit transactionnel permet de conserver une
correspondance entre une modification réussie et sa trace.

Il ne constitue pas pour autant un journal inviolable
face à un administrateur de la base de données.

### Validation et limites

Les scénarios observés démontrent les comportements
testés, notamment le rollback, l'idempotence et
la concurrence.

Ils ne constituent pas une preuve formelle de sécurité
pour toutes les combinaisons d'opérations possibles.

### Conditions de réévaluation

- Échec d'un test d'autorisation ou d'atomicité.
- Incohérence entre modification métier et audit.
- Besoin de délégation entre plusieurs organismes.
- Besoin d'une granularité supérieure aux quatre rôles.

### Preuves expérimentales

- [Matrice expérimentale](../jalon3/validation-experimentale.md)
- [Rollback](../jalon3/preuves/atomicite-rbac.md)
- [Initialisation](../jalon3/preuves/fondateur-validation.md)
- [Concurrence](../jalon3/preuves/integration-rbac.md)
- [Tests PostgreSQL](../../tests/integration/rbac-postgres.ts)

### Apprentissage transférable

L'autorisation ne doit pas être considérée comme une
simple condition d'affichage. Elle participe à la
cohérence transactionnelle du domaine métier.

## Actualisation probatoire — 6 décembre 2026

Le statut initial de proposition est historique.
Le RBAC est implémenté et couvert par des validations
complémentaires sur PostgreSQL isolé.

Cette qualification ne démontre pas exhaustivement
les parcours navigateur ni la totalité des usages
administratifs en production.

Voir [qualification finale](../jalon4/qualification-finale.md).
