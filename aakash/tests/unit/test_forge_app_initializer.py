import runpy
import sys
from threading import Lock
from types import SimpleNamespace

import pytest

from aakash.forge import forge_app_initializer


def test_forge_main_uses_shared_logging_initializer(monkeypatch: pytest.MonkeyPatch) -> None:
    logging_calls: list[str] = []
    uvicorn_calls: list[dict[str, object]] = []

    monkeypatch.setattr(forge_app_initializer, "_SERVER_LOGGING_CONFIGURED", False)
    monkeypatch.setattr(forge_app_initializer, "_SERVER_LOGGING_LOCK", Lock())

    import aakash.forge.sdk.forge_log as forge_log

    monkeypatch.setattr(forge_log, "setup_logger", lambda: logging_calls.append("setup"))
    monkeypatch.setattr("aakash.exceptions.require_server_extra_modules", lambda *_args, **_kwargs: None)
    monkeypatch.setattr("aakash.analytics.capture", lambda *_args, **_kwargs: None)
    monkeypatch.setitem(
        sys.modules,
        "uvicorn",
        SimpleNamespace(run=lambda *args, **kwargs: uvicorn_calls.append({"args": args, "kwargs": kwargs})),
    )

    runpy.run_module("aakash.forge.__main__", run_name="__main__")
    forge_app_initializer._ensure_server_logging_configured()

    assert logging_calls == ["setup"]
    assert len(uvicorn_calls) == 1
