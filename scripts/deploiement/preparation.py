import json
import os
import re
import shutil
import subprocess
import tempfile

from pathlib import Path

from scripts.deploiement.integrite import construire, verifier
from scripts.deploiement.livraison import sql_identique
from scripts.deploiement.journal import synchroniser_dossier


def commande(args, cwd, env, timeout=600):
    subprocess.run(
        args,
        cwd=cwd,
        env=env,
        timeout=timeout,
        check=True
    )


def environnement(node, home):
    return {
        "PATH": str(node) + ":/usr/bin:/bin",
        "HOME": str(home),
        "LANG": "C.UTF-8",
        "CI": "true",
        "NEXT_TELEMETRY_DISABLED": "1",
        "DATABASE_URL": (
            "postgresql://test:test@127.0.0.1:1/test"
        )
    }


def preparer(depot, releases, active, sha, node):
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("SHA invalide")

    depot = Path(depot).resolve(strict=True)
    releases = Path(releases).resolve(strict=True)
    active = Path(active).resolve(strict=True)
    node = Path(node).resolve(strict=True)

    if not (node / "node").is_file():
        raise ValueError("Node absent")

    if not (node / "npm").is_file():
        raise ValueError("npm absent")

    espace = Path(tempfile.mkdtemp(
        prefix=".preparation-",
        dir=releases
    ))

    version = espace / "source"
    version.mkdir()

    home = espace / "home"
    home.mkdir()

    env = environnement(node, home)

    try:
        archive = espace / "source.tar"

        commande(
            [
                "git", "archive",
                "--format=tar",
                "--output=" + str(archive),
                sha
            ],
            depot, env, 120
        )

        commande(
            ["tar", "-xf", str(archive)],
            version, env, 120
        )

        for p in version.rglob("*"):
            if p.is_symlink():
                raise ValueError("Lien source interdit")

        for nom in (
            ".env", ".env.local",
            ".env.production",
            ".env.production.local",
            "uploads"
        ):
            if (version / nom).exists():
                raise ValueError("Donnees sensibles presentes")

        if not sql_identique(active, version):
            raise ValueError("Contrat SQL incompatible")

        commande(
            ["npm", "ci"],
            version, env, 900
        )

        commande(
            ["npx", "--no-install", "prisma", "generate"],
            version, env, 180
        )

        commande(
            ["npm", "test"],
            version, env, 300
        )

        commande(
            [
                "python3", "-m", "unittest",
                "discover", "-s", "tests/deploiement", "-v"
            ],
            version, env, 180
        )

        commande(
            ["npm", "run", "build"],
            version, env, 600
        )

        commande(
            ["npx", "--no-install", "tsc", "--noEmit"],
            version, env, 300
        )

        (version / ".revision").write_text(sha + "\n")

        manifeste = construire(version, sha)

        if not verifier(version, manifeste, sha):
            raise ValueError("Integrite invalide")

        destination = releases / (
            sha + "-" + espace.name.rsplit("-", 1)[-1]
        )

        if destination.exists():
            raise ValueError("Destination existante")

        os.rename(version, destination)
        synchroniser_dossier(releases)

        return destination, manifeste

    finally:
        shutil.rmtree(espace)
