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
