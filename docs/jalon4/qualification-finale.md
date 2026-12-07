# Qualification complémentaire du jalon 4

Date : 6 décembre 2026.

Révision expérimentale :
`892cbf792bc1819b60ba08b66766664278e395ea`.

## Synthèse

Les validations complémentaires renforcent la
traçabilité du projet sans assimiler réussite
technique, authenticité historique et validation
scientifique.

## OPT-02 — Validation fonctionnelle

| Contrôle | Résultat |
|---|---|
| Vitest | 289/289 |
| Fichiers Vitest | 19/19 |
| TypeScript | Réussi |
| Migrations PostgreSQL | 14, schéma à jour |
| Intégration RBAC adaptée | Réussie |
| Intégration recherche adaptée | 8/8 contrôles |
| Intégrité des journaux | 10/10 |
| Disponibilité locale après recette | HTTP 200 |

Les intégrations utilisent PostgreSQL 16 temporaire,
des données synthétiques et un worktree indépendant.

La recette RBAC est adaptée et la recherche est
encapsulée dans Vitest. Ces résultats ne constituent
pas une validation exhaustive du navigateur,
de Google OAuth ou du cycle communautaire complet.

L'atomicité entre fichiers médias et persistance
relationnelle reste à qualifier.

## OPT-03 — Intégration et livraison continues

Sur les 30 exécutions CI récentes collectées :

- 28 réussites ;
- 2 échecs associés à la même révision ;
- réussite de la révision corrective suivante.

La proportion descriptive de réussite est de 93,33 %.
Les exécutions ne sont pas statistiquement indépendantes.

La CI couvre les tests Vitest, les tests Python de
déploiement et de maintenance, la compilation Next.js
et la vérification TypeScript.

La révision expérimentale possède une CI réussie,
identifiant 47746648779.

La réussite CI ne prouve pas à elle seule que cette
révision exacte est servie par la production.

## OPT-04 — Cohérence architecturale

Les ADR historiques sont conservés avec des addenda
distinguant les décisions initiales, les réalisations
et les limites expérimentales.

Les objectifs de disponibilité, RPO et RTO ne sont
pas assimilés à des garanties mesurées.

## OPT-05 — Coûts et incidents

Les coûts doivent distinguer :

- temps de diagnostic et de correction ;
- indisponibilité effective ;
- consommation de ressources ;
- prévention et maintenance ;
- coût d'opportunité.

Modèle proposé :

    C_total = T_humain × taux_horaire
            + C_indisponibilite
            + C_ressources
            + C_prevention

Ce modèle n'est pas une estimation financière réelle.

L'abandon du WAL continu constitue un arbitrage
documenté entre complexité, coût temporel et
résilience. Son coût économique exact demeure inconnu.

Les deux échecs CI observés illustrent une détection
de défaut, mais ne mesurent pas une économie causale.

## OPT-06 — Apprentissages transférables

| Cas technique | Compétence mobilisée |
|---|---|
| Prisma et PostgreSQL | Diagnostic transactionnel |
| RBAC | Autorisations et invariants |
| Déploiement continu | Isolation et récupération |
| Sauvegardes | Intégrité et résilience |
| Recherche | Validation expérimentale |
| Git et CI | Reproductibilité et traçabilité |
| Collaboration IA | Qualification des preuves |

Cette matrice synthétise les compétences mobilisées
dans les travaux documentés. Elle ne remplace pas
une démonstration individuelle de leur maîtrise.

## Limites transversales

- Conversations historiques originales incomplètes.
- Intégrité cryptographique distincte de l'authenticité.
- Absence de recette navigateur exhaustive.
- Absence de mesure longitudinale de disponibilité.
- Coûts économiques non quantifiés.
- HAARE formalisée et appliquée, mais non validée
  scientifiquement par une étude indépendante.

## Références

- [Traces IA](qualification-traces-ia.md)
- [Invariants métier](../jalon3/invariants-metier.md)
- [Validation expérimentale](../jalon3/validation-experimentale.md)
- [ADR RBAC](../adr/007-administration-rbac.md)
- [ADR déploiement](../adr/008-deploiement-controle.md)
- [ADR abandon WAL](../adr/010-abandon-wal.md)
- [Surveillance des sauvegardes](../surveillance-sauvegardes.md)
- [Bilan des incidents](../../blog/2026-12-06-bilan-incidents.md)

## Intégrité du corpus source

SHA-256 :

`a467d71862c7d079b6068c520e97b435b5f0bc22ed7d0edd2ad540aa5892f43f`
