import re

def decision(cible, active, executions):
    if not isinstance(cible, str):
        return "REFUS_SHA"

    if not re.fullmatch(r"[0-9a-f]{40}", cible):
        return "REFUS_SHA"

    if cible == active:
        return "DEJA_DEPLOYE"

    if not isinstance(executions, list):
        return "REFUS_DONNEES"

    candidats = [
        r for r in executions
        if isinstance(r, dict)
        and r.get("head_sha") == cible
        and r.get("head_branch") == "main"
        and r.get("event") == "push"
        and r.get("path") == ".github/workflows/ci.yml"
    ]

    if not candidats:
        return "ATTENTE_CI"

    if any(
        type(r.get("id")) is not int
        or type(r.get("run_attempt")) is not int
        for r in candidats
    ):
        return "REFUS_DONNEES"

    dernier = max(
        candidats,
        key=lambda r: (r["id"], r["run_attempt"])
    )

    if dernier.get("status") != "completed":
        return "ATTENTE_CI"

    if dernier.get("conclusion") != "success":
        return "REFUS_CI"

    return "AUTORISE"
