import typing
from typing import Any

from aakash._version import __version__
from aakash.utils import setup_windows_event_loop_policy

if typing.TYPE_CHECKING:
    # Expose the server lazy-imports (runtime-gated via __getattr__ below) to type checkers so
    # `aakash.AakashPage` / `aakash.cached` resolve to the real symbols. Without this mypy sees
    # them only as __getattr__'s Any and flakily reports "not valid as a type" / "Any? not
    # callable" in the generated scripts, depending on incremental-cache state.
    from aakash.core.script_generations.aakash_page import RunContext, AakashPage  # noqa: E402,F401
    from aakash.core.script_generations.workflow_wrappers import cached, workflow  # noqa: E402,F401
    from aakash.library import Aakash  # noqa: E402,F401


setup_windows_event_loop_policy()
# Server entrypoints configure package logging; base SDK imports stay side-effect-light.

_base_lazy_imports = {
    "Aakash": "aakash.library",
    "AakashEnvironment": "aakash.client",
    "RunEngine": "aakash.schemas.run_enums",
    "RunStatus": "aakash.schemas.run_enums",
}

_server_lazy_imports = {
    "AakashPage": "aakash.core.script_generations.aakash_page",
    "RunContext": "aakash.core.script_generations.aakash_page",
    "setup": "aakash.core.script_generations.run_initializer",
    "cached": "aakash.core.script_generations.workflow_wrappers",
    "workflow": "aakash.core.script_generations.workflow_wrappers",
    "conditional": "aakash.services.script_service",
    "action": "aakash.services.script_service",
    "download": "aakash.services.script_service",
    "extract": "aakash.services.script_service",
    "http_request": "aakash.services.script_service",
    "goto": "aakash.services.script_service",
    "login": "aakash.services.script_service",
    "loop": "aakash.services.script_service",
    "while_loop": "aakash.services.script_service",
    "parse_file": "aakash.services.script_service",
    "parse_pdf": "aakash.services.script_service",
    "prompt": "aakash.services.script_service",
    "render_list": "aakash.services.script_service",
    "render_template": "aakash.services.script_service",
    "run_code": "aakash.services.script_service",
    "run_script": "aakash.services.script_service",
    "run_task": "aakash.services.script_service",
    "send_email": "aakash.services.script_service",
    "upload_file": "aakash.services.script_service",
    "validate": "aakash.services.script_service",
    "wait": "aakash.services.script_service",
}
# Keep server-only names in __all__ for backwards-compatible wildcard exports;
# direct access remains lazily gated by the aakash[server] extra.
_all_lazy_imports = {**_base_lazy_imports, **_server_lazy_imports}
__all__ = ["__version__", *_base_lazy_imports, *_server_lazy_imports]


def __getattr__(name: str) -> Any:
    if name in _all_lazy_imports:
        module_path = _all_lazy_imports[name]
        from importlib import import_module  # noqa: PLC0415

        try:
            module = import_module(module_path)
        except ImportError as exc:
            if name in _server_lazy_imports:
                from aakash.exceptions import raise_server_extra_required  # noqa: PLC0415

                raise_server_extra_required(f"aakash.{name}", exc)
            raise

        # For attributes that need to be extracted from the module
        if hasattr(module, name):
            value = getattr(module, name)
        else:
            # For module-level imports like "app"
            value = module

        # Cache the imported value
        globals()[name] = value
        return value

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
