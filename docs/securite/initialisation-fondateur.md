# Initialisation du fondateur

Initialisation hors application du premier SUPER_ADMIN.

## Preconditions

- Sauvegarde PostgreSQL verifiee.
- Migrations RBAC appliquees.
- Identite explicitement confirmee.
- Compte actif.

## Garanties

- Transaction Serializable.
- Verrou consultatif PostgreSQL.
- Refus d'un second fondateur.
- Idempotence.
- Revocation des sessions du compte promu.
- Preservation des autres comptes.
- Journalisation atomique.

## Incident de programmation

La premiere recette a echoue car pg_advisory_xact_lock
retourne un type void non deserialisable par Prisma
avec $queryRaw.

Le remplacement par $executeRaw conserve le verrou
sans demander la deserialisation du resultat.

## Execution

Fournir DATABASE_URL, FONDATEUR_ID, FONDATEUR_NOM
et CONFIRMER_FONDATEUR.

Executer scripts/initialiser-fondateur.cjs avec Node.js.

Le fondateur doit ensuite ouvrir une nouvelle session.
Le journal identifie le beneficiaire comme acteur et cible
de cette operation exceptionnelle hors application.
