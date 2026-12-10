# Notifications operationnelles

Validation du 3 decembre 2026.

- SMTP Gmail avec TLS et mot de passe application.
- Configuration privee hors Git, permissions 600.
- Profil AppArmor msmtp en mode enforce.
- Surveillance toutes les cinq minutes.
- Notifications de changement de gravite.
- Deduplication des alertes identiques.
- Notification de retablissement.
- Rappel quotidien des alertes persistantes.

Sept scenarios isoles ont valide les transitions
et la deduplication de base.

Le serveur SMTP a accepte le courriel de validation.

## Limites

- Confirmation de reception par le destinataire requise.
- Rappel quotidien non teste.
- Secret SMTP non chiffre au repos.
- Une panne totale du Pi ou du reseau empeche
  les notifications locales.

## Supervision interne

Voir ADR-011.

La politique proposee remplace les resumes SMTP
par un journal interne reserve au SUPER_ADMIN.
Les courriels critiques deviennent facultatifs.

Le deploiement des scripts locaux doit etre
qualifie separement de la livraison applicative.
