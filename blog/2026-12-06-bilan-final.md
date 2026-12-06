# Bilan final — Entraide Boisbriand

**Date de rédaction : 6 décembre 2026.**

Ce billet présente une synthèse rétrospective du projet.
Il distingue les résultats observés, les interprétations
et les limites des preuves disponibles.

## Intelligence artificielle : de la proposition à la preuve

### 1. Tâches confiées à l'intelligence artificielle

L'assistance de ChatGPT a notamment été utilisée pour :

- Examiner des alternatives architecturales.
- Proposer des commandes et des procédures techniques.
- Analyser la rétroaction du professeur.
- Examiner la cohérence entre Prisma, SQL et documentation.
- Formuler des hypothèses de diagnostic.
- Proposer des tests et des contrôles de validation.
- Structurer les résultats et les comptes rendus.

Les opérations ont été exécutées dans l'environnement
du projet. Les résultats observés ont ensuite orienté
les corrections et les décisions.

[Développement et consolidation][dev] ·
[Architecture et données][arch] ·
[Session de maintenance][maintenance].

### 2. Contributions et résultats

#### Révision architecturale

Lors de la reprise du 3 décembre, l'assistance a contribué
à l'analyse des différences entre le dépôt local et distant,
ainsi qu'à la vérification des contrats de données.

Une migration concernant la table Session a été différée
jusqu'à la vérification des données, des index et de la
sauvegarde PostgreSQL.

Après intervention, les observations documentées comprennent
12 migrations appliquées, la conservation des contraintes
vérifiées et 29 tests réussis sur 29.

Ce résultat témoigne de l'intérêt d'une démarche assistée
et contrôlée. Il ne mesure pas l'efficacité propre de l'IA.

[Documentation architecturale][arch] ·
[Compte rendu de la révision][revision].

#### Diagnostic et validation expérimentale

L'incident Prisma du 4 décembre a montré qu'une instruction
SQL valide pouvait échouer au niveau du contrat de
désérialisation de l'ORM.

Le remplacement de `$queryRaw` par `$executeRaw` pour
l'acquisition du verrou transactionnel a été suivi
d'une recette comprenant cinq contrôles réussis.

La correction est identifiable dans le commit `7c87ea7`.
Les journaux techniques étayent le résultat, mais ne
permettent pas d'isoler précisément la contribution
respective de chaque participant au diagnostic.

[Rapport d'incident Prisma][prisma].

### 3. Déceptions et défaillances

#### Complexité architecturale : expérimentation WAL

La restauration PITR a démontré sa faisabilité en laboratoire.
Cependant, la qualification intégrée en production
n'a pas été achevée.

L'assistance IA a contribué à une fragmentation excessive
des itérations et à des corrections successives
de l'intégration systemd.

L'expérimentation a été abandonnée pour la version actuelle
en raison de son coût temporel, de sa complexité et
des exigences de maintenabilité.

L'objectif de RPO de 60 secondes a également été abandonné.

La leçon principale est qu'une solution techniquement
réalisable n'est pas nécessairement une décision
architecturale rationnelle.

Les prochaines expérimentations devront disposer d'un
budget temporel, de critères mesurables de réussite
et de conditions explicites d'abandon.

[ADR-010 : abandon de la réplication WAL][wal].

#### Fiabilité des commandes proposées

Le 6 décembre, une commande GitHub CLI proposée par
l'assistance IA a échoué avec le message
`unknown flag: --json`.

Les deux contrôles CI avaient pourtant réussi.

La reprise a utilisé `statusCheckRollup` via `gh pr view`,
sans relancer les tests précédents.

Cet incident montre qu'une commande plausible peut être
incompatible avec la version réellement installée.

La prévention repose notamment sur la vérification
des capacités de l'outil, le contrôle des codes de retour
et la reprise depuis le dernier état confirmé.

[Bilan des incidents][incidents].

### 4. Surprises et résultats inattendus

#### Disponibilité apparente

Le site public retournait HTTP 200 alors que PostgreSQL
était arrêté. Cette observation a montré que la disponibilité
d'une page ne suffisait pas à démontrer la santé
de toutes les composantes applicatives.

La cause initiale de l'arrêt de PostgreSQL reste inconnue.

[Incident PostgreSQL][arch].

#### Performance : une hypothèse non confirmée

Le changement de réseau devait permettre d'examiner
l'hypothèse d'une amélioration des performances mobiles.

| Indicateur | Avant | Après |
|---|---:|---:|
| Performance mobile | 75 | 73 |
| Performance bureau | 96 | 98 |
| TBT mobile (ms) | 1405,5 | 1727,5 |

L'amélioration mobile attendue n'a pas été observée.

Une seule mesure par condition, la variabilité des audits
et les changements système empêchent d'établir
une attribution causale.

Cette expérience illustre la nécessité de confronter
les hypothèses aux observations, y compris lorsque
les résultats contredisent les attentes.

Elle ne démontre pas une défaillance propre de l'IA.

[Audit comparatif Lighthouse][bell].

### 5. Supervision humaine et évolution méthodologique

L'assistance a progressivement été encadrée par une
distinction entre quatre étapes :

1. Proposition d'une solution ou d'une hypothèse.
2. Expérimentation dans un périmètre défini.
3. Observation et conservation des résultats.
4. Interprétation critique et décision.

Les propositions de l'IA ne constituent pas des autorisations
d'exécution ni des preuves de validité.

Les migrations, les opérations sensibles et les arbitrages
architecturaux nécessitent une supervision adaptée
aux conséquences possibles.

L'abandon de l'intégration WAL illustre également
la nécessité de pouvoir interrompre une expérimentation,
même lorsque des résultats intermédiaires sont positifs.

Cette évolution participe à la formalisation de HAARE,
une démarche de travail orientée vers la preuve,
la confrontation des hypothèses et la maîtrise des décisions.

HAARE demeure une démarche en développement.
Son efficacité comparative n'a pas fait l'objet
d'une validation scientifique indépendante.

### 6. Limites de l'évaluation

Les documents disponibles permettent de qualifier
des contributions, des erreurs et des résultats techniques.

Toutefois :

- Les conversations historiques originales n'ont pas
  toutes été récupérées.
- Certains comptes rendus sont rétrospectifs.
- Les coûts humains par incident ne sont pas quantifiés.
- Aucun groupe de comparaison sans assistance IA
  n'a été constitué.
- Les gains de productivité ne sont pas mesurés
  par un protocole expérimental contrôlé.

Il n'est donc pas possible de calculer un gain causal
de productivité ni de généraliser les observations
à l'ensemble des projets logiciels.

### 7. Conclusion critique

L'intelligence artificielle a constitué un instrument
de proposition, de diagnostic et de structuration.

Elle a également introduit des erreurs de compatibilité,
des itérations supplémentaires et des difficultés
de maîtrise de la complexité.

Sa valeur dépend notamment de la capacité à vérifier
ses propositions, à reconnaître leurs limites et
à conserver la responsabilité des décisions.

Une solution générée n'est pas une solution démontrée.

[dev]: ./2026-12-04-developpement.md
[arch]: ./2026-10-13-architecture-donnees.md
[maintenance]: ../docs/transcriptions/2026-12-03-maintenance.md
[revision]: ../docs/transcriptions/2026-12-03-revision-jalon2.md
[prisma]: ../docs/incidents/2026-12-04-prisma-verrou.md
[wal]: ../docs/adr/010-abandon-wal.md
[incidents]: ./2026-12-06-bilan-incidents.md
[bell]: ../docs/performance/2026-12-05-audit-bell.md
