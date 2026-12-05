# Audit comparatif apres migration Bell

Date : 5 decembre 2026.

## Question experimentale

Le changement de reseau suffit-il a atteindre les objectifs Lighthouse sur mobile ?

## Protocole

Lighthouse 13.7.0, meme Raspberry Pi, parametres de simulation compares automatiquement.
Un audit par profil et par environnement.

## Resultats observes

| Profil | Indicateur | Avant | Apres |
|---|---|---:|---:|
| mobile | performance | 75 | 73 |
| mobile | accessibility | 100 | 100 |
| mobile | best-practices | 100 | 100 |
| mobile | seo | 100 | 100 |
| mobile | largest-contentful-paint (ms) | 967.803 | 1428.853 |
| mobile | total-blocking-time (ms) | 1405.500 | 1727.500 |
| mobile | cumulative-layout-shift | 0.000 | 0.000 |
| desktop | performance | 96 | 98 |
| desktop | accessibility | 100 | 100 |
| desktop | best-practices | 100 | 100 |
| desktop | seo | 100 | 100 |
| desktop | largest-contentful-paint (ms) | 415.683 | 409.649 |
| desktop | total-blocking-time (ms) | 159.000 | 120.500 |
| desktop | cumulative-layout-shift | 0.000 | 0.000 |

## Interpretation critique

Les objectifs mobiles ne sont pas atteints.
Le profil bureau atteint les objectifs de performance et de TBT.
Le changement de reseau ne suffit donc pas, dans les conditions observees, a atteindre les objectifs mobiles.

Les mises a jour systeme et la variabilite des mesures empechent une attribution causale.
Les couts JavaScript et de mise en page constituent des pistes, non des causes demontrees.

## Prochaines investigations

- Repeter les audits et comparer les medianes.
- Examiner les bundles et les couts d'hydratation.
- Isoler les scripts tiers.
- Mesurer les recalculs de mise en page.
- Verifier les non-regressions apres optimisation.

## Integrite des sources originales

Rapports conserves localement sur le Raspberry Pi.
Les empreintes identifient les rapports sources ; elles ne remplacent pas leur contenu integral.

- `lighthouse-20261204-073203/mobile.json` : `0c218721f21fb244307178cb2094207c7866a38a97b13344299343500f563466`
- `lighthouse-20261204-073203/desktop.json` : `7727113e37d25e7fbff8761ca080ea7308db87c3e13b7a26f6681fe1c9ad8335`
- `lighthouse-20261205-100407/mobile.json` : `7114fb35e9ea1ee2542f5dce9c0b930bf0abcf1e6f40859fccdc1691ce844c1f`
- `lighthouse-20261205-100407/desktop.json` : `ba3da696cd43b627dea3a5a1563ebdaa9e0ad641ba223e2d4d132ec047989251`
