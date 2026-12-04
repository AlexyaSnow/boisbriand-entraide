# Registre des anomalies techniques

Derniere consolidation : 3 decembre 2026.

| ID | Anomalie | Etat |
|---|---|---|
| SEC-001 | AppArmor initialement inactif | Corrige |
| SEC-002 | Protection AppArmor de SMTP | Validee |
| SEC-003 | Regle UFW superflue port 3000 | Corrige |
| SEC-004 | Regle UFW superflue port 8000 | Corrige |
| SEC-005 | Regle SSH temporaire partage cellulaire | Attente Bell |
| SEC-006 | 336 mises a jour disponibles | A traiter |
| SEC-007 | Sauvegardes USB chiffrees | Operationnelles, rotation du secret restante |
| SEC-008 | Sauvegardes distantes | Operationnelles, portee OAuth effective a confirmer |
| SEC-009 | Notifications SMTP | Installees, reception a confirmer |
| SEC-010 | Service RPCBind inutile | Corrige |
| SEC-011 | Service Nginx inutile | Corrige |
| SEC-012 | Exposition Avahi | A reevaluer |
| SEC-013 | Capacite Google Drive limitee | A surveiller |
| SEC-014 | Secret USB expose | Rotation requise |
| SEC-015 | Absence de surveillance externe | A traiter |
| SEC-016 | Secret SMTP non chiffre au repos | A evaluer |
| INF-001 | Lecteur USB initial inutilisable | Contourne |
| INF-002 | Retention non appliquee | Simulation validee |
| INF-003 | Restauration applicative integrale | A tester |
| INF-004 | Depreciation API CJS Vite | A traiter |
| INF-005 | Execution nocturne planifiee | A observer |
| INF-006 | Rappel quotidien des alertes | A tester |

## Priorites restantes

### Priorite haute

- Installer les mises a jour systeme dans une fenetre
  de maintenance controlee.
- Renouveler le secret USB expose.
- Verifier les permissions OAuth effectives.
- Mettre en place une surveillance externe.
- Tester la restauration integrale de l'application.

### Priorite moyenne

- Appliquer la politique de retention apres autorisation.
- Verifier les notifications de bout en bout.
- Observer une execution nocturne automatique.
- Retirer la regle SSH temporaire apres installation Bell.
- Evaluer le stockage des identifiants SMTP.
- Surveiller la capacite Google Drive.

### Priorite basse

- Traiter la depreciation Vite.
- Reevaluer Avahi sur le reseau permanent.
- Remplacer ou retirer le lecteur USB defectueux.

## Regles de cloture

Une anomalie ne peut etre declaree corrigee sans
preuve technique ou validation observable.

L'absence d'alerte du moniteur ne constitue pas
une certification de securite.
