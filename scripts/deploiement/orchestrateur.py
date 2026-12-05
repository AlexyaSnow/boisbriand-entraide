from pathlib import Path

from scripts.deploiement.controleur import sous_verrou
from scripts.deploiement.journal import (
    ecrire, synchroniser_dossier
)
from scripts.deploiement.livraison import (
    basculer, verifier_version, sql_identique
)
from scripts.deploiement.recuperation import recuperer

def orchestrer(verrou, journal, lien, releases,
               candidate, sauvegarder,
               redemarrer, verifier):

    def transaction():
        lien_actif = Path(lien)
        racine = Path(releases).resolve(strict=True)

        reprise = recuperer(
            journal, lien_actif, racine,
            redemarrer, verifier
        )

        if reprise == "ROLLBACK_CRITIQUE":
            return reprise

        if not lien_actif.is_symlink():
            raise ValueError("Pointeur actif invalide")

        ancienne = lien_actif.resolve(strict=True)
        cible = Path(candidate).resolve(strict=True)

        for version in (ancienne, cible):
            if version.parent != racine:
                raise ValueError("Version hors perimetre")
            verifier_version(version)

        if ancienne == cible:
            return "DEJA_DEPLOYE"

        if not sql_identique(ancienne, cible):
            return "REFUS_SQL"

        if sauvegarder() is not True:
            return "REFUS_SAUVEGARDE"

        donnees = {
            "ancienne": str(ancienne),
            "candidate": str(cible),
            "etat": "PREPARE",
        }

        def enregistrer(etat):
            donnees["etat"] = etat
            ecrire(journal, donnees)

        enregistrer("PREPARE")

        try:
            basculer(lien_actif, cible)
            synchroniser_dossier(lien_actif.parent)

            enregistrer("BASCULE")

            redemarrer()

            enregistrer("VALIDATION")

            if verifier() is not True:
                raise RuntimeError("Sante invalide")

            enregistrer("CONFIRME")
            return "DEPLOYE"

        except Exception:
            return recuperer(
                journal, lien_actif, racine,
                redemarrer, verifier
            )

    return sous_verrou(verrou, transaction)
