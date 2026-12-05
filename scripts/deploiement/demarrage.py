from pathlib import Path

from scripts.deploiement.journal import (
    lire, synchroniser_dossier
)
from scripts.deploiement.livraison import (
    basculer, sql_identique
)
from scripts.deploiement.recuperation import (
    versions_autorisees
)


def restaurer_pointeur(racine):
    racine = Path(racine).resolve(strict=True)

    lien = racine / "active"
    journal = racine / "transaction.json"
    releases = racine / "releases"

    if not lien.is_symlink():
        raise ValueError("Pointeur actif invalide")

    active = lien.resolve(strict=True)

    if active.parent != releases.resolve(strict=True):
        raise ValueError("Version hors perimetre")

    data = lire(journal)

    if data is None:
        return "AUCUNE_TRANSACTION"

    ancienne, candidate = versions_autorisees(
        data, releases
    )

    if data["etat"] == "CONFIRME":
        if active != candidate:
            raise ValueError("Confirmation incoherente")

        return "CONFIRME"

    if data["etat"] == "ROLLBACK_OK":
        if active != ancienne:
            raise ValueError("Rollback incoherent")

        return "ROLLBACK_OK"

    if active not in (ancienne, candidate):
        raise ValueError("Version inattendue")

    if not sql_identique(ancienne, candidate):
        raise ValueError("Contrat SQL incompatible")

    if active != ancienne:
        basculer(lien, ancienne)
        synchroniser_dossier(lien.parent)

    # Ne pas confirmer le rollback avant validation
    # effective du processus applicatif.
    return "POINTEUR_RESTAURE"


def main():
    from scripts.deploiement.manifestes import (
        verifier_version_persistante
    )

    racine = Path.home() / "entraide-livraisons"

    resultat = restaurer_pointeur(racine)

    active = (racine / "active").resolve(strict=True)

    if not verifier_version_persistante(racine, active):
        raise ValueError("Reference de demarrage invalide")

    print(resultat, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
