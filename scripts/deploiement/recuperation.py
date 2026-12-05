from pathlib import Path

from scripts.deploiement.journal import (
    lire, ecrire, synchroniser_dossier
)
from scripts.deploiement.livraison import (
    basculer, verifier_version, sql_identique
)

TERMINAUX = {"CONFIRME", "ROLLBACK_OK"}

def versions_autorisees(donnees, releases):
    releases = Path(releases).resolve(strict=True)

    versions = []

    for cle in ("ancienne", "candidate"):
        version = Path(donnees[cle]).resolve(strict=True)

        if version.parent != releases:
            raise ValueError("Version hors perimetre")

        verifier_version(version)
        versions.append(version)

    return tuple(versions)

def recuperer(journal, lien, releases,
              redemarrer, verifier):

    donnees = lire(journal)

    if donnees is None:
        return "AUCUNE_TRANSACTION"

    ancienne, candidate = versions_autorisees(
        donnees, releases
    )

    lien = Path(lien)

    if not lien.is_symlink():
        raise ValueError("Pointeur actif invalide")

    active = lien.resolve(strict=True)

    if donnees["etat"] in TERMINAUX:
        attendue = (
            candidate if donnees["etat"] == "CONFIRME"
            else ancienne
        )

        if active != attendue:
            raise ValueError("Etat terminal incoherent")

        return "TRANSACTION_TERMINEE"

    if active not in (ancienne, candidate):
        raise ValueError("Version active inattendue")

    if not sql_identique(ancienne, candidate):
        raise ValueError("Contrats SQL incompatibles")

    try:
        if active != ancienne:
            basculer(lien, ancienne)
            synchroniser_dossier(lien.parent)

        redemarrer()

        if verifier() is not True:
            raise RuntimeError("Sante non confirmee")

        donnees["etat"] = "ROLLBACK_OK"
        ecrire(journal, donnees)
        return "ROLLBACK_OK"

    except Exception:
        donnees["etat"] = "ROLLBACK_CRITIQUE"
        ecrire(journal, donnees)
        return "ROLLBACK_CRITIQUE"
