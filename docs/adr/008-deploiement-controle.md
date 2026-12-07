# ADR 008 — Deploiement continu controle

## Contexte

Une construction automatisee execute des dependances
tierces. Le partage du reseau de production pendant
cette execution augmente la surface d'exposition.

## Decision

Separer l'approvisionnement des ressources de leur
installation et de leur execution.

Les archives npm sont qualifiees par origine HTTPS
et empreinte SHA-512.

Les moteurs Prisma sont verrouilles par version
et empreinte SHA-256.

L'installation, la generation Prisma, les tests
et la compilation sont executes hors ligne dans
un environnement Bubblewrap.

Le deploiement repose sur une revision exacte,
un manifeste, une sauvegarde et une bascule
transactionnelle avec validation et rollback.

## Alternatives

- Construction directement sur la production :
  rejetee pour son exposition aux effets de bord.
- Construction confinee avec reseau partage :
  rejetee en raison du risque reseau residuel.
- Construction hors ligne : retenue.

## Consequences

La mise a niveau de Prisma exige une nouvelle
qualification des moteurs.

La construction necessite un approvisionnement
prealable des ressources.

Le manifeste inclut les moteurs Prisma identifies.

## Limites

Les empreintes ne remplacent pas une signature
independante de provenance.

Le confinement reduit les risques sans garantir
une protection absolue contre du code hostile.

La compatibilite des anciens manifestes doit etre
validee avant activation.

Le deploiement automatique reste desactive
jusqu'a la qualification operationnelle.

## Evolution du contrat d'integrite

Le format 1 conserve le perimetre historique.
Le format 2 ajoute les moteurs Prisma inventories.

Les nouvelles constructions produisent le format 2.
Les anciennes references restent verifiables selon
leur contrat historique.

La recette a confirme la correspondance des deux
binaires natifs avec les archives de l'editeur,
sans signature cryptographique independante.

Un test de regression a detecte un partage de
dictionnaire mutable. La construction du manifeste
utilise desormais une copie independante.

## Durcissement operationnel

La copie des moteurs Prisma est effectuee dans
le confinement, sans partage du reseau.

Les nouvelles livraisons exigent le format 2
du manifeste.

La progression du cache npm est synthetisee
par groupes de 25 archives.

Une unite systemd de recuperation est preparee
pour verifier le pointeur avant le demarrage.

Le test de confinement couvre explicitement
la nouvelle operation de copie.

## Actualisation probatoire — 6 décembre 2026

La mention historique de désactivation automatique
décrit un état antérieur du projet.

Les travaux ultérieurs ont introduit et qualifié
des mécanismes de livraison continue contrôlée,
notamment dans les PR 26 à 29.

La CI réussie et la disponibilité HTTP ne suffisent
pas à démontrer la correspondance exacte entre
une révision Git et la version servie.

Voir [qualification finale](../jalon4/qualification-finale.md).
