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
