#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime, timedelta
import argparse
import re


def selection(backups):
    ordered = sorted(backups, reverse=True)
    keep = set()

    policies = [
        (7, lambda d: d.date()),
        (4, lambda d: d.isocalendar()[:2]),
        (12, lambda d: (d.year, d.month)),
    ]

    for limit, period in policies:
        seen = set()

        for date, path in ordered:
            key = period(date)

            if key not in seen and len(seen) < limit:
                seen.add(key)
                keep.add(path)

    return keep


def inventory(root):
    backups = []

    for path in root.iterdir():
        if path.is_symlink() or not path.is_dir():
            continue

        if not re.fullmatch(r"\d{8}-\d{6}", path.name):
            continue

        try:
            date = datetime.strptime(
                path.name, "%Y%m%d-%H%M%S"
            )
        except ValueError:
            continue

        required = (
            "database.dump",
            "uploads.tar.gz",
            "SHA256SUMS",
        )

        if not all(
            (path / name).is_file()
            and not (path / name).is_symlink()
            and (path / name).stat().st_size > 0
            for name in required
        ):
            print(f"ARCHIVE INCOMPLETE : {path.name}")
            continue

        backups.append((date, path))

    return backups


def self_test():
    start = datetime(2026, 12, 3, 3)

    backups = [
        (start - timedelta(days=i), Path(str(i)))
        for i in range(730)
    ]

    keep = selection(backups)

    assert 7 <= len(keep) <= 23
    assert Path("0") in keep
    assert all(Path(str(i)) in keep for i in range(7))
    assert Path("729") not in keep
    assert selection([]) == set()
    assert selection(backups[:1]) == {Path("0")}

    print("Tests de retention : 6/6 reussis")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.home() /
        "backups/entraide/automatiques",
    )
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    backups = inventory(args.root)
    keep = selection(backups)

    for date, path in sorted(backups, reverse=True):
        status = (
            "CONSERVER" if path in keep
            else "EXPIRATION POSSIBLE"
        )
        print(f"{status} : {path.name}")

    print(f"Archives completes : {len(backups)}")
    print(f"Archives a conserver : {len(keep)}")
    print(f"Archives expirables : {len(backups)-len(keep)}")
    print("Simulation uniquement : aucune suppression.")


if __name__ == "__main__":
    main()
