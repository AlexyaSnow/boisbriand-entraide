#!/usr/bin/env python3
import datetime
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import sys

os.umask(0o077)

STATE = pathlib.Path(
    os.environ.get(
        "ENTRAIDE_STATE_DIR",
        str(pathlib.Path.home() / ".local/state/entraide")
    )
)

def now():
    return datetime.datetime.now(
        datetime.timezone.utc
    ).isoformat()

def connect():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(
        STATE / "supervision.sqlite3",
        timeout=10
    )
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout=10000")
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY,
            fingerprint TEXT NOT NULL,
            severity TEXT NOT NULL,
            title TEXT NOT NULL,
            day TEXT NOT NULL,
            first_seen TEXT NOT NULL,
            last_seen TEXT NOT NULL,
            occurrences INTEGER NOT NULL DEFAULT 1,
            UNIQUE(fingerprint, day)
        );

        CREATE TABLE IF NOT EXISTS preferences (
            id INTEGER PRIMARY KEY CHECK(id=1),
            email_enabled INTEGER NOT NULL
                CHECK(email_enabled IN (0,1))
        );

        CREATE TABLE IF NOT EXISTS preference_audit (
            id INTEGER PRIMARY KEY,
            actor TEXT NOT NULL,
            previous INTEGER NOT NULL,
            current INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );

        INSERT OR IGNORE INTO preferences
        VALUES (1,0);
    """)
    db.commit()
    return db

def classify(message):
    patterns = [
        (r"Endpoint PostgreSQL", "Endpoint PostgreSQL"),
        (r"Service entraide", "Service Entraide"),
        (r"Service cloudflared", "Tunnel Cloudflare"),
        (r"Service docker", "Service Docker"),
        (r"PostgreSQL", "PostgreSQL"),
        (r"Next.js", "Application Next.js"),
        (r"Site public", "Disponibilite publique"),
        (r"Disque", "Stockage disque"),
        (r"Memoire", "Memoire vive"),
        (r"Temperature", "Temperature CPU"),
        (r"Integrite", "Integrite des sauvegardes"),
        (r"Sauvegarde", "Sauvegarde locale"),
        (r"USB", "Sauvegarde USB"),
        (r"Google Drive|Drive", "Sauvegarde distante"),
    ]

    for pattern, title in patterns:
        if re.search(pattern, message, re.I):
            return title

    return "Incident non classe"

def events(report, level):
    result = set()

    for line in report.splitlines():
        match = re.match(
            r"^\s*(CRITICAL|CRITIQUE|WARNING|WARN|AVERTISSEMENT)\s*:\s*(.*)",
            line,
            re.I
        )

        if not match:
            continue

        severity = (
            "CRITIQUE"
            if match[1].upper() in ("CRITICAL", "CRITIQUE")
            else "AVERTISSEMENT"
        )

        result.add((severity, classify(match[2])))

    if level == "CRITIQUE" and not any(
        severity == "CRITIQUE" for severity, _ in result
    ):
        result.add(("CRITIQUE", "Echec du moniteur"))

    if level == "AVERTISSEMENT" and not result:
        result.add(("AVERTISSEMENT", "Incident non classe"))

    if level == "OK" and not result:
        result.add(("OK", "Surveillance nominale"))

    return sorted(result)

def record(report, level):
    timestamp = now()
    day = timestamp[:10]

    with connect() as db:
        for severity, title in events(report, level):
            fingerprint = hashlib.sha256(
                (severity + ":" + title).encode()
            ).hexdigest()

            db.execute("""
                INSERT INTO events (
                    fingerprint, severity, title,
                    day, first_seen, last_seen
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(fingerprint, day)
                DO UPDATE SET
                    last_seen=excluded.last_seen,
                    occurrences=occurrences+1
            """, (
                fingerprint, severity, title,
                day, timestamp, timestamp
            ))

        db.execute("""
            DELETE FROM events
            WHERE day < date('now', '-90 days')
        """)

def enabled():
    with connect() as db:
        return db.execute("""
            SELECT email_enabled
            FROM preferences WHERE id=1
        """).fetchone()[0]

def configure(actor, value):
    if value not in (0, 1):
        raise ValueError("Preference invalide")

    if not actor or len(actor) > 200:
        raise ValueError("Acteur invalide")

    with connect() as db:
        db.execute("BEGIN IMMEDIATE")

        previous = db.execute("""
            SELECT email_enabled
            FROM preferences WHERE id=1
        """).fetchone()[0]

        if previous != value:
            db.execute("""
                UPDATE preferences
                SET email_enabled=?
                WHERE id=1
            """, (value,))

            db.execute("""
                INSERT INTO preference_audit (
                    actor, previous, current, created_at
                ) VALUES (?, ?, ?, ?)
            """, (actor, previous, value, now()))

def listing(page, severity):
    page = max(1, min(10000, page))
    allowed = ("TOUS", "OK", "AVERTISSEMENT", "CRITIQUE")

    if severity not in allowed:
        raise ValueError("Filtre invalide")

    where = ""
    params = ()

    if severity != "TOUS":
        where = " WHERE severity=?"
        params = (severity,)

    with connect() as db:
        count = db.execute(
            "SELECT count(*) FROM events" + where,
            params
        ).fetchone()[0]

        rows = db.execute(
            "SELECT severity,title,first_seen,last_seen,"
            "occurrences FROM events" + where +
            " ORDER BY last_seen DESC,id DESC"
            " LIMIT 20 OFFSET ?",
            params + ((page - 1) * 20,)
        ).fetchall()

        return {
            "emailEnabled": bool(enabled()),
            "total": count,
            "page": page,
            "events": [dict(row) for row in rows]
        }

def main():
    command = sys.argv[1]

    if command == "record":
        record(sys.stdin.read(), sys.argv[2])
    elif command == "enabled":
        print(enabled())
    elif command == "configure":
        configure(sys.argv[2], int(sys.argv[3]))
    elif command == "list":
        print(json.dumps(
            listing(int(sys.argv[2]), sys.argv[3])
        ))
    elif command == "signature":
        items = [
            item for item in events(
                sys.stdin.read(), sys.argv[2]
            ) if item[0] == "CRITIQUE"
        ]
        print(hashlib.sha256(
            json.dumps(items).encode()
        ).hexdigest())
    else:
        raise ValueError("Commande invalide")

if __name__ == "__main__":
    main()
