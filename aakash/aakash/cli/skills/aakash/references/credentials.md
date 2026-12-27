# Credential Management

## Create credentials (non-interactive)

Use env vars for secrets — CLI flags are visible in `ps` and `/proc/*/cmdline`.

```bash
# Set secrets as env vars BEFORE the command (not inline — avoids shell history leak)
export AAKASH_CRED_PASSWORD="s3cret"
aakash credentials add --name "prod-login" --type password \
  --username "user@example.com" --json

# With TOTP
export AAKASH_CRED_PASSWORD="s3cret"
export AAKASH_CRED_TOTP="JBSWY3DPEHPK3PXP"
aakash credentials add --name "prod-mfa" --type password \
  --username "user@example.com" --json

# Credit card (sensitive fields via env vars)
export AAKASH_CRED_CARD_NUMBER="4111111111111111"
export AAKASH_CRED_CVV="123"
aakash credentials add --name "test-card" --type credit_card \
  --exp-month "12" --exp-year "2027" --card-brand "visa" \
  --holder-name "John Doe" --json

# Secret (API key, token, etc.)
export AAKASH_CRED_SECRET_VALUE="sk_live_abc123"
aakash credentials add --name "api-token" --type secret \
  --secret-label "Stripe key" --json
```

Set `AAKASH_NON_INTERACTIVE=1` to ensure prompts never fire.

## List and lookup

```bash
aakash credential list --json
aakash credential get --id cred_abc123 --json
```

## Delete

```bash
aakash credentials delete cred_abc123 --yes --json
```

## Naming convention

Use environment and target domain: `prod-salesforce-primary`, `staging-hubspot-sandbox`.

## Safety

- Use env vars for secrets, not CLI flags.
- Never print secrets in logs.
- Confirm credential IDs map to the expected system.
- Delete stale credentials proactively.
