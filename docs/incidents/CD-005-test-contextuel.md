# CD-005 — Test dependant du contexte d'execution

## Observation

XXL-01B : 139 tests Python reussissent sur l'hote.
Dans Bubblewrap, un test echoue sur /build-home.

Les 289 tests applicatifs reussissent lors
des deux recettes.

## Cause

Path.home() designe le HOME du processus courant.
Dans le confinement, ce chemin vaut /build-home.

Le test confondait le HOME autorise du laboratoire
avec le repertoire personnel de l'hote.

## Correction

Analyser les sources et destinations des montages,
plutot que rechercher indistinctement un chemin
dans les arguments du processus.

## Non-regression

Tester explicitement les deux contextes HOME,
les destinations accessibles en ecriture et
le montage Node.js en lecture seule.

## Apprentissage

Un test de securite doit exprimer un invariant
independant du contexte dans lequel il s'execute.

Un test vert sur l'hote ne garantit pas
sa validite dans un environnement confine.

## Limites

Les tests structurels des arguments Bubblewrap
ne remplacent pas une recette reelle.

Le reseau partage durant l'approvisionnement
demeure un risque residuel.

## Trace originale

- Journal : XXL-01B-20261205-161452.log
- SHA-256 : 76922c8aa9f6ed4db1f09b306fa2a4b6e9125ed8740f7fe19d33cb6d9e9a33ad
