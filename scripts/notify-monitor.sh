#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STATE="${ENTRAIDE_STATE_DIR:-$HOME/.local/state/entraide}"
MONITOR="${ENTRAIDE_MONITOR:-$ROOT/scripts/monitor.sh}"
SENDER="${ENTRAIDE_SENDER:-$ROOT/scripts/send-alert.sh}"

mkdir -p "$STATE"

exec 9>"$STATE/notify.lock"
flock -n 9 || exit 0

STATUS=0
REPORT=$(bash "$MONITOR" 2>&1 </dev/null) || STATUS=$?

if (( STATUS != 0 )); then
    LEVEL="CRITIQUE"
elif grep -Eq 'Bilan : 0 critique\(s\), 0 avertissement\(s\)' <<< "$REPORT"; then
    LEVEL="OK"
else
    LEVEL="AVERTISSEMENT"
fi

SIGNATURE=$(printf '%s\n' "$LEVEL" \
    "$(grep -Ei 'critique|warning|avertissement' <<< "$REPORT" || true)" |
    sha256sum | cut -d' ' -f1)

FILE="$STATE/notification-state"
PREVIOUS="OK"
OLD_SIGNATURE=""
LAST=0

if [ -s "$FILE" ]; then
    mapfile -t DATA < "$FILE"
    PREVIOUS="${DATA[0]:-OK}"
    OLD_SIGNATURE="${DATA[1]:-}"
    LAST="${DATA[2]:-0}"
fi

NOW=$(date +%s)
SEND=0

if [ "$LEVEL" != "$PREVIOUS" ]; then
    SEND=1
elif [ "$LEVEL" != OK ] &&
     [ "$SIGNATURE" != "$OLD_SIGNATURE" ]; then
    SEND=1
elif [ "$LEVEL" != OK ] &&
     (( NOW - LAST >= 86400 )); then
    SEND=1
fi

if (( SEND == 1 )); then
    SUBJECT="[ENTRAIDE] $LEVEL"

    if [ "$LEVEL" = OK ]; then
        SUBJECT="[ENTRAIDE] RETABLISSEMENT"
    fi

    printf '%s\n\n%s\n' "$(date -Is)" "$REPORT" |
        bash "$SENDER" "$SUBJECT"

    LAST="$NOW"
    echo "Notification envoyee : $LEVEL"
else
    echo "Aucune nouvelle notification : $LEVEL"
fi

TMP=$(mktemp "$STATE/.notification.XXXXXX")

printf '%s\n%s\n%s\n' \
    "$LEVEL" "$SIGNATURE" "$LAST" > "$TMP"

mv "$TMP" "$FILE"
