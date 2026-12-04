# Moderation administrative

Le masquage administratif est reversible.
Il ne modifie pas le statut metier de l'annonce.

Les annonces masquees sont exclues des recherches
et de leur page publique individuelle.

Les nouvelles reponses et acceptations sont refusees
lorsque le controle de visibilite constate un masquage.

La moderation exige une permission RBAC et un motif.
Le changement et son audit utilisent une transaction.

Les echanges et messages historiques sont conserves.

## Validations restantes avant deploiement

- Concurrence entre moderation et actions communautaires.
- Controle des medias et des sessions.
- Tests reels des transactions PostgreSQL.
- Interface de restauration et tableau administratif.
- Initialisation explicite du compte fondateur.
