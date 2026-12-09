# Qualification des preuves historiques

## 1. Incident Prisma du 4 décembre 2026

Les journaux 76B2 et 76B3 constituent deux
observations historiques distinctes.

| Controle | 76B2 | 76B3 |
|---|---|---|
| Migrations PostgreSQL | 14/14 | 14/14 |
| Initialisation | Echec | Succes |
| Confirmation obligatoire | Non qualifiee | OK |
| Idempotence | Non qualifiee | OK |
| Second fondateur refuse | Non qualifie | OK |
| Roles, sessions et audit | Non qualifies | OK |

### Observation avant correction

    Invalid prisma.$queryRaw() invocation
    Failed to deserialize column of type 'void'.

### Analyse causale

La PR 23 documente une incompatibilite entre
la deserialisation Prisma et le retour void
de pg_advisory_xact_lock.

Le remplacement de $queryRaw par $executeRaw
permet une execution sans deserialisation
du resultat du verrou transactionnel.

### Observation apres correction

    OK : confirmation obligatoire
    OK : initialisation
    OK : idempotence
    OK : second fondateur refuse
    OK : roles, sessions et audit
    RECETTE_FONDATEUR_OK

Commit associe : 7c87ea7.

## 2. Empreintes des sources historiques

- `76B2-20261204-112818.log` : `f01d30cf006066d02dec835191b59d7ed608e7696198afbf36c97bbe2d5142d1`
- `76B3-20261204-120731.log` : `d9dc011ffeaf23aaa5dbf0d4adf3a03b4089d5d5a9beb96ec32ac6bdf1b707cc`
- `prisma.log` : `1d61ebfa92ca6483283d6b09a3f9111fad6e17c92d045900acb5e754053316a8`

Les originaux sont conserves hors du depot.
Les empreintes permettent leur verification
par comparaison avec les fichiers sources.

## 3. Limites experimentales

- Comparaison historique avant/apres.
- Pas de nouvelle reproduction effectuee ici.
- Authenticite absolue non garantie par SHA-256.
- prisma.log documente la generation du client,
  pas a lui seul la resolution de l'incident.
- Les transcriptions IA originales restent
  distinctes de ces preuves techniques.
