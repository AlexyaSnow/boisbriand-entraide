#!/usr/bin/env python3

import datetime
import json
import os
import pathlib
import re
import sys
import tempfile

os.umask(0o077)

LIMIT = 200
MAX_INPUT = 1024 * 1024

RULES = (
    (r"endpoint postgresql", "Endpoint PostgreSQL"),
    (r"service entraide", "Service Entraide"),
    (r"service cloudflared", "Tunnel Cloudflare"),
    (r"service docker", "Service Docker"),
    (r"postgresql", "PostgreSQL"),
    (r"next\.js", "Application Next.js"),
    (r"site public", "Disponibilite publique"),
    (r"disque", "Stockage disque"),
    (r"memoire", "Memoire vive"),
    (r"temperature", "Temperature CPU"),
    (r"integrite.*sauvegarde", "Integrite des sauvegardes"),
    (r"google drive", "Sauvegarde distante"),
    (r"usb", "Sauvegarde USB"),
    (r"sauvegarde", "Sauvegarde locale"),
)

TITLES = {title for _, title in RULES} | {
    "Incident non classe",
    "Echec du moniteur",
    "Controle nominal",
}

SEVERITIES = {"OK", "WARNING", "CRITICAL"}


def state_directory():
    path = pathlib.Path(
        os.environ.get(
            "ENTRAIDE_STATE_DIR",
            str(pathlib.Path.home() / ".local/state/entraide"),
        )
    )
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = path.lstat()

    if (
        path.is_symlink()
        or not path.is_dir()
        or info.st_uid != os.getuid()
        or info.st_mode & 0o077
    ):
        raise PermissionError("Repertoire de supervision non protege")

    return path


def atomic_json(path, value):
    fd, name = tempfile.mkstemp(
        prefix=".supervision-",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())

        os.replace(name, path)

        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    finally:
        if os.path.exists(name):
            os.unlink(name)


def read_json(path, default):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        return default

    with os.fdopen(fd, encoding="utf-8") as f:
        info = os.fstat(f.fileno())

        if (
            info.st_uid != os.getuid()
            or info.st_mode & 0o077
            or info.st_size > MAX_INPUT
        ):
            raise PermissionError("Fichier de supervision invalide")

        return json.load(f)


def classify(message):
    for pattern, title in RULES:
        if re.search(pattern, message, re.IGNORECASE):
            return title

    return "Incident non classe"


def extract(report, failed):
    events = set()

    for line in report.splitlines():
        match = re.match(
            r"^\s*(CRITICAL|WARNING)\s*:\s*(.*)$",
            line,
            re.IGNORECASE,
        )

        if match:
            events.add((
                match.group(1).upper(),
                classify(match.group(2)),
            ))

    if failed and not any(
        severity == "CRITICAL"
        for severity, _ in events
    ):
        events.add(("CRITICAL", "Echec du moniteur"))

    if not events:
        events.add(("OK", "Controle nominal"))

    return sorted(events)


def record(directory, events):
    path = directory / "supervision-journal.json"

    old = read_json(path, [])
    if not isinstance(old, list):
        raise ValueError("Journal invalide")

    now = datetime.datetime.now(
        datetime.timezone.utc
    ).isoformat(timespec="seconds")

    day = now[:10]
    records = {}

    for event in old[-LIMIT:]:
        if not isinstance(event, dict):
            continue

        severity = event.get("severity")
        title = event.get("title")
        first = event.get("first_seen")
        last = event.get("last_seen")
        count = event.get("occurrences")

        if (
            severity not in SEVERITIES
            or title not in TITLES
            or not isinstance(first, str)
            or not isinstance(last, str)
            or not isinstance(count, int)
            or not 1 <= count <= 1000000
        ):
            continue

        try:
            datetime.datetime.fromisoformat(first)
            datetime.datetime.fromisoformat(last)
        except ValueError:
            continue

        key = (last[:10], severity, title)

        records[key] = {
            "severity": severity,
            "title": title,
            "first_seen": first,
            "last_seen": last,
            "occurrences": count,
        }

    for severity, title in events:
        key = (day, severity, title)

        if key not in records:
            records[key] = {
                "severity": severity,
                "title": title,
                "first_seen": now,
                "last_seen": now,
                "occurrences": 0,
            }

        records[key]["last_seen"] = now
        records[key]["occurrences"] = min(
            records[key]["occurrences"] + 1,
            1000000,
        )

    cutoff = (
        datetime.datetime.now(datetime.timezone.utc)
        - datetime.timedelta(days=90)
    ).date().isoformat()

    result = sorted(
        (
            item for item in records.values()
            if item["last_seen"][:10] >= cutoff
        ),
        key=lambda item: item["last_seen"],
        reverse=True,
    )[:LIMIT]

    atomic_json(path, result)


def main():
    directory = state_directory()

    if len(sys.argv) != 2:
        raise SystemExit("Usage invalide")

    if sys.argv[1] == "enabled":
        preference = read_json(
            directory / "supervision-preference.json",
            {"emailEnabled": False},
        )

        print(
            "1" if isinstance(preference, dict)
            and preference.get("emailEnabled") is True
            else "0"
        )
        return

    if sys.argv[1] not in {"0", "1"}:
        raise SystemExit("Statut invalide")

    report = sys.stdin.read(MAX_INPUT + 1)

    if len(report) > MAX_INPUT:
        raise ValueError("Rapport trop volumineux")

    events = extract(report, sys.argv[1] == "1")

    record(directory, events)

    print(json.dumps([
        title for severity, title in events
        if severity == "CRITICAL"
    ]))


if __name__ == "__main__":
    main()
