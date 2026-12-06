# ADR-010 — Abandon de la replication WAL continue

## Statut

Decision acceptee — 6 decembre 2026.

## Contexte

Le projet Entraide Boisbriand a experimente
la replication physique PostgreSQL continue
afin de reduire la perte potentielle de donnees
et le delai de restauration.

## Alternatives examinees

1. Replication WAL continue et restauration PITR.
2. Sauvegardes periodiques multidestination.
3. Report de la replication continue.

## Resultats experimentaux

Les experimentations ont demontre la faisabilite
technique de la restauration PITR en laboratoire.

Les composants transactionnels, les mecanismes
de verrouillage et les controles de recuperation
ont fait l'objet de validations distinctes.

Toutefois, la qualification integree en production
n'a pas ete achevee.

## Decision

Abandonner la replication WAL continue pour
la version actuelle.

Conserver les sauvegardes periodiques,
les controles d'integrite, la surveillance
et le deploiement automatise.

## Justification

- Cout temporel disproportionne.
- Complexite operationnelle supplementaire.
- Qualification de production incomplete.
- Priorite a la maintenabilite.
- Respect du gel du perimetre.

## Consequences

L'objectif de RPO de 60 secondes est abandonne
pour cette version.

L'intervalle nominal des sauvegardes demeure
de 30 minutes. Cet intervalle ne constitue pas
une garantie de RPO.

Les preuves experimentales sont conservees.

## Retour d'experience

Toute experimentation architecturale future
devra disposer d'un budget temporel,
de criteres mesurables de reussite
et de conditions explicites d'abandon.

L'assistance IA a contribue a une fragmentation
excessive des iterations et a des corrections
successives de l'integration systemd.

Ces limites doivent etre documentees
et prises en compte dans les projets futurs.

## Reconsideration

La replication WAL pourra etre reexaminee
si les exigences metier, le volume de donnees
ou les objectifs de disponibilite le justifient.
