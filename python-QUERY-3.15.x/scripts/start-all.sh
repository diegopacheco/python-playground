#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require uv
port="$(service_port app)"

log "starting"
if port_up "$port"; then
  log "app already running"
else
  start_bg app "$ROOT" env PORT="$port" uv run src/main.py
  wait_port_up "$port" 60 || fail "app did not open port $port, see $LOGS/app.log"
fi
log "app up on $(service_url app)"

"$SCRIPTS/status.sh"

log "links"
for name in $(service_names); do
  printf "%-14s %s\n" "$name" "$(service_url "$name")"
done
