import json
import os
import re
import subprocess
import time
import urllib.request

from pathlib import Path


def commande(args, cwd=None, timeout=120):
    return subprocess.run(
        args,
        cwd=cwd,
        timeout=timeout,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    ).stdout.strip()


def sante_http(url):
    try:
        requete = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Entraide-CD/1.0",
                "Accept": "application/json",
                "Cache-Control": "no-cache"
            }
        )
        with urllib.request.urlopen(requete, timeout=15) as r:
            return (
                r.status == 200
                and json.load(r).get("status") == "ok"
            )
    except (OSError, ValueError, AttributeError):
        return False


def pid_service(service):
    return int(commande([
        "systemctl", "show", service,
        "-p", "MainPID", "--value"
    ]))


def identite(pid, version, node):
    if pid <= 0:
        return False

    try:
        proc = Path("/proc") / str(pid)

        return (
            (proc / "cwd").resolve(strict=True)
            == Path(version).resolve(strict=True)
            and
            (proc / "exe").resolve(strict=True)
            == Path(node).resolve(strict=True)
        )

    except OSError:
        return False


def attendre_sante(
    service, version, node,
    locale, publique,
    delai=90
):
    fin = time.monotonic() + delai

    while time.monotonic() < fin:
        try:
            pid = pid_service(service)

            if (
                identite(pid, version, node)
                and sante_http(locale)
                and sante_http(publique)
                and pid_service(service) == pid
                and identite(pid, version, node)
            ):
                return True

        except (
            OSError, ValueError,
            subprocess.SubprocessError
        ):
            pass

        time.sleep(2)

    return False


def archives_valides(archive):
    archive = Path(archive)

    if not archive.is_dir() or archive.is_symlink():
        return False

    for nom in (
        "database.dump",
        "uploads.tar.gz",
        "SHA256SUMS"
    ):
        p = archive / nom

        if (
            not p.is_file()
            or p.is_symlink()
            or p.stat().st_size == 0
        ):
            return False

    try:
        lignes = (
            archive / "SHA256SUMS"
        ).read_text().splitlines()

        noms = []

        for ligne in lignes:
            m = re.fullmatch(
                r"[0-9a-f]{64} [ *]"
                r"(database\.dump|uploads\.tar\.gz)",
                ligne
            )

            if not m:
                return False

            noms.append(m.group(1))

        if sorted(noms) != [
            "database.dump", "uploads.tar.gz"
        ]:
            return False

        commande(
            ["sha256sum", "-c", "SHA256SUMS"],
            cwd=archive,
            timeout=120
        )

        return True

    except (OSError, subprocess.SubprocessError):
        return False


def sauvegarder(production, destination):
    production = Path(production).resolve(strict=True)
    destination = Path(destination).resolve(strict=True)

    avant = set(destination.iterdir())

    try:
        commande(
            [
                "/bin/bash",
                str(production / "scripts/backup.sh")
            ],
            cwd=production,
            timeout=600
        )

        apres = set(destination.iterdir())

        nouvelles = [
            p for p in apres - avant
            if re.fullmatch(
                r"\d{8}-\d{6}", p.name
            )
        ]

        return (
            len(nouvelles) == 1
            and archives_valides(nouvelles[0])
        )

    except (OSError, subprocess.SubprocessError):
        return False


def relier_persistance(version, production):
    version = Path(version).resolve(strict=True)
    production = Path(production).resolve(strict=True)

    for nom in (".env", "uploads"):
        source = production / nom
        cible = version / nom

        if not source.exists():
            raise ValueError("Persistance absente")

        if cible.is_symlink():
            if cible.resolve(strict=True) != source.resolve():
                raise ValueError("Lien persistant incorrect")
            continue

        if cible.exists():
            raise ValueError("Persistance deja presente")

        cible.symlink_to(
            source,
            target_is_directory=source.is_dir()
        )
