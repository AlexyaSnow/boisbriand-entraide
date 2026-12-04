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
