# CLI and MCP Parity Summary

Common mappings:

- `aakash browser navigate` -> `aakash_navigate`
- `aakash browser act` -> `aakash_act`
- `aakash browser extract` -> `aakash_extract`
- `aakash workflow run` -> `aakash_workflow_run` (`--browser-profile-id` -> `browser_profile_id`)
- `aakash workflow runs` -> `aakash_workflow_run_list` (`--tag` -> `tags`, `--include-child-runs` -> `include_child_runs`)
- `aakash browser session create` -> `aakash_browser_session_create` (`--browser-profile-id`, `--browser-type`, `--extension`, `--generate-browser-profile` -> `browser_profile_id`, `browser_type`, `extensions`, `generate_browser_profile`)
- `aakash credential list` -> `aakash_credential_list`

Use CLI for local operator workflows and MCP tools for agent-driven integrations.

## Agent-Aware CLI

The CLI supports structured JSON output and non-interactive mode for AI agents:

| Feature | CLI flag | Env var |
|---------|----------|---------|
| Structured JSON output | `--json` on any command | - |
| Non-interactive mode | - | `AAKASH_NON_INTERACTIVE=1` or `CI=true` |
| Skip confirmations | `--yes` or `--force` | - |
| Discover commands | `aakash capabilities --json` | - |

All `--json` responses use the same envelope:
`{schema_version, ok, action, data, error, warnings, browser_context, artifacts, timing_ms}`
