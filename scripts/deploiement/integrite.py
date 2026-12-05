import hashlib
import json
import re

from pathlib import Path

from scripts.deploiement.livraison import verifier_version

SHA = re.compile(r"[0-9a-f]{40}")

def empreinte(fichier):
    h = hashlib.sha256()

    with Path(fichier).open("rb") as f:
        for bloc in iter(lambda: f.read(1048576), b""):
            h.update(bloc)

    return h.hexdigest()

def inventaire(version):
    version = Path(version).resolve(strict=True)
    verifier_version(version)

    resultat = {}

    for nom in (
        "package.json",
        "package-lock.json",
        "prisma/schema.prisma",
        ".revision"
    ):
        p = version / nom

        if not p.is_file() or p.is_symlink():
            raise ValueError("Fichier invalide: " + nom)

        resultat[nom] = empreinte(p)

    for dossier in ("prisma/migrations", ".next"):
        racine = version / dossier

        if not racine.is_dir() or racine.is_symlink():
            raise ValueError("Dossier invalide")

        for p in sorted(racine.rglob("*")):
            relatif = p.relative_to(version)

            if dossier == ".next" and (
                "cache" in relatif.parts[1:2]
            ):
                continue

            if p.is_symlink():
                raise ValueError("Lien inattendu")

            if p.is_file():
                resultat[str(relatif)] = empreinte(p)

    return resultat

def construire(version, revision):
    version = Path(version)

    if not SHA.fullmatch(revision):
        raise ValueError("Revision invalide")

    if (version / ".revision").read_text().strip() != revision:
        raise ValueError("Revision incoherente")

    return {
        "format": 1,
        "revision": revision,
        "fichiers": inventaire(version),
    }

def verifier(version, manifeste, revision):
    if not isinstance(manifeste, dict):
        return False

    try:
        return construire(version, revision) == manifeste
    except (OSError, ValueError):
        return False

def charger(chemin):
    return json.loads(Path(chemin).read_text())
