# Maintenance du serveur

## Surveillance

Le timer entraide-monitor.timer execute une verification
periodique des services et ressources.

    systemctl list-timers entraide-monitor.timer
    journalctl -u entraide-monitor.service -n 30

## Sauvegardes

Le timer entraide-backup.timer est configure pour 03 h.

    sudo systemctl start entraide-backup.service
    journalctl -u entraide-backup.service -n 30

Les archives sont conservees dans :

    ~/backups/entraide/automatiques/

Chaque sauvegarde comprend la base PostgreSQL,
les fichiers televerses et leurs empreintes SHA-256.

## Retention

Simulation uniquement :

    python3 scripts/retention.py

Tests de la politique :

    python3 scripts/retention.py --self-test

## Configuration

Le fichier .env doit rester prive et exclu de Git.
POSTGRES_PASSWORD est obligatoire pour Docker Compose.

DATABASE_URL doit correspondre aux identifiants
effectivement configures dans PostgreSQL.

## Limites actuelles

Une copie externe des sauvegardes reste necessaire.
La surveillance locale ne remplace pas une surveillance
externe capable de detecter une panne complete du Pi.

## Renforcement de la surveillance — 2026-12-03

Une defaillance de l'endpoint de sante ne doit plus
interrompre les autres controles du moniteur.

Les incidents sont comptabilises avant le bilan final.

Le moniteur verifie egalement les empreintes SHA-256
de la sauvegarde automatique la plus recente.

La verification d'integrite ne remplace pas un test
de restauration.
