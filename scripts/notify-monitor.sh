#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

STATE="${ENTRAIDE_STATE_DIR:-$HOME/.local/state/entraide}"

export ENTRAIDE_STATE_DIR="$STATE"

mkdir -p -- "$STATE"

if [ -L "$STATE" ] || [ ! -O "$STATE" ]; then
    echo "Repertoire de supervision invalide" >&2
    exit 1
fi

if [ "$(stat -c '%a' "$STATE")" != 700 ]; then
    echo "Permissions de supervision invalides" >&2
    exit 1
fi

exec 9>"$STATE/supervision-notify.lock"

flock -n 9 || exit 0

FAILED=0

REPORT="$(bash "$HERE/monitor.sh" 2>&1)" || FAILED=1

SIGNATURE="$(
    printf '%s\n' "$REPORT" |
        python3 "$HERE/supervision-journal.py" "$FAILED"
)"

EMAIL="$(
    python3 "$HERE/supervision-journal.py" enabled
)"

LAST_FILE="$STATE/supervision-last-email"
LAST_TIME=0
LAST_SIGNATURE=""

if [ -f "$LAST_FILE" ] && [ ! -L "$LAST_FILE" ]; then
    {
        read -r LAST_TIME || true
        read -r LAST_SIGNATURE || true
    } < "$LAST_FILE"
fi

if [[ ! "$LAST_TIME" =~ ^[0-9]{1,12}$ ]]; then
    LAST_TIME=0
fi

NOW="$(date +%s)"

if [ "$EMAIL" = 1 ] && [ "$SIGNATURE" != '[]' ]; then
    if [ "$SIGNATURE" != "$LAST_SIGNATURE" ] ||
       [ "$((NOW - LAST_TIME))" -ge 21600 ]; then

        printf '%s\n' \
            "Incident critique detecte." \
            "$SIGNATURE" \
            "Consulter la supervision administrative." |
            bash "$HERE/send-alert.sh" \
                "Entraide - incident critique"

        LAST_TIME="$NOW"
        LAST_SIGNATURE="$SIGNATURE"
    fi
else
    LAST_TIME=0
    LAST_SIGNATURE=""
fi

TMP="$(mktemp "$STATE/.supervision-email-XXXXXX")"

trap 'rm -f -- "$TMP"' EXIT

printf '%s\n%s\n' \
    "$LAST_TIME" "$LAST_SIGNATURE" >"$TMP"

mv -f -- "$TMP" "$LAST_FILE"

echo "Supervision enregistree"
