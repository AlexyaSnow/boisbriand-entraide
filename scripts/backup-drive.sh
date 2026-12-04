#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

ROOT="$HOME/backups/entraide/automatiques"
STATE="$HOME/.local/state/entraide"
REMOTE="entraide-drive-crypt:"

mkdir -p "$STATE"

exec 9>"$ROOT/.backup-drive.lock"
flock -n 9 || {
    echo "Une sauvegarde distante est deja active"
    exit 1
}

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
trap 'echo "ECHEC sauvegarde distante ligne $LINENO" >&2' ERR

SOURCE=$(find "$ROOT" -mindepth 1 -maxdepth 1 \
    -type d -name '20??????-??????' | sort | tail -n 1)

test -n "$SOURCE"
NAME=$(basename "$SOURCE")

for FILE in database.dump uploads.tar.gz SHA256SUMS; do
    test -s "$SOURCE/$FILE"
done

(
    cd "$SOURCE"
    sha256sum -c SHA256SUMS
)

timeout 600s rclone copy "$SOURCE" "$REMOTE$NAME" \
    --immutable \
    --transfers 2 \
    --checkers 4 \
    --retries 3 \
    --low-level-retries 5 \
    --contimeout 15s \
    --timeout 60s \
    --log-level INFO </dev/null

timeout 600s rclone copy "$REMOTE$NAME" "$WORK" \
    --retries 3 \
    --contimeout 15s \
    --timeout 60s </dev/null

for FILE in database.dump uploads.tar.gz SHA256SUMS; do
    cmp "$SOURCE/$FILE" "$WORK/$FILE"
done

(
    cd "$WORK"
    sha256sum -c SHA256SUMS
)

MARKER=$(mktemp "$STATE/.drive-success.XXXXXX")

printf '%s\n%s\n' "$NAME" "$(date +%s)" > "$MARKER"

mv "$MARKER" "$STATE/drive-success"

echo "OK : sauvegarde Google Drive verifiee : $NAME"
