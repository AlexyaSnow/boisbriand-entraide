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

## Analyse architecturale complémentaire — 2026-12-05

### Problématique : visibilité et confidentialité

La découvrabilité publique et le contrôle des accès
répondent à des objectifs différents.

### Comparaison qualitative des alternatives

| Critère | Next.js natif | Bibliothèque PWA | Cloudflare seul |
|---|---|---|---|
| Intégration au code | Directe | Dépend de la bibliothèque | Configuration externe |
| Maintenance | Conventions du framework | Dépendance supplémentaire | Configuration du fournisseur |
| Fonctionnement hors ligne | Non implémenté ici | Possible | Non garanti |
| Confidentialité | Autorisation applicative requise | Autorisation applicative requise | Autorisation applicative requise |

### Séparation des responsabilités

- Le sitemap facilite la découverte des pages publiques.
- Les directives robots expriment une politique d'indexation.
- Le manifest décrit les propriétés de l'application.
- Les contrôles serveur déterminent les accès autorisés.

Aucune de ces métadonnées ne constitue une autorisation
d'accès ni une garantie de confidentialité.

### Interprétation des mesures

Le dernier audit avant le déploiement RBAC indique
96/100 sur ordinateur et 75/100 sur mobile.

La cible mobile de 90/100 n'est donc pas atteinte.

Ces résultats caractérisent les conditions de mesure
utilisées. Ils ne permettent pas d'attribuer la différence
au réseau, au processeur ou au JavaScript isolément.

### Conditions de réévaluation

- Performance mobile durablement inférieure à 90/100.
- LCP supérieur à 2,5 secondes dans le protocole retenu.
- TBT supérieur à 200 ms dans les audits de laboratoire.
- Apparition d'un besoin fonctionnel hors ligne.
- Défaut d'autorisation sur une route personnelle.

Les mesures devront être répétées dans des conditions
comparables avant toute attribution causale.

### Apprentissage transférable

Une métrique synthétique oriente le diagnostic.
Elle ne remplace ni l'analyse des causes ni les tests
de sécurité fonctionnels.
