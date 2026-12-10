# Supervision administrative minimaliste

Statut : propose, en attente de qualification finale.

## Decision

Reutiliser le moniteur et le timer existants.

Le producteur conserve uniquement des evenements
normalises dans un fichier JSON prive et borne.

Next.js utilise les primitives natives de lecture et
d'ecriture de fichiers, sans lancer de sous-processus.

Les preferences SMTP sont desactivees par defaut.

## Securite

- Autorisation configuration et role SUPER_ADMIN.
- Aucun journal brut expose.
- Aucune dependance npm supplementaire.
- Aucune nouvelle base ou migration SQL.
- Aucun nouveau service systemd.
- Ecritures atomiques et fichiers prives.
- Limite de 200 evenements agreges et 90 jours.
- Courriels critiques assainis et dedupliques.

## Limites

Le dernier changement de preference est conserve.
Il ne constitue pas un historique d'audit complet.

Le journal est un historique operationnel borne,
non une preuve inviolable ou un SIEM.

La panne du site peut rendre le journal inaccessible.
Les courriels desactives ne fournissent pas d'alerte
externe independante.

Le stockage local doit etre qualifie en production.
Les services partagent actuellement un compte Unix :
aucune isolation forte entre eux n'est revendiquee.

La livraison doit verifier les permissions, le cache
hors ligne, la compatibilite des chemins et le rollback.
