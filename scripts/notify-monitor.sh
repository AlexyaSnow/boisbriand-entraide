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

NOW=$(date +%s)
DAY=$(date +%F)
HOUR=$(date +%H)

STATUS=0
REPORT=$(bash "$MONITOR" 2>&1 </dev/null) || STATUS=$?

if (( STATUS != 0 )) ||
   grep -Eqi '^[[:space:]]*(CRITICAL|CRITIQUE)[[:space:]]*:' <<< "$REPORT"; then
    LEVEL="CRITIQUE"
elif grep -Eq 'Bilan : 0 critique\(s\), 0 avertissement\(s\)' <<< "$REPORT"; then
    LEVEL="OK"
else
    LEVEL="AVERTISSEMENT"
fi

SIGNATURE=$(
    {
        printf '%s\n' "$LEVEL"
        grep -Ei '^[[:space:]]*(CRITICAL|CRITIQUE)[[:space:]]*:' \
            <<< "$REPORT" || true
    } | LC_ALL=C sort -u | sha256sum | cut -d' ' -f1
)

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

[[ "$LAST" =~ ^[0-9]+$ ]] || LAST=0

send_report() {
    printf '%s\n\n%s\n' "$(date -Is)" "$REPORT" |
        bash "$SENDER" "$1"
}

if [ "$LEVEL" = CRITIQUE ]; then
    if [ "$PREVIOUS" != CRITIQUE ] ||
       [ "$SIGNATURE" != "$OLD_SIGNATURE" ] ||
       (( NOW - LAST >= 21600 )); then

        send_report "[ENTRAIDE] CRITIQUE"
        LAST="$NOW"
    fi
elif [ "$PREVIOUS" = CRITIQUE ] ||
     { [ "$PREVIOUS" = AVERTISSEMENT ] &&
       [ "$LEVEL" = OK ]; }; then

    send_report "[ENTRAIDE] RETABLISSEMENT - $LEVEL"
    LAST="$NOW"
fi

TMP=$(mktemp "$STATE/.notification.XXXXXX")
printf '%s\n%s\n%s\n' \
    "$LEVEL" "$SIGNATURE" "$LAST" > "$TMP"
mv "$TMP" "$FILE"

DIGEST="$STATE/notification-digest-day"
HISTORY="$STATE/notification-events"

if [ "$LEVEL" = AVERTISSEMENT ] ||
   grep -Eqi '^[[:space:]]*(WARNING|WARN|AVERTISSEMENT)[[:space:]]*:' <<< "$REPORT"; then
    WARNING=$(grep -Ei '^[[:space:]]*(WARNING|WARN|AVERTISSEMENT)[[:space:]]*:' \
        <<< "$REPORT" || true)

    [ -n "$WARNING" ] || WARNING="Avertissement detecte"

    while IFS= read -r LINE; do
        [ -n "$LINE" ] || continue
        if ! grep -Fxq -- "$LINE" "$HISTORY" 2>/dev/null; then
            printf '%s\n' "$LINE" >> "$HISTORY"
        fi
    done <<< "$WARNING"
fi

LAST_DAY=""
[ ! -f "$DIGEST" ] || LAST_DAY=$(cat "$DIGEST")

if (( 10#$HOUR >= 7 )) && [ "$LAST_DAY" != "$DAY" ]; then
    {
        printf 'Resume quotidien Entraide - %s\n\n' "$DAY"
        printf 'Etat actuel : %s\n\n' "$LEVEL"
        printf '%s\n' "$REPORT"
        printf '\nAvertissements collectes :\n'
        if [ -s "$HISTORY" ]; then
            cat "$HISTORY"
        else
            printf 'Aucun\n'
        fi
    } | bash "$SENDER" "[ENTRAIDE] RESUME QUOTIDIEN"

    TMP=$(mktemp "$STATE/.digest.XXXXXX")
    printf '%s\n' "$DAY" > "$TMP"
    mv "$TMP" "$DIGEST"
    : > "$HISTORY"
fi

echo "Notification policy : $LEVEL"
