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

Les coûts, mécanismes de prévention et contrôles de détection seront approfondis séparément.
