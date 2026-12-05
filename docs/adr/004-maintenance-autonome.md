# ADR 004 — Maintenance autonome et resilience

Date : 2026-12-03
Statut : accepte pour implementation

## Contexte

Le projet est heberge sur un Raspberry Pi.
Une interruption de PostgreSQL a deja ete constatee.
La compilation dependait aussi de ressources externes.

## Criteres prioritaires

1. Protection et recuperation des donnees.
2. Disponibilite du service.
3. Simplicite operationnelle.
4. Reproductibilite des compilations.
5. Maitrise des couts.

## Alternatives

- Maintenance exclusivement manuelle.
- Infrastructure infonuagique entierement geree.
- Automatisation locale avec Docker et Systemd.

## Decision

Conserver le Raspberry Pi et automatiser les operations
avec les outils existants.

- Redemarrage automatique de PostgreSQL.
- Exposition PostgreSQL limitee a localhost.
- Identifiants externalises.
- Sauvegardes quotidiennes PostgreSQL et fichiers.
- Surveillance periodique des services et ressources.
- Endpoint HTTP de sante PostgreSQL.
- Polices locales versionnees.

## Validation

Une restauration isolee de la base et des fichiers
a ete realisee avec succes.

Les 32 tests applicatifs et la compilation Next.js
ont reussi le 3 decembre 2026.

## Limites

La retention est actuellement en simulation.
Les sauvegardes restent sur le Raspberry Pi.
Les notifications externes ne sont pas configurees.
La restauration complete de l'application reste a tester.
L'endpoint doit encore etre deploye en production.

## Conditions de revision

Reexaminer cette decision si la disponibilite,
la capacite de stockage ou les besoins de restauration
depassent les possibilites du Raspberry Pi.

## Actualisation du 4 décembre 2026

Les limites initiales sont conservées comme trace historique.

Depuis cette décision :

- Les sauvegardes USB et Google Drive chiffrées sont automatisées.
- Des restaurations isolées des données ont réussi.
- Les notifications SMTP sont configurées.
- L'endpoint de santé est déployé en production.
- La sauvegarde nocturne a été vérifiée.
- La rétention reste en simulation.

La restauration intégrale de l'application et la surveillance
externe indépendante restent à valider.

## Analyse architecturale complémentaire — 2026-12-05

### Problématique : fiabilité et récupération

La disponibilité immédiate et la capacité de récupération
constituent deux propriétés distinctes. Un service peut
répondre correctement sans disposer de sauvegardes fiables.

### Comparaison qualitative des alternatives

| Critère | Maintenance manuelle | Cloud géré | Automatisation locale |
|---|---|---|---|
| Régularité des opérations | Dépend de l'opérateur | Selon le service | Planification automatisée |
| Contrôle des données | Local | Selon le fournisseur | Local avec copies externes |
| Charge opérationnelle | Élevée | Partiellement déléguée | Automatisation à maintenir |
| Coûts | Temps humain | Abonnement potentiel | Matériel et exploitation |
| Dépendance externe | Faible | Forte | Partielle |

Cette comparaison est qualitative. Aucun coût total
comparatif n'a été mesuré.

### Objectifs de résilience

| Indicateur | Objectif | État démontré |
|---|---|---|
| Disponibilité | 99,9 % | Non mesurée à long terme |
| RPO | 1 heure | Non atteint par la seule sauvegarde quotidienne |
| RTO | 30 minutes | Non démontré pour une restauration intégrale |

Une sauvegarde quotidienne implique une fenêtre nominale
pouvant atteindre 24 heures entre deux sauvegardes réussies.
Un échec de sauvegarde peut augmenter cette fenêtre.

### Conditions de réévaluation

- RPO observé supérieur à l'objectif.
- Restauration intégrale dépassant le RTO.
- Disponibilité mesurée inférieure à 99,9 %.
- Saturation durable des ressources matérielles.

Ces conditions sont des critères proposés pour le suivi,
et non des résultats expérimentaux acquis.

### Preuves et ressources

- [Sauvegardes USB](../infrastructure/sauvegardes-usb.md)
- [Sauvegardes Drive](../infrastructure/sauvegardes-drive.md)
- [Bilan de maintenance](../infrastructure/bilan-2026-12-03.md)

### Apprentissage transférable

La réussite d'une sauvegarde ne démontre pas la capacité
de restauration. Une stratégie de résilience doit être
évaluée par des exercices de récupération indépendants.
