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


## Complément analytique — 5 décembre 2026

### Fiabilité : que démontre réellement un succès ?

Une réponse HTTP 200 confirme une réponse du service,
mais ne démontre pas son intégrité transactionnelle.
La distinction entre indicateurs et objectifs de service,
formalisée dans [Google SRE][sre], éclaire cette limite.

Les expériences PostgreSQL ont vérifié l'atomicité,
l'idempotence, l'unicité et la concurrence dans des
scénarios définis. La [matrice expérimentale][matrice]
distingue ces résultats des propriétés encore non démontrées.

**Enseignement :** tester une fonctionnalité ne suffit pas ;
il faut également vérifier les invariants qu'elle doit préserver.

### Abstraction : masquer la complexité ne la supprime pas

PostgreSQL fournit un [verrou transactionnel][postgres]
dont la fonction retourne le type void. Prisma distingue
la récupération de résultats de leur simple exécution
dans son [contrat d'interface][prisma].

Le remplacement de $queryRaw par $executeRaw,
suivi de cinq contrôles réussis, étaye le diagnostic
d'une incompatibilité entre ces contrats.

**Enseignement :** lorsqu'une abstraction échoue,
examiner les interfaces entre les couches avant
de multiplier les corrections empiriques.

[Analyse de l'incident et preuves][incident].

### Performance : confronter l'hypothèse aux mesures

| Indicateur | Avant Bell | Après Bell |
|---|---:|---:|
| Performance mobile | 75 | 73 |
| Performance bureau | 96 | 98 |
| TBT mobile (ms) | 1405,5 | 1727,5 |

Le [Total Blocking Time][tbt] quantifie les portions
bloquantes des tâches longues du thread principal.

L'amélioration mobile attendue n'a pas été observée.
Les objectifs restent non atteints malgré le changement
de réseau. Un audit par condition et les changements
système interdisent toutefois une attribution causale.

**Enseignement :** une hypothèse plausible doit rester
révisable. Les prochaines expériences isoleront les
coûts JavaScript, l'hydratation et la mise en page.

[Protocole, résultats et empreintes][bell].

### Intelligence artificielle : proposition ou démonstration ?

L'assistance IA accélère la formulation des solutions,
mais leur plausibilité ne garantit pas leur validité.

Proposition, expérience, observation et interprétation
constituent quatre étapes distinctes. Les erreurs
rencontrées imposent de vérifier les contrats techniques
et les résultats plutôt que d'accepter automatiquement
les recommandations.

**Enseignement :** conserver le jugement humain
et rendre les décisions vérifiables.

### Synthèse

La qualité logicielle repose autant sur les propriétés
démontrées que sur les fonctionnalités livrées.
Le prochain jalon devra prolonger cette démarche :
restauration intégrale, surveillance indépendante
et optimisation mobile mesurable.

[Index des preuves][index] ·
[Invariants métier][invariants] ·
[Reproduction Git][git].

[sre]: https://sre.google/sre-book/service-level-objectives/
[postgres]: https://www.postgresql.org/docs/16/explicit-locking.html
[prisma]: https://www.prisma.io/docs/orm/v6/prisma-client/using-raw-sql/raw-queries
[tbt]: https://developer.chrome.com/docs/lighthouse/performance/lighthouse-total-blocking-time
[matrice]: ../docs/jalon3/validation-experimentale.md
[incident]: ../docs/jalon3/analyse-prisma.md
[bell]: ../docs/performance/2026-12-05-audit-bell.md
[index]: ../docs/jalon3/index-preuves.md
[invariants]: ../docs/jalon3/invariants-metier.md
[git]: ../docs/jalon3/reproduction-git.md
