# Incident de compilation des polices — 3 décembre 2026

## Symptôme

La compilation Next.js 15.5.26 échouait dans app/layout.tsx
avec une TypeError dans le chargeur next/font/google.

Les 32 tests applicatifs réussissaient avant la compilation.

## Localisation

La ligne 122 du chargeur tentait de lire le premier groupe
d'une expression régulière appliquée à une URL de police.

Le résultat de cette expression était nul.

Les domaines Google Fonts étaient accessibles. Une panne
réseau complète n'a donc pas été constatée. Le format exact
de l'URL responsable n'a pas été établi.

## Correction

Les familles DM Sans et Fraunces sont désormais intégrées
localement avec next/font/local et leurs licences SIL OFL.

Les variables CSS existantes sont conservées.

## Validation

Les tests applicatifs et la compilation isolée ont réussi.
La route /api/health est présente dans la compilation.

## Apprentissage

La réussite des tests unitaires ne garantit pas celle
d'une compilation de production.

Les ressources nécessaires au build doivent autant que
possible être versionnées et disponibles localement.
