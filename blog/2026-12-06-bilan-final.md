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

---

## Logiciels libres : choix, compromis et autonomie

### 1. Inventaire et licences

Le projet repose sur un ensemble de composants libres
et de services externes dont les responsabilités diffèrent.

L'inventaire du fichier de verrouillage npm, effectué
sur la révision `b786d9a`, identifie quatorze dépendances
directes et 217 entrées de paquets.

| Composant | Version verrouillée | Licence déclarée |
|---|---|---|
| Next.js | 15.5.26 | MIT |
| React | 19.3.0 | MIT |
| React DOM | 19.3.0 | MIT |
| TypeScript | 5.9.3 | Apache-2.0 |
| Prisma CLI | 6.19.3 | Apache-2.0 |
| Prisma Client | 6.19.3 | Apache-2.0 |
| Auth.js / NextAuth | 5.0.0-beta.32 | ISC |
| Adaptateur Prisma Auth.js | 2.11.3 | ISC |
| Sharp | 0.34.5 | Apache-2.0 |
| Vitest | 2.1.9 | MIT |
| AWS SDK S3 | 3.1142.0 | Apache-2.0 |
| Types Node.js | 22.20.4 | MIT |
| Types React | 19.3.0 | MIT |
| Types React DOM | 19.3.0 | MIT |

Les dépendances directes déclarent sept licences MIT,
cinq Apache-2.0 et deux ISC.

Ces licences permissives facilitent généralement
l'utilisation, la modification et la redistribution,
sous réserve de respecter leurs conditions respectives.

Les dépendances indirectes comprennent également
des licences LGPL, BSD, CC-BY-4.0 et des expressions
combinant plusieurs licences.

La présence de composants sous LGPL impose d'examiner
les obligations applicables selon leur intégration
et les modalités de redistribution.

Les métadonnées du lockfile ne remplacent pas
l'examen des textes de licence et des notices.

Cet inventaire ne constitue ni un audit juridique,
ni une nomenclature exhaustive de l'environnement
de production.

### 2. Framework et langage : Next.js, React et TypeScript

Next.js permet de réunir l'interface et les traitements
serveur dans une architecture cohérente.

Le billet initial documente deux alternatives :
Django et une architecture React avec Express séparé.

Le choix repose principalement sur la familiarité
avec React et la réduction de la charge de maintenance
associée à plusieurs services distincts.

TypeScript ajoute une vérification statique des contrats.
Cette vérification complète les tests, sans garantir
la validité de toutes les données à l'exécution.

Le compromis réside dans le couplage aux conventions
du framework et dans la nécessité de suivre ses évolutions.

L'incident des actions serveur montre notamment
qu'un contrat métier valide peut rester incompatible
avec le contrat technique attendu par React.

[Choix initiaux][oss-fondations] ·
[Architecture][arch].

### 3. Persistance : PostgreSQL et Prisma

PostgreSQL 16 constitue le moteur relationnel retenu.

Les contraintes d'unicité, les clés étrangères et
les transactions permettent de soutenir les invariants
du domaine, notamment la relation entre annonce,
échange et jeton.

Prisma facilite la description du schéma, la gestion
des migrations et l'accès typé aux données.

Les alternatives documentées comprennent JSON,
SQLite et une base exclusivement hébergée.

SQLite dispose également de transactions et de
contraintes référentielles. Son rejet ne doit donc
pas être interprété comme une incapacité générale
à préserver l'intégrité.

Le choix de PostgreSQL répond ici aux besoins
d'exploitation, de concurrence et d'évolution.

L'incident de désérialisation du type void rappelle
que l'ORM ne dispense pas de comprendre les contrats SQL.

La recherche réutilise également PostgreSQL plutôt
que d'introduire immédiatement un moteur spécialisé.

Cette décision réduit les dépendances opérationnelles,
mais conserve des limites de pertinence et de pagination
qui devront être évaluées avec des catalogues plus grands.

[ADR-003][oss-data] · [ADR-005][oss-search] ·
[Incident Prisma][prisma].

### 4. Identité et autorisation : Auth.js

Auth.js et son adaptateur Prisma assurent l'intégration
du mécanisme d'authentification avec les données
applicatives.

Le fournisseur Google a été retenu afin d'éviter
la gestion locale des mots de passe.

Les alternatives documentées comprennent une
authentification locale, Facebook OAuth et
l'absence de compte.

Le compromis est une dépendance externe pour
l'établissement de l'identité et une exclusion
des personnes ne souhaitant pas utiliser Google.

La liberté du composant Auth.js ne signifie pas
que le service Google soit libre ou autonome.

L'autorisation métier repose séparément sur des rôles
applicatifs persistés dans PostgreSQL.

Le système ne dépend donc pas d'un service RBAC externe,
mais doit maintenir ses propres règles et tests.

La version verrouillée de NextAuth demeure une bêta.
Ce statut justifie une attention particulière aux
évolutions et aux tests de non-régression.

[ADR-001][oss-auth] · [ADR-007][oss-rbac].

### 5. Médias et visibilité

Sharp fournit des fonctions de traitement d'images.
Son rôle technique est distinct de celui du framework.

La présence de bibliothèques natives implique
des contraintes supplémentaires de compatibilité
et de redistribution.

Le SDK AWS S3 fournit une interface vers des services
de stockage compatibles S3. Sa présence dans le
lockfile ne démontre pas son utilisation effective
ni l'emploi d'un service AWS en production.

Les motivations historiques précises de la sélection
de Sharp et du SDK S3 ne sont pas établies
par les sources architecturales examinées.

Pour la visibilité publique, les conventions natives
de Next.js ont été préférées à une bibliothèque
PWA supplémentaire.

Cette décision évite une dépendance additionnelle,
mais ne fournit pas de fonctionnement hors ligne.

[ADR-006][oss-seo].

### 6. Tests, exploitation et livraison

Vitest soutient les tests automatisés du code applicatif.

La chaîne d'intégration utilise également Node.js,
npm, Python unittest et la vérification TypeScript.

Le workflow versionné exécute les tests applicatifs,
les tests de déploiement, les tests de maintenance,
la compilation et la vérification statique.

Cette combinaison vérifie plusieurs catégories
de propriétés, sans démontrer une couverture exhaustive.

L'exploitation locale repose notamment sur Docker,
Docker Compose et systemd.

La construction contrôlée utilise Bubblewrap afin
d'isoler les opérations de préparation de livraison.

La séparation de l'approvisionnement et de la
construction hors ligne réduit l'exposition réseau,
mais augmente les exigences de gestion des ressources
et des dépendances binaires.

Les empreintes vérifient la concordance des ressources.
Elles ne constituent pas une authentification
indépendante de leur provenance.

L'ADR-008 conserve un état historique antérieur
à la qualification opérationnelle du déploiement
automatique réalisée au jalon 4.

[Workflow CI][oss-ci] · [ADR-004][oss-maintenance] ·
[ADR-008][oss-cd].

### 7. Liberté logicielle et dépendances externes

| Dimension | Choix | Limite |
|---|---|---|
| Code applicatif | Composants libres | Licences et maintenance |
| Données | PostgreSQL local | Exploitation et sauvegardes |
| Identité | Auth.js et Google OAuth | Fournisseur externe |
| Livraison | Outils locaux et GitHub Actions | Service CI externe |
| Exposition publique | Cloudflare Tunnel | Fournisseur réseau |
| Copies externes | Google Drive | Service de stockage externe |

L'auto-hébergement sur Raspberry Pi remplace
l'hébergement payant initialement envisagé.

Cette décision accroît le contrôle local de
l'application et des données.

Elle ne supprime ni les coûts matériels,
ni la consommation électrique, ni le temps
nécessaire à l'administration.

La disponibilité du code source des composants
ne garantit pas l'indépendance de tous les services.

Par ailleurs, un dépôt publiquement accessible
n'est pas automatiquement un logiciel libre.
Les droits de redistribution du code propre
au projet doivent être explicitement établis.

Aucun fichier de licence racine n'a été identifié
dans le corpus architectural sélectionné.

### 8. Analyse critique des choix

La réduction du nombre de services et de dépendances
constitue un fil conducteur des décisions.

Cette orientation apparaît dans le choix du framework,
de la recherche PostgreSQL, du RBAC applicatif
et des métadonnées natives de Next.js.

Elle ne doit toutefois pas devenir un objectif absolu.

L'expérimentation WAL montre qu'une technologie
libre, performante et techniquement réalisable
peut rester inadaptée au périmètre opérationnel.

La maintenabilité, les coûts et les conditions
de récupération doivent participer à la décision.

[ADR-010][wal].

### 9. Conclusion sur les logiciels libres

Le principal intérêt de ces composants réside
dans la possibilité de comprendre, d'adapter
et de maîtriser progressivement les mécanismes
sur lesquels repose l'application.

Leur sélection doit néanmoins rester fondée
sur les exigences du projet, les alternatives
disponibles et les coûts de maintenance.

La liberté logicielle constitue un levier
d'autonomie, non une garantie automatique
de sécurité, de qualité ou d'indépendance.

[oss-fondations]: ./2026-09-28-fondations.md
[oss-data]: ../docs/adr/003-persistance-postgresql.md
[oss-search]: ../docs/adr/005-recherche-annonces.md
[oss-auth]: ../docs/adr/001-authentification-google.md
[oss-rbac]: ../docs/adr/007-administration-rbac.md
[oss-seo]: ../docs/adr/006-seo-pwa-confidentialite.md
[oss-ci]: ../.github/workflows/ci.yml
[oss-maintenance]: ../docs/adr/004-maintenance-autonome.md
[oss-cd]: ../docs/adr/008-deploiement-controle.md

---

## Apprentissages : de l'experimentation au jugement technique

Cette synthese identifie sept apprentissages issus
des experiences documentees pendant le projet.
Elle distingue les observations, les enseignements
et leurs applications possibles dans de futurs projets.

### APP-01 — Distinguer une proposition d'une preuve

Une proposition techniquement plausible ne constitue
pas une demonstration.

Le projet a notamment montre qu'une reponse HTTP 200
pouvait coexister avec une indisponibilite PostgreSQL.
De meme, la reussite de tests applicatifs ne garantissait
pas la reussite de la compilation de production.

Ces situations conduisent a distinguer les proprietes
observees des conclusions que l'on souhaite etablir.

**Transfert :** associer chaque exigence importante
a un controle adapte, a un resultat observable et
a des limites explicites.

[Developpement et consolidation][dev] ·
[Architecture et donnees][arch].

### APP-02 — Arbitrer plutot qu'accumuler

L'experimentation WAL a demontre la faisabilite
de la restauration PITR en laboratoire.

La qualification integree en production n'a cependant
pas ete achevee. La complexite operationnelle et
le cout temporel ont motive son abandon.

L'apprentissage consiste a distinguer la possibilite
technique de la pertinence architecturale.

Une architecture doit etre evaluee selon ses benefices,
ses contraintes, son cout de maintenance et les
consequences de ses defaillances.

**Transfert :** definir avant chaque experimentation
un budget temporel, des criteres mesurables de reussite
et des conditions explicites d'abandon.

[Decision architecturale ADR-010][wal].

### APP-03 — Accepter les resultats contradictoires

Le changement de reseau devait permettre d'examiner
une hypothese d'amelioration des performances mobiles.

Le score Lighthouse mobile est passe de 75 a 73,
tandis que le score bureau est passe de 96 a 98.

Le resultat mobile attendu n'a donc pas ete observe.

Une seule mesure par condition et les changements
systeme empechent toutefois d'attribuer ces variations
au changement de reseau.

L'experience apprend a ne pas transformer une
hypothese plausible en explication causale.

**Transfert :** definir les variables experimentales,
repeter les mesures, examiner leur dispersion et
rechercher les facteurs de confusion avant de conclure.

[Audit comparatif Lighthouse][bell].

### APP-04 — Comprendre les contrats entre couches

L'incident Prisma a revele qu'une operation SQL
valide pouvait echouer dans la couche d'abstraction.

La fonction PostgreSQL retournait le type void,
alors que la methode utilisee tentait de deserialiser
un resultat.

Le remplacement cible de $queryRaw par $executeRaw
a ete suivi de cinq controles reussis.

Cette experience montre l'interet d'examiner
les contrats d'interface avant de multiplier
les corrections empiriques.

**Transfert :** documenter les preconditions,
les types de retour, les effets transactionnels
et les comportements d'erreur aux frontieres
entre composants.

[Incident Prisma][prisma].

### APP-05 — Concevoir la recuperation avec la fonctionnalite

Le bilan des incidents rassemble seize cas documentes
et un retour d'experience supplementaire sur l'outillage.

Les difficultes de compilation, de disponibilite,
de confinement et de compatibilite montrent que
la livraison d'une fonctionnalite ne suffit pas
a garantir son exploitation durable.

La prevention, la detection et la recuperation
doivent etre considerees conjointement.

Les strategies formulees dans le bilan constituent
des recommandations, et non une liste de mesures
toutes implementees et qualifiees.

**Transfert :** associer aux operations critiques
des controles preventifs, des signaux de defaillance
et une procedure de reprise verifiable.

[Bilan des incidents][incidents].

### APP-06 — Faire evoluer la supervision de l'intelligence artificielle

L'assistance IA a contribue a la formulation
d'hypotheses, de commandes et de tests.

Elle a egalement introduit des erreurs de compatibilite
et une fragmentation excessive de certaines iterations.

L'evolution methodologique consiste a separer :

1. La proposition.
2. L'experimentation.
3. L'observation.
4. L'interpretation et la decision.

L'automatisation des operations deterministes peut
faciliter la collecte et la verification des preuves.
Elle ne remplace pas le jugement sur leur signification.

**Transfert :** verifier les capacites des outils,
conserver les resultats originaux, regrouper les
operations compatibles et maintenir une supervision
humaine proportionnee aux consequences.

[Developpement et consolidation][dev] ·
[Retour d'experience architectural][wal].

### APP-07 — Qualifier une livraison, pas seulement une compilation

Le deploiement controle distingue l'approvisionnement,
la construction, la validation et l'activation.

Les ressources npm et Prisma sont identifiees par
leurs versions et leurs empreintes. La construction
est executee dans un environnement confine hors ligne.

Le manifeste, la revision exacte et la bascule
transactionnelle participent a la tracabilite
et a la recuperation des livraisons.

L'ADR-008 conserve l'etat historique anterieur
a la qualification operationnelle du jalon 4.

La concordance des empreintes ne constitue pas
une authentification independante de provenance.
La reproductibilite bit a bit entre environnements
independants n'est pas non plus demontree.

**Transfert :** definir le contrat de livraison,
identifier les ressources, isoler la construction
et verifier les conditions de recuperation.

[ADR-008 : deploiement controle][oss-cd].

## HAARE — Formalisation methodologique

Les experiences du projet participent a la
formalisation d'une demarche de travail nommee HAARE.

Ses six principes fondateurs sont :

1. **Exigence probatoire** — Toute affirmation importante doit renvoyer à une preuve identifiable.
2. **Pensée contradictoire** — Rechercher les éléments susceptibles d'invalider nos conclusions.
3. **Transparence chronologique** — Distinguer les événements originaux des reconstructions rétrospectives.
4. **Rationalité décisionnelle** — Évaluer les alternatives, les coûts et les conséquences.
5. **Apprentissage métacognitif** — Identifier ce que l'expérimentation a changé dans notre raisonnement.
6. **Élégance documentaire** — Rendre une information complexe intelligible sans sacrifier sa précision.

Cette formalisation ne constitue pas une validation
scientifique de la methode.

Une evaluation future pourrait comparer plusieurs
demarches de developpement selon des criteres definis
a l'avance : cout humain, taux de reprise, qualite
des preuves, reproductibilite et erreurs residuelles.

Ces pistes constituent un programme d'investigation,
et non des resultats acquis.

## Ce que la pratique apporte a la theorie

Les concepts de transaction, de test, de modularite
et de deploiement prennent une dimension concrete
lorsqu'ils sont confrontes aux contraintes d'un
systeme effectivement exploite.

L'incident Prisma illustre les limites d'une
abstraction. L'experimentation WAL illustre les
arbitrages entre ambition technique et maintenabilite.
Les audits Lighthouse illustrent les difficultes
d'interpretation des mesures.

Ces experiences rendent observables les consequences
de decisions qui pourraient autrement rester abstraites.

Elles ne permettent toutefois pas d'affirmer que
ces apprentissages auraient ete impossibles sans
ce projet ou sans assistance IA.

## Limites et perspectives

Les conversations historiques originales restent
partiellement indisponibles. Certains documents
sont des reconstructions retrospectives.

Les couts humains ne sont pas quantifies par incident.
Les gains causaux de productivite ne sont pas etablis.

La validation scientifique independante de HAARE
reste a effectuer.

Les apprentissages presentes constituent une
interpretation argumentee des experiences documentees,
et non une mesure psychometrique des connaissances.

## Conclusion generale

Entraide Boisbriand a constitue un terrain
d'experimentation du genie logiciel applique.

Le principal enseignement ne reside pas uniquement
dans l'accumulation de fonctionnalites ou d'outils,
mais dans la capacite a justifier les decisions,
a confronter les hypotheses aux observations,
a reconnaitre les limites et a maitriser la complexite.

La qualite d'une solution depend autant de ce que
l'on peut demontrer que de ce que l'on parvient
a construire.
