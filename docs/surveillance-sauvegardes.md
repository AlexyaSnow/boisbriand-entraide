# Surveillance de la fraicheur des sauvegardes

## Contexte

Le calendrier des sauvegardes logiques passe
de 24 heures a 30 minutes.

Les anciens seuils de 26 et 48 heures ne sont
plus adaptes a cette frequence.

## Politique

- Normal : age inferieur a 2700 secondes.
- Avertissement : age entre 2700 et 3599 secondes.
- Critique : age superieur ou egal a 3600 secondes.
- Horodatage futur ou invalide : critique.

## Implementation

Le module scripts/fraicheur.py centralise
la classification temporelle.

Les trois moniteurs utilisent la date source
inscrite dans le nom de l'archive.

Le moniteur Drive distingue la fraicheur
de la latence de replication.

Les heures historiques ambigues sont interpretees
en retenant l'instant le plus ancien.

## Validation

- 9 tests unitaires.
- 13 tests fonctionnels simules.
- Verification syntaxique de 7 scripts.
- Aucune interruption volontaire de production.

Commande de reproduction :

    python3 -m unittest discover -s tests/maintenance -v

## Limites

Le nom historique de l'archive ne constitue pas
une preuve cryptographique de son horodatage.

La selection lexicographique reste imparfaite
lors du changement d'heure saisonnier.

Le marqueur Drive atteste une verification passee,
pas une disponibilite distante permanente.

Les tests simules ne remplacent pas une recette
sur les destinations physiques.

Le RPO global de 60 secondes reste non qualifie.

L'activation des scripts de maintenance est
distincte du deploiement de l'application.

## Actualisation des objectifs — 6 décembre 2026

L'objectif historique de RPO de 60 secondes a été
abandonné conformément à l'ADR-010.

La fréquence de surveillance ne constitue pas
une garantie de perte maximale de données.

Voir [ADR-010](adr/010-abandon-wal.md).
