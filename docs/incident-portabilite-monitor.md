# Incident de portabilite du moniteur

## Observation

Commit : 6391bdde24bd.

Les 176 tests Python passent sur Raspberry Pi.
Deux pipelines GitHub Actions echouent.

Executions :
- 47609837358
- 47609841902

## Cause racine

Le fichier thermique specifique au materiel
est absent du runner GitHub.

La lecture par awk interrompt le moniteur
avant le controle des sauvegardes.

## Correction

- Injection du chemin thermique.
- Injection du chemin des informations memoire.
- Degradation controlee en cas de capteur absent.
- Poursuite des controles critiques.
- Sept nouveaux tests de non-regression.

## Enseignement

Un test fonctionnel doit isoler les dependances
materielles qui ne constituent pas son objet.

Une defaillance de telemetrie secondaire
ne doit pas neutraliser les controles critiques.

La validation distante du correctif reste requise.
