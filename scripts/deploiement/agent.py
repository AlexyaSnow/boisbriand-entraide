import json
import os
import re
import tempfile

from pathlib import Path

from scripts.deploiement.controleur import (
    sous_verrou, evaluer
)
from scripts.deploiement.integrite import verifier
from scripts.deploiement.journal import (
    lire, synchroniser_dossier
)
from scripts.deploiement.livraison import (
    verifier_version, sql_identique
)
from scripts.deploiement.orchestrateur import orchestrer
from scripts.deploiement.recuperation import recuperer


def revision(version):
    sha = (Path(version) / ".revision").read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Revision invalide")
    return sha


def quarantaine(chemin):
    p = Path(chemin)
    if not p.exists():
        return {}
    data = json.loads(p.read_text())
    if not isinstance(data, dict):
        raise ValueError("Quarantaine invalide")
    return data


def isoler(chemin, sha, motif):
    p = Path(chemin)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = quarantaine(p)
    data[sha] = motif

    fd, tmp = tempfile.mkstemp(dir=p.parent)

    try:
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())

        os.replace(tmp, p)
        synchroniser_dossier(p.parent)

    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def executer(
    racine, preparer, sauvegarder,
    redemarrer, verifier_sante,
    autoriser=evaluer
):
    racine = Path(racine).resolve(strict=True)
    releases = racine / "releases"
    lien = racine / "active"
    journal = racine / "transaction.json"
    refus = racine / "quarantaine.json"

    def cycle():
        if not lien.is_symlink():
            raise ValueError("Pointeur actif invalide")

        active = lien.resolve(strict=True)

        if active.parent != releases.resolve(strict=True):
            raise ValueError("Version active hors perimetre")

        verifier_version(active)

        precedent = lire(journal)

        reprise = recuperer(
            journal, lien, releases,
            redemarrer, verifier_sante
        )

        if reprise == "ROLLBACK_CRITIQUE":
            return reprise

        if precedent is not None:
            courant = lire(journal)

            if courant["etat"] == "ROLLBACK_OK":
                sha = revision(courant["candidate"])
                isoler(refus, sha, "ROLLBACK")

        active = lien.resolve(strict=True)
        sha_active = revision(active)

        if verifier_sante() is not True:
            return "REFUS_SANTE_ACTIVE"

        cible, decision = autoriser(sha_active)

        if decision != "AUTORISE":
            return decision

        if not re.fullmatch(r"[0-9a-f]{40}", cible):
            return "REFUS_SHA"

        if cible in quarantaine(refus):
            return "REFUS_QUARANTAINE"

        candidate, manifeste = preparer(cible)
        candidate = Path(candidate).resolve(strict=True)

        if candidate.parent != releases.resolve(strict=True):
            return "REFUS_PERIMETRE"

        if candidate == active:
            return "REFUS_CANDIDATE_ACTIVE"

        if not verifier(candidate, manifeste, cible):
            return "REFUS_INTEGRITE"

        if not sql_identique(active, candidate):
            return "REFUS_SQL"

        def sauvegarde_et_autorisation():
            if sauvegarder() is not True:
                return False

            if autoriser(sha_active) != (cible, "AUTORISE"):
                return False

            return verifier(candidate, manifeste, cible)

        resultat = orchestrer(
            racine / "transaction.lock",
            journal,
            lien,
            releases,
            candidate,
            sauvegarde_et_autorisation,
            redemarrer,
            verifier_sante
        )

        if resultat in (
            "ROLLBACK_OK", "ROLLBACK_CRITIQUE"
        ):
            isoler(refus, cible, resultat)

        return resultat

    return sous_verrou(
        racine / "agent.lock",
        cycle
    )
