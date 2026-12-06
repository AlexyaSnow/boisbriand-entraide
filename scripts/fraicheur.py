#!/usr/bin/env python3

import re
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

WARNING = 2700
CRITICAL = 3600
ZONE = ZoneInfo("America/Toronto")


def source_epoch(name):
    if not re.fullmatch(r"[0-9]{8}-[0-9]{6}", name):
        raise ValueError("Nom archive invalide")

    dt = datetime.strptime(name, "%Y%m%d-%H%M%S")
    candidates = []

    for fold in (0, 1):
        aware = dt.replace(tzinfo=ZONE, fold=fold)
        epoch = int(aware.timestamp())

        if datetime.fromtimestamp(
            epoch, ZONE
        ).replace(tzinfo=None) == dt:
            candidates.append(epoch)

    if not candidates:
        raise ValueError("Heure locale inexistante")

    return min(candidates)


def classify(age):
    if age < 0:
        return 2
    if age >= CRITICAL:
        return 2
    if age >= WARNING:
        return 1
    return 0


def evaluate(name, now, replicated=None):
    source = source_epoch(name)
    age = now - source

    if age < 0:
        raise ValueError("Archive future")

    if replicated is not None:
        if not source <= replicated <= now:
            raise ValueError("Replication incoherente")

    return age, classify(age)


def main():
    try:
        name = sys.argv[1]
        now = int(time.time())
        replicated = None

        if len(sys.argv) == 3:
            if not re.fullmatch(
                r"[0-9]{1,12}", sys.argv[2]
            ):
                raise ValueError("Marqueur invalide")

            replicated = int(sys.argv[2])

        age, status = evaluate(
            name, now, replicated
        )

        report = f"archive={name} age={age}s"

        if replicated is not None:
            latency = replicated - source_epoch(name)
            report += f" latence={latency}s"

        print(report)
        return status

    except (ValueError, IndexError, OverflowError) as exc:
        print(f"Horodatage invalide : {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
