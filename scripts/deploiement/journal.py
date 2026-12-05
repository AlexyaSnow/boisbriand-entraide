import json
import os
import tempfile

from pathlib import Path

ETATS = {
    "PREPARE",
    "BASCULE",
    "VALIDATION",
    "CONFIRME",
    "ROLLBACK_OK",
    "ROLLBACK_CRITIQUE",
}

def synchroniser_dossier(dossier):
    fd = os.open(dossier, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def ecrire(chemin, donnees):
    chemin = Path(chemin)

    if donnees.get("etat") not in ETATS:
        raise ValueError("Etat invalide")

    chemin.parent.mkdir(parents=True, exist_ok=True)

    fd, temporaire = tempfile.mkstemp(
        prefix=".transaction-",
        dir=chemin.parent
    )

    try:
        with os.fdopen(fd, "w") as fichier:
            json.dump(donnees, fichier, sort_keys=True)
            fichier.flush()
            os.fsync(fichier.fileno())

        os.replace(temporaire, chemin)
        synchroniser_dossier(chemin.parent)

    finally:
        if os.path.exists(temporaire):
            os.unlink(temporaire)

def lire(chemin):
    chemin = Path(chemin)

    if not chemin.exists():
        return None

    donnees = json.loads(chemin.read_text())

    if not isinstance(donnees, dict):
        raise ValueError("Journal invalide")

    if donnees.get("etat") not in ETATS:
        raise ValueError("Etat inconnu")

    for cle in ("ancienne", "candidate"):
        valeur = donnees.get(cle)

        if not isinstance(valeur, str):
            raise ValueError("Version invalide")

        if not Path(valeur).is_absolute():
            raise ValueError("Chemin non absolu")

    return donnees
