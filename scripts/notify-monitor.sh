#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STATE="${ENTRAIDE_STATE_DIR:-$HOME/.local/state/entraide}"
MONITOR="${ENTRAIDE_MONITOR:-$ROOT/scripts/monitor.sh}"
SENDER="${ENTRAIDE_SENDER:-$ROOT/scripts/send-alert.sh}"
JOURNAL="$ROOT/scripts/supervision.py"

export ENTRAIDE_STATE_DIR="$STATE"

mkdir -p "$STATE"

exec 9>"$STATE/notify.lock"
flock -n 9 || exit 0

NOW="$(date +%s)"
STATUS=0

REPORT="$(bash "$MONITOR" 2>&1 </dev/null)" || STATUS=$?

if (( STATUS != 0 )) ||
    grep -Eqi '^[[:space:]]*(CRITICAL|CRITIQUE)[[:space:]]*:' \
    <<< "$REPORT"; then
    LEVEL="CRITIQUE"
elif grep -Eq \
    'Bilan : 0 critique\(s\), 0 avertissement\(s\)' \
    <<< "$REPORT"; then
    LEVEL="OK"
else
    LEVEL="AVERTISSEMENT"
fi

printf '%s\n' "$REPORT" |
    python3 "$JOURNAL" record "$LEVEL"

EMAIL="$(python3 "$JOURNAL" enabled)"

SIGNATURE="$(
    printf '%s\n' "$REPORT" |
        python3 "$JOURNAL" signature "$LEVEL"
)"

FILE="$STATE/supervision-email-state"
PREVIOUS=""
OLD_SIGNATURE=""
LAST=0

if [[ -s "$FILE" ]]; then
    mapfile -t DATA < "$FILE"
    PREVIOUS="${DATA[0]:-}"
    OLD_SIGNATURE="${DATA[1]:-}"
    LAST="${DATA[2]:-0}"
fi

[[ "$LAST" =~ ^[0-9]+$ ]] || LAST=0

if [[ "$EMAIL" = 1 && "$LEVEL" = CRITIQUE ]]; then
    if [[ "$PREVIOUS" != CRITIQUE ||
          "$SIGNATURE" != "$OLD_SIGNATURE" ]] ||
          (( NOW - LAST >= 21600 )); then

        printf '%s\n\n%s\n' "$(date -Is)" "$REPORT" |
            bash "$SENDER" "[ENTRAIDE] CRITIQUE"

        LAST="$NOW"
    fi
elif [[ "$EMAIL" = 0 ]]; then
    LAST=0
fi

TMP="$(mktemp "$STATE/.supervision-email.XXXXXX")"

printf '%s\n%s\n%s\n' \
    "$LEVEL" "$SIGNATURE" "$LAST" > "$TMP"

mv "$TMP" "$FILE"

printf 'Supervision : %s | EMAIL=%s\n' "$LEVEL" "$EMAIL"
