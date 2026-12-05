# Validation experimentale — Jalon 3

## Objectif

Verifier des proprietes critiques du domaine metier,
au-dela de la seule disponibilite de l'application.

## Resultats observes

| Propriete | Experience | Resultat | Preuve |
|---|---|---|---|
| Compatibilite Prisma | Execution du verrou PostgreSQL | Echec initial documente | [Erreur](preuves/prisma-erreur.md) |
| Idempotence | Initialisation repetee | Controle reussi | [Fondateur](preuves/fondateur-validation.md) |
| Unicite | Seconde initialisation | Refusee | [Fondateur](preuves/fondateur-validation.md) |
| Atomicite | Echec provoque pendant une operation | Modifications annulees | [Rollback](preuves/atomicite-rbac.md) |
| Sessions | Suspension interrompue | Session preservee | [Rollback](preuves/atomicite-rbac.md) |
| Autorisation | Operation interdite | Refusee | [Integration](preuves/integration-rbac.md) |
| Concurrence | Operations concurrentes | Audit unique | [Integration](preuves/integration-rbac.md) |
| Reversibilite | Masquage puis restauration | Controle reussi | [Integration](preuves/integration-rbac.md) |

## Interpretation

Les experiences verifient des comportements observes,
notamment lorsque des operations echouent ou entrent
en concurrence. Elles completent les tests unitaires
par des controles utilisant PostgreSQL.

## Reproductibilite

- Tests versionnes : `tests/`.
- Integration RBAC : `tests/integration/rbac-postgres.ts`.
- Initialisation : `scripts/initialiser-fondateur.cjs`.
- Correction associee : commit `7c87ea7`.
- Journaux sources conserves sur le Raspberry Pi.

Les empreintes identifient les journaux sources.
Elles ne remplacent pas leur consultation integrale.

## Portee

Les resultats concernent les scenarios effectivement
executes. Ils ne constituent pas une preuve exhaustive
de securite ni une mesure de disponibilite a long terme.
