"""Tests for scroll_to_top and scroll_to_next_page None-guard in AakashFrame."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from aakash.webeye.utils.page import AakashFrame


@pytest.fixture
def aakash_frame() -> AakashFrame:
    """Create a AakashFrame with a mock frame."""
    frame = AsyncMock()
    sf = AakashFrame.__new__(AakashFrame)
    sf.frame = frame
    return sf


@pytest.mark.asyncio
async def test_scroll_to_top_returns_float(aakash_frame: AakashFrame) -> None:
    with patch.object(AakashFrame, "evaluate", new_callable=AsyncMock, return_value=123.45):
        result = await aakash_frame.scroll_to_top(draw_boxes=False, frame="", frame_index=0)
    assert result == 123.45
    assert isinstance(result, float)


@pytest.mark.asyncio
async def test_scroll_to_top_none_returns_zero(aakash_frame: AakashFrame) -> None:
    with patch.object(AakashFrame, "evaluate", new_callable=AsyncMock, return_value=None):
        result = await aakash_frame.scroll_to_top(draw_boxes=False, frame="", frame_index=0)
    assert result == 0.0
    assert isinstance(result, float)


@pytest.mark.asyncio
async def test_scroll_to_top_string_returns_zero(aakash_frame: AakashFrame) -> None:
    with patch.object(AakashFrame, "evaluate", new_callable=AsyncMock, return_value="bad"):
        result = await aakash_frame.scroll_to_top(draw_boxes=False, frame="", frame_index=0)
    assert result == 0.0


@pytest.mark.asyncio
async def test_scroll_to_next_page_returns_float(aakash_frame: AakashFrame) -> None:
    with patch.object(AakashFrame, "evaluate", new_callable=AsyncMock, return_value=500.0):
        result = await aakash_frame.scroll_to_next_page(draw_boxes=False, frame="", frame_index=0)
    assert result == 500.0
    assert isinstance(result, float)


@pytest.mark.asyncio
async def test_scroll_to_next_page_none_returns_zero(aakash_frame: AakashFrame) -> None:
    with patch.object(AakashFrame, "evaluate", new_callable=AsyncMock, return_value=None):
        result = await aakash_frame.scroll_to_next_page(draw_boxes=False, frame="", frame_index=0)
    assert result == 0.0
    assert isinstance(result, float)
