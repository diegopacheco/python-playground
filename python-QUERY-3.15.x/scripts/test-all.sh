#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require uv
require uvx

log "tests started"
PYTHONPATH=src uv run python -m unittest discover -s tests -v || fail "unit tests failed"
uvx ty check || fail "type check failed"
log "tests passed"
