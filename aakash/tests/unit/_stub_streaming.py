from __future__ import annotations

import sys
from types import ModuleType
from typing import Sequence
from unittest.mock import MagicMock

# Importing a streaming route module triggers aakash.forge.sdk.routes.__init__,
# which eagerly imports sibling route modules with heavy side effects (e.g. AWS clients).
# Stub those modules so streaming-only tests stay fast and deterministic.
_BASE_STUB_MODULES: list[str] = [
    "aakash.forge.sdk.api.aws",
    "aakash.forge.sdk.routes.agent_protocol",
    "aakash.forge.sdk.routes.browser_profiles",
    "aakash.forge.sdk.routes.browser_sessions",
    "aakash.forge.sdk.routes.credentials",
    "aakash.forge.sdk.routes.debug_sessions",
    "aakash.forge.sdk.routes.prompts",
    "aakash.forge.sdk.routes.pylon",
    "aakash.forge.sdk.routes.run_blocks",
    "aakash.forge.sdk.routes.scripts",
    "aakash.forge.sdk.routes.sdk",
    "aakash.forge.sdk.routes.webhooks",
    "aakash.forge.sdk.routes.ember",
    "aakash.forge.sdk.routes.streaming.cdp_input",
    "aakash.forge.sdk.routes.streaming.messages",
    "aakash.forge.sdk.routes.streaming.notifications",
]


def import_with_stubs(module_path: str, extra_stubs: Sequence[str] = ()) -> ModuleType:
    """Import a streaming module after temporarily stubbing heavy dependencies."""
    all_stubs = list(_BASE_STUB_MODULES) + list(extra_stubs)
    installed: dict[str, MagicMock] = {}
    for mod in all_stubs:
        if mod not in sys.modules:
            installed[mod] = sys.modules[mod] = MagicMock()

    try:
        __import__(module_path)
        return sys.modules[module_path]
    finally:
        for mod in installed:
            del sys.modules[mod]
