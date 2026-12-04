# Incident — Authentification Git

Date : 3 décembre 2026

## Symptôme

La publication des modifications sur GitHub
a rencontré des difficultés d'authentification.

Un premier problème concernait l'identité Git locale.
Une tentative de publication HTTPS a ensuite échoué.

## Analyse

Les métadonnées d'identité des commits et
l'authentification distante sont distinctes.

Configurer le nom et le courriel Git ne suffit pas
à autoriser une publication distante.

## Résolution

Configuration de l'identité Git locale.
Passage du dépôt distant de HTTPS à SSH.

Adresse distante :

    git@github.com:AlexyaSnow/boisbriand-entraide.git

## Enseignement

Distinguer l'identité des commits,
le protocole de transport et les autorisations.

## Limites

Ce rapport est une synthèse rétrospective.
Les commandes originales et le message exact
de l'échec HTTPS restent à récupérer.
