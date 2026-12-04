# Incident Git — Contrôle des espaces superflus

Date : 3 décembre 2026

## Contexte

Intégration locale des polices DM Sans et Fraunces
pour résoudre un problème de compilation Next.js.

## Difficulté

Le contrôle Git des modifications indexées a signalé
des espaces superflus dans les fichiers de licence.

Commande de contrôle utilisée :

    git diff --cached --check

## Résolution

Normalisation des espaces dans les fichiers de licence,
sans modification intentionnelle de leur contenu textuel.

## Vérification reproductible

    git show --stat c8b85cf
    git show --check c8b85cf

Le contrôle final effectué le 4 décembre ne signale
aucune anomalie dans ce commit.

## Apprentissage

Le contrôle des modifications indexées permet
de détecter certaines anomalies avant un commit.

## Limites

Le commit final et son contrôle sont vérifiables.
La sortie initiale complète et les commandes exactes
de normalisation ne sont pas conservées dans ce rapport.

Il s'agit d'une synthèse rétrospective, et non
d'une reproduction intégrale de la session.
