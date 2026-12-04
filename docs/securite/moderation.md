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

## Medias et concurrence

La route des medias controle la visibilite avant
la lecture du fichier et avant toute reponse 304.

Les participants actifs d'un echange existant
conservent l'acces aux photos correspondantes.

Les reponses HTTP exigent une revalidation.
Les anciennes copies en cache ne sont pas
retroactivement effacables.

Les operations administratives verrouillent
les utilisateurs concernes dans un ordre stable.

La politique de stockage externe et les courses
entre suspension et actions communautaires
restent a verifier avant deploiement.

### Concurrence des actions communautaires

Les mutations communautaires vérifient de nouveau les
permissions dans leur transaction PostgreSQL, après
verrouillage des comptes concernés.

Les verrous utilisateurs sont acquis dans un ordre stable.
Une acceptation exige également un répondant actif.

Les échanges existants restent accessibles aux participants
actifs selon les règles métier. Une suspension ne supprime
ni les annonces, ni les échanges, ni les messages.

Les fichiers préparés avant une publication refusée peuvent
subsister dans le stockage. Leur nettoyage constitue une
opération distincte. Les médias sans annonce autorisée ne
sont pas distribués par la route applicative.

### Confidentialite des jetons d'echange

Le lien contenant le jeton est affiche exclusivement aux
participants actifs de l'echange.

La lecture des messages est conditionnee par un filtre
PostgreSQL associant le jeton et l'identifiant du participant.

Un visiteur non autorise obtient une reponse 404, comme
pour un jeton inexistant. Les privileges administratifs
ne donnent aucun acces aux conversations privees.
