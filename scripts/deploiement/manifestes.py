import json
import os
import re
import tempfile

from pathlib import Path

from scripts.deploiement.integrite import verifier
from scripts.deploiement.journal import synchroniser_dossier


def emplacement(racine, version):
    racine = Path(racine).resolve(strict=True)
    version = Path(version).resolve(strict=True)

    if version.parent != (racine / "releases").resolve():
        raise ValueError("Version hors perimetre")

    if not re.fullmatch(
        r"[0-9a-f]{40}(?:-[A-Za-z0-9_]+)?",
        version.name
    ):
        raise ValueError("Nom de version invalide")

    return racine / "manifestes" / (version.name + ".json")


def enregistrer(racine, version, manifeste):
    version = Path(version).resolve(strict=True)
    sha = (version / ".revision").read_text().strip()

    if not verifier(version, manifeste, sha):
        raise ValueError("Manifeste incoherent")

    cible = emplacement(racine, version)
    cible.parent.mkdir(mode=0o700, exist_ok=True)

    if cible.exists():
        if cible.is_symlink():
            raise ValueError("Lien manifeste interdit")

        if json.loads(cible.read_text()) != manifeste:
            raise ValueError("Manifeste deja different")

        return cible

    fd, tmp = tempfile.mkstemp(dir=cible.parent)

    try:
        with os.fdopen(fd, "w") as f:
            json.dump(manifeste, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())

        os.replace(tmp, cible)
        synchroniser_dossier(cible.parent)

    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

    return cible


def verifier_version_persistante(racine, version):
    try:
        version = Path(version).resolve(strict=True)
        cible = emplacement(racine, version)

        if not cible.is_file() or cible.is_symlink():
            return False

        sha = (version / ".revision").read_text().strip()
        manifeste = json.loads(cible.read_text())

        return verifier(version, manifeste, sha)

    except (OSError, ValueError, TypeError):
        return False
