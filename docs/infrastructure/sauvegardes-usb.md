# Sauvegardes USB chiffrees

Date de validation : 2026-12-03

## Architecture

- Support USB ext4 de 16 Go.
- Montage permanent avec identification UUID.
- Chiffrement Rclone Crypt des fichiers et des noms.
- Sauvegarde locale quotidienne a 03h00.
- Declenchement USB par systemd OnSuccess.
- Surveillance toutes les cinq minutes.
- Verification SHA-256 apres dechiffrement.

## Validations operationnelles

- Transfert chiffre et comparaison binaire : reussis.
- Restauration PostgreSQL isolee depuis USB : reussie.
- Declenchement automatique systemd : reussi.
- Cycle observe de sauvegarde et transfert : environ 2 secondes.
- Absence logique du support : detectee.
- Refus du transfert sans USB : code 2.
- Protection du stockage systeme : validee.
- Recuperation apres remontage : reussie.
- Detection critique par le moniteur : validee.
- Tests de regression : 54/54.

## Limites et risques residuels

- Le chiffrement concerne les archives, pas le volume entier.
- La configuration Rclone doit rester privee.
- La conservation independante des secrets reste a confirmer.
- Le second secret a ete expose et sa rotation reste recommandee.
- La premiere execution nocturne reste a observer.
- La retention automatique reste a implementer.
- Une copie externe chiffree reste necessaire.
- Le test de restauration ne couvre pas encore toute l'application.

## Seuils de surveillance

- Occupation : avertissement 80 %, critique 90 %.
- Anciennete : avertissement 26 h, critique 48 h.
- Support absent ou incorrect : critique.
- Service de sauvegarde en echec : critique.
