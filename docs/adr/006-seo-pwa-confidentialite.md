# ADR 006 — Visibilité, PWA et confidentialité

- Date : 2026-12-04
- Statut : accepté pour la version candidate

## Contexte

L'application doit être découvrable et faciliter
son utilisation sur les appareils mobiles, sans
favoriser l'indexation des espaces personnels.

## Critères de décision

1. Confidentialité des utilisateurs.
2. Simplicité et maintenabilité.
3. Compatibilité avec Next.js.
4. Performance et accessibilité.
5. Réduction des dépendances externes.

## Solutions envisagées

- Métadonnées natives de Next.js.
- Bibliothèque PWA spécialisée.
- Configuration exclusivement au niveau Cloudflare.

## Décision

Utiliser les conventions natives de Next.js pour
robots.txt, sitemap.xml, le manifest et les
métadonnées Open Graph.

Limiter le sitemap à quatre pages publiques.

Appliquer noindex et nofollow aux sept familles
de routes exclues de l'indexation souhaitée.

Réutiliser l'identité visuelle existante pour
les icônes PNG de 192 et 512 pixels.

Ne pas introduire de service worker à cette étape.

## Conséquences

Aucune nouvelle dépendance applicative.

Le manifest prépare l'installation de l'application,
mais ne garantit pas son installabilité sur tous
les navigateurs.

Aucun fonctionnement hors ligne n'est revendiqué.

Les directives robots ne remplacent jamais les
contrôles d'accès et ne garantissent pas la
désindexation effective.

## Validation

Le 4 décembre 2026 :

- Tests Vitest réussis.
- Compilation Next.js réussie.
- Vérification TypeScript réussie.
- Robots et sitemap validés sur une instance locale.
- Manifest et dimensions des icônes validés.
- Métadonnées Open Graph détectées.
- Directives d'indexation vérifiées sur neuf routes.
- Instance candidate arrêtée après les tests.
- Santé de la production confirmée.

## Conditions de révision

- Modification des exigences de confidentialité.
- Besoin réel de fonctionnement hors ligne.
- Incompatibilité avec les navigateurs ciblés.
- Modification des directives par Cloudflare.

La validation publique et les tests
d'installabilité restent à effectuer.

## Actualisation du 4 décembre 2026

Statut actuel : accepté et déployé.

Les ressources publiques robots.txt, sitemap.xml et
manifest.webmanifest ont été vérifiées en production.

Le manifest a été contrôlé dans Chromium.
L'installation effective sur tous les appareils
n'est pas revendiquée.

Dernières mesures Lighthouse avant le déploiement RBAC :

- Accessibilité : 100/100.
- SEO : 100/100.
- Performance ordinateur : 96/100.
- Performance mobile : 75/100.

La reprise des optimisations mobiles est reportée
jusqu'à l'installation du modem Bell.
La cible mobile reste de 90/100.
