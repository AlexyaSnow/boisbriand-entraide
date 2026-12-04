#!/usr/bin/env bash
set -Eeuo pipefail

STATE="${ENTRAIDE_STATE_DIR:-$HOME/.local/state/entraide}"
MARKER="$STATE/drive-success"

if [ ! -s "$MARKER" ]; then
    echo "Google Drive : aucune sauvegarde verifiee"
    exit 2
fi

mapfile -t DATA < "$MARKER"

NAME="${DATA[0]:-}"
STAMP="${DATA[1]:-}"

if [[ ! "$NAME" =~ ^[0-9]{8}-[0-9]{6}$ ]] ||
   [[ ! "$STAMP" =~ ^[0-9]{1,12}$ ]]; then
    echo "Google Drive : marqueur invalide"
    exit 2
fi

NOW=$(date +%s)

if (( STAMP > NOW )); then
    echo "Google Drive : horodatage invalide"
    exit 2
fi

AGE=$(( (NOW - STAMP) / 3600 ))

if (( AGE >= 48 )); then
    echo "Google Drive : sauvegarde critique, age=${AGE}h"
    exit 2
elif (( AGE >= 26 )); then
    echo "Google Drive : sauvegarde ancienne, age=${AGE}h"
    exit 1
fi

if [ "${ENTRAIDE_TEST_MODE:-0}" != 1 ]; then
    RESULT=$(systemctl show entraide-backup-drive.service \
        --property=Result --value)

    if [ "$RESULT" != success ]; then
        echo "Google Drive : dernier service en echec"
        exit 2
    fi
fi

echo "OK : Google Drive=$NAME age=${AGE}h"
