# ADR-011 — Supervision et notifications

## Statut

Propose pour qualification.

## Decision

Introduire un journal SQLite persistant, distinct
des donnees metier PostgreSQL et des versions
applicatives immuables.

L'acces web et la modification des preferences
exigent la permission configuration, reservee
au SUPER_ADMIN.

Les courriels critiques sont desactives par defaut.
Les avertissements sont conserves dans le journal.
Les evenements sont agreges par jour et categorie.
La retention des evenements est de 90 jours.

Les changements de preferences sont audites
transactionnellement dans SQLite.

## Securite

Aucun rapport brut du moniteur n'est conserve
dans le journal. Les titres sont issus d'une
liste fermee de categories.

Les autorisations sont verifiees cote serveur.

## Limites

La perte du serveur ou de SQLite peut rendre
le journal indisponible.

Un canal externe independant reste a qualifier.

La sauvegarde et la restauration de SQLite
doivent etre qualifiees avant de revendiquer
une garantie de recuperation.

Le deploiement du moniteur local est distinct
de la livraison automatique de Next.js.

Les categories inconnues sont agregees sous
un titre generique.

## Validation

Tests de persistance, audit, aggregation,
filtrage, minimisation et simulation SMTP.

Aucune migration Prisma.
