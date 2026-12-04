# Inventaire Git du Jalon 3

Etat de reference : 4 decembre 2026, commit b3210ca.

## Distribution des commits

```text
      3 2026-10-19
     34 2026-12-03
     18 2026-12-04
```

## Pull Requests fusionnees

```text
b3210ca Merge pull request #23 from AlexyaSnow/feat/administration-rbac
63e7dde Merge pull request #22 from AlexyaSnow/feat/seo-pwa
0bb133c Merge pull request #21 from AlexyaSnow/fix/hydratation-accueil
2b80615 Merge pull request #20 from AlexyaSnow/docs/bilan-maintenance
b16cb4c Merge pull request #19 from AlexyaSnow/fix/finalisation-maintenance
9ca37a7 Merge pull request #18 from AlexyaSnow/feat/recherche-annonces
d7af14c Merge pull request #17 from AlexyaSnow/feat/performance-medias
dc41101 Merge pull request #16 from AlexyaSnow/feat/maintenance-autonome
```

## Historique

```text
b3210ca | 2026-12-04 12:11:56 -0500 | Merge pull request #23 from AlexyaSnow/feat/administration-rbac
7c87ea7 | 2026-12-04 12:07:50 -0500 | feat(rbac): initialisation transactionnelle du fondateur
9e7c4e8 | 2026-12-04 10:36:50 -0500 | fix(securite): proteger les jetons et les conversations privees
65ca30e | 2026-12-04 10:19:54 -0500 | fix(rbac): verifier les permissions dans les transactions communautaires
cfc391f | 2026-12-04 10:05:47 -0500 | feat(admin): ajouter le tableau de bord et la gestion administrative
ea8acd0 | 2026-12-04 09:53:36 -0500 | test(rbac): valider les services sur PostgreSQL isole
8782efb | 2026-12-04 09:33:06 -0500 | fix(rbac): proteger les medias et verrouiller les permissions administratives
96e0724 | 2026-12-04 09:18:06 -0500 | fix(rbac): renforcer les sessions et les transitions concurrentes
4027447 | 2026-12-04 09:15:19 -0500 | feat(rbac): remplacer la suppression et consolider les controles administratifs
e4727eb | 2026-12-04 09:13:16 -0500 | feat(moderation): masquer et restaurer avec audit transactionnel
4ebdd58 | 2026-12-04 09:08:13 -0500 | feat(moderation): introduire la visibilite administrative des annonces
723acb7 | 2026-12-04 09:04:41 -0500 | feat(rbac): administrer les comptes avec audit transactionnel
294bcf9 | 2026-12-04 09:02:38 -0500 | feat(rbac): proteger les actions communautaires
d87faae | 2026-12-04 08:16:16 -0500 | feat(rbac): centraliser les autorisations serveur
36c7c37 | 2026-12-04 08:12:34 -0500 | feat(rbac): ajouter les roles persistants et le journal administratif
e321ce2 | 2026-12-04 08:05:46 -0500 | feat(rbac): definir la politique de permissions et ses tests
63e7dde | 2026-12-04 07:16:59 -0500 | Merge pull request #22 from AlexyaSnow/feat/seo-pwa
a6400d2 | 2026-12-04 07:14:13 -0500 | feat(seo): ajouter sitemap, manifest et directives indexation
0bb133c | 2026-12-03 22:37:55 -0500 | Merge pull request #21 from AlexyaSnow/fix/hydratation-accueil
3a83f1a | 2026-12-03 22:35:00 -0500 | perf(accueil): paralleliser les lectures et reduire le JavaScript client
3778f11 | 2026-12-03 22:35:00 -0500 | perf(fonts): reduire les axes des polices WOFF2
04a24c1 | 2026-12-03 21:54:19 -0500 | feat(ui): ajouter le favicon officiel Entraide Boisbriand
384a50a | 2026-12-03 20:23:44 -0500 | fix(ui): harmoniser le bouton de recherche
e69d831 | 2026-12-03 20:16:45 -0500 | fix(ui): stabiliser le rendu initial du compte a rebours
2b80615 | 2026-12-03 19:58:29 -0500 | Merge pull request #20 from AlexyaSnow/docs/bilan-maintenance
36026e5 | 2026-12-03 19:57:37 -0500 | docs(infra): consolider le bilan et le registre des anomalies
b16cb4c | 2026-12-03 19:54:55 -0500 | Merge pull request #19 from AlexyaSnow/fix/finalisation-maintenance
eee2e8f | 2026-12-03 19:49:49 -0500 | feat(monitoring): automatiser les notifications et retablissements
85d2f2c | 2026-12-03 19:49:49 -0500 | feat(backup): automatiser les sauvegardes distantes chiffrees
6ae74bd | 2026-12-03 17:47:25 -0500 | feat(backup): automatiser et surveiller les sauvegardes USB chiffrees
2949f53 | 2026-12-03 15:15:23 -0500 | fix(monitoring): poursuivre les controles et verifier les sauvegardes
9ca37a7 | 2026-12-03 14:44:30 -0500 | Merge pull request #18 from AlexyaSnow/feat/recherche-annonces
0eec86a | 2026-12-03 14:42:53 -0500 | fix(css): ameliorer la compatibilite des filtres
9c0028b | 2026-12-03 14:41:18 -0500 | feat(recherche): integrer les filtres et la pagination bilingue
c72ad96 | 2026-12-03 14:35:31 -0500 | test(recherche): valider les requetes sur PostgreSQL
106ed5f | 2026-12-03 14:33:13 -0500 | feat(recherche): ajouter un moteur de filtrage et pagination teste
fa7971c | 2026-12-03 14:33:01 -0500 | docs(performance): consigner les mesures apres deploiement
d7af14c | 2026-12-03 14:26:36 -0500 | Merge pull request #17 from AlexyaSnow/feat/performance-medias
3d95147 | 2026-12-03 14:24:00 -0500 | perf(fonts): compresser les polices au format WOFF2
2397226 | 2026-12-03 14:22:18 -0500 | feat(monitoring): verifier la sante applicative et documenter les mesures
aaa046c | 2026-12-03 14:22:17 -0500 | perf(media): ajouter la revalidation HTTP et corriger les types MIME
dc41101 | 2026-12-03 14:15:47 -0500 | Merge pull request #16 from AlexyaSnow/feat/maintenance-autonome
934995d | 2026-12-03 14:13:54 -0500 | ci: verifier la compilation Next.js
b907824 | 2026-12-03 14:11:13 -0500 | docs(infra): formaliser la maintenance et renforcer la CI
c8b85cf | 2026-12-03 14:11:02 -0500 | fix(build): integrer localement les polices
1e76f93 | 2026-12-03 12:02:16 -0500 | fix(security): externaliser les identifiants PostgreSQL
16183c9 | 2026-12-03 11:57:50 -0500 | feat(backup): definir et tester la politique de retention
4ebea02 | 2026-12-03 11:55:41 -0500 | feat(monitoring): automatiser la surveillance du Raspberry Pi
7601566 | 2026-12-03 11:52:39 -0500 | feat(infra): automatiser les sauvegardes PostgreSQL et fichiers
ab2a137 | 2026-12-03 11:47:04 -0500 | feat(monitoring): ajouter un endpoint de sante PostgreSQL et ses tests
11c0ea5 | 2026-12-03 11:42:42 -0500 | fix(infra): redemarrer automatiquement et isoler PostgreSQL
c65aa33 | 2026-12-03 08:01:05 -0500 | docs(jalon2): approfondir les decisions architecturales et documenter leur validation
d384ebf | 2026-10-19 14:38:26 -0400 | migration : auteurId obligatoire
f8a8c73 | 2026-10-19 12:32:30 -0400 | blogue : préciser ce que la base garantit vraiment
9ba915f | 2026-10-19 12:32:24 -0400 | schema : auteurId obligatoire sur Annonce (invariant ADR 003)
```
