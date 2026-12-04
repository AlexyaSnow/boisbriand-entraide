# Sauvegardes distantes Google Drive

Validation du 3 decembre 2026.

## Architecture

- Rclone Crypt avec chiffrement des fichiers et des noms.
- Transfert apres reussite de la sauvegarde locale.
- Archives distantes non ecrasees avec --immutable.
- Recuperation et comparaison binaire apres transfert.
- Verification SHA-256.
- Marqueur local du dernier transfert verifie.
- Surveillance de l'anciennete et du resultat systemd.

## Validation

La restauration distante isolee a confirme :
- 1 annonce ;
- 3 utilisateurs ;
- 0 echange ;
- 12 migrations ;
- 6 fichiers.

Les endpoints de sante local et public sont restes disponibles.
Les 54 tests de regression ont reussi.

Le declenchement des sauvegardes USB et Drive apres
une sauvegarde locale a egalement ete valide.

## Limites

- Permissions OAuth effectives a confirmer.
- Capacite distante limitee.
- Surveillance externe encore necessaire.
- Restauration applicative integrale non testee.
- Retention distante non automatisee.
- Copie chiffree de la configuration conservee hors du Pi.
