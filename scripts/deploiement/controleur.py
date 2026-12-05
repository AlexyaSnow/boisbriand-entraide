import argparse
import fcntl
import json
import re
import sys
import urllib.request
import urllib.error

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

from scripts.deploiement.politique import decision

BASE = (
    "https://api.github.com/repos/"
    "AlexyaSnow/boisbriand-entraide"
)

def journal(evenement, **details):
    print(json.dumps({
        "date": datetime.now(timezone.utc).isoformat(),
        "evenement": evenement,
        **details
    }, ensure_ascii=False), flush=True)

def lire_api(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Entraide-CD",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    })

    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def revision_distante(lire=lire_api):
    sha = lire(BASE + "/commits/main")["sha"]

    if not isinstance(sha, str):
        raise ValueError("SHA distant invalide")

    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("SHA distant invalide")

    return sha

def executions_ci(sha, lire=lire_api):
    params = urlencode({
        "branch": "main",
        "event": "push",
        "head_sha": sha,
        "per_page": 100,
    })

    data = lire(
        BASE + "/actions/workflows/ci.yml/runs?"
        + params
    )

    runs = data["workflow_runs"]

    if not isinstance(runs, list):
        raise ValueError("Liste CI invalide")

    if data["total_count"] > len(runs):
        raise ValueError("Historique CI incomplet")

    return runs

def evaluer(active, lire=lire_api):
    cible = revision_distante(lire)

    if cible == active:
        return cible, "DEJA_DEPLOYE"

    runs = executions_ci(cible, lire)
    resultat = decision(cible, active, runs)

    if resultat == "AUTORISE":
        if revision_distante(lire) != cible:
            return cible, "ATTENTE_REVISION"

    return cible, resultat

def sous_verrou(chemin, action):
    chemin = Path(chemin)
    chemin.parent.mkdir(
        parents=True, exist_ok=True, mode=0o700
    )

    with chemin.open("a") as verrou:
        try:
            fcntl.flock(
                verrou,
                fcntl.LOCK_EX | fcntl.LOCK_NB
            )
        except BlockingIOError:
            return "OCCUPE"

        try:
            return action()
        finally:
            fcntl.flock(verrou, fcntl.LOCK_UN)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--active", required=True)
    parser.add_argument("--verrou", required=True)
    args = parser.parse_args()

    if not re.fullmatch(r"[0-9a-f]{40}", args.active):
        journal("REFUS_SHA_ACTIF")
        return 1

    def simulation():
        cible, resultat = evaluer(args.active)
        journal(
            "DECISION",
            cible=cible,
            active=args.active,
            resultat=resultat,
            simulation=True
        )
        return resultat

    try:
        resultat = sous_verrou(
            args.verrou, simulation
        )
        if resultat == "OCCUPE":
            journal("OCCUPE")
        return 0

    except urllib.error.HTTPError as e:
        journal(
            "ATTENTE_API",
            code=e.code,
            quota=e.headers.get(
                "X-RateLimit-Remaining"
            ),
            reset=e.headers.get(
                "X-RateLimit-Reset"
            ),
            retry_after=e.headers.get(
                "Retry-After"
            )
        )
        return 1

    except (
        OSError, ValueError, KeyError, TypeError
    ) as e:
        journal(
            "REFUS_ERREUR",
            categorie=type(e).__name__
        )
        return 1

if __name__ == "__main__":
    sys.exit(main())
