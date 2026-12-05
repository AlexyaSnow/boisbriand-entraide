# CD-003 — Dependances implicites de Node.js

## Observations

Le montage partiel de Node.js provoquait une
erreur execvp sur npm.

Le montage complet a ensuite revele une erreur
uv_os_homedir returned ENOENT.

## Causes et corrections

Les liens npm et npx necessitent le repertoire
lib de la distribution Node.js.

npm necessite egalement un HOME accessible.

La correction monte la distribution complete
en lecture seule et definit un HOME dedie.

## Validation

Les experiences 120F4C et 120F4D ont valide
la correction.

## Apprentissage

Les dependances structurelles et environnementales
doivent etre considerees dans la conception
d'un environnement de compilation reproductible.
