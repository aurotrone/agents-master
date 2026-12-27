# Aakash MCP Server

The Aakash MCP server gives AI assistants (Claude, Cursor, Windsurf, Codex) full browser control -- clicking, filling forms, extracting data, navigating pages, uploading files, managing workflows, and more. 75+ tools, one server.

## Quickstart

```bash
pip install aakash
aakash setup claude-code

# or if you're using other coding agents
aakash setup
```

## Setup

### Cloud (recommended)

Get an API key from [app.aakash.com](https://app.aakash.com), then configure your client:

**Claude Code:**
```bash
claude mcp add-json aakash '{"type":"http","url":"https://api.aakash.com/mcp/","headers":{"x-api-key":"YOUR_API_KEY"}}' --scope user
```

**Cursor** (`~/.cursor/mcp.json`):
```json
{
  "mcpServers": {
    "aakash": {
      "type": "streamable-http",
      "url": "https://api.aakash.com/mcp/",
      "headers": { "x-api-key": "YOUR_API_KEY" }
    }
  }
}
```

**Windsurf** (`~/.codeium/windsurf/mcp_config.json`):
```json
{
  "mcpServers": {
    "aakash": {
      "type": "streamable-http",
      "url": "https://api.aakash.com/mcp/",
      "headers": { "x-api-key": "YOUR_API_KEY" }
    }
  }
}
```

### Local (self-hosted)

```bash
aakash init        # interactive setup wizard
aakash run server  # start the local API server
```

Manual config for any MCP client:
```json
{
  "mcpServers": {
    "aakash": {
      "command": "python3",
      "args": ["-m", "aakash", "run", "mcp"],
      "env": {
        "AAKASH_BASE_URL": "http://localhost:8000",
        "AAKASH_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

To narrow an install to one job, append `"--scope", "operate"` (run/monitor), `"--scope", "build"` (author workflows), `"--scope", "browser"` (direct browser control), or `"--scope", "lean"` (focused browser surface: direct actions with selector-scoped page reading) to `args`; omitting the flag serves the full default surface (`--scope all`).

## Tools

### Browser Sessions
`aakash_browser_session_create`, `aakash_browser_session_close`, `aakash_browser_session_list`, `aakash_browser_session_get`, `aakash_browser_session_connect`

### Browser Profiles
`aakash_browser_profile_create`, `aakash_browser_profile_list`, `aakash_browser_profile_get`, `aakash_browser_profile_update`, `aakash_browser_profile_delete`

### Browser Actions
`aakash_act` (natural language), `aakash_navigate`, `aakash_click`, `aakash_type`, `aakash_hover`, `aakash_scroll`, `aakash_select_option`, `aakash_press_key`, `aakash_drag`, `aakash_file_upload`, `aakash_wait`

### Data Extraction & Validation
`aakash_extract` (structured JSON output), `aakash_screenshot`, `aakash_find`, `aakash_validate`, `aakash_evaluate` (run JavaScript), `aakash_get_html`, `aakash_get_value`, `aakash_get_styles`

### Authentication & Credentials
`aakash_login`, `aakash_credential_list`, `aakash_credential_get`, `aakash_credential_delete`, `aakash_onepassword_items`, `aakash_onepassword_config_get`, `aakash_onepassword_config_set`, `aakash_onepassword_config_clear`, `aakash_bitwarden_items`, `aakash_bitwarden_config_get`, `aakash_bitwarden_config_set`, `aakash_bitwarden_config_clear`

Supports Aakash vault, Bitwarden, 1Password, and Azure Key Vault with automatic 2FA/TOTP.

### Tabs & Frames
`aakash_tab_new`, `aakash_tab_list`, `aakash_tab_switch`, `aakash_tab_close`, `aakash_tab_wait_for_new`, `aakash_frame_list`, `aakash_frame_switch`, `aakash_frame_main`

In extension mode, `aakash_tab_close(hand_back=True)` gives the tab back to the user and leaves it open in Chrome.
The default, `hand_back=False`, asks Chrome to close the tab.

### Network & Console Inspection
`aakash_console_messages`, `aakash_network_requests`, `aakash_network_request_detail`, `aakash_network_route`, `aakash_network_unroute`, `aakash_get_errors`, `aakash_har_start`, `aakash_har_stop`, `aakash_handle_dialog`

### Browser State & Storage
`aakash_state_save`, `aakash_state_load`, `aakash_get_session_storage`, `aakash_set_session_storage`, `aakash_clear_session_storage`, `aakash_clear_local_storage`, `aakash_clipboard_read`, `aakash_clipboard_write`

### Workflows
`aakash_workflow_create`, `aakash_workflow_list`, `aakash_workflow_get`, `aakash_workflow_run_list`, `aakash_workflow_run`, `aakash_workflow_status`, `aakash_workflow_retry`, `aakash_workflow_update`, `aakash_workflow_delete`, `aakash_workflow_cancel`, `aakash_workflow_update_folder`

### Workflow Building Blocks
`aakash_block_schema`, `aakash_block_validate` -- 23 block types for multi-step automations.

### Cached Scripts
`aakash_script_list_for_workflow`, `aakash_script_get_code`, `aakash_script_versions`, `aakash_script_fallback_episodes`

### Organization
`aakash_folder_create`, `aakash_folder_list`, `aakash_folder_get`, `aakash_folder_update`, `aakash_folder_delete`

### Findings
`aakash_finding_list`, `aakash_finding_update`, `aakash_finding_apply_fix`, `aakash_finding_automatic_changes` -- read the Findings Aakash Cloud writes about an organization's agents, then mute, unmute, resolve, reopen, or apply a prepared fix, and choose whether Aakash applies fixes to an agent itself. Self-hosted servers answer that Findings are a Aakash Cloud feature.

### Feedback

| Tool | Purpose |
|------|---------|
| `aakash_feedback` | Report a Aakash problem to the team operating the connected server. Available in every scope. |

## Switching Configs

Use the CLI to switch between API keys or environments without manual editing:

```bash
aakash mcp switch
```

## Full Documentation

[aakash.com/docs/integrations/mcp](https://www.aakash.com/docs/integrations/mcp)
