"""Regression guard: typer groups must exit 0 (printing help) when invoked with
no subcommand, across click <8.2 and >=8.2.

Click 8.2 changed ``no_args_is_help`` to raise ``NoArgsIsHelpError`` (exit code
2) instead of echoing help and exiting 0. ``AakashTyperGroup`` restores the
exit-0 behavior so ``aakash <group>`` keeps working on click 8.2+.
"""

from __future__ import annotations

import typer
from typer.testing import CliRunner

from aakash.cli.lazy import AakashTyperGroup

runner = CliRunner()


def _build_group() -> typer.Typer:
    app = typer.Typer(cls=AakashTyperGroup, help="Top help.", no_args_is_help=True)
    sub = typer.Typer(cls=AakashTyperGroup, help="Sub help.", no_args_is_help=True)
    app.add_typer(sub, name="sub")

    @app.command("foo")
    def foo() -> None:
        typer.echo("foo ran")

    @sub.command("bar")
    def bar() -> None:
        typer.echo("bar ran")

    return app


class TestAakashTyperGroupNoArgs:
    def test_group_with_no_subcommand_exits_zero(self) -> None:
        result = runner.invoke(_build_group(), [])
        assert result.exit_code == 0
        assert "Top help." in result.output


class TestRealCliGroupsNoArgs:
    def test_top_level_cli_exits_zero(self) -> None:
        from aakash.cli.commands import cli_app

        result = runner.invoke(cli_app, [])
        assert result.exit_code == 0
        assert "Aakash CLI" in result.output
