"""Shared core layer for Aakash CLI and MCP tools.

This package provides reusable primitives that both MCP tools and CLI commands
import from, preventing logic duplication across interfaces.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

_LAZY_EXPORTS = {
    # client.py
    "get_aakash": ("aakash.cli.core.client", "get_aakash"),
    # result.py
    "Artifact": ("aakash.cli.core.result", "Artifact"),
    "BrowserContext": ("aakash.cli.core.result", "BrowserContext"),
    "ErrorCode": ("aakash.cli.core.result", "ErrorCode"),
    "Timer": ("aakash.cli.core.result", "Timer"),
    "make_error": ("aakash.cli.core.result", "make_error"),
    "make_result": ("aakash.cli.core.result", "make_result"),
    # artifacts.py
    "get_artifact_dir": ("aakash.cli.core.artifacts", "get_artifact_dir"),
    "save_artifact": ("aakash.cli.core.artifacts", "save_artifact"),
    # session_manager.py
    "BrowserNotAvailableError": ("aakash.cli.core.session_manager", "BrowserNotAvailableError"),
    "SessionState": ("aakash.cli.core.session_manager", "SessionState"),
    "browser_session": ("aakash.cli.core.session_manager", "browser_session"),
    "get_current_session": ("aakash.cli.core.session_manager", "get_current_session"),
    "get_page": ("aakash.cli.core.session_manager", "get_page"),
    "no_browser_error": ("aakash.cli.core.session_manager", "no_browser_error"),
    "resolve_browser": ("aakash.cli.core.session_manager", "resolve_browser"),
    "set_current_session": ("aakash.cli.core.session_manager", "set_current_session"),
}

__all__ = [
    # client.py
    "get_aakash",
    # result.py
    "Artifact",
    "BrowserContext",
    "ErrorCode",
    "Timer",
    "make_error",
    "make_result",
    # artifacts.py
    "get_artifact_dir",
    "save_artifact",
    # session_manager.py
    "BrowserNotAvailableError",
    "SessionState",
    "browser_session",
    "get_current_session",
    "get_page",
    "no_browser_error",
    "resolve_browser",
    "set_current_session",
]


def __getattr__(name: str) -> Any:
    if name not in _LAZY_EXPORTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    module_path, attr_name = _LAZY_EXPORTS[name]
    value = getattr(import_module(module_path), attr_name)
    globals()[name] = value
    return value
