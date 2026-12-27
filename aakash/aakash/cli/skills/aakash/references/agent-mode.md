# Agent Mode

Patterns for using the Aakash CLI from AI agents and CI/CD pipelines.

## Discovery

```bash
# Top-level commands (~1.4K tokens, default)
aakash capabilities --json

# Drill into a specific command group
aakash capabilities workflow --json

# Full tree (~20K tokens, opt-in)
aakash capabilities --depth 3 --json
```

## Non-interactive mode

Set `AAKASH_NON_INTERACTIVE=1` or `CI=true` to prevent interactive prompts.
All required values must be passed via env vars or flags. Errors return JSON when `--json` is set.

## Credentials (secrets)

Use env vars for secrets — CLI flags are visible in `ps` and `/proc/*/cmdline`.

```bash
# Set secrets as env vars BEFORE the command (not inline — avoids shell history leak)
export AAKASH_CRED_PASSWORD="s3cret"
export AAKASH_CRED_TOTP="JBSWY3DP"
aakash credentials add --name "prod-login" --type password \
  --username "user@example.com" --json

# Credit card
export AAKASH_CRED_CARD_NUMBER="4111111111111111"
export AAKASH_CRED_CVV="123"
aakash credentials add --name "test-card" --type credit_card \
  --exp-month 12 --exp-year 2027 --card-brand visa --holder-name "John Doe" --json

# Secret
export AAKASH_CRED_SECRET_VALUE="sk_live_abc123"
aakash credentials add --name "api-token" --type secret --json

# Delete without confirmation
aakash credentials delete cred_abc123 --yes --json
```

Available env vars: `AAKASH_CRED_PASSWORD`, `AAKASH_CRED_TOTP`,
`AAKASH_CRED_CARD_NUMBER`, `AAKASH_CRED_CVV`, `AAKASH_CRED_SECRET_VALUE`,
`AAKASH_CRED_USERNAME`, `AAKASH_CRED_EXP_MONTH`, `AAKASH_CRED_EXP_YEAR`,
`AAKASH_CRED_CARD_BRAND`, `AAKASH_CRED_HOLDER_NAME`, `AAKASH_CRED_SECRET_LABEL`.

## Other commands

```bash
aakash run ui --force
aakash workflow list --json | jq '.ok'
aakash status --json | jq '.data'
```

## Structured output

Every `--json` response uses the same envelope:
`{schema_version, ok, action, data, error, warnings, browser_context, artifacts, timing_ms}`
