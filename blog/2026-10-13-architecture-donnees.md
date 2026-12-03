---
title: Architecture et données
date: 2026-10-13
---

**Décision architecturale**

J’ai choisi Next.js avec TypeScript, PostgreSQL et une authentification Google. Le contexte : une application transactionnelle qui doit survivre au cours, avec des utilisateurs réels et des données personnelles. J’ai écarté un backend séparé (plus de pièces à maintenir pour une personne seule) et une base document (les relations item–échange–jeton sont strictes). Une auth locale avec mot de passe aurait ajouté de la gestion de comptes sans gain pour ce cas. La liste fermée de lieux est une règle métier appliquée dans le code : le jeton stocke seulement un identifiant, et le code refuse tout ce qui n’est pas dans `POINTS_AUTORISES`.

**Obstacle**

Le premier déploiement payant (Fly) dépassait ce que je voulais dépenser pour un projet qui doit durer. J’ai basculé sur un Raspberry Pi chez moi, avec un tunnel Cloudflare. L’application est en ligne, le domaine pointe dessus, et je n’ai pas de facture mensuelle. Le déploiement reste manuel pour l’instant ; le CI/CD automatique viendra au Jalon 4.

**Schéma**

Le schéma impose qu’une annonce a un auteur (auteurId obligatoire), qu’un item n’a qu’un échange, et qu’un échange n’a qu’un jeton. Pas de fil public, pas de relation « ami ». Les lieux ne sont pas une table SQL : ils sont une liste fermée dans le code. La base stocke l’identifiant choisi (`pointId`), mais c’est le code qui vérifie qu’il appartient à la liste. Ça évite de stocker une adresse libre, sans faire croire que le moteur de base de données l’interdit à lui seul.

## Révision du 3 décembre 2026

### Obstacle technique : compilation des actions serveur

Les commits `6d5b1af` et `eb32016` documentent un problème de compatibilité entre les actions serveur et les formulaires lors de la compilation Next.js.

Le problème se situait notamment dans les composants `BoutonsCloture.tsx` et `FormulaireFavoris.tsx`. Les formulaires appelaient directement des fonctions retournant un résultat métier, alors que leur attribut `action` attendait une fonction compatible avec le contrat de React.

La correction consiste à introduire des fonctions asynchrones intermédiaires qui attendent le résultat de l'action serveur sans retourner directement celui-ci. Dans le formulaire des favoris, cette séparation permet également de traiter explicitement les erreurs.

Cette modification illustre l'importance de distinguer le contrat technique d'un composant d'interface du contrat métier d'une action serveur.

### Obstacle technique : coexistence de deux instances

La documentation d'hébergement du Raspberry Pi décrit également un conflit entre le service systemd et le lancement manuel de Next.js sur le port 3000, associé à une erreur HTTP 502 du tunnel Cloudflare.

La solution documentée consiste à confier l'exécution du serveur à systemd et à séparer le répertoire de compilation du répertoire utilisé en production.

Le commit `feaab8a` introduit notamment la variable `NEXT_DIST_DIR`, permettant de préparer un nouveau build sans écraser immédiatement celui utilisé par le serveur.

Cette décision réduit le risque d'interruption pendant une mise à jour et facilite le retour à une version antérieure.

### Utilisation de l'intelligence artificielle

Lors de la reprise du projet le 3 décembre, j'ai utilisé ChatGPT pour analyser la rétroaction du professeur, examiner les différences entre le dépôt local et le dépôt distant, puis vérifier la cohérence entre le schéma Prisma, la migration SQL et la documentation.

Cette démarche a également permis de relever un risque lié à la migration de la table `Session`. Plutôt que d'exécuter automatiquement la migration proposée, nous avons reporté son application jusqu'à la vérification de l'état réel de la base de données.

L'assistance par IA sert ici à soutenir le diagnostic et la révision technique. Les résultats des commandes Git et les fichiers du projet constituent les preuves utilisées pour vérifier ses propositions.

### Incident PostgreSQL et validation en production

Le 3 décembre 2026, la commande `prisma migrate status`
a retourné une erreur P1001. Le diagnostic Docker a révélé
que le conteneur PostgreSQL était arrêté, alors que le site
public retournait toujours HTTP 200.

Le redémarrage du conteneur a rétabli la connexion.
La cause initiale de son arrêt demeure inconnue.

Une migration restait à appliquer. Avant son exécution,
j'ai vérifié l'absence d'annonces sans auteur, la présence
d'un index unique indépendant sur sessionToken et créé
une sauvegarde PostgreSQL dont la lisibilité a été vérifiée.

Résultats après migration :

- 12 migrations appliquées sur 12.
- Contrainte auteurId NOT NULL confirmée.
- Index unique de sessionToken conservé.
- Nombre d'annonces inchangé.
- 29 tests automatisés réussis sur 29.
- Page publique accessible avec HTTP 200.

Cette intervention démontre qu'une réponse HTTP 200
ne suffit pas à établir la santé de toutes les composantes
d'une application.

[Transcription IA du 3 décembre](../docs/transcriptions/2026-12-03-revision-jalon2.md)
