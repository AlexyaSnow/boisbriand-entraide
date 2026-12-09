# Index des preuves — Jalon 3

## Guide de lecture

Cet index relie les dimensions du développement aux
artefacts permettant leur examen indépendant.

| Dimension | Ressource | Objet de verification |
|---|---|---|
| Architecture | [ADR](../adr/) | Decisions et compromis |
| Evolution Git | [Inventaire](inventaire-git.md) | Historique du developpement |
| Debogage | [Analyse Prisma](analyse-prisma.md) | Symptome, correction et validation |
| Gestion du code | [Incident Git](../incidents/2026-12-03-controle-git.md) | Detection et correction |
| Validation | [Matrice experimentale](validation-experimentale.md) | Resultats observes |
| Domaine | [Invariants](invariants-metier.md) | Conception et verification |
| Reflexion | [Blogue](../../blog/2026-12-04-developpement.md) | Bilan du developpement |
| Collaboration | [Sessions](../transcriptions/) | Comptes rendus disponibles |

Les comptes rendus retrospectifs ne remplacent pas
les transcriptions authentiques. Les commandes
historiques manquantes ne sont pas inventees.

## Lecture architecturale

| Décision | Problématique |
|---|---|
| [ADR 004](../adr/004-maintenance-autonome.md) | Fiabilité et récupération |
| [ADR 005](../adr/005-recherche-annonces.md) | Complexité et passage à l'échelle |
| [ADR 006](../adr/006-seo-pwa-confidentialite.md) | Visibilité et confidentialité |
| [ADR 007](../adr/007-administration-rbac.md) | Intégrité transactionnelle |

Les analyses complémentaires distinguent les observations,
les objectifs et les protocoles expérimentaux proposés.

[Reproduction contrôlée Git](reproduction-git.md).

## Audit complémentaire du 5 décembre

- [Comparaison Lighthouse après migration Bell](../performance/2026-12-05-audit-bell.md).
- [Complément analytique du blogue](../../blog/2026-12-04-developpement.md).

Les huit empreintes des journaux techniques et rapports Lighthouse ont été comparées aux sources locales sans divergence détectée.

## Consolidation documentaire complémentaire

- [Inventaire complémentaire](inventaire-complementaire.md)
- [Matrice documentaire](matrice-conformite.md)
- [Lecture architecturale](lecture-architecturale.md)
- [Qualification interne](qualification-academique.md)
- [Préparation de la remise](preparation-remise.md)

Réserve ouverte : transcriptions originales et remise ENA.


## Complement OMEGA-05

- [Qualification Prisma](preuves/omega/qualification-prisma.md)
- [Registre des PR](preuves/omega/registre-pr.md)
