# Incident — Désérialisation Prisma du type void

Date : 4 décembre 2026

## Symptôme

Le script d'initialisation du fondateur échoue
pendant une recette PostgreSQL isolée.

Les 14 migrations avaient pourtant réussi.

## Message d'erreur

    Invalid prisma.$queryRaw() invocation:
    Failed to deserialize column of type 'void'.

## Localisation

Fichier : scripts/initialiser-fondateur.cjs

Instruction initiale :

    await tx.$queryRaw
        SELECT pg_advisory_xact_lock(141076)

## Analyse

La fonction PostgreSQL retourne le type void.
Prisma tente de désérialiser ce résultat avec $queryRaw.

Le programme recherche uniquement l'effet
transactionnel du verrou, pas sa valeur de retour.

## Correction

Remplacement de $queryRaw par $executeRaw
pour cette instruction uniquement.

La lecture suivante, qui retourne un identifiant,
continue d'utiliser $queryRaw.

## Validation

Une nouvelle recette PostgreSQL isolée confirme :

- Confirmation obligatoire.
- Initialisation réussie.
- Idempotence.
- Refus d'un second fondateur.
- Cohérence des rôles, sessions et audit.

Commit : 7c87ea7.

## Journaux originaux

- 76B2-20261204-112818.log
- 76B3-20261204-120731.log

## Enseignement

Une requête SQL valide peut échouer en raison
du contrat de conversion des données de l'ORM.

La localisation repose sur le message d'erreur
et l'inspection du code.
Aucun breakpoint interactif n'est revendiqué.
