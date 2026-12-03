#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$HOME/backups/entraide/automatiques"
STAMP="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$DEST"
chmod 700 "$DEST"

exec 9>"$DEST/.backup.lock"
flock -n 9 || {
    echo "Une sauvegarde est deja en cours."
    exit 1
}

TMP="$(mktemp -d "$DEST/.tmp-XXXXXXXX")"
trap 'rm -rf -- "$TMP"' EXIT

cd "$ROOT"

echo "[1/4] Sauvegarde PostgreSQL"

docker compose exec -T db pg_dump \
    -U entraide -d entraide -Fc \
    > "$TMP/database.dump"

echo "[2/4] Sauvegarde des fichiers"

tar -czf "$TMP/uploads.tar.gz" uploads

echo "[3/4] Verification des archives"

docker compose exec -T db pg_restore \
    --file=/dev/null < "$TMP/database.dump"

tar -tzf "$TMP/uploads.tar.gz" > /dev/null

echo "[4/4] Calcul des empreintes SHA-256"

(
    cd "$TMP"
    sha256sum database.dump uploads.tar.gz > SHA256SUMS
    sha256sum -c SHA256SUMS
)

test ! -e "$DEST/$STAMP"
mv -- "$TMP" "$DEST/$STAMP"

echo "Sauvegarde terminee : $DEST/$STAMP"
