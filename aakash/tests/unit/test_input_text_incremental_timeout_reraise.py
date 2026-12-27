"""Ancestor-path regression for the neutral ``AakashPageAnalysisTimeout`` (RUS-5 / SKY-12007).

``IncrementalScrapePage.get_incremental_element_tree`` retries the analysis once without waiting;
if that second attempt also times out it raises ``AakashPageAnalysisTimeout`` up into
``handle_input_text_action``'s incremental-processing block. Previously this surfaced as a Playwright
``TimeoutError`` (a ``PlaywrightError``), which the handler's Playwright-specific ``except`` re-raised,
so the input action failed rather than silently succeeding. The neutral timeout is not a
``PlaywrightError``, so without explicit handling it would fall into the broad ``except Exception`` that
swallows incremental-processing errors and the action would falsely return ``ActionSuccess``.
"""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from aakash.exceptions import AakashPageAnalysisTimeout
from aakash.forge.sdk.models import StepStatus
from aakash.webeye.actions.actions import InputOrSelectContext, InputTextAction
from aakash.webeye.actions.handler import ActionHandler, handle_input_text_action
from aakash.webeye.actions.responses import ActionSuccess
from aakash.webeye.browser_engine import BrowserEngineMetadata, BrowserEngineSelection
from aakash.webeye.scraper.scraper import IncrementalScrapePage
from tests.unit.conftest import make_input_element_mock
from tests.unit.helpers import make_organization, make_step, make_task

_NOW = datetime.now(UTC)
_ORG = make_organization(_NOW)
_TASK = make_task(_NOW, _ORG, navigation_payload={}, navigation_goal="Fill the field")
_STEP = make_step(_NOW, _TASK, step_id="stp-1", status=StepStatus.created, order=0, output=None)


class _EngineError(Exception):
    pass


class _EngineTimeout(_EngineError):
    pass


async def _never_start():  # pragma: no cover - never awaited
    raise AssertionError("start_driver must not be called")


def _engine_selection() -> BrowserEngineSelection:
    return BrowserEngineSelection(
        name="engine-a",
        start_driver=_never_start,
        error_type=_EngineError,
        timeout_error_type=_EngineTimeout,
        metadata=BrowserEngineMetadata(name="engine-a", version="0.0.0"),
        selection_reason="test",
    )


@pytest.mark.asyncio
async def test_incremental_element_tree_propagates_when_both_attempts_time_out() -> None:
    """Both the wait-until-finished attempt and the no-wait retry raising ``AakashPageAnalysisTimeout``
    must leave the timeout propagating out of ``get_incremental_element_tree`` (the ancestor that feeds
    the input handler), not be swallowed by the one-shot retry."""
    aakash_frame = MagicMock()
    aakash_frame.get_frame.return_value = MagicMock()
    aakash_frame.get_incremental_element_tree = AsyncMock(
        side_effect=AakashPageAnalysisTimeout("Aakash timed out trying to analyze the page")
    )

    incremental = IncrementalScrapePage(aakash_frame=aakash_frame)

    with pytest.raises(AakashPageAnalysisTimeout):
        await incremental.get_incremental_element_tree(AsyncMock())

    assert aakash_frame.get_incremental_element_tree.await_count == 2


async def _run_input_with_incremental_error(
    error: BaseException, engine_selection: BrowserEngineSelection | None = None, via_dispatcher: bool = False
) -> list:
    aakash_el = make_input_element_mock(element_id="AADC")
    dom_instance = MagicMock()
    dom_instance.get_aakash_element_by_id = AsyncMock(return_value=aakash_el)

    inc = MagicMock()
    inc.start_listen_dom_increment = AsyncMock()
    inc.stop_listen_dom_increment = AsyncMock()
    inc.get_incremental_element_tree = AsyncMock(side_effect=error)

    aakash_frame = MagicMock()
    aakash_frame.safe_wait_for_animation_end = AsyncMock()

    scraped_page = MagicMock()
    scraped_page.id_to_element_dict = {"AADC": {"tagName": "input"}}

    context = InputOrSelectContext(field="Account", is_search_bar=True, is_location_input=False)
    action = InputTextAction(element_id="AADC", text="123456", reasoning="type the account number")

    with (
        patch("aakash.webeye.actions.handler.DomUtil", return_value=dom_instance),
        patch("aakash.webeye.actions.handler.AakashFrame.create_instance", new=AsyncMock(return_value=aakash_frame)),
        patch("aakash.webeye.actions.handler.IncrementalScrapePage", return_value=inc),
        patch("aakash.webeye.actions.handler.get_input_value", new=AsyncMock(return_value="")),
        patch(
            "aakash.webeye.actions.handler.get_actual_value_of_parameter_if_secret_with_task",
            return_value="123456",
        ),
        patch("aakash.webeye.actions.handler._get_input_or_select_context", new=AsyncMock(return_value=context)),
        patch(
            "aakash.webeye.actions.handler.resolve_engine_selection_for_task",
            return_value=engine_selection,
        ),
    ):
        if via_dispatcher:
            return await ActionHandler._handle_action(
                scraped_page=scraped_page, task=_TASK, step=_STEP, page=MagicMock(), action=action
            )
        return await handle_input_text_action(
            action=action, page=MagicMock(), scraped_page=scraped_page, task=_TASK, step=_STEP
        )


@pytest.mark.asyncio
async def test_input_action_reraises_semantic_analysis_timeout() -> None:
    """A ``AakashPageAnalysisTimeout`` out of incremental processing must propagate (former
    Playwright-timeout behavior), never be swallowed into an ``ActionSuccess``."""
    with pytest.raises(AakashPageAnalysisTimeout):
        await _run_input_with_incremental_error(
            AakashPageAnalysisTimeout("Aakash timed out trying to analyze the page")
        )


@pytest.mark.asyncio
async def test_input_action_tolerates_selected_engine_navigation_error() -> None:
    """A pinned non-stock engine's navigation error during incremental processing is tolerated
    exactly like the stock Playwright navigation error (silently continue, action succeeds)."""
    results = await _run_input_with_incremental_error(
        _EngineError("Execution context was destroyed"), engine_selection=_engine_selection()
    )
    assert len(results) == 1 and isinstance(results[0], ActionSuccess)


@pytest.mark.asyncio
async def test_input_action_reraises_selected_engine_non_navigation_error() -> None:
    """A pinned engine's non-navigation error must be re-raised, mirroring the stock
    Playwright-error contract, instead of being swallowed into an ActionSuccess."""
    with pytest.raises(_EngineError):
        await _run_input_with_incremental_error(
            _EngineError("something genuinely unexpected"), engine_selection=_engine_selection()
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("message", ["Execution context was destroyed", "something genuinely unexpected"])
async def test_input_action_reraises_foreign_error_under_selected_engine(message: str) -> None:
    """Under a pinned non-stock engine, a stock Playwright error is foreign — it is not one of this
    engine's tolerances, so it must propagate exactly as the pre-PR ``except PlaywrightError`` re-raised
    it, never fall through to a false ``ActionSuccess``. This holds even for a navigation-shaped message:
    the navigation tolerance belongs to the selected engine's own errors, not to a foreign driver."""
    from playwright.async_api import Error as PlaywrightError

    with pytest.raises(PlaywrightError):
        await _run_input_with_incremental_error(PlaywrightError(message), engine_selection=_engine_selection())
