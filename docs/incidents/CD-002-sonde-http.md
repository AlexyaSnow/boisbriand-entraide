# CD-002 — Faux negatif de la sonde HTTP

Date : 5 decembre 2026.

## Symptome

La sonde Python publique retourne False alors que
la production repond HTTP 200 avec curl.

## Experience differentielle

| Client | Local | Public |
|---|---:|---:|
| Python-urllib/3 | 200 | 403 |
| Entraide-CD/1.0 | 200 | 200 |
| curl/8.0 | 200 | 200 |
| curl natif | 200 | 200 |

## Interpretation

Le resultat varie selon le User-Agent.
Le mecanisme interne du filtrage distant
n'a pas ete etabli.

## Correction

Identification explicite de la sonde Entraide-CD/1.0.
Conservation des controles HTTP et JSON.
Ajout de tests de non-regression.

## Prevention

Tester les sondes avec leurs clients reels avant
activation d'une decision automatique de rollback.

## Limite

Une sonde HTTP valide ne prouve pas a elle seule
l'integrite des transactions metier.
