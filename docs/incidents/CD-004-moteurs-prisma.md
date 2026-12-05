# CD-004 — Moteurs binaires Prisma

## Observation

npm ci --offline a reussi.

Prisma generate a ensuite echoue avec
getaddrinfo EAI_AGAIN sur binaries.prisma.sh.

## Correction

L'approvisionnement des moteurs est separe
de la generation du client Prisma.

Les tests et la compilation sont executes
sans acces au reseau de l'hote.

## Validation

Experience 120F4D : generation, tests,
compilation et TypeScript reussis.

## Limite

L'approvisionnement conserve temporairement
le reseau de l'hote.

L'execution du script Prisma postinstall
avec cet acces constitue un risque residuel.

Ce risque doit etre traite avant activation.
