import hashlib
import os
import uuid

from pathlib import Path

def empreintes_sql(racine):
    racine = Path(racine)
    schema = racine / "prisma/schema.prisma"
    migrations = racine / "prisma/migrations"

    if not schema.is_file() or not migrations.is_dir():
        raise ValueError("Contrat SQL incomplet")

    fichiers = [schema] + sorted(
        p for p in migrations.rglob("*")
        if p.is_file()
    )

    if len(fichiers) < 2:
        raise ValueError("Migrations absentes")

    return {
        str(p.relative_to(racine)):
        hashlib.sha256(p.read_bytes()).hexdigest()
        for p in fichiers
    }

def sql_identique(active, candidate):
    return empreintes_sql(active) == empreintes_sql(candidate)

def verifier_version(version):
    version = Path(version)

    if not version.is_dir():
        raise ValueError("Version absente")

    for fichier in (
        "package.json",
        "package-lock.json",
        ".next/BUILD_ID"
    ):
        p = version / fichier
        if not p.is_file() or p.stat().st_size == 0:
            raise ValueError("Version incomplete: " + fichier)

    if not (version / "node_modules").is_dir():
        raise ValueError("Dependances absentes")

def basculer(lien, destination):
    lien = Path(lien)
    destination = Path(destination).resolve(strict=True)

    if not lien.is_symlink():
        raise ValueError("Pointeur actif invalide")

    temporaire = lien.parent / (
        ".bascule-" + uuid.uuid4().hex
    )

    try:
        temporaire.symlink_to(
            destination, target_is_directory=True
        )
        os.replace(temporaire, lien)
    finally:
        if temporaire.is_symlink():
            temporaire.unlink()

def livrer(lien, candidate, sauvegarder,
           redemarrer, verifier):
    lien = Path(lien)

    if not lien.is_symlink():
        raise ValueError("Pointeur actif invalide")

    active = lien.resolve(strict=True)
    candidate = Path(candidate).resolve(strict=True)

    verifier_version(active)
    verifier_version(candidate)

    if active == candidate:
        return "DEJA_DEPLOYE"

    if not sql_identique(active, candidate):
        return "REFUS_SQL"

    if sauvegarder() is not True:
        return "REFUS_SAUVEGARDE"

    basculer(lien, candidate)

    try:
        redemarrer()

        if verifier() is not True:
            raise RuntimeError("Validation candidate echouee")

        return "DEPLOYE"

    except Exception:
        try:
            basculer(lien, active)
            redemarrer()

            if verifier() is not True:
                raise RuntimeError("Validation rollback echouee")

            return "ROLLBACK_OK"

        except Exception:
            return "ROLLBACK_CRITIQUE"
