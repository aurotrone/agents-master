"""Tests for ``_store_classify_result`` metadata lifecycle on AakashContext
and the consume-at-entry invariant in ``ai_element_fallback``.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from aakash.core.script_generations.real_aakash_page_ai import RealAakashPageAi
from aakash.exceptions import AakashActionFailed
from aakash.forge import app
from aakash.forge.sdk.api.llm.exceptions import LLMProviderErrorRetryableTask
from aakash.forge.sdk.core import aakash_context


@pytest.fixture
def ctx() -> aakash_context.AakashContext:
    aakash_context.set(aakash_context.AakashContext(organization_id="o_test", workflow_run_id="wr_test"))
    yield aakash_context.current()
    aakash_context.reset()


def test_matched_result_clears_meta(ctx: aakash_context.AakashContext) -> None:
    ctx.last_classify_meta = {"result": "UNKNOWN", "stale": True}
    RealAakashPageAi._store_classify_result(
        "card_link",
        current_url="https://example.com/recipe/123",
        options={"card_link": "single recipe card"},
        block_label="search_block",
    )
    assert ctx.last_classify_meta is None
    assert ctx.last_classify_result == "card_link"


def test_no_context_no_raise() -> None:
    """When there's no current AakashContext, the helper is a silent no-op."""
    RealAakashPageAi._store_classify_result(
        "UNKNOWN",
        current_url="https://example.com",
        options={"a": "x"},
        block_label=None,
    )


def _make_page_stub(url: str = "https://example.com/x") -> SimpleNamespace:
    async def _inner_text(_selector: str) -> str:
        return "page text"

    return SimpleNamespace(url=url, inner_text=_inner_text)


def _make_page_ai_stub(page: SimpleNamespace) -> RealAakashPageAi:
    inst = RealAakashPageAi.__new__(RealAakashPageAi)
    inst.page = page  # type: ignore[assignment]
    inst.scraped_page = SimpleNamespace()  # type: ignore[assignment]
    inst.current_label = "block_a"
    return inst


@pytest.fixture
def fallback_ctx() -> aakash_context.AakashContext:
    aakash_context.set(
        aakash_context.AakashContext(
            organization_id="o_test",
            workflow_run_id="wr_test",
            workflow_permanent_id="wpid_test",
        )
    )
    yield aakash_context.current()
    aakash_context.reset()


@pytest.mark.parametrize(
    "act_error", [AakashActionFailed("The CLICK action failed"), LLMProviderErrorRetryableTask("TEST_LLM")]
)
@pytest.mark.asyncio
async def test_ai_element_fallback_validates_after_act_on_subsequent_iterations(
    fallback_ctx: aakash_context.AakashContext, monkeypatch: pytest.MonkeyPatch, act_error: Exception
) -> None:
    """After the first act, every iteration validates before acting again so a
    completed goal short-circuits the loop without a stale extra act. A failed
    act must not end the loop, or a cached run that recovers today would fail. The
    relative call ordering (act → validate → act → validate, then break) is
    asserted against a parent mock manager to prevent regressions.
    """
    page = _make_page_stub()
    page_ai = _make_page_ai_stub(page)

    parent = MagicMock()
    validate_mock = AsyncMock(side_effect=[False, True])
    act_mock = AsyncMock(side_effect=[act_error, None])
    parent.attach_mock(validate_mock, "validate")
    parent.attach_mock(act_mock, "act")

    monkeypatch.setattr(page_ai, "ai_validate", validate_mock)
    monkeypatch.setattr(page_ai, "ai_act", act_mock)
    monkeypatch.setattr(app.DATABASE.scripts, "create_fallback_episode", AsyncMock(return_value=None))

    await page_ai.ai_element_fallback(navigation_goal="real goal", max_steps=5)

    call_names = [c[0] for c in parent.mock_calls]
    assert call_names == ["act", "validate", "act", "validate"]


@pytest.mark.asyncio
async def test_ai_element_fallback_max_steps_one_can_succeed(
    fallback_ctx: aakash_context.AakashContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``max_steps=1`` must be able to succeed when the single act completes the
    goal — guaranteed by a final post-loop validate that runs when the loop
    exhausts without an early break.
    """
    page = _make_page_stub()
    page_ai = _make_page_ai_stub(page)

    validate_mock = AsyncMock(return_value=True)
    act_mock = AsyncMock(return_value=None)
    monkeypatch.setattr(page_ai, "ai_validate", validate_mock)
    monkeypatch.setattr(page_ai, "ai_act", act_mock)
    monkeypatch.setattr(app.DATABASE.scripts, "create_fallback_episode", AsyncMock(return_value=None))

    await page_ai.ai_element_fallback(navigation_goal="real goal", max_steps=1)

    assert act_mock.await_count == 1
    assert validate_mock.await_count == 1


@pytest.mark.asyncio
async def test_ai_element_fallback_raises_when_max_steps_exhausted_without_completion(
    fallback_ctx: aakash_context.AakashContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """If every act runs and the final validate still says incomplete, the
    method raises rather than silently succeeding.
    """
    page = _make_page_stub()
    page_ai = _make_page_ai_stub(page)

    validate_mock = AsyncMock(return_value=False)
    act_mock = AsyncMock(return_value=None)
    monkeypatch.setattr(page_ai, "ai_validate", validate_mock)
    monkeypatch.setattr(page_ai, "ai_act", act_mock)
    monkeypatch.setattr(app.DATABASE.scripts, "create_fallback_episode", AsyncMock(return_value=None))

    with pytest.raises(Exception, match="did not complete within 2 steps"):
        await page_ai.ai_element_fallback(navigation_goal="real goal", max_steps=2)

    assert act_mock.await_count == 2
    assert validate_mock.await_count == 2
