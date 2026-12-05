# Reproduction controlee — Git

Date : 2026-12-05T08:17:32-05:00

Environnement : git version 2.47.3.

## Question experimentale

Le controle Git detecte-t-il les espaces finaux ?
Leur suppression permet-elle de corriger cette
anomalie sans modifier les mots du fichier temoin ?

## Protocole

Un depot temporaire independant est initialise.

Une ligne contenant trois espaces finaux est ajoutee
puis indexee avec `git add exemple.txt`.

Le controle `git diff --cached --check` est execute.

Un script Python supprime les espaces et tabulations
finaux et verifie l'egalite des listes de mots.

Le fichier est reindexe et le controle repete.

## Observation originale

~~text
exemple.txt:2: trailing whitespace.
+Nouvelle ligne
~~

Apres correction :

- Controle Git : code de sortie 0.
- Egalite des listes de mots : assertion reussie.

## Interpretation

La reproduction confirme le mecanisme de detection
et la correction sur ce fichier temoin.

Elle ne prouve pas que toute normalisation des espaces
est sans consequence semantique.

Cette experience nouvelle ne constitue pas une
recuperation des commandes historiques.

[Incident historique](../incidents/2026-12-03-controle-git.md).

## Prevention

Executer `git diff --cached --check` avant le commit,
examiner le diff et limiter les corrections aux
fichiers concernes.
