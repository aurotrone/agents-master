from __future__ import annotations

import subprocess

from typer.testing import CliRunner

from aakash.cli import quickstart as quickstart_module
from aakash.cli.quickstart import quickstart_app


def test_install_server_extra_assume_yes_skips_prompt(monkeypatch) -> None:
    commands: list[list[str]] = []

    monkeypatch.setattr(quickstart_module, "_server_extra_install_target", lambda: "aakash[server]==1.2.3")
    monkeypatch.setattr(
        quickstart_module.Confirm,
        "ask",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("should not prompt")),
    )
    monkeypatch.setattr(
        quickstart_module.subprocess,
        "run",
        lambda command, **kwargs: commands.append(command) or subprocess.CompletedProcess(command, returncode=0),
    )

    assert quickstart_module._install_server_extra_for_quickstart(assume_yes=True) is True
    assert commands == [
        [
            quickstart_module.sys.executable,
            "-m",
            "pip",
            "install",
            "--retries",
            "5",
            "--timeout",
            "60",
            "aakash[server]==1.2.3",
        ]
    ]


def test_quickstart_non_interactive_server_options_skip_prompts(monkeypatch) -> None:
    calls: list[dict] = []

    def fake_init_env(**kwargs):
        calls.append(kwargs)
        return False

    monkeypatch.setattr("aakash.cli.quickstart._has_server_quickstart_extra", lambda: True)
    monkeypatch.setattr("aakash.cli.quickstart.check_docker_compose_file", lambda: False)
    monkeypatch.setattr("aakash.cli.init_command.init_env", fake_init_env)
    monkeypatch.setattr(
        "aakash.cli.quickstart.Confirm.ask",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("should not prompt")),
    )

    result = CliRunner().invoke(
        quickstart_app,
        [
            "--non-interactive",
            "--skip-browser-install",
            "--database-string",
            "postgresql+psycopg://aakash:aakash@postgres:5432/aakash",
        ],
    )

    assert result.exit_code == 0
    assert calls
    call = calls[0]
    assert call["no_postgres"] is False
    assert call["mode"] == "local"
    assert call["skip_llm_setup"] is True
    assert call["configure_mcp"] is False
    assert call["browser_type"] == "chromium-headless"
    assert call["analytics_id"] == "anonymous"
    assert call["return_result"] is True


def test_quickstart_non_interactive_without_database_string_skips_postgres_prompt(monkeypatch) -> None:
    calls: list[dict] = []

    monkeypatch.setattr("aakash.cli.quickstart._has_server_quickstart_extra", lambda: True)
    monkeypatch.setattr("aakash.cli.quickstart.check_docker_compose_file", lambda: False)
    monkeypatch.setattr("aakash.cli.quickstart._run_server_quickstart", lambda **kwargs: calls.append(kwargs))
    monkeypatch.setattr(
        "aakash.cli.quickstart.Confirm.ask",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("should not prompt")),
    )

    result = CliRunner().invoke(quickstart_app, ["--non-interactive"])

    assert result.exit_code == 0
    assert "Non-interactive quickstart will not prompt to start PostgreSQL" in result.output
    assert "--database-string" in result.output
    assert calls
    call = calls[0]
    assert call["no_postgres"] is True
    assert call["database_string"] == ""
    assert call["skip_llm_setup"] is True
    assert call["configure_mcp"] is False
    assert call["browser_type"] == "chromium-headless"
    assert call["analytics_id"] == "anonymous"
    assert call["start_services_now"] is False
