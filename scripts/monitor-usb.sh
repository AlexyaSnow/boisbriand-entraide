#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C

USB="/mnt/entraide-backup"
UUID="1f4b673d-576b-439d-b988-7a351a0718e5"

if ! mountpoint -q "$USB"; then
    echo "CRITIQUE : support USB absent"
    exit 2
fi

if [ "$(findmnt -n -o UUID --target "$USB")" != "$UUID" ]; then
    echo "CRITIQUE : support USB incorrect"
    exit 2
fi

RESULT=$(systemctl show entraide-backup-usb.service \
    -p Result --value)

if [ "$RESULT" != "success" ]; then
    echo "CRITIQUE : service USB en echec"
    exit 2
fi

USAGE=$(df -P "$USB" | awk 'NR==2 {gsub(/%/,"",$5); print $5}')

if [ "$USAGE" -ge 90 ]; then
    echo "CRITIQUE : USB utilise a ${USAGE}%"
    exit 2
fi

INVENTORY=$(timeout 30 rclone lsf entraide-usb: \
    --dirs-only </dev/null) || {
    echo "CRITIQUE : inventaire USB inaccessible"
    exit 2
}

LATEST=$(printf '%s\n' "$INVENTORY" |
    sed 's:/$::' |
    grep -E '^[0-9]{8}-[0-9]{6}$' |
    sort | tail -n 1) || true

if [ -z "$LATEST" ]; then
    echo "CRITIQUE : aucune sauvegarde USB"
    exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

FRESH_STATUS=0
FRESH_REPORT="$(python3 "$SCRIPT_DIR/fraicheur.py" \
    "$LATEST")" || FRESH_STATUS=$?

if (( FRESH_STATUS >= 2 )); then
    echo "CRITIQUE : USB $FRESH_REPORT"
    exit 2
fi

if (( FRESH_STATUS == 1 || USAGE >= 80 )); then
    echo "AVERTISSEMENT : USB=${USAGE}% $FRESH_REPORT"
    exit 1
fi

echo "OK : USB=${USAGE}% $FRESH_REPORT"
