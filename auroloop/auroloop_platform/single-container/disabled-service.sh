#!/usr/bin/env bash

set -Eeuo pipefail

# shellcheck source=common.sh
source "${AUROLOOP_ASSET_DIR:-/opt/auroloop/single-container}/common.sh"

log "${1:-optional service} is disabled by configuration"
exec sleep infinity
