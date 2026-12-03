#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

USB="/mnt/entraide-backup"
UUID="1f4b673d-576b-439d-b988-7a351a0718e5"
ROOT="$HOME/backups/entraide/automatiques"
REMOTE="entraide-usb:"

trap 'echo "ERREUR : sauvegarde USB, ligne $LINENO" >&2' ERR

exec 9>"$ROOT/.backup-usb.lock"
flock -n 9 || {
    echo "Transfert deja en cours" >&2
    exit 1
}

check_usb() {
    mountpoint -q "$USB" &&
    test "$(findmnt -n -o UUID --target "$USB")" = "$UUID"
}

if ! check_usb; then
    echo "ERREUR : support USB absent ou incorrect" >&2
    exit 2
fi

SOURCE=$(find "$ROOT" -mindepth 1 -maxdepth 1 \
    -type d -name '20??????-??????' |
    sort | tail -n 1)

test -n "$SOURCE"
NAME=$(basename "$SOURCE")

for FILE in database.dump uploads.tar.gz SHA256SUMS; do
    test -s "$SOURCE/$FILE"
done

echo "Sauvegarde selectionnee : $NAME"

(cd "$SOURCE" && sha256sum -c SHA256SUMS)

check_usb

rclone copy "$SOURCE" "$REMOTE$NAME" \
    --ignore-times \
    --transfers 2 \
    --checkers 4 \
    --retries 3 \
    --low-level-retries 5 \
    --contimeout 15s \
    --timeout 60s \
    --log-level INFO

check_usb

VERIFY=$(mktemp -d)
trap 'rm -rf -- "$VERIFY"' EXIT

rclone copy "$REMOTE$NAME" "$VERIFY" \
    --transfers 2 \
    --retries 3 \
    --timeout 60s

cmp "$SOURCE/SHA256SUMS" "$VERIFY/SHA256SUMS"

(cd "$VERIFY" && sha256sum -c SHA256SUMS)

cmp "$SOURCE/database.dump" "$VERIFY/database.dump"
cmp "$SOURCE/uploads.tar.gz" "$VERIFY/uploads.tar.gz"

check_usb
sync -f "$USB"

echo "SUCCES : sauvegarde USB chiffree et verifiee : $NAME"
