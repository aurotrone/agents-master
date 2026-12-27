#!/usr/bin/env bash

set -Eeuo pipefail

readonly AUROLOOP_RUNTIME_DIR="${AUROLOOP_RUNTIME_DIR:-/run/auroloop}"
readonly AUROLOOP_READY_FILE="${AUROLOOP_READY_FILE:-${AUROLOOP_RUNTIME_DIR}/ready}"
readonly AUROLOOP_RUNTIME_ENV="${AUROLOOP_RUNTIME_ENV:-/data/config/runtime.env}"
readonly AUROLOOP_ASSET_DIR="${AUROLOOP_ASSET_DIR:-/opt/auroloop/single-container}"
readonly AUROLOOP_BACKEND_DIR="${AUROLOOP_BACKEND_DIR:-/app/auroloop_platform/backend}"
readonly AUROLOOP_FRONTEND_DIR="${AUROLOOP_FRONTEND_DIR:-/app/frontend}"
readonly AUROLOOP_INTERNAL_HEALTH_PATH=/health_check
readonly AUROLOOP_WEBSOCKET_PORT=8001
readonly AUROLOOP_EXECUTION_MANAGER_PORT=8002
readonly AUROLOOP_EXECUTION_SCHEDULER_PORT=8003
readonly AUROLOOP_DATABASE_API_PORT=8005
readonly AUROLOOP_AGENT_API_PORT=8006
readonly AUROLOOP_NOTIFICATION_SERVICE_PORT=8007
readonly AUROLOOP_COPILOT_EXECUTOR_PORT=8008
readonly AUROLOOP_PLATFORM_LINKING_SERVICE_PORT=8009
readonly AUROLOOP_COPILOT_CHAT_BRIDGE_PORT=8010
readonly AUROLOOP_BATCH_EXECUTOR_PORT=8011
readonly AUROLOOP_SWAP_CREDENTIAL_SERVICE_PORT=8012

log() {
  printf '%s [single-container] %s\n' "$(date -u +'%Y-%m-%dT%H:%M:%SZ')" "$*"
}

fatal() {
  log "ERROR: $*" >&2
  exit 1
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || fatal "required command is missing: $1"
}

validate_legacy_auth() {
  case "${AUROLOOP_ENABLE_LEGACY_AUTH:-false}" in
    true)
      if [[ -n "${JWT_VERIFY_KEY:-}" && -n "${SUPABASE_JWT_SECRET:-}" && \
        "${JWT_VERIFY_KEY}" != "${SUPABASE_JWT_SECRET}" ]]; then
        fatal "JWT_VERIFY_KEY and SUPABASE_JWT_SECRET must match during legacy auth migration"
      fi
      local legacy_secret="${JWT_VERIFY_KEY:-${SUPABASE_JWT_SECRET:-}}"
      ((${#legacy_secret} >= 32)) || \
        fatal "legacy auth requires a shared secret of at least 32 characters"
      JWT_VERIFY_KEY="${legacy_secret}"
      SUPABASE_JWT_SECRET="${legacy_secret}"
      export JWT_VERIFY_KEY SUPABASE_JWT_SECRET
      log "legacy symmetric JWT verification is explicitly enabled"
      ;;
    false | "")
      if [[ -n "${JWT_VERIFY_KEY:-}" || -n "${SUPABASE_JWT_SECRET:-}" ]]; then
        fatal "legacy JWT secrets were supplied; remove them or explicitly set AUROLOOP_ENABLE_LEGACY_AUTH=true"
      fi
      JWT_VERIFY_KEY=''
      SUPABASE_JWT_SECRET=''
      export JWT_VERIFY_KEY SUPABASE_JWT_SECRET
      ;;
    *)
      fatal "AUROLOOP_ENABLE_LEGACY_AUTH must be true or false"
      ;;
  esac
}

load_runtime_config() {
  [[ -f "${AUROLOOP_RUNTIME_ENV}" ]] || fatal "missing runtime config: ${AUROLOOP_RUNTIME_ENV}"
  while IFS= read -r line || [[ -n "${line}" ]]; do
    [[ -z "${line}" || "${line}" == \#* ]] && continue
    local name="${line%%=*}"
    local value="${line#*=}"
    [[ "${name}" != "${line}" ]] || fatal "malformed runtime config entry"
    case "${name}" in
      AUROLOOP_RUNTIME_CONFIG_VERSION | POSTGRES_PASSWORD | RABBITMQ_DEFAULT_USER | RABBITMQ_DEFAULT_PASS | REDIS_PASSWORD | BETTER_AUTH_SECRET | ENCRYPTION_KEY | UNSUBSCRIBE_SECRET_KEY | GRAPHITI_FALKORDB_PASSWORD | INTERNAL_API_KEY | BAN_RECORD_HASH_KEY | VAPID_PRIVATE_KEY | VAPID_PUBLIC_KEY)
        export "${name}=${value}"
        ;;
      *)
        fatal "unknown key in runtime config: ${name}"
        ;;
    esac
  done <"${AUROLOOP_RUNTIME_ENV}"
}

wait_for_ready_file() {
  local timeout="${AUROLOOP_STARTUP_TIMEOUT:-600}"
  local elapsed=0
  while [[ ! -f "${AUROLOOP_READY_FILE}" ]]; do
    ((elapsed < timeout)) || fatal "startup did not complete within ${timeout}s"
    sleep 1
    ((elapsed += 1))
  done
}

run_as() {
  local user="$1"
  shift
  runuser --user "${user}" -- "$@"
}

run_rabbitmq_cli() {
  run_as rabbitmq /usr/bin/env -i \
    PATH=/opt/rabbitmq/sbin:/opt/erlang/bin:/opt/openssl/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    HOME=/data/rabbitmq \
    LANG=C.UTF-8 \
    RABBITMQ_NODENAME=rabbit@localhost \
    ERL_EPMD_ADDRESS=127.0.0.1 \
    "$@"
}
