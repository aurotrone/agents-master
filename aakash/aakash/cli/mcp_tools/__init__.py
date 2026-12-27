"""Aakash MCP Tools.

This module provides MCP (Model Context Protocol) tools for browser automation
and workflow management. Tools are registered with FastMCP and can be used by
AI assistants like Claude.
"""

from __future__ import annotations

import functools
from typing import Any

try:
    from fastmcp import FastMCP as _FastMCP
    from mcp.types import ToolAnnotations
except ImportError as fastmcp_import_error:
    _FASTMCP_IMPORT_ERROR: ImportError | None = fastmcp_import_error

    class ToolAnnotations:  # type: ignore[no-redef]
        def __init__(self, **_: Any) -> None:
            pass

    class _FastMCP:  # type: ignore[no-redef]
        def __init__(self, *_: Any, **__: Any) -> None:
            pass

        def add_middleware(self, *_: Any, **__: Any) -> None:
            return None

        def tool(self, *_: Any, **__: Any) -> Any:
            def decorator(func: Any) -> Any:
                return func

            return decorator

        def prompt(self, *_: Any, **__: Any) -> Any:
            def decorator(func: Any) -> Any:
                return func

            return decorator

        def run(self, *_: Any, **__: Any) -> None:
            raise _FASTMCP_IMPORT_ERROR or ImportError("fastmcp is required to run the Aakash MCP server.")

else:
    _FASTMCP_IMPORT_ERROR = None

from aakash.cli.mcp_tools.browser import EITHER_STATE_OUTPUT_SCHEMA

from .agent_skill import (
    aakash_agent_skill_delete,
    aakash_agent_skill_get,
    aakash_agent_skill_list,
    aakash_agent_skill_save,
)
from .blocks import (
    aakash_block_schema,
    aakash_block_validate,
    aakash_workflow_knowledge,
)
from .browser import (
    aakash_act,
    aakash_click,
    aakash_clipboard_read,
    aakash_clipboard_write,
    aakash_drag,
    aakash_evaluate,
    aakash_evaluate_and_screenshot,
    aakash_execute,
    aakash_extract,
    aakash_extract_and_screenshot,
    aakash_file_upload,
    aakash_find,
    aakash_frame_list,
    aakash_frame_main,
    aakash_frame_switch,
    aakash_hover,
    aakash_login,
    aakash_navigate,
    aakash_navigate_and_screenshot,
    aakash_navigate_extract_and_screenshot,
    aakash_observe,
    aakash_press_key,
    aakash_run_task,
    aakash_screenshot,
    aakash_scroll,
    aakash_select_option,
    aakash_type,
    aakash_validate,
    aakash_wait,
    aakash_wait_for_either_state,
)
from .browser_profiles import (
    aakash_browser_profile_create,
    aakash_browser_profile_delete,
    aakash_browser_profile_get,
    aakash_browser_profile_list,
    aakash_browser_profile_update,
)
from .cdp_input import aakash_write_grid
from .code_block import aakash_code_block_lint, aakash_code_block_synthesize
from .credential import (
    aakash_bitwarden_config_clear,
    aakash_bitwarden_config_get,
    aakash_bitwarden_config_set,
    aakash_bitwarden_items,
    aakash_credential_delete,
    aakash_credential_get,
    aakash_credential_list,
    aakash_onepassword_config_clear,
    aakash_onepassword_config_get,
    aakash_onepassword_config_set,
    aakash_onepassword_items,
)
from .ember import (
    aakash_ember_answer,
    aakash_ember_check,
    aakash_ember_decide,
    aakash_ember_list,
    aakash_ember_send,
    aakash_ember_stop,
)
from .feedback import aakash_feedback
from .finding import (
    aakash_finding_apply_fix,
    aakash_finding_automatic_changes,
    aakash_finding_list,
    aakash_finding_update,
)
from .folder import (
    aakash_folder_create,
    aakash_folder_delete,
    aakash_folder_get,
    aakash_folder_list,
    aakash_folder_update,
)
from .inspection import (
    aakash_console_messages,
    aakash_get_errors,
    aakash_get_html,
    aakash_get_styles,
    aakash_get_value,
    aakash_handle_dialog,
    aakash_har_start,
    aakash_har_stop,
    aakash_network_request_detail,
    aakash_network_requests,
    aakash_network_route,
    aakash_network_unroute,
    aakash_page,
)
from .instructions import DEFAULT_INSTRUCTIONS
from .org import (
    aakash_org_get,
    aakash_org_update,
)
from .output_tools import (
    EXTRACT_STRUCTURED_DESCRIPTION,
    FINISH_DESCRIPTION,
    aakash_extract_structured,
    aakash_finish,
)
from .prompts import build_workflow, debug_automation, extract_data, qa_test
from .response import response_transformed, size_capped
from .response_browser import format_browser_response
from .response_network import (
    format_har_response,
    format_network_request_detail_response,
    format_network_requests_response,
)
from .response_storage import format_storage_response
from .response_workflow import format_workflow_response
from .schedule import (
    aakash_schedule_cancel,
    aakash_schedule_create,
    aakash_schedule_delete,
    aakash_schedule_disable,
    aakash_schedule_enable,
    aakash_schedule_get,
    aakash_schedule_list,
    aakash_schedule_list_for_workflow,
    aakash_schedule_update,
)
from .scripts import (
    aakash_script_fallback_episodes,
    aakash_script_get_code,
    aakash_script_list_for_workflow,
    aakash_script_versions,
)
from .session import (
    aakash_browser_session_close,
    aakash_browser_session_connect,
    aakash_browser_session_create,
    aakash_browser_session_get,
    aakash_browser_session_list,
)
from .state import aakash_state_load, aakash_state_save
from .storage import (
    aakash_clear_local_storage,
    aakash_clear_session_storage,
    aakash_get_session_storage,
    aakash_set_session_storage,
)
from .tabs import (
    aakash_open_tabs,
    aakash_tab_close,
    aakash_tab_list,
    aakash_tab_new,
    aakash_tab_switch,
    aakash_tab_wait_for_new,
)
from .trajectory import aakash_trajectory_get
from .workflow import (
    guard_definition_size,
    aakash_workflow_cancel,
    aakash_workflow_create,
    aakash_workflow_delete,
    aakash_workflow_get,
    aakash_workflow_list,
    aakash_workflow_retry,
    aakash_workflow_run,
    aakash_workflow_run_list,
    aakash_workflow_status,
    aakash_workflow_update,
    aakash_workflow_update_folder,
)

_RUN_TASK_TOOL_DESCRIPTION = (
    "Run a one-off autonomous trial via the highest-cost AI path. "
    "Not for production or reusable automations. "
    "Prefer direct tools (click/type/select via selector) and aakash_observe + aakash_execute."
)


def _add_telemetry_middleware() -> None:
    if _FASTMCP_IMPORT_ERROR is not None:
        return
    from .telemetry import MCPTelemetryMiddleware  # noqa: PLC0415

    mcp.add_middleware(MCPTelemetryMiddleware())


def _add_argument_validation_middleware() -> None:
    if _FASTMCP_IMPORT_ERROR is not None:
        return
    from .argument_validation import MCPArgumentValidationMiddleware  # noqa: PLC0415

    # Registered after telemetry so telemetry stays the outermost wrapper and
    # still records the call; this one rejects malformed arguments before
    # dispatch runs (and logs a raw pydantic error).
    mcp.add_middleware(MCPArgumentValidationMiddleware())


def _add_stateless_connection_middleware() -> None:
    if _FASTMCP_IMPORT_ERROR is not None:
        return
    from .connection_scope import MCPStatelessConnectionMiddleware  # noqa: PLC0415

    mcp.add_middleware(MCPStatelessConnectionMiddleware())


# -- Tool annotation factories --
# Every tool registered with FastMCP must carry a human-readable `title`
# (required by the Claude Connectors Directory). We build per-tool
# ToolAnnotations with a title + explicit safety hints rather than sharing
# flyweight constants. Browser-page tools are open-world because they can
# interact with arbitrary websites, including read-only inspection.
def _ro(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=True, openWorldHint=False, destructiveHint=False)


def _web_ro(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=True, openWorldHint=True, destructiveHint=False)


def _mut(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=False, openWorldHint=False, destructiveHint=False)


def _dest(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=False, openWorldHint=False, destructiveHint=True)


def _web_mut(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=False, openWorldHint=True, destructiveHint=False)


def _web_dest(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=False, openWorldHint=True, destructiveHint=True)


mcp = _FastMCP(
    "Aakash",
    instructions=DEFAULT_INSTRUCTIONS,
)
_add_telemetry_middleware()
_add_argument_validation_middleware()
_add_stateless_connection_middleware()

# -- Browser session management --
mcp.tool(tags={"session", "lean"}, annotations=_mut("Create Browser Session"))(aakash_browser_session_create)
mcp.tool(tags={"session", "lean"}, annotations=_dest("Close Browser Session"))(aakash_browser_session_close)
mcp.tool(tags={"session", "lean"}, annotations=_ro("List Browser Sessions"))(aakash_browser_session_list)
mcp.tool(tags={"session", "lean"}, annotations=_ro("Get Browser Session"))(aakash_browser_session_get)
mcp.tool(tags={"session", "lean"}, annotations=_web_mut("Connect to Browser Session"))(aakash_browser_session_connect)

# -- Browser profile management --
mcp.tool(tags={"browser_profile"}, annotations=_mut("Create Browser Profile"))(aakash_browser_profile_create)
mcp.tool(tags={"browser_profile"}, annotations=_ro("List Browser Profiles"))(aakash_browser_profile_list)
mcp.tool(tags={"browser_profile"}, annotations=_ro("Get Browser Profile"))(aakash_browser_profile_get)
mcp.tool(tags={"browser_profile"}, annotations=_mut("Update Browser Profile"))(aakash_browser_profile_update)
mcp.tool(tags={"browser_profile"}, annotations=_dest("Delete Browser Profile"))(aakash_browser_profile_delete)

# -- Primary tools (AI-powered exploration + observation) --
# Browser tools run against arbitrary websites. Read-only inspection remains
# non-destructive, but still open-world because the target site is unbounded.
mcp.tool(tags={"ai_powered", "browser_primitive"}, annotations=_web_dest("Perform Browser Action (AI)"))(aakash_act)
mcp.tool(tags={"ai_powered"}, annotations=_web_ro("Extract Data from Page (AI)"))(
    response_transformed(
        formatter=format_browser_response,
        recovery_hint="Retry aakash_extract with verbosity='full' to recover raw extracted data, subject to the final size cap.",
    )(aakash_extract)
)
mcp.tool(tags={"ai_powered"}, annotations=_web_ro("Extract Data + Screenshot (AI)"))(
    response_transformed(
        formatter=format_browser_response,
        recovery_hint=(
            "Retry aakash_extract_and_screenshot with verbosity='full' to recover raw extracted data, "
            "subject to the final size cap."
        ),
    )(aakash_extract_and_screenshot)
)
mcp.tool(tags={"ai_powered"}, annotations=_web_ro("Validate Page Condition (AI)"))(aakash_validate)
mcp.tool(
    description=_RUN_TASK_TOOL_DESCRIPTION,
    tags={"ai_powered"},
    annotations=_web_dest("Run Autonomous Browser Task (AI)"),
)(aakash_run_task)
mcp.tool(tags={"ai_powered", "browser_primitive", "lean"}, annotations=_web_mut("Log in to Website (AI)"))(
    aakash_login
)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_mut("Navigate to URL"))(aakash_navigate)
mcp.tool(tags={"browser_primitive"}, annotations=_web_mut("Navigate to URL + Screenshot"))(
    size_capped(aakash_navigate_and_screenshot)
)
mcp.tool(tags={"ai_powered"}, annotations=_web_mut("Navigate + Extract Data + Screenshot (AI)"))(
    response_transformed(
        formatter=format_browser_response,
        recovery_hint=(
            "Retry aakash_navigate_extract_and_screenshot with verbosity='full' to recover raw extracted data, "
            "subject to the final size cap."
        ),
    )(aakash_navigate_extract_and_screenshot)
)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_ro("Take Screenshot"))(aakash_screenshot)
mcp.tool(tags={"browser_primitive"}, annotations=_web_dest("Evaluate JavaScript"))(
    response_transformed(
        formatter=format_browser_response,
        recovery_hint="Retry aakash_evaluate with verbosity='full' to recover the raw value, subject to the final size cap.",
    )(aakash_evaluate)
)
mcp.tool(tags={"browser_primitive"}, annotations=_web_dest("Evaluate JavaScript + Screenshot"))(
    response_transformed(
        formatter=format_browser_response,
        recovery_hint=(
            "Retry aakash_evaluate_and_screenshot with verbosity='full' to recover the raw value, "
            "subject to the final size cap."
        ),
    )(aakash_evaluate_and_screenshot)
)

# -- Clipboard --
mcp.tool(tags={"browser_primitive"}, annotations=_ro("Read Clipboard"))(aakash_clipboard_read)
mcp.tool(tags={"browser_primitive"}, annotations=_mut("Write Clipboard"))(aakash_clipboard_write)

# -- Batch tools (observe + execute for multi-step optimization) --
mcp.tool(tags={"browser_primitive", "batch"}, annotations=_web_ro("Observe Page Structure"))(aakash_observe)
mcp.tool(tags={"browser_primitive", "batch"}, annotations=_web_dest("Execute Batch Actions"))(aakash_execute)
mcp.tool(tags={"browser_primitive"}, annotations=_web_dest("Write Grid"))(size_capped(aakash_write_grid))

# -- Precision tools (selector/intent-based browser primitives) --
# Input/action primitives can submit, overwrite, or delete arbitrary website state.
# Passive pointer/scroll state changes are open-world but non-destructive.
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_dest("Click Element"))(aakash_click)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_dest("Drag Element"))(aakash_drag)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_dest("Upload File"))(aakash_file_upload)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_mut("Hover Element"))(aakash_hover)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_dest("Type Text"))(aakash_type)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_mut("Scroll Page"))(aakash_scroll)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_dest("Select Option"))(aakash_select_option)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_dest("Press Key"))(aakash_press_key)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_ro("Wait"))(aakash_wait)
mcp.tool(
    tags={"browser_primitive", "lean"},
    annotations=_web_ro("Wait For Either State"),
    output_schema=EITHER_STATE_OUTPUT_SCHEMA,
)(aakash_wait_for_either_state)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_ro("Find Element"))(aakash_find)

# -- Tab management (multi-tab) --
mcp.tool(tags={"tab_management", "lean"}, annotations=_web_ro("List Tabs"))(aakash_tab_list)
mcp.tool(tags={"tab_management", "lean"}, annotations=_web_mut("Open New Tab"))(aakash_tab_new)
mcp.tool(tags={"tab_management", "browser_primitive", "lean"}, annotations=_web_mut("Open Tabs"))(
    size_capped(aakash_open_tabs)
)
mcp.tool(tags={"tab_management", "lean"}, annotations=_mut("Switch Tab"))(aakash_tab_switch)
mcp.tool(tags={"tab_management", "lean"}, annotations=_dest("Close Tab"))(aakash_tab_close)
mcp.tool(tags={"tab_management", "lean"}, annotations=_web_ro("Wait for New Tab"))(aakash_tab_wait_for_new)

# -- Frame management (iframe switching) --
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_mut("Switch Iframe"))(aakash_frame_switch)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_mut("Switch to Main Frame"))(aakash_frame_main)
mcp.tool(tags={"browser_primitive", "lean"}, annotations=_web_ro("List Iframes"))(aakash_frame_list)

# -- Auth state persistence --
mcp.tool(tags={"state"}, annotations=_web_mut("Save Browser State"))(aakash_state_save)
mcp.tool(tags={"state"}, annotations=_web_mut("Load Browser State"))(aakash_state_load)

# -- Inspection tools (console, network, dialog, page errors, DOM) --
# console_messages, network_requests, handle_dialog, and get_errors accept
# clear=True, which mutates captured session buffers.
mcp.tool(tags={"inspection"}, annotations=_web_mut("Get Console Messages"))(aakash_console_messages)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Get Network Requests"))(
    response_transformed(
        formatter=format_network_requests_response,
        recovery_hint=(
            "Use a retained request_id with aakash_network_request_detail for headers/body. "
            "If clear=False, retry with verbosity='full' for all compact list metadata. "
            "If clear=True, omitted requests were cleared and cannot be recovered."
        ),
    )(aakash_network_requests)
)
mcp.tool(tags={"inspection"}, annotations=_web_ro("Get Network Request Detail"))(
    response_transformed(
        formatter=format_network_request_detail_response,
        recovery_hint=(
            "Retry aakash_network_request_detail with verbosity='full' for the sanitized request and captured "
            "body, subject to the final size cap."
        ),
    )(aakash_network_request_detail)
)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Route Network Requests"))(aakash_network_route)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Remove Network Route"))(aakash_network_unroute)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Handle Browser Dialog"))(aakash_handle_dialog)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Get Page Errors"))(aakash_get_errors)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Start HAR Recording"))(aakash_har_start)
mcp.tool(tags={"inspection"}, annotations=_web_mut("Stop HAR Recording"))(
    response_transformed(
        formatter=format_har_response,
        recovery_hint=(
            "The stopped capture is not recoverable. Re-record with aakash_har_start, then call "
            "aakash_har_stop with verbosity='full'."
        ),
    )(aakash_har_stop)
)
mcp.tool(tags={"inspection", "lean"}, annotations=_web_ro("Get Element HTML"))(size_capped(aakash_get_html))
mcp.tool(tags={"inspection", "lean"}, annotations=_web_ro("Get Element Value"))(aakash_get_value)
mcp.tool(tags={"inspection"}, annotations=_web_ro("Get Element Styles"))(aakash_get_styles)

# -- Web storage (sessionStorage + localStorage) --
mcp.tool(tags={"storage"}, annotations=_web_ro("Get Session Storage"))(
    response_transformed(
        formatter=format_storage_response,
        recovery_hint="Retry aakash_get_session_storage with verbosity='full' to recover raw values, subject to the final size cap.",
    )(aakash_get_session_storage)
)
mcp.tool(tags={"storage"}, annotations=_web_mut("Set Session Storage"))(aakash_set_session_storage)
mcp.tool(tags={"storage"}, annotations=_web_dest("Clear Session Storage"))(aakash_clear_session_storage)
mcp.tool(tags={"storage"}, annotations=_web_dest("Clear Local Storage"))(aakash_clear_local_storage)

# -- Block discovery + validation (no browser needed) --
mcp.tool(tags={"block_discovery"}, annotations=_ro("Get Workflow Knowledge"))(aakash_workflow_knowledge)
mcp.tool(tags={"block_discovery"}, annotations=_ro("Get Workflow Block Schema"))(aakash_block_schema)
mcp.tool(tags={"block_discovery"}, annotations=_ro("Validate Workflow Block"))(aakash_block_validate)
mcp.tool(tags={"block_discovery"}, annotations=_ro("Lint Code Block"))(aakash_code_block_lint)
mcp.tool(tags={"block_discovery"}, annotations=_ro("Synthesize Code Block"))(aakash_code_block_synthesize)
mcp.tool(tags={"block_discovery"}, annotations=_ro("Get Browser Trajectory"))(aakash_trajectory_get)

# -- Organization settings (no browser needed) --
mcp.tool(tags={"settings"}, annotations=_ro("Get Organization Settings"))(aakash_org_get)
mcp.tool(tags={"settings"}, annotations=_mut("Update Organization Settings"))(aakash_org_update)

# Cloud-only routes; the agent_skill tag is in no named scope, so only the 'all' scope exposes these tools.
mcp.tool(tags={"agent_skill"}, annotations=_ro("List Agent Skills"))(size_capped(aakash_agent_skill_list))
mcp.tool(tags={"agent_skill"}, annotations=_ro("Get Agent Skill"))(size_capped(aakash_agent_skill_get))
mcp.tool(tags={"agent_skill"}, annotations=_mut("Save Agent Skill"))(aakash_agent_skill_save)
mcp.tool(tags={"agent_skill"}, annotations=_dest("Delete Agent Skill"))(aakash_agent_skill_delete)

# -- Credential lookup (no browser needed) --
mcp.tool(tags={"credential"}, annotations=_ro("List Credentials"))(aakash_credential_list)
mcp.tool(tags={"credential"}, annotations=_ro("Get Credential"))(aakash_credential_get)
mcp.tool(tags={"credential"}, annotations=_dest("Delete Credential"))(aakash_credential_delete)
mcp.tool(tags={"credential", "onepassword"}, annotations=_ro("List 1Password Items"))(aakash_onepassword_items)
mcp.tool(tags={"credential", "onepassword"}, annotations=_ro("Get 1Password Configuration"))(
    aakash_onepassword_config_get
)
mcp.tool(tags={"credential", "onepassword"}, annotations=_dest("Set 1Password Configuration"))(
    aakash_onepassword_config_set
)
mcp.tool(tags={"credential", "onepassword"}, annotations=_dest("Clear 1Password Configuration"))(
    aakash_onepassword_config_clear
)
mcp.tool(tags={"credential", "bitwarden"}, annotations=_ro("List Bitwarden Items"))(aakash_bitwarden_items)
mcp.tool(tags={"credential", "bitwarden"}, annotations=_ro("Get Bitwarden Configuration"))(aakash_bitwarden_config_get)
mcp.tool(tags={"credential", "bitwarden"}, annotations=_dest("Set Bitwarden Configuration"))(
    aakash_bitwarden_config_set
)
mcp.tool(tags={"credential", "bitwarden"}, annotations=_dest("Clear Bitwarden Configuration"))(
    aakash_bitwarden_config_clear
)

# -- Folder management (no browser needed) --
mcp.tool(tags={"folder"}, annotations=_ro("List Folders"))(aakash_folder_list)
mcp.tool(tags={"folder"}, annotations=_mut("Create Folder"))(aakash_folder_create)
mcp.tool(tags={"folder"}, annotations=_ro("Get Folder"))(aakash_folder_get)
mcp.tool(tags={"folder"}, annotations=_mut("Update Folder"))(aakash_folder_update)
mcp.tool(tags={"folder"}, annotations=_dest("Delete Folder"))(aakash_folder_delete)

# -- Workflow management (CRUD + execution, no browser needed) --
mcp.tool(tags={"workflow"}, annotations=_ro("List Workflows"))(size_capped(aakash_workflow_list))
mcp.tool(tags={"workflow"}, annotations=_ro("Get Workflow"))(size_capped(guard_definition_size(aakash_workflow_get)))
mcp.tool(tags={"workflow"}, annotations=_ro("List Workflow Runs"))(size_capped(aakash_workflow_run_list))
mcp.tool(tags={"workflow"}, annotations=_mut("Create Workflow"))(aakash_workflow_create)
mcp.tool(tags={"workflow"}, annotations=_mut("Update Workflow"))(aakash_workflow_update)
mcp.tool(tags={"workflow"}, annotations=_mut("Move Workflow to Folder"))(aakash_workflow_update_folder)
mcp.tool(tags={"workflow"}, annotations=_dest("Delete Workflow"))(aakash_workflow_delete)
mcp.tool(tags={"workflow"}, annotations=_web_dest("Run Workflow"))(
    response_transformed(
        formatter=functools.partial(format_workflow_response, tool_name="aakash_workflow_run"),
        recovery_hint=(
            "Call aakash_workflow_status with the returned run_id and verbosity='full' to recover full run output."
        ),
    )(aakash_workflow_run)
)
mcp.tool(tags={"workflow"}, annotations=_ro("Get Workflow Run Status"))(
    response_transformed(
        formatter=functools.partial(format_workflow_response, tool_name="aakash_workflow_status"),
        recovery_hint=(
            "Retry aakash_workflow_status with the same run_id and verbosity='full' to recover full run output."
        ),
    )(aakash_workflow_status)
)
mcp.tool(tags={"workflow"}, annotations=_web_dest("Retry Workflow Run"))(aakash_workflow_retry)
mcp.tool(tags={"workflow"}, annotations=_dest("Cancel Workflow Run"))(aakash_workflow_cancel)

# -- Schedule management (no browser needed) --
mcp.tool(tags={"schedule"}, annotations=_ro("List Workflow Schedules"))(aakash_schedule_list)
mcp.tool(tags={"schedule"}, annotations=_ro("List Schedules for a Workflow"))(aakash_schedule_list_for_workflow)
mcp.tool(tags={"schedule"}, annotations=_ro("Get Workflow Schedule"))(aakash_schedule_get)
mcp.tool(tags={"schedule"}, annotations=_mut("Create Workflow Schedule"))(aakash_schedule_create)
mcp.tool(tags={"schedule"}, annotations=_mut("Update Workflow Schedule"))(aakash_schedule_update)
mcp.tool(tags={"schedule"}, annotations=_mut("Enable Workflow Schedule"))(aakash_schedule_enable)
mcp.tool(tags={"schedule"}, annotations=_mut("Disable Workflow Schedule"))(aakash_schedule_disable)
mcp.tool(tags={"schedule"}, annotations=_dest("Cancel One-Time Workflow Schedule"))(aakash_schedule_cancel)
mcp.tool(tags={"schedule"}, annotations=_dest("Delete Workflow Schedule"))(aakash_schedule_delete)

# -- Script/caching tools (no browser needed) --
mcp.tool(tags={"script"}, annotations=_ro("List Workflow Scripts"))(aakash_script_list_for_workflow)
mcp.tool(tags={"script"}, annotations=_ro("Get Script Code"))(size_capped(aakash_script_get_code))
mcp.tool(tags={"script"}, annotations=_ro("List Script Versions"))(aakash_script_versions)
mcp.tool(tags={"script"}, annotations=_ro("Get Script Fallback Episodes"))(aakash_script_fallback_episodes)

# -- Prompts (methodology guides injected into LLM conversations) --
mcp.prompt()(build_workflow)
mcp.prompt()(debug_automation)
mcp.prompt()(extract_data)
mcp.prompt()(qa_test)

# -- Schema-constrained output tools --
# size_capped: extraction returns unbounded page content, finish echoes caller output verbatim.
mcp.tool(
    description=EXTRACT_STRUCTURED_DESCRIPTION, tags={"lean"}, annotations=_web_ro("Extract Structured Data (AI)")
)(size_capped(aakash_extract_structured))
# _ro: finish echoes its own input and touches nothing — no browser, network, or server state.
mcp.tool(description=FINISH_DESCRIPTION, tags={"lean"}, annotations=_ro("Declare Final Output"))(
    size_capped(aakash_finish)
)
# Additive page-read surface; intentionally excluded from every existing scope.
mcp.tool(tags={"page_read", "lean"}, annotations=_web_ro("Read Page"))(size_capped(aakash_page))

# -- Ember --
mcp.tool(tags={"ember"}, annotations=_web_dest("Ember: Send Message"))(size_capped(aakash_ember_send))
mcp.tool(tags={"ember"}, annotations=_ro("Ember: Check Chat"))(size_capped(aakash_ember_check))
mcp.tool(tags={"ember"}, annotations=_ro("Ember: List Chats"))(size_capped(aakash_ember_list))
mcp.tool(tags={"ember"}, annotations=_dest("Ember: Stop Turn"))(size_capped(aakash_ember_stop))
mcp.tool(tags={"ember"}, annotations=_web_dest("Ember: Answer"))(size_capped(aakash_ember_answer))
mcp.tool(tags={"ember"}, annotations=_web_dest("Ember: Decide"))(size_capped(aakash_ember_decide))

mcp.tool(tags={"finding"}, annotations=_ro("List Findings"))(size_capped(aakash_finding_list))
mcp.tool(tags={"finding"}, annotations=_mut("Update Finding"))(size_capped(aakash_finding_update))
mcp.tool(tags={"finding"}, annotations=_dest("Apply Finding Fix"))(size_capped(aakash_finding_apply_fix))
mcp.tool(tags={"finding"}, annotations=_dest("Automatic Changes"))(size_capped(aakash_finding_automatic_changes))

# -- Feedback --
mcp.tool(tags={"feedback"}, annotations=_mut("Send Feedback to Aakash"))(aakash_feedback)

__all__ = [
    "mcp",
    # Session
    "aakash_browser_session_create",
    "aakash_browser_session_close",
    "aakash_browser_session_list",
    "aakash_browser_session_get",
    "aakash_browser_session_connect",
    # Browser profiles
    "aakash_browser_profile_create",
    "aakash_browser_profile_list",
    "aakash_browser_profile_get",
    "aakash_browser_profile_update",
    "aakash_browser_profile_delete",
    # Primary (AI-powered)
    "aakash_act",
    "aakash_extract",
    "aakash_extract_and_screenshot",
    "aakash_validate",
    "aakash_run_task",
    "aakash_login",
    "aakash_navigate",
    "aakash_navigate_and_screenshot",
    "aakash_navigate_extract_and_screenshot",
    "aakash_screenshot",
    "aakash_evaluate",
    "aakash_evaluate_and_screenshot",
    # Clipboard
    "aakash_clipboard_read",
    "aakash_clipboard_write",
    # Batch tools (observe + execute)
    "aakash_observe",
    "aakash_execute",
    # Precision (selector/intent browser primitives)
    "aakash_click",
    "aakash_drag",
    "aakash_file_upload",
    "aakash_hover",
    "aakash_type",
    "aakash_scroll",
    "aakash_select_option",
    "aakash_press_key",
    "aakash_wait",
    "aakash_wait_for_either_state",
    "aakash_find",
    # Tab management
    "aakash_tab_list",
    "aakash_tab_new",
    "aakash_tab_switch",
    "aakash_tab_close",
    "aakash_tab_wait_for_new",
    # Frame management (iframe switching)
    "aakash_frame_switch",
    "aakash_frame_main",
    "aakash_frame_list",
    # Inspection (console, network, dialog, page errors, DOM)
    "aakash_console_messages",
    "aakash_network_requests",
    "aakash_network_request_detail",
    "aakash_network_route",
    "aakash_network_unroute",
    "aakash_handle_dialog",
    "aakash_get_errors",
    "aakash_har_start",
    "aakash_har_stop",
    "aakash_get_html",
    "aakash_page",
    "aakash_get_value",
    "aakash_get_styles",
    # Web storage
    "aakash_get_session_storage",
    "aakash_set_session_storage",
    "aakash_clear_session_storage",
    "aakash_clear_local_storage",
    # Block discovery + validation
    "aakash_workflow_knowledge",
    "aakash_block_schema",
    "aakash_block_validate",
    "aakash_code_block_lint",
    "aakash_code_block_synthesize",
    "aakash_trajectory_get",
    # Organization settings
    "aakash_org_get",
    "aakash_org_update",
    "aakash_agent_skill_list",
    "aakash_agent_skill_get",
    "aakash_agent_skill_save",
    "aakash_agent_skill_delete",
    # Credential lookup
    "aakash_credential_list",
    "aakash_credential_get",
    "aakash_credential_delete",
    "aakash_onepassword_items",
    "aakash_onepassword_config_get",
    "aakash_onepassword_config_set",
    "aakash_onepassword_config_clear",
    "aakash_bitwarden_items",
    "aakash_bitwarden_config_get",
    "aakash_bitwarden_config_set",
    "aakash_bitwarden_config_clear",
    # Folder management
    "aakash_folder_list",
    "aakash_folder_create",
    "aakash_folder_get",
    "aakash_folder_update",
    "aakash_folder_delete",
    # Workflow management
    "aakash_workflow_list",
    "aakash_workflow_get",
    "aakash_workflow_run_list",
    "aakash_workflow_create",
    "aakash_workflow_update",
    "aakash_workflow_update_folder",
    "aakash_workflow_delete",
    "aakash_workflow_run",
    "aakash_workflow_status",
    "aakash_workflow_retry",
    "aakash_workflow_cancel",
    # Schedule management
    "aakash_schedule_list",
    "aakash_schedule_list_for_workflow",
    "aakash_schedule_get",
    "aakash_schedule_create",
    "aakash_schedule_update",
    "aakash_schedule_enable",
    "aakash_schedule_disable",
    "aakash_schedule_cancel",
    "aakash_schedule_delete",
    # Script/caching
    "aakash_script_list_for_workflow",
    "aakash_script_get_code",
    "aakash_script_versions",
    "aakash_script_fallback_episodes",
    # Auth state persistence
    "aakash_state_save",
    "aakash_state_load",
    # Prompts
    "build_workflow",
    "debug_automation",
    "extract_data",
    "qa_test",
    # Schema-constrained output
    "aakash_extract_structured",
    "aakash_finish",
    # Ember
    "aakash_ember_send",
    "aakash_ember_check",
    "aakash_ember_list",
    "aakash_ember_stop",
    "aakash_ember_answer",
    "aakash_ember_decide",
    "aakash_finding_list",
    "aakash_finding_update",
    "aakash_finding_apply_fix",
    "aakash_finding_automatic_changes",
    # Feedback
    "aakash_feedback",
]
