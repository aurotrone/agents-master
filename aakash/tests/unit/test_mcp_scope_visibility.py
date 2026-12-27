from __future__ import annotations

import importlib.util
import inspect
import re
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any, get_args, get_type_hints

import pytest
from fastmcp import Client, FastMCP
from fastmcp.exceptions import ToolError
from typer.testing import CliRunner

from aakash.cli.mcp_tools.scopes import MCPScope

REPOSITORY_ROOT = Path(__file__).parents[2]
SCOPES_PATH = REPOSITORY_ROOT / "aakash/cli/mcp_tools/scopes.py"


def _load_scopes_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("mcp_scopes_under_test", SCOPES_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def scoped_mcp() -> Iterator[FastMCP]:
    from aakash.cli.mcp_tools import mcp

    original_transforms = list(mcp._transforms)
    try:
        yield mcp
    finally:
        mcp._transforms[:] = original_transforms


async def _tool_names(server: FastMCP) -> set[str]:
    return {tool.name for tool in await server.list_tools(run_middleware=False)}


async def _prompt_names(server: FastMCP) -> set[str]:
    return {prompt.name for prompt in await server.list_prompts()}


def test_cli_scope_choices_match_scope_map() -> None:
    from aakash.cli.run_commands import run_mcp
    from aakash.cli.setup_commands import MCPToolScope

    scopes = _load_scopes_module()
    scope_annotation = get_type_hints(run_mcp, include_extras=True)["scope"]
    scope_literal = get_args(scope_annotation)[0]

    assert set(get_args(scope_literal)) == {"all", *scopes.SCOPES}
    assert {scope.value for scope in MCPToolScope} == {"all", *scopes.SCOPES}


def test_run_mcp_scope_default_is_all() -> None:
    from aakash.cli.run_commands import run_mcp

    assert inspect.signature(run_mcp).parameters["scope"].default == "all"


@pytest.mark.asyncio
async def test_operate_filters_only_tools_through_in_memory_client() -> None:
    scopes = _load_scopes_module()
    server = FastMCP("scope-test")

    @server.tool(tags={"workflow"})
    def included_tool() -> str:
        return "included"

    @server.tool(tags={"credential"})
    def excluded_tool() -> str:
        return "excluded"

    @server.prompt
    def untagged_prompt() -> str:
        return "still visible"

    scopes.apply_scope(server, "operate")

    async with Client(server) as client:
        tools = {tool.name for tool in await client.list_tools()}
        prompts = {prompt.name for prompt in await client.list_prompts()}

    assert tools == {"included_tool"}
    assert prompts == {"untagged_prompt"}


@pytest.mark.asyncio
async def test_real_server_all_scope_keeps_default_surface(scoped_mcp: FastMCP) -> None:
    from aakash.cli.mcp_tools.scopes import apply_scope

    before_tools = await _tool_names(scoped_mcp)
    before_prompts = await _prompt_names(scoped_mcp)

    apply_scope(scoped_mcp, "all")

    assert await _tool_names(scoped_mcp) == before_tools
    assert await _prompt_names(scoped_mcp) == before_prompts


# Resolved sizes are pinned deliberately: a tag renamed on ONE tool of many survives elsewhere,
# so the scope silently loses a tool. Only an external oracle catches that, so these numbers are a ratchet:
# adding or re-tagging a tool must be a conscious edit here, reviewed alongside the scope map.
RESOLVED_SCOPE_SIZES: dict[MCPScope, int] = {"operate": 40, "build": 72, "browser": 55, "lean": 34}

# Same ratchet for the unfiltered (`all`) surface. Kept in one place because duplicated copies
# drift: a registration that bumps only its own copy leaves the others to fail in CI.
TOTAL_TOOL_COUNT: int = 131


@pytest.mark.asyncio
async def test_real_scopes_resolve_to_pinned_sizes(scoped_mcp: FastMCP) -> None:
    from aakash.cli.mcp_tools.scopes import SCOPES, apply_scope

    assert set(RESOLVED_SCOPE_SIZES) == set(SCOPES)

    for scope, expected in RESOLVED_SCOPE_SIZES.items():
        scoped_mcp._transforms.clear()
        apply_scope(scoped_mcp, scope)

        assert len(await _tool_names(scoped_mcp)) == expected, scope


@pytest.mark.asyncio
async def test_lean_scope_resolves_to_exact_existing_tools(scoped_mcp: FastMCP) -> None:
    from aakash.cli.mcp_tools.scopes import apply_scope

    expected = {
        "aakash_feedback",
        "aakash_browser_session_create",
        "aakash_browser_session_close",
        "aakash_browser_session_list",
        "aakash_browser_session_get",
        "aakash_browser_session_connect",
        "aakash_login",
        "aakash_navigate",
        "aakash_screenshot",
        "aakash_click",
        "aakash_type",
        "aakash_select_option",
        "aakash_press_key",
        "aakash_scroll",
        "aakash_hover",
        "aakash_drag",
        "aakash_file_upload",
        "aakash_wait",
        "aakash_wait_for_either_state",
        "aakash_find",
        "aakash_get_html",
        "aakash_get_value",
        "aakash_tab_list",
        "aakash_tab_new",
        "aakash_open_tabs",
        "aakash_tab_switch",
        "aakash_tab_close",
        "aakash_tab_wait_for_new",
        "aakash_frame_switch",
        "aakash_frame_main",
        "aakash_frame_list",
        # main #14957 tagged its schema-constrained output tools `lean` on arrival.
        "aakash_extract_structured",
        "aakash_finish",
        # main #14936 tagged its paginated page reader `lean` on arrival.
        "aakash_page",
    }

    scoped_mcp._transforms.clear()
    apply_scope(scoped_mcp, "lean")

    assert await _tool_names(scoped_mcp) == expected


@pytest.mark.asyncio
async def test_hidden_tools_are_not_listed_or_callable_from_focused_scopes(scoped_mcp: FastMCP) -> None:
    """Credential tags are excluded on purpose: the family includes destructive tools."""
    from aakash.cli.mcp_tools.scopes import SCOPES, apply_scope

    excluded = {"credential", "onepassword", "bitwarden", "storage", "settings"}
    full_tools = await _tool_names(scoped_mcp)
    credential_tools = {
        tool.name for tool in await scoped_mcp.list_tools(run_middleware=False) if set(tool.tags) & excluded
    }
    assert credential_tools, "expected credential-tagged tools to exist; the tag vocabulary moved"
    assert "aakash_credential_list" in credential_tools
    assert "aakash_navigate" in full_tools

    for scope in SCOPES:
        scoped_mcp._transforms.clear()
        apply_scope(scoped_mcp, scope)

        assert not (await _tool_names(scoped_mcp)) & credential_tools, scope

        # Call-side enforcement, not just listing: probe tools each scope must refuse.
        probes = {
            "operate": ("aakash_credential_list", "aakash_navigate"),
            "lean": ("aakash_credential_list", "aakash_evaluate"),
        }.get(scope)
        if probes:
            listed = await _tool_names(scoped_mcp)
            async with Client(scoped_mcp) as client:
                for tool_name in probes:
                    assert tool_name not in listed, (scope, tool_name)
                    with pytest.raises(ToolError, match=f"Unknown tool: '{tool_name}'"):
                        await client.call_tool(tool_name, {})


def test_run_mcp_cli_scope_operate_reaches_apply_scope(monkeypatch: pytest.MonkeyPatch) -> None:
    from aakash.cli import run_commands
    from aakash.cli.mcp_tools import mcp, scopes
    from aakash.cli.run_commands import run_app

    calls: list[tuple[FastMCP, str]] = []

    async def fake_run_mcp_with_cleanup(*_args: Any, **_kwargs: Any) -> None:
        return None

    def fake_apply_scope(server: FastMCP, scope: str) -> None:
        calls.append((server, scope))

    monkeypatch.setattr(run_commands, "prepare_cli_runtime", lambda *args, **kwargs: None)
    monkeypatch.setattr(run_commands, "_run_mcp_with_cleanup", fake_run_mcp_with_cleanup)
    monkeypatch.setattr(run_commands, "_cleanup_mcp_resources_sync", lambda: None)
    monkeypatch.setattr(run_commands, "_start_stdin_eof_watcher", lambda: (None, None))
    monkeypatch.setattr("aakash.forge.forge_app_initializer.start_forge_app", lambda **_kwargs: None)
    monkeypatch.setattr(scopes, "apply_scope", fake_apply_scope)

    result = CliRunner().invoke(run_app, ["mcp", "--transport", "streamable-http", "--scope", "operate"])

    assert result.exit_code == 0, result.output
    assert calls == [(mcp, "operate")]


def test_run_mcp_cli_selects_lean_instructions_once_at_boot(monkeypatch: pytest.MonkeyPatch) -> None:
    from aakash.cli import run_commands
    from aakash.cli.mcp_tools import mcp, scopes
    from aakash.cli.mcp_tools.instructions import LEAN_INSTRUCTIONS
    from aakash.cli.run_commands import run_app

    calls: list[str] = []

    async def fake_run_mcp_with_cleanup(*_args: Any, **_kwargs: Any) -> None:
        calls.append(mcp.instructions)

    # Not a no-op: boot mutates the mcp singleton; monkeypatch restores it so it cannot leak.
    monkeypatch.setattr(mcp, "instructions", mcp.instructions)
    monkeypatch.setattr(run_commands, "prepare_cli_runtime", lambda *args, **kwargs: None)
    monkeypatch.setattr(run_commands, "_run_mcp_with_cleanup", fake_run_mcp_with_cleanup)
    monkeypatch.setattr(run_commands, "_cleanup_mcp_resources_sync", lambda: None)
    monkeypatch.setattr(run_commands, "_start_stdin_eof_watcher", lambda: (None, None))
    monkeypatch.setattr("aakash.forge.forge_app_initializer.start_forge_app", lambda **_kwargs: None)
    monkeypatch.setattr(scopes, "apply_scope", lambda *_args, **_kwargs: None)

    result = CliRunner().invoke(run_app, ["mcp", "--transport", "streamable-http", "--scope", "lean"])

    assert result.exit_code == 0, result.output
    assert calls == [LEAN_INSTRUCTIONS]


def test_cli_rejects_invalid_scope_as_typed_choice() -> None:
    from aakash.cli.run_commands import run_app

    result = CliRunner().invoke(run_app, ["mcp", "--scope", "invalid"])

    assert result.exit_code == 2
    # CI renders typer errors through rich (ANSI codes + box-drawn panel with
    # line wrapping), local terminals may render plain — normalize both before
    # asserting so the test is independent of the error-rendering backend.
    plain = re.sub(r"\x1b\[[0-9;]*m", "", result.output)
    normalized = " ".join(plain.replace("│", " ").split())
    assert "Invalid value for '--scope'" in normalized
