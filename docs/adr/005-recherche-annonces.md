# ADR 005 — Recherche et pagination des annonces

Date : 2026-12-03

Statut : acceptee

## Contexte

La page d'accueil affichait les vingt annonces ouvertes
les plus recentes, sans recherche ni pagination.

## Criteres de decision

1. Respect des regles metier et confidentialite.
2. Simplicite de maintenance.
3. Compatibilite avec PostgreSQL et Prisma.
4. Accessibilite et partage des recherches.
5. Maitrise des ressources du Raspberry Pi.

## Alternatives

- Filtrage navigateur : simple, mais limite aux annonces
  deja chargees.
- Recherche PostgreSQL avec Prisma : reutilise
  l'infrastructure et permet une pagination serveur.
- Moteur externe : plus evolutif, mais ajoute des
  dependances et des couts operationnels.

## Decision

Recherche serveur PostgreSQL avec Prisma.

Les parametres sont transmis dans l'URL et normalises.
La recherche porte sur le titre et le detail.
Les filtres utilisent des valeurs autorisees.
Seules les annonces ouvertes sont selectionnees.

Pagination de vingt annonces, limite de mille pages,
recherche de cent caracteres maximum.

Le tri utilise la date puis l'identifiant pour garantir
un ordre deterministe.

La maquette a ete approuvee avant integration.

## Validation

- Quatorze tests unitaires du moteur reussis.
- Huit verifications PostgreSQL reussies.
- Transaction de test annulee sans annonce residuelle.

## Limites et revision

La recherche ignore la casse, mais pas necessairement
les accents. La pagination par decalage peut devenir
couteuse lorsque le catalogue augmente.

Reexaminer la decision si les mesures PostgreSQL
montrent une degradation significative ou si le
catalogue depasse les limites actuelles.

Les index specialises et la pagination par curseur
restent des evolutions possibles.

## Actualisation du 4 décembre 2026

La recherche est déployée en production.

L'introduction de la modération administrative ajoute
une condition de visibilité : les annonces masquées
sont exclues des résultats publics.

La pagination et le filtrage ont été validés sur PostgreSQL.
La recette navigateur exhaustive avec un catalogue volumineux
reste à compléter.

## Analyse architecturale complémentaire — 2026-12-05

### Problématique : passage à l'échelle

La recherche doit préserver les règles de visibilité
tout en limitant les données transférées au navigateur.

### Comparaison qualitative des alternatives

| Critère | Navigateur | PostgreSQL | Moteur externe |
|---|---|---|---|
| Catalogue complet | Chargement supplémentaire | Requête serveur | Index dédié |
| Confidentialité | Filtrage serveur préalable requis | Conditions intégrées aux requêtes | Synchronisation des règles requise |
| Pagination | Limitée aux données disponibles | Native | Selon le moteur |
| Maintenance | Simple à petite échelle | Infrastructure existante | Service supplémentaire |
| Pertinence avancée | Limitée | Extensible | Généralement spécialisée |

### Analyse algorithmique

Une recherche par parcours complet peut nécessiter
l'examen d'un nombre de lignes proportionnel à la taille
du catalogue.

La pagination par décalage peut également nécessiter
le traitement de lignes précédant la page demandée.

Le coût réel dépend toutefois des index, du plan
d'exécution, de la sélectivité et du volume des données.
Aucune complexité mesurée de la requête actuelle
n'est revendiquée.

Le tri secondaire par identifiant stabilise l'ordre
pour un état donné du catalogue. Il ne garantit pas
une pagination immuable lorsque les données changent.

### Protocole proposé pour la réévaluation

1. Générer des catalogues synthétiques de tailles croissantes.
2. Mesurer plusieurs recherches représentatives.
3. Examiner les plans avec EXPLAIN ANALYZE.
4. Comparer les latences médianes et au 95e percentile.
5. Évaluer les index spécialisés et la pagination par curseur.

Un seuil exploratoire de 200 ms au 95e percentile
pour la requête SQL est proposé comme signal de révision.
Ce seuil reste à valider selon les besoins réels.

### Preuves

- [Tests unitaires](../../tests/recherche.test.ts)
- [Intégration PostgreSQL](../../tests/integration/recherche-postgres.ts)
- [Modération et recherche](../../tests/moderation-recherche.test.ts)

### Apprentissage transférable

Une architecture simple peut être préférable tant que
les mesures ne justifient pas une complexité supplémentaire.
