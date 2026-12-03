# ADR 004 — Maintenance autonome et resilience

Date : 2026-12-03
Statut : accepte pour implementation

## Contexte

Le projet est heberge sur un Raspberry Pi.
Une interruption de PostgreSQL a deja ete constatee.
La compilation dependait aussi de ressources externes.

## Criteres prioritaires

1. Protection et recuperation des donnees.
2. Disponibilite du service.
3. Simplicite operationnelle.
4. Reproductibilite des compilations.
5. Maitrise des couts.

## Alternatives

- Maintenance exclusivement manuelle.
- Infrastructure infonuagique entierement geree.
- Automatisation locale avec Docker et Systemd.

## Decision

Conserver le Raspberry Pi et automatiser les operations
avec les outils existants.

- Redemarrage automatique de PostgreSQL.
- Exposition PostgreSQL limitee a localhost.
- Identifiants externalises.
- Sauvegardes quotidiennes PostgreSQL et fichiers.
- Surveillance periodique des services et ressources.
- Endpoint HTTP de sante PostgreSQL.
- Polices locales versionnees.

## Validation

Une restauration isolee de la base et des fichiers
a ete realisee avec succes.

Les 32 tests applicatifs et la compilation Next.js
ont reussi le 3 decembre 2026.

## Limites

La retention est actuellement en simulation.
Les sauvegardes restent sur le Raspberry Pi.
Les notifications externes ne sont pas configurees.
La restauration complete de l'application reste a tester.
L'endpoint doit encore etre deploye en production.

## Conditions de revision

Reexaminer cette decision si la disponibilite,
la capacite de stockage ou les besoins de restauration
depassent les possibilites du Raspberry Pi.
