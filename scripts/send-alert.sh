#!/usr/bin/env bash
set -Eeuo pipefail

CONFIG="$HOME/.config/entraide"
FROM=$(cat "$CONFIG/mail-from")
TO=$(cat "$CONFIG/mail-to")
SUBJECT="${1:-Notification Entraide}"

{
    printf 'From: %s\n' "$FROM"
    printf 'To: %s\n' "$TO"
    printf 'Subject: %s\n' "$SUBJECT"
    printf 'Date: %s\n' "$(date -R)"
    printf 'MIME-Version: 1.0\n'
    printf 'Content-Type: text/plain; charset=UTF-8\n\n'
    cat
} | timeout 60s msmtp --account=entraide -- "$TO"
