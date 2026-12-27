"""Registry-level invariant: every registered MCP tool must carry a human-readable title.

The Claude Connectors Directory submission form rejects servers whose tools
are missing `title` in `ToolAnnotations` (the raw snake_case function name is
not user-facing).
"""

from __future__ import annotations

import pytest

from aakash.cli.mcp_tools import mcp


@pytest.mark.asyncio
async def test_every_tool_has_a_title() -> None:
    tools = await mcp.list_tools()
    assert tools, "MCP server registered zero tools"

    missing = [t.name for t in tools if t.annotations is None or not t.annotations.title]
    assert not missing, f"Tools missing title annotation: {missing}"


@pytest.mark.asyncio
async def test_every_tool_has_required_apps_hints() -> None:
    tools = await mcp.list_tools()
    assert tools, "MCP server registered zero tools"

    required_hint_names = ("readOnlyHint", "openWorldHint", "destructiveHint")
    missing = [
        t.name
        for t in tools
        if t.annotations is None or any(getattr(t.annotations, hint_name) is None for hint_name in required_hint_names)
    ]
    assert not missing, f"Tools missing Apps hint annotations: {missing}"


@pytest.mark.asyncio
async def test_destructive_tools_flagged() -> None:
    """Tools that delete / close / cancel must carry destructiveHint=True."""
    tools = await mcp.list_tools()
    by_name = {t.name: t for t in tools}

    # A representative sample — extending this set is fine, but none of the
    # listed tools should silently lose their destructive annotation. The
    # three AI-driven / eval tools (`aakash_act`, `aakash_run_task`,
    # `aakash_evaluate`) are included because a user-supplied prompt or
    # JavaScript expression can mutate the page destructively; the
    # `destructiveHint` tells the client's consent surface so.
    expected_destructive = {
        "aakash_browser_session_close",
        "aakash_tab_close",
        "aakash_clear_session_storage",
        "aakash_clear_local_storage",
        "aakash_credential_delete",
        "aakash_onepassword_config_clear",
        "aakash_bitwarden_config_clear",
        "aakash_onepassword_config_set",
        "aakash_bitwarden_config_set",
        "aakash_ember_stop",
        "aakash_ember_answer",
        "aakash_folder_delete",
        "aakash_workflow_delete",
        "aakash_workflow_cancel",
        "aakash_act",
        "aakash_run_task",
        "aakash_evaluate",
    }

    for name in expected_destructive:
        tool = by_name.get(name)
        assert tool is not None, f"Expected tool not registered: {name}"
        assert tool.annotations is not None, f"Tool missing annotations: {name}"
        assert tool.annotations.destructiveHint is True, f"Tool {name} expected destructiveHint=True"


@pytest.mark.asyncio
async def test_read_only_sampling_marked_read_only() -> None:
    """Sanity check that known read-only tools keep readOnlyHint=True."""
    tools = await mcp.list_tools()
    by_name = {t.name: t for t in tools}

    expected_ro = {
        "aakash_browser_session_list",
        "aakash_browser_session_get",
        "aakash_extract",
        "aakash_validate",
        "aakash_screenshot",
        "aakash_find",
        "aakash_get_html",
        "aakash_workflow_list",
        "aakash_workflow_get",
        "aakash_onepassword_items",
        "aakash_onepassword_config_get",
        "aakash_bitwarden_items",
        "aakash_bitwarden_config_get",
    }

    for name in expected_ro:
        tool = by_name.get(name)
        assert tool is not None, f"Expected tool not registered: {name}"
        assert tool.annotations is not None, f"Tool missing annotations: {name}"
        assert tool.annotations.readOnlyHint is True, f"Tool {name} expected readOnlyHint=True"


@pytest.mark.asyncio
async def test_open_world_sampling_matches_policy() -> None:
    """Sanity check arbitrary-web tools are open-world, including read-only inspection."""
    tools = await mcp.list_tools()
    by_name = {t.name: t for t in tools}

    # Representative samples lock the taxonomy without duplicating the whole
    # registry. Read-only page inspection is non-destructive, but still
    # open-world because the target website set is unbounded.
    expected_open_world = {
        "aakash_act",
        "aakash_run_task",
        "aakash_login",
        "aakash_browser_session_connect",
        "aakash_extract",
        "aakash_screenshot",
        "aakash_observe",
        "aakash_navigate",
        "aakash_tab_new",
        "aakash_click",
        "aakash_type",
        "aakash_scroll",
        "aakash_hover",
        "aakash_network_requests",
        "aakash_get_html",
        "aakash_get_session_storage",
        "aakash_workflow_run",
    }
    expected_closed_world = {
        "aakash_browser_session_list",
        "aakash_clipboard_read",
        "aakash_workflow_list",
        "aakash_folder_create",
        "aakash_credential_list",
        "aakash_onepassword_items",
        "aakash_bitwarden_items",
        "aakash_script_get_code",
    }

    for name in expected_open_world:
        tool = by_name.get(name)
        assert tool is not None, f"Expected tool not registered: {name}"
        assert tool.annotations is not None, f"Tool missing annotations: {name}"
        assert tool.annotations.openWorldHint is True, f"Tool {name} expected openWorldHint=True"

    for name in expected_closed_world:
        tool = by_name.get(name)
        assert tool is not None, f"Expected tool not registered: {name}"
        assert tool.annotations is not None, f"Tool missing annotations: {name}"
        assert tool.annotations.openWorldHint is False, f"Tool {name} expected openWorldHint=False"
