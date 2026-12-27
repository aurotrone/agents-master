# Tool Map by Outcome

## Quick check or extraction

| Tool | Purpose |
|------|---------|
| `aakash_validate` | Answer a yes/no question about the current page |
| `aakash_extract` | Pull structured data from the current page |

## Single action

| Tool | Purpose |
|------|---------|
| `aakash_click` | Click an element when you know the target |
| `aakash_type` | Type text into an element when you know the target |
| `aakash_select_option` | Select a dropdown option |
| `aakash_act` | Perform a natural-language action when you do not know exact selectors |

## Throwaway autonomous trial

| Tool | Purpose |
|------|---------|
| `aakash_run_task` | Execute a one-off exploratory automation with a prompt and URL |

## Open and operate a website

| Tool | Purpose |
|------|---------|
| `aakash_browser_session_create` | Start a new browser session, optionally with a browser profile, browser type or extensions |
| `aakash_browser_session_connect` | Attach to an existing session |
| `aakash_browser_session_list` | List active sessions |
| `aakash_browser_session_get` | Get session details, including browser type and any loaded profile |
| `aakash_browser_session_close` | Close a session |
| `aakash_navigate` | Navigate to a URL |
| `aakash_act` | Perform an AI-driven action |
| `aakash_extract` | Extract structured data |
| `aakash_validate` | Assert a condition on the page |
| `aakash_screenshot` | Capture a screenshot |

## Browser primitives

| Tool | Purpose |
|------|---------|
| `aakash_hover` | Hover over an element |
| `aakash_scroll` | Scroll the page |
| `aakash_press_key` | Press a keyboard key |
| `aakash_wait` | Wait for a condition or duration |
| `aakash_evaluate` | Execute JavaScript in the page (unavailable in extension mode) |

## Build reusable or multi-page automation

| Tool | Purpose |
|------|---------|
| `aakash_workflow_create` | Create a workflow definition |
| `aakash_workflow_list` | List workflows |
| `aakash_workflow_get` | Get workflow details |
| `aakash_workflow_run_list` | List runs for a workflow; filter by status or tag, or include child runs |
| `aakash_workflow_update` | Update a workflow; an omitted `retry_policy`, `browser_settings` or `completion_contract` is kept, and null clears it |
| `aakash_workflow_delete` | Delete a workflow |
| `aakash_workflow_run` | Execute a workflow, optionally from a browser profile |
| `aakash_workflow_status` | Check run status, including retry state |
| `aakash_workflow_retry` | Retry a terminal workflow run |
| `aakash_workflow_cancel` | Cancel a running workflow |

## Ask Ember to build

Ember (the new name for Aakash's Workflow Copilot; the app may still say Copilot) builds, tests and fixes workflows
with its own browser. Use these only when the user names Ember or Copilot.

| Tool | Purpose |
|------|---------|
| `aakash_ember_send` | Start an Ember turn, or steer a running one with `if_turn_running='steer'` |
| `aakash_ember_check` | Watch a turn: progress (pass `since`), questions, reply, proposal and diff |
| `aakash_ember_list` | List or search Ember chats and see which are running or waiting on the user |
| `aakash_ember_stop` | Stop a running turn when the user asks |
| `aakash_ember_answer` | Pass the user's answer to an Ember question, or their thumbs rating of a turn |
| `aakash_ember_decide` | Pass the user's choice on an approval, deletion, login card or proposal; never choose for them |

## Act on Findings

| Tool | Purpose |
|------|---------|
| `aakash_finding_list` | List the Findings Aakash wrote about agents, with each one's revision and any prepared fix, or read one by `finding_id` |
| `aakash_finding_update` | Mark Got it, mute for a week, 30 days or until unmuted, unmute, resolve or reopen a Finding, passing the revision the list returned |
| `aakash_finding_apply_fix` | Apply a Finding's prepared fix to its agent, passing both revisions; this changes the agent |
| `aakash_finding_automatic_changes` | Read or set whether Aakash applies its fixes to an agent, or to every agent, itself; turn it on only when the user asks |

## Workflow blocks

| Tool | Purpose |
|------|---------|
| `aakash_block_schema` | Get the schema for a block type |
| `aakash_block_validate` | Validate a block definition |

## Operate credentials

| Tool | Purpose |
|------|---------|
| `aakash_credential_list` | List stored credentials |
| `aakash_credential_get` | Get credential details |
| `aakash_credential_delete` | Delete a credential |
| `aakash_login` | Use a credential in a browser session |

## Report a Aakash problem

| Tool | Purpose |
|------|---------|
| `aakash_feedback` | Send one report per distinct problem to the team operating the connected server. Available in every scope. |
