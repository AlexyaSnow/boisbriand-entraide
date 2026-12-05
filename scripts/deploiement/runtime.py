import argparse
import json
import subprocess
import sys

from pathlib import Path

from scripts.deploiement.agent import executer
from scripts.deploiement.manifestes import (
    enregistrer, verifier_version_persistante
)

from scripts.deploiement.controleur import (
    evaluer, journal
)
from scripts.deploiement.preparation import preparer
from scripts.deploiement.systeme import (
    attendre_sante, sauvegarder,
    relier_persistance
)
from scripts.deploiement.temporisation import (
    autorisation_temporisee
)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--executer", action="store_true"
    )

    args = parser.parse_args()

    home = Path.home()
    racine = home / "entraide-livraisons"
    production = home / "boisbriand-entraide"
    depot = home / "entraide-agent-runtime"

    node = (
        home / ".local/loisirs-node22"
        / "node-v22.23.5-linux-arm64/bin"
    )

    if not args.executer:
        journal(
            "SIMULATION",
            activation=False,
            racine=str(racine),
            production=str(production),
            depot=str(depot)
        )
        return 0

    if not (racine / "activation.json").is_file():
        journal("REFUS_ACTIVATION")
        return 1

    config = json.loads(
        (racine / "activation.json").read_text()
    )

    if config.get("autorise") is not True:
        journal("REFUS_ACTIVATION")
        return 1

    def autoriser(active):
        return autorisation_temporisee(
            racine / "temporisation.json",
            active,
            evaluer
        )

    def preparation(sha):
        subprocess.run(
            [
                "git", "-C", str(depot),
                "fetch", "--no-tags",
                "https://github.com/"
                "AlexyaSnow/boisbriand-entraide.git",
                "refs/heads/main"
            ],
            check=True,
            timeout=120
        )

        distant = subprocess.check_output(
            [
                "git", "-C", str(depot),
                "rev-parse", "FETCH_HEAD"
            ],
            text=True
        ).strip()

        if distant != sha:
            raise ValueError("Revision distante changeante")

        version, manifeste = preparer(
            depot,
            racine / "releases",
            (racine / "active").resolve(strict=True),
            sha,
            node
        )

        if manifeste.get("format") != 2:
            raise ValueError("Format de livraison obsolete")

        enregistrer(racine, version, manifeste)
        relier_persistance(version, production)

        return version, manifeste

    def backup():
        return sauvegarder(
            production,
            home / "backups/entraide/automatiques"
        )

    def restart():
        subprocess.run(
            [
                "/usr/bin/sudo", "-n",
                "/usr/bin/systemctl",
                "restart", "entraide.service"
            ],
            check=True,
            timeout=210
        )

    def health():
        version = (racine / "active").resolve(strict=True)

        if not verifier_version_persistante(racine, version):
            return False

        return attendre_sante(
            "entraide",
            (racine / "active").resolve(strict=True),
            node / "node",
            "http://127.0.0.1:3000/api/health",
            "https://entraideboisbriand.com/api/health"
        )

    try:
        resultat = executer(
            racine,
            preparation,
            backup,
            restart,
            health,
            autoriser
        )

        journal("RESULTAT_AGENT", resultat=resultat)

        if resultat == "ROLLBACK_CRITIQUE":
            return 1

        return 0

    except Exception as e:
        journal(
            "ERREUR_AGENT",
            categorie=type(e).__name__
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
