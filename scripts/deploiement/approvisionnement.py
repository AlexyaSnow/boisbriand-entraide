"""Approvisionnement controle sans scripts distants."""

import base64
import hashlib
import json
import re
import shutil
import urllib.request

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit


def qualifier(lock):
    ressources = {}

    for nom, paquet in lock["packages"].items():
        if not nom:
            continue

        url = paquet.get("resolved")
        integrite = paquet.get("integrity")

        if not url or not integrite:
            raise ValueError("Ressource incomplete")

        u = urlsplit(url)

        if (
            u.scheme != "https"
            or u.netloc != "registry.npmjs.org"
            or u.query
            or u.fragment
            or not u.path.endswith(".tgz")
        ):
            raise ValueError("Origine interdite")

        if not integrite.startswith("sha512-"):
            raise ValueError("Empreinte interdite")

        try:
            empreinte = base64.b64decode(
                integrite[7:], validate=True
            )
        except ValueError as e:
            raise ValueError("Empreinte invalide") from e

        if len(empreinte) != 64:
            raise ValueError("Empreinte incomplete")

        if (
            url in ressources
            and ressources[url] != integrite
        ):
            raise ValueError("Empreintes contradictoires")

        ressources[url] = integrite

    if not ressources:
        raise ValueError("Verrou vide")

    return ressources


def verifier_archive(path, attendu):
    h = hashlib.sha512()

    with Path(path).open("rb") as f:
        for bloc in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            h.update(bloc)

    observe = (
        "sha512-"
        + base64.b64encode(h.digest()).decode()
    )

    return observe == attendu


class SansRedirection(
    urllib.request.HTTPRedirectHandler
):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Redirection interdite")


def telecharger(entree, destination):
    url, integrite = entree

    nom = hashlib.sha256(
        url.encode()
    ).hexdigest() + ".tgz"

    cible = destination / nom

    client = urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        SansRedirection()
    )

    try:
        with client.open(url, timeout=60) as source:
            if source.status != 200:
                raise ValueError("Reponse HTTP invalide")

            with cible.open("xb") as fichier:
                taille = 0

                while True:
                    bloc = source.read(1024 * 1024)

                    if not bloc:
                        break

                    taille += len(bloc)

                    if taille > 250 * 1024 * 1024:
                        raise ValueError("Archive trop grande")

                    fichier.write(bloc)

        if not verifier_archive(cible, integrite):
            raise ValueError("Archive corrompue")

        return nom

    except Exception:
        cible.unlink(missing_ok=True)
        raise


def approvisionner(source, destination):
    lock = json.loads(
        (source / "package-lock.json").read_text()
    )

    ressources = qualifier(lock)
    destination.mkdir(mode=0o700)

    with ThreadPoolExecutor(max_workers=4) as pool:
        archives = list(pool.map(
            lambda entree: telecharger(
                entree, destination
            ),
            ressources.items()
        ))

    return archives


def moteurs(source, destination, reserve):
    configuration = json.loads(
        Path(__file__).with_name(
            "moteurs-prisma.json"
        ).read_text()
    )

    lock = json.loads(
        (source / "package-lock.json").read_text()
    )

    version = lock["packages"][
        "node_modules/@prisma/engines"
    ]["version"]

    if (
        version != configuration["version"]
        or not re.fullmatch(
            r"[0-9]+\.[0-9]+\.[0-9]+", version
        )
    ):
        raise ValueError("Version Prisma non qualifiee")

    destination.mkdir(mode=0o700)

    for nom, sha in configuration["moteurs"].items():
        if Path(nom).name != nom:
            raise ValueError("Nom de moteur invalide")

        origine = reserve / version / nom

        if not origine.is_file() or origine.is_symlink():
            raise ValueError("Moteur absent ou invalide")

        cible = destination / nom
        shutil.copy2(origine, cible)

        if hashlib.sha256(
            cible.read_bytes()
        ).hexdigest() != sha:
            raise ValueError("Moteur corrompu")

        cible.chmod(0o500)

    return configuration
