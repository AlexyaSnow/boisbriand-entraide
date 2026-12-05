import json
import os
import tempfile
import time
import urllib.error

from pathlib import Path

from scripts.deploiement.journal import synchroniser_dossier


def disponible(chemin, maintenant=None):
    maintenant = (
        time.time() if maintenant is None
        else maintenant
    )

    p = Path(chemin)

    if not p.exists():
        return True

    data = json.loads(p.read_text())

    return maintenant >= float(data["reprise"])


def enregistrer(chemin, reprise):
    p = Path(chemin)
    p.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp = tempfile.mkstemp(dir=p.parent)

    try:
        with os.fdopen(fd, "w") as f:
            json.dump({"reprise": reprise}, f)
            f.flush()
            os.fsync(f.fileno())

        os.replace(tmp, p)
        synchroniser_dossier(p.parent)

    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def delai_http(erreur, maintenant):
    delai = 300

    if erreur.code in (403, 429):
        delai = 900

        try:
            delai = max(
                delai,
                int(erreur.headers.get(
                    "Retry-After", "0"
                ))
            )
        except (ValueError, TypeError):
            pass

        try:
            reset = int(erreur.headers.get(
                "X-RateLimit-Reset", "0"
            ))

            delai = max(
                delai, reset - maintenant + 30
            )

        except (ValueError, TypeError):
            pass

    return maintenant + delai


def autorisation_temporisee(
    chemin, active, autoriser
):
    maintenant = time.time()

    if not disponible(chemin, maintenant):
        return active, "ATTENTE_TEMPORISATION"

    try:
        return autoriser(active)

    except urllib.error.HTTPError as e:
        enregistrer(
            chemin,
            delai_http(e, maintenant)
        )

        return active, "ATTENTE_API"

    except OSError:
        enregistrer(chemin, maintenant + 300)

        return active, "ATTENTE_RESEAU"
