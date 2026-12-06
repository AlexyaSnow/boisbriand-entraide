# Bilan rétrospectif des incidents techniques

**Date de rédaction : 6 décembre 2026.**

Ce bilan rassemble les difficultés documentées depuis le début du projet. Il ne constitue pas un journal contemporain des incidents.

## Rapports techniques

### INC-001 — Portabilité du moniteur

**Difficulté :** Des contrôles locaux réussissaient alors que le moniteur échouait dans GitHub Actions.

**Réponse :** Injection des chemins système et gestion contrôlée des capteurs absents.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incident-portabilite-monitor.md)

### INC-002 — Authentification Git

**Difficulté :** Difficulté d'authentification lors des opérations Git.

**Réponse :** Distinguer identité Git et authentification auprès du dépôt distant.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/2026-12-03-authentification-git.md)

### INC-003 — Compilation des polices

**Difficulté :** Échec de compilation malgré des tests réussis.

**Réponse :** Utilisation de polices locales et validation par compilation de production.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/2026-12-03-compilation-polices.md)

### INC-004 — Contrôle des espaces Git

**Difficulté :** Détection d'espaces superflus dans les modifications.

**Réponse :** Correction et contrôle des différences Git.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/2026-12-03-controle-git.md)

### INC-005 — Désérialisation Prisma

**Difficulté :** Incompatibilité de désérialisation du type void.

**Réponse :** Remplacement de `$queryRaw` par `$executeRaw` pour l'opération concernée.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/2026-12-04-prisma-verrou.md)

### INC-006 — Faux négatif HTTP

**Difficulté :** Résultats divergents entre clients HTTP.

**Réponse :** Comparaison différentielle des sondes et adaptation du contrôle.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/CD-002-sonde-http.md)

### INC-007 — Confinement Node.js

**Difficulté :** Dépendances implicites indisponibles dans l'environnement confiné.

**Réponse :** Adaptation des montages et de l'environnement d'exécution.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/CD-003-confinement-node.md)

### INC-008 — Moteurs Prisma

**Difficulté :** Génération Prisma dépendante de ressources binaires indisponibles hors ligne.

**Réponse :** Approvisionnement séparé des moteurs requis.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/CD-004-moteurs-prisma.md)

### INC-009 — Test dépendant du contexte

**Difficulté :** Un test échouait dans le confinement malgré sa réussite sur l'hôte.

**Réponse :** Reformulation du test autour de l'invariant réellement recherché.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/CD-005-test-contextuel.md)

### INC-010 — Approvisionnement hors ligne

**Difficulté :** Dépendance aux téléchargements pendant la préparation des livraisons.

**Réponse :** Approvisionnement préalable et vérification cryptographique des ressources.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/CD-006-approvisionnement.md)

### INC-011 — Provenance Prisma

**Difficulté :** Difficulté initiale de récupération des références de contrôle.

**Réponse :** Comparaison des empreintes avec les valeurs publiées par l'éditeur. Ce contrôle établit une concordance d'intégrité, sans authentification indépendante de la provenance.

[Rapport technique et limites](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/incidents/CD-007-provenance-prisma.md)

## Difficultés complémentaires

### PostgreSQL — P1001

Indisponibilité de PostgreSQL. La cause initiale de l'arrêt reste inconnue.

[Documentation associée](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/blog/2026-10-13-architecture-donnees.md)

### Collision du port 3000

Conflit de processus et indisponibilité HTTP. Ne pas assimiler disponibilité locale et publique.

[Documentation associée](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/blog/2026-10-13-architecture-donnees.md)

### Hydratation de l'accueil

Correction et validation de la page d'accueil dans les conditions documentées.

[Documentation associée](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/performance/2026-12-03-optimisation-accueil.md)

### Performance Lighthouse

Résultats divergents selon le profil. Aucune amélioration causale globale démontrée.

[Documentation associée](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/performance/2026-12-05-audit-bell.md)

## Expérimentation abandonnée

### Abandon de l'intégration WAL

Expérimentation partiellement concluante, mais intégration de production non qualifiée. Abandon motivé par les coûts et la complexité.

[Documentation associée](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/docs/adr/010-abandon-wal.md)

## Billets historiques

- [2026-09-28-fondations](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/blog/2026-09-28-fondations.md)
- [2026-10-13-architecture-donnees](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/blog/2026-10-13-architecture-donnees.md)
- [2026-12-04-developpement](https://github.com/AlexyaSnow/boisbriand-entraide/blob/4d432c45ad9394192de37424c1c1132737ba17ed/blog/2026-12-04-developpement.md)

## Limites

L'inventaire historique n'est pas garanti exhaustif. Certaines preuves originales sont indisponibles. Les références versionnées ne démontrent pas à elles seules les causes de chaque incident.

## Analyse des coûts

### Méthode et limites

Les coûts humains par incident ne sont pas quantifiés.
Les données disponibles ne permettent pas d'établir
un classement horaire ou financier fiable.

L'extraction automatisée a produit 32 occurrences
candidates. Certaines sont redondantes, notamment
les observations provenant du même billet
d'architecture. Une occurrence ne constitue donc
pas nécessairement une preuve indépendante.

Les priorités suivantes sont qualitatives et reposent
sur les conséquences documentées.

### Mesures disponibles

| Observation | Valeur | Qualification |
|---|---:|---|
| Compilation CD-006 | 36,6 s | Durée d'exécution |
| Compilation après optimisation | 45 s | Durée d'exécution |
| Polices avant optimisation | 284 000 octets | Volume initial |
| Polices après optimisation | 110 900 octets | Volume final |
| Réduction des polices | 60,95 % | Gain mesuré |
| RPO WAL | 60 s | Objectif abandonné |
| Sauvegardes | 30 min | Intervalle nominal |

Les deux durées de compilation ne constituent pas
une comparaison expérimentale contrôlée.

La réduction des polices représente 173 100 octets.
Elle ne démontre pas une réduction proportionnelle
du temps de chargement. Le First Load JS demeure
à 111 ko dans les deux versions documentées.

### Difficultés prioritaires

L'expérimentation WAL présente un coût d'opportunité
explicitement reconnu dans l'ADR 010.

Les incidents PostgreSQL P1001 et de collision du
port 3000 concernent la disponibilité technique.
La durée exacte d'indisponibilité publique
n'est pas établie par les observations retenues.

Le faux négatif HTTP révèle un risque de décision
automatique de rollback fondée sur une sonde
insuffisamment représentative.

L'incompatibilité Prisma avec le type void bloque
l'initialisation du fondateur. Elle montre la
nécessité de vérifier les contrats entre SQL
et la couche d'accès aux données.

Les difficultés de confinement Node.js et
d'approvisionnement Prisma illustrent le coût
des dépendances implicites dans la qualification
d'un déploiement reproductible.

### Arbitrage architectural : WAL

La restauration PITR a démontré sa faisabilité
en laboratoire. Toutefois, la qualification
intégrée en production n'a pas été achevée.

La décision du 6 décembre privilégie la
maintenabilité et la maîtrise du périmètre.

L'objectif de RPO de 60 secondes est abandonné.
L'intervalle nominal de sauvegarde de 30 minutes
ne constitue pas une garantie de RPO.

Pour les futures expérimentations, un budget
temporel, des critères mesurables de réussite
et des conditions d'abandon doivent être définis
avant l'intégration.

La faisabilité technique ne suffit pas à justifier
une décision architecturale.

## Prévention, détection et récupération

Les stratégies suivantes constituent des
recommandations issues du retour d'expérience.
Leur présence ne signifie pas qu'elles sont
toutes implémentées ou qualifiées en production.


### INC-001 — Portabilite du moniteur

- **Prévention :** Tester les dependances systeme sur plusieurs environnements.
- **Détection :** Simuler les capteurs et fichiers systeme absents.
- **Récupération :** Utiliser une degradation controlee.


### INC-002 — Authentification Git

- **Prévention :** Verifier les capacites et identites avant les operations.
- **Détection :** Distinguer erreurs d'identite et erreurs d'authentification.
- **Récupération :** Corriger uniquement le mecanisme concerne.


### INC-003 — Compilation des polices

- **Prévention :** Maitriser les dependances externes de compilation.
- **Détection :** Executer une compilation de production dans la CI.
- **Récupération :** Utiliser des ressources locales autorisees.


### INC-004 — Espaces Git

- **Prévention :** Integrer des controles de formatage.
- **Détection :** Executer git diff --check avant le commit.
- **Récupération :** Corriger les differences sans modification semantique.


### INC-005 — Deserialisation Prisma

- **Prévention :** Verifier les contrats de retour des operations SQL.
- **Détection :** Tester les operations sur PostgreSQL reel.
- **Récupération :** Corriger la methode d'execution et verifier les invariants.


### INC-006 — Faux negatif HTTP

- **Prévention :** Definir un contrat explicite pour les sondes.
- **Détection :** Comparer les resultats de clients HTTP distincts.
- **Récupération :** Isoler le comportement divergent avant correction.


### INC-007 — Confinement Node.js

- **Prévention :** Inventorier les dependances du runtime.
- **Détection :** Tester dans le confinement cible des le debut.
- **Récupération :** Corriger les dependances et montages necessaires.


### INC-008 — Moteurs Prisma

- **Prévention :** Provisionner explicitement les ressources binaires.
- **Détection :** Tester la generation en environnement hors ligne.
- **Récupération :** Restaurer les ressources validees.


### INC-009 — Test contextuel

- **Prévention :** Tester les invariants plutot que les chemins implicites.
- **Détection :** Comparer les executions hote et environnement confine.
- **Récupération :** Reformuler le test sans affaiblir son invariant.


### INC-010 — Approvisionnement hors ligne

- **Prévention :** Separer acquisition et compilation.
- **Détection :** Verifier la disponibilite et les empreintes des ressources.
- **Récupération :** Reconstituer le cache depuis les sources autorisees.


### INC-011 — Provenance Prisma

- **Prévention :** Documenter les sources et les limites de confiance.
- **Détection :** Comparer les empreintes aux references disponibles.
- **Récupération :** Bloquer les ressources dont l'integrite diverge.


### COMP-001 — PostgreSQL P1001

- **Prévention :** Surveillance de la disponibilite PostgreSQL
- **Détection :** Sonde de disponibilite applicative et journaux
- **Récupération :** Diagnostic avant reprise du service


### COMP-002 — Collision du port 3000

- **Prévention :** Gestion explicite des processus et ports
- **Détection :** Controle du processus proprietaire du port
- **Récupération :** Retablissement du service concerne


### COMP-003 — Hydratation

- **Prévention :** Verifier la coherence serveur et client
- **Détection :** Controle navigateur en production simulee
- **Récupération :** Correction ciblee et regression


### COMP-004 — Lighthouse

- **Prévention :** Stabiliser les conditions experimentales
- **Détection :** Mesures repetees et comparaison par profil
- **Récupération :** Reevaluer les optimisations non concluantes


### COMP-005 — WAL

- **Prévention :** Fixer un budget et des criteres de sortie
- **Détection :** Evaluer les ecarts aux objectifs experimentaux
- **Récupération :** Arreter une integration disproportionnee


## Retour d'expérience sur l'outillage

Pendant la clôture documentaire du 6 décembre,
une commande GitHub CLI a échoué avec le message
`unknown flag: --json`.

Les deux contrôles CI avaient pourtant réussi.
L'interruption provenait d'une option non prise
en charge par la version locale de l'outil.

La reprise a utilisé `statusCheckRollup` via
`gh pr view`. La publication a ensuite été
confirmée sans relancer les tests précédents.

- Prévention : vérifier les capacités des outils.
- Détection : contrôler les codes de retour.
- Récupération : reprendre depuis le dernier état
  transactionnel confirmé.

Cet incident illustre une limite de portabilité
dans un script proposé par l'assistance IA.

## Conclusion

La maîtrise des défaillances exige de distinguer
les symptômes, les causes, les coûts et les
mécanismes de récupération.

Les mesures disponibles permettent de documenter
des résultats techniques, mais pas de quantifier
rétrospectivement tous les coûts humains.

La prévention doit être proportionnée aux risques,
et les expérimentations doivent pouvoir être
interrompues lorsque leur coût devient
disproportionné par rapport aux bénéfices attendus.
