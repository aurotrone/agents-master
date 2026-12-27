# syntax=docker/dockerfile:1.7@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e

# Build the relocatable frontend on glibc so its standalone native modules can
# be copied into the Debian appliance image. Browser-facing service URLs are
# intentionally same-origin paths; the in-container reverse proxy decides
# where they land at runtime.
FROM node:24.22.1-bookworm-slim@sha256:55fb5f5a527ea2c5c4a95f963e48ef90aa38c7b346054fdc8ee9957a2b55d205 AS frontend

WORKDIR /app
RUN corepack enable

COPY auroloop_platform/frontend/package.json auroloop_platform/frontend/pnpm-lock.yaml ./
COPY auroloop_platform/frontend/patches ./patches
RUN --mount=type=cache,target=/root/.local/share/pnpm \
    pnpm install --frozen-lockfile

COPY auroloop_platform/frontend/ ./

ARG NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS=""

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    NEXT_PUBLIC_AGPT_SERVER_URL=/_agpt/api \
    NEXT_PUBLIC_AGPT_WS_SERVER_URL=/_agpt/ws \
    NEXT_PUBLIC_FRONTEND_BASE_URL="" \
    NEXT_PUBLIC_APP_ENV=local \
    NEXT_PUBLIC_BEHAVE_AS=LOCAL \
    NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS=${NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS} \
    NEXT_PUBLIC_SOURCEMAPS=false \
    NEXT_PUBLIC_TURNSTILE=disabled \
    NEXT_PUBLIC_VAPID_PUBLIC_KEY="" \
    BETTER_AUTH_SECRET=build-only-placeholder-not-used-at-runtime \
    DATABASE_URL="postgresql:///postgres?host=%2Frun%2Fpostgresql&user=auroloop_frontend"

# `pnpm build` sets the build's heap cap itself (16 GiB, through cross-env in
# package.json), so a NODE_OPTIONS cap here never took effect. A lower cap
# doesn't get the build under 8 GiB either; see "Requirements" in
# docs/platform/single-container.md.
RUN pnpm run generate:api \
    && pnpm build \
    && rm -f .env .env.local .env.production

FROM node:24.22.1-bookworm-slim@sha256:55fb5f5a527ea2c5c4a95f963e48ef90aa38c7b346054fdc8ee9957a2b55d205 AS node-runtime

ARG NPM_VERSION=12.0.2
RUN npm install --global "npm@${NPM_VERSION}" \
    && npm cache clean --force

# RabbitMQ's official image ships a self-contained Erlang/OpenSSL runtime.
# Pin the current supported 4.1.x patch by its multi-platform manifest.
FROM rabbitmq:4.3.6@sha256:3e5cc23235b0eb850f604e8ace10d9a9b6d05be3e36730e53522ee9ead707a9e AS rabbitmq

# FalkorDB provides the Graphiti memory store. Copy only the server and module;
# its browser UI is not part of the appliance image.
# Ahead of infra's 4.12.5 until every FalkorDB pin and the Redis license bundle move together (OPEN-3746, #16224).
FROM falkordb/falkordb-server:v4.20.1@sha256:8b676c2e72271f5d06541136eb214b0db50180636cc86f7ee38d63287e9b8d13 AS falkordb

# auroloop-backend is supplied by Docker Bake from the existing backend
# Dockerfile's server target. The appliance takes only Auroloop's code from it
# (what the server target adds on top of server-base), so drop the dependency
# venv that server-base already provides.
FROM auroloop-backend AS backend-code

RUN rm -rf /app/auroloop_platform/backend/.venv

# auroloop-backend-base is supplied by Docker Bake from the backend Dockerfile's
# server-base target: the backend image before Auroloop's code is added. The
# appliance stacks its own dependencies on it and adds the code last, so a new
# commit only rebuilds and re-stores the code layers. This keeps the backend
# image contract independent from the opt-in single-container distribution.
FROM auroloop-backend-base AS single-container

# The normal backend image stores generated Prisma engines under root's cache.
# Appliance services run unprivileged, so relocate those inherited engines to a
# traversable path without changing the backend image used by cloud deployments.
RUN install -d -m 0755 /opt/prisma-python \
    && cp -a /root/.cache/prisma-python/binaries /opt/prisma-python/binaries \
    && set -- /opt/prisma-python/binaries/*/*/node_modules/prisma/build/index.js \
    && test "$#" -eq 1 \
    && prisma_cli="$1" \
    && test -f "${prisma_cli}" \
    && prisma_node_modules="${prisma_cli%/prisma/build/index.js}" \
    && set -- "${prisma_node_modules}"/prisma/query-engine-* \
    && test "$#" -eq 1 \
    && query_engine="$1" \
    && test -f "${query_engine}" \
    && test -x "${query_engine}" \
    && ln -s "${prisma_node_modules}" /opt/prisma-python/binaries/node_modules \
    && ln -s "${query_engine}" /opt/prisma-python/query-engine

ENV DEBIAN_FRONTEND=noninteractive

# APT_REFRESH is part of the cache key of every RUN after it, so a new value
# re-runs the package install below and security fixes reach the image instead
# of staying behind a cached layer. CI passes the key from
# .github/scripts/apt_refresh.py, which changes once a day and whenever Debian
# publishes security updates.
ARG APT_REFRESH

# Block service auto-start during package installation; Supervisor owns every
# daemon at runtime. PostgreSQL comes from PGDG to retain PG15 parity on Debian
# 13, while Valkey comes from Debian's security-maintained BSD build.
# Persistent volume ownership must remain stable across package upgrades.
# Pre-create the accounts with the IDs used by the first image release; fail
# the build rather than silently shifting them if the base ever claims an ID.
RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
    && chmod 0755 /usr/sbin/policy-rc.d \
    && groupadd --system --gid 102 postgres \
    && useradd --system --uid 100 --gid postgres --home-dir /var/lib/postgresql --shell /bin/bash postgres \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        gnupg \
        postgresql-common \
    && install -d -m 0755 /etc/apt/keyrings \
    && curl -fsSL https://www.postgresql.org/media/keys/ACCC4CF8.asc \
        | gpg --dearmor -o /etc/apt/keyrings/postgresql.gpg \
    && printf 'deb [signed-by=/etc/apt/keyrings/postgresql.gpg] https://apt.postgresql.org/pub/repos/apt trixie-pgdg main\n' \
        > /etc/apt/sources.list.d/pgdg.list \
    && printf 'create_main_cluster = false\n' > /etc/postgresql-common/createcluster.conf \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        bash \
        libgomp1 \
        netcat-openbsd \
        nginx \
        openssl \
        postgresql-15 \
        postgresql-client-15 \
        postgresql-15-pgvector \
        procps \
        supervisor \
        tini \
        util-linux \
        valkey-server \
        valkey-tools \
    && rm -f /usr/sbin/policy-rc.d \
        /etc/ssl/private/ssl-cert-snakeoil.key \
        /etc/ssl/certs/ssl-cert-snakeoil.pem \
    && find /etc/ssl/certs -maxdepth 1 -type l \
        -lname '*ssl-cert-snakeoil.pem' -delete \
    && test ! -e /etc/ssl/private/ssl-cert-snakeoil.key \
    && test ! -e /etc/ssl/certs/ssl-cert-snakeoil.pem \
    && test -x /usr/bin/setpriv \
    && test -z "$(find /etc/ssl/certs -maxdepth 1 -type l \
        -lname '*ssl-cert-snakeoil.pem' -print -quit)" \
    && rm -rf /var/lib/apt/lists/* /var/lib/postgresql/15/main

# Node 24 is required by the frontend. Backend Prisma and agent-browser also
# use this binary through PATH; their npm packages remain from server-base.
COPY --from=frontend /usr/local/bin/node /usr/local/bin/node
COPY --from=frontend /usr/local/LICENSE /usr/share/licenses/nodejs/LICENSE
RUN rm -rf /usr/lib/node_modules/npm
COPY --from=node-runtime /usr/local/lib/node_modules/npm /usr/lib/node_modules/npm

# RabbitMQ + Erlang runtime and their bundled third-party license files.
COPY --from=rabbitmq /opt/erlang /opt/erlang
COPY --from=rabbitmq /opt/openssl /opt/openssl
COPY --from=rabbitmq /opt/rabbitmq /opt/rabbitmq

# FalkorDB server only (no bundled Browser UI).
COPY --from=falkordb /usr/local/bin/redis-server /opt/falkordb/redis-server
COPY --from=falkordb /var/lib/falkordb/bin/falkordb.so /opt/falkordb/falkordb.so

# Runtime orchestration, proxy, health tooling, and database compatibility shim.
COPY auroloop_platform/single-container/bootstrap.sh \
     auroloop_platform/single-container/common.sh \
     auroloop_platform/single-container/disabled-service.sh \
     auroloop_platform/single-container/entrypoint.sh \
     auroloop_platform/single-container/fatal_listener.py \
     auroloop_platform/single-container/healthcheck.sh \
     auroloop_platform/single-container/probe.py \
     auroloop_platform/single-container/promote-admin.sh \
     auroloop_platform/single-container/run-app.sh \
     auroloop_platform/single-container/run-frontend.sh \
     auroloop_platform/single-container/run-optional-app.sh \
     auroloop_platform/single-container/run-service.sh \
     auroloop_platform/single-container/runtime_config.py \
     auroloop_platform/single-container/watchdog.sh \
     /opt/auroloop/single-container/
COPY auroloop_platform/single-container/nginx /opt/auroloop/single-container/nginx
COPY auroloop_platform/single-container/python /opt/auroloop/single-container/python
COPY auroloop_platform/single-container/rabbitmq /opt/auroloop/single-container/rabbitmq
COPY auroloop_platform/single-container/supervisor /opt/auroloop/single-container/supervisor
COPY auroloop_platform/db/init/00-init.sql /opt/auroloop/single-container/00-init.sql
COPY auroloop_platform/LICENSE.md /usr/share/licenses/auroloop-platform/LICENSE.md
COPY auroloop_platform/single-container/licenses/FalkorDB-SSPL-1.0.txt /usr/share/licenses/falkordb/SSPL-1.0.txt
COPY auroloop_platform/single-container/licenses/FalkorDB-SOURCE.txt /usr/share/licenses/falkordb/SOURCE.txt
COPY auroloop_platform/single-container/licenses/Redis-LICENSE.txt /usr/share/licenses/redis/LICENSE.txt
COPY auroloop_platform/single-container/licenses/Redis-REDISCONTRIBUTIONS.txt /usr/share/licenses/redis/REDISCONTRIBUTIONS.txt
COPY auroloop_platform/single-container/licenses/Redis-SOURCE.txt /usr/share/licenses/redis/SOURCE.txt
COPY auroloop_platform/single-container/licenses/redis/deps /usr/share/licenses/redis/deps
COPY auroloop_platform/single-container/licenses/redis/src /usr/share/licenses/redis/src

RUN groupadd --system --gid 10001 auroloop \
    && useradd --system --uid 10001 --gid auroloop --home-dir /data/home --shell /usr/sbin/nologin auroloop \
    && groupadd --system --gid 10002 rabbitmq \
    && useradd --system --uid 10002 --gid rabbitmq --home-dir /data/rabbitmq --shell /usr/sbin/nologin rabbitmq \
    && groupadd --system --gid 10003 auroloop-valkey \
    && useradd --system --uid 10003 --gid auroloop-valkey --home-dir /data/valkey --shell /usr/sbin/nologin auroloop-valkey \
    && groupadd --system --gid 10004 auroloop-falkor \
    && useradd --system --uid 10004 --gid auroloop-falkor --home-dir /data/falkordb --shell /usr/sbin/nologin auroloop-falkor \
    && groupadd --system --gid 10005 auroloop_frontend \
    && useradd --system --uid 10005 --gid auroloop_frontend --home-dir /data/frontend-home --shell /usr/sbin/nologin auroloop_frontend \
    && groupadd --system --gid 10006 auroloop_proxy \
    && useradd --system --uid 10006 --gid auroloop_proxy --home-dir /run/auroloop/nginx/home --shell /usr/sbin/nologin auroloop_proxy \
    && chmod -R a+rX /opt/auroloop/single-container /usr/share/licenses/auroloop-platform /usr/share/licenses/falkordb /usr/share/licenses/redis \
    && find /opt/auroloop/single-container -type f \( -name '*.sh' -o -name 'entrypoint' -o -name 'auroloop-*' \) -exec chmod 0755 {} + \
    && ln -sf /opt/auroloop/single-container/healthcheck.sh /usr/local/bin/auroloop-healthcheck \
    && ln -sf /opt/auroloop/single-container/promote-admin.sh /usr/local/bin/auroloop-admin

# Everything above changes only when dependencies do. Everything below changes
# with Auroloop's code, so it goes last and a new commit reuses the layers above.

# Next standalone server and immutable assets.
COPY --from=frontend /app/.next/standalone /app/frontend
COPY --from=frontend /app/.next/static /app/frontend/.next/static
COPY --from=frontend /app/public /app/frontend/public

# Next's standalone trace over-includes Orval's build-only esbuild dependency.
# It is never used by the production server and must not ship as runtime code.
RUN rm -rf \
        /app/frontend/node_modules/.pnpm/esbuild@* \
        /app/frontend/node_modules/.pnpm/@esbuild+linux-*@* \
    && find /app/frontend/node_modules -type l \
        \( -name esbuild -o -path '*/node_modules/@esbuild/linux-*' \) -delete \
    && rm -rf /app/frontend/.next/cache \
    && ln -s /data/cache/next /app/frontend/.next/cache

# Auroloop's backend code and docs, then its entry points (rest, executor, ...),
# installed the same way the backend server target does on top of server-base.
WORKDIR /app/auroloop_platform/backend
COPY --from=backend-code /app/auroloop_platform/auroloop_libs /app/auroloop_platform/auroloop_libs
COPY --from=backend-code /app/auroloop_platform/backend /app/auroloop_platform/backend
COPY --from=backend-code /app/auroloop_platform/catalog /app/auroloop_platform/catalog
COPY --from=backend-code /app/docs /app/docs
RUN POETRY_VIRTUALENVS_CREATE=true POETRY_VIRTUALENVS_IN_PROJECT=true \
    poetry install --no-ansi --only-root \
    && rm -f /app/auroloop_platform/backend/config.json \
    && ln -s /data/config/backend.json /app/auroloop_platform/backend/config.json

# Declared after the last layer-producing step, like the build arguments
# below, so choosing a flag does not invalidate the cached layers.
ARG NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS=""
ENV PATH="/opt/rabbitmq/sbin:/opt/erlang/bin:/opt/openssl/bin:/usr/lib/postgresql/15/bin:/app/auroloop_platform/backend/.venv/bin:${PATH}" \
    ERLANG_INSTALL_PATH_PREFIX=/opt/erlang \
    OPENSSL_INSTALL_PATH_PREFIX=/opt/openssl \
    RABBITMQ_HOME=/opt/rabbitmq \
    RABBITMQ_DATA_DIR=/data/rabbitmq \
    RUNNING_UNDER_SYSTEMD=true \
    PGDATA=/data/postgres \
    PORT=3001 \
    HOSTNAME=127.0.0.1 \
    LANG=C.UTF-8 \
    LANGUAGE=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PRISMA_BINARY_CACHE_DIR=/opt/prisma-python/binaries \
    PRISMA_QUERY_ENGINE_BINARY=/opt/prisma-python/query-engine \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FORCE_FLAG_SHOW_ORG_SETTINGS=${NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS} \
    AUROLOOP_PUBLIC_URL=http://localhost:3000

# These build arguments change on every build, so they are declared only after
# the last layer-producing step to keep them out of the layer cache keys.
ARG IMAGE_VERSION=dev
ARG VCS_REF=unknown

LABEL org.opencontainers.image.title="Auroloop Platform single-container" \
      org.opencontainers.image.description="Single-node Auroloop Platform distribution" \
      org.opencontainers.image.source="https://github.com/Significant-Gravitas/Auroloop" \
      org.opencontainers.image.licenses="LicenseRef-PolyForm-Shield-1.0.0 AND SSPL-1.0" \
      org.opencontainers.image.version="${IMAGE_VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}"

WORKDIR /app/auroloop_platform/backend

VOLUME ["/data"]
EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=45s --start-period=5m --retries=10 \
    CMD ["/usr/local/bin/auroloop-healthcheck"]

ENTRYPOINT ["/usr/bin/tini", "--", "/opt/auroloop/single-container/entrypoint.sh"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/opt/auroloop/single-container/supervisor/supervisord.conf"]
