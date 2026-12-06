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

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

FRESH_STATUS=0
FRESH_REPORT="$(python3 "$SCRIPT_DIR/fraicheur.py" \
    "$NAME" "$STAMP")" || FRESH_STATUS=$?

if [ "${ENTRAIDE_TEST_MODE:-0}" != 1 ]; then
    RESULT=$(systemctl show entraide-backup-drive.service \
        --property=Result --value)

    if [ "$RESULT" != success ]; then
        echo "Google Drive : dernier service en echec"
        exit 2
    fi
fi

case "$FRESH_STATUS" in
    0) echo "OK : Google Drive $FRESH_REPORT" ;;
    1) echo "Google Drive : avertissement $FRESH_REPORT"; exit 1 ;;
    *) echo "Google Drive : critique $FRESH_REPORT"; exit 2 ;;
esac
