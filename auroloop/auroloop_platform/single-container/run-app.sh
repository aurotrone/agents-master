#!/usr/bin/env bash

set -Eeuo pipefail

# shellcheck source=common.sh
source "${AUROLOOP_ASSET_DIR:-/opt/auroloop/single-container}/common.sh"

name="${1:-application}"
shift || true
(($# > 0)) || fatal "no command supplied for ${name}"

wait_for_ready_file
log "starting ${name}"
export HOME="${AUROLOOP_HOME:-/data/home}"
export XDG_CACHE_HOME="${AUROLOOP_CACHE_DIR:-/data/cache/backend}"
exec "$@"
