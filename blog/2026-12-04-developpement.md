# Jalon 3 — Développement et consolidation

Date : 4 décembre 2026

## Évolution depuis le jalon 2

Le développement d'Entraide Boisbriand a évolué
vers une application plus robuste, maintenable
et sécurisée.

Cinq chantiers structurants ont été réalisés :

- Maintenance autonome et résilience.
- Optimisation des médias et des performances.
- Recherche, filtres et pagination.
- Visibilité, PWA et confidentialité.
- Administration et contrôle des accès RBAC.

Ces travaux sont documentés dans les Pull Requests
fusionnées et les décisions architecturales.

## Ce qui a bien fonctionné

La séparation des travaux en branches spécialisées
a facilité la validation des changements.

Les tests automatisés ont progressivement enrichi
la couverture fonctionnelle du projet.

La dernière recette RBAC comptait 289 tests
et 14 migrations PostgreSQL.

Les sauvegardes et les restaurations isolées
ont également permis de réduire les risques
associés aux interventions sur les données.

## Une difficulté de programmation

L'initialisation du premier administrateur
a révélé une incompatibilité entre Prisma
et une fonction PostgreSQL retournant le type void.

Le problème a été localisé à partir du message
d'erreur et de l'inspection du code.

Le remplacement de $queryRaw par $executeRaw
pour l'acquisition du verrou transactionnel
a permis de réussir la recette suivante.

Cette difficulté illustre l'importance de comprendre
les contrats entre les différentes couches logicielles.

Voir le [rapport d'incident Prisma](../docs/incidents/2026-12-04-prisma-verrou.md).

## Une difficulté avec Git

Les difficultés d'identité locale et d'authentification
distante ont nécessité de distinguer la configuration
des commits du mécanisme de publication GitHub.

Le passage à SSH a permis de poursuivre les publications.

Voir le [rapport Git](../docs/incidents/2026-12-03-authentification-git.md).

Un second incident concernait les espaces superflus
dans les licences des polices locales. Le controle
des modifications indexees avec git diff --cached --check
a permis de detecter cette anomalie avant le commit.

Le commit c8b85cf permet de verifier le resultat final
avec git show --check c8b85cf.

Voir le [rapport de controle Git](../docs/incidents/2026-12-03-controle-git.md).

## Utilisation de l'intelligence artificielle

ChatGPT a contribué à proposer des architectures,
des commandes, des tests et des pistes de diagnostic.

Les propositions ont été confrontées aux résultats
obtenus sur le Raspberry Pi.

Certaines commandes ont échoué et ont nécessité
des corrections successives.

L'assistance ne constitue donc pas une garantie
de validité technique.

Les décisions sensibles, notamment les migrations,
les sauvegardes et l'initialisation du fondateur,
ont nécessité des contrôles spécifiques.

Comptes rendus des sessions :

- [Maintenance autonome](../docs/transcriptions/2026-12-03-maintenance.md).
- [Administration RBAC](../docs/transcriptions/2026-12-04-rbac.md).

## Ce qui pourrait être amélioré

Une part importante du développement a été concentrée
sur les journées des 3 et 4 décembre.

Cette concentration limite la démonstration
d'une progression régulière sur plusieurs semaines.

Le tableau GitHub Projects a été consolidé
rétrospectivement le 4 décembre.

Pour les prochains travaux, une meilleure pratique
serait d'alimenter le tableau au fil des interventions
et de documenter les difficultés au moment
où elles surviennent.

Il serait également préférable de conserver
systématiquement les transcriptions et les preuves
techniques dès leur production.

## Limites techniques actuelles

- Performance mobile à réévaluer.
- Restauration intégrale de l'application à tester.
- Surveillance externe indépendante à compléter.
- Recette des formulaires administratifs à terminer.
- Mises à jour système à planifier.

Ces éléments restent dans le backlog.

## Conclusion

Ce jalon représente une consolidation technique
et architecturale du projet.

L'objectif du prochain jalon sera de finaliser
les validations restantes et de démontrer
la qualité de la livraison dans son ensemble.

## Références

- [Historique Git](../docs/jalon3/inventaire-git.md).
- [Décisions architecturales](../docs/adr/).
- [GitHub Projects](https://github.com/users/AlexyaSnow/projects/4).
- [Pull Requests](https://github.com/AlexyaSnow/boisbriand-entraide/pulls?q=is%3Apr+is%3Amerged).
