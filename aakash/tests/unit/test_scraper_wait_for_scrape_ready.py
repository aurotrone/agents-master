from unittest.mock import AsyncMock, patch

import pytest

from aakash.config import settings
from aakash.webeye.scraper import scraper
from aakash.webeye.utils.page import AakashFrame


@pytest.mark.asyncio
async def test_wait_for_scrape_ready_uses_page_ready_when_enabled() -> None:
    aakash_frame = AakashFrame(frame=AsyncMock())

    with (
        patch.object(scraper, "_should_use_page_ready_wait", return_value=True),
        patch.object(aakash_frame, "wait_for_page_ready") as wait_for_page_ready,
        patch.object(aakash_frame, "safe_wait_for_animation_end") as wait_for_animation,
    ):
        await scraper._wait_for_scrape_ready(aakash_frame)

    wait_for_page_ready.assert_awaited_once_with(
        network_idle_timeout_ms=settings.PAGE_READY_NETWORK_IDLE_TIMEOUT_MS,
        loading_indicator_timeout_ms=settings.PAGE_READY_LOADING_INDICATOR_TIMEOUT_MS,
        dom_stable_ms=settings.PAGE_READY_DOM_STABLE_MS,
        dom_stability_timeout_ms=settings.PAGE_READY_DOM_STABILITY_TIMEOUT_MS,
        deadline=None,
    )
    wait_for_animation.assert_not_awaited()
