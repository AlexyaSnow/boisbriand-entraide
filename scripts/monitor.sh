#!/usr/bin/env bash

set -Eeuo pipefail




ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

ERRORS=0
WARNINGS=0

critical() {
    echo "CRITICAL: $*"
    ERRORS=$((ERRORS + 1))
}

warning() {
    echo "WARNING: $*"
    WARNINGS=$((WARNINGS + 1))
}

# Verification applicative PostgreSQL
if ! curl -fsS --max-time 10 \
    http://127.0.0.1:3000/api/health >/dev/null; then
    critical "Endpoint PostgreSQL indisponible"
fi

for service in entraide cloudflared docker; do
    if ! systemctl is-active --quiet "$service"; then
        critical "Service $service inactif"
    fi
done

if ! timeout 15 docker compose exec -T db \
    pg_isready -U entraide -d entraide \
    </dev/null >/dev/null 2>&1; then
    critical "PostgreSQL indisponible"
fi

if ! curl -fsS --max-time 15 \
    http://127.0.0.1:3000/ \
    -o /dev/null; then
    critical "Next.js local indisponible"
fi

if ! curl -fsS --max-time 20 \
    https://entraideboisbriand.com \
    -o /dev/null; then
    warning "Site public inaccessible depuis le Pi"
fi

DISK="$(df -P / | awk 'NR==2 {gsub(/%/,"",$5); print $5}')"

if (( DISK >= 90 )); then
    critical "Disque utilise a ${DISK}%"
elif (( DISK >= 80 )); then
    warning "Disque utilise a ${DISK}%"
fi

MEM="$(awk '
/^MemTotal:/ {total=$2}
/^MemAvailable:/ {available=$2}
END {printf "%d", 100*(total-available)/total}
' "${ENTRAIDE_MEMINFO_FILE:-/proc/meminfo}")"

if (( MEM >= 95 )); then
    critical "Memoire utilisee a ${MEM}%"
elif (( MEM >= 85 )); then
    warning "Memoire utilisee a ${MEM}%"
fi

THERMAL_FILE="${ENTRAIDE_THERMAL_FILE:-/sys/class/thermal/thermal_zone0/temp}"
TEMP="N/D"

if RAW_TEMP="$(cat "$THERMAL_FILE" 2>/dev/null)" &&
   [[ "$RAW_TEMP" =~ ^-?[0-9]{1,6}$ ]]; then

    TEMP="$(awk -v value="$RAW_TEMP" 'BEGIN {print int(value/1000)}')"

    if (( TEMP >= 80 )); then
        critical "Temperature CPU : ${TEMP} C"
    elif (( TEMP >= 70 )); then
        warning "Temperature CPU : ${TEMP} C"
    fi
else
    warning "Temperature CPU indisponible"
fi

DEST="$HOME/backups/entraide/automatiques"

LATEST="$(find "$DEST" -mindepth 1 -maxdepth 1 \
    -type d -name '20??????-??????' | sort | tail -n 1)"

if [[ -z "$LATEST" || ! -s "$LATEST/SHA256SUMS" ||
      ! -s "$LATEST/database.dump" ||
      ! -s "$LATEST/uploads.tar.gz" ]]; then
    critical "Sauvegarde valide non trouvee"
else
    if ! (
        cd "$LATEST"
        sha256sum --status -c SHA256SUMS
    ); then
        critical "Integrite de la sauvegarde compromise"
    fi

    FRESH_STATUS=0
    FRESH_REPORT="$(python3 "$ROOT/scripts/fraicheur.py" \
        "$(basename "$LATEST")")" || FRESH_STATUS=$?

    case "$FRESH_STATUS" in
        0) echo "OK : sauvegarde locale $FRESH_REPORT" ;;
        1) warning "Sauvegarde locale : $FRESH_REPORT" ;;
        *) critical "Sauvegarde locale : $FRESH_REPORT" ;;
    esac

fi

# Surveillance du stockage USB
USB_STATUS=0
USB_REPORT="$(bash "$ROOT/scripts/monitor-usb.sh" </dev/null 2>&1)" || USB_STATUS=$?

case "$USB_STATUS" in
    0) echo "$USB_REPORT" ;;
    1) warning "$USB_REPORT" ;;
    2) critical "$USB_REPORT" ;;
    *) critical "Erreur inattendue du moniteur USB : $USB_STATUS - $USB_REPORT" ;;
esac

echo "Disque=${DISK}% RAM=${MEM}% CPU=${TEMP}C"

DRIVE_STATUS=0
DRIVE_REPORT="$(bash "$ROOT/scripts/monitor-drive.sh" </dev/null 2>&1)" || DRIVE_STATUS=$?

case "$DRIVE_STATUS" in
    0) echo "$DRIVE_REPORT" ;;
    1) warning "$DRIVE_REPORT" ;;
    2) critical "$DRIVE_REPORT" ;;
    *) critical "Google Drive : erreur du moniteur" ;;
esac

echo "Bilan : $ERRORS critique(s), $WARNINGS avertissement(s)"

if (( ERRORS > 0 )); then
    exit 1
fi

exit 0
