#!/usr/bin/env bash

set -Eeuo pipefail

# shellcheck source=common.sh
source "${AUROLOOP_ASSET_DIR:-/opt/auroloop/single-container}/common.sh"

service="${1:-}"

case "${service}" in
  postgres)
    postgres_bindir="${POSTGRES_BINDIR:-/usr/lib/postgresql/15/bin}"
    exec "${postgres_bindir}/postgres" -D "${PGDATA:-/data/postgres}"
    ;;
  valkey-0 | valkey-1 | valkey-2)
    index="${service##*-}"
    port="$((17000 + index))"
    exec valkey-server "${AUROLOOP_RUNTIME_DIR}/valkey/${port}.conf"
    ;;
  rabbitmq)
    exec /opt/rabbitmq/sbin/rabbitmq-server
    ;;
  falkordb)
    exec /opt/falkordb/redis-server "${AUROLOOP_RUNTIME_DIR}/falkordb.conf"
    ;;
  *)
    fatal "unknown bundled service: ${service:-<empty>}"
    ;;
esac
