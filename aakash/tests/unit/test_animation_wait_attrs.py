"""Tests for animation wait span attribute instrumentation."""

from unittest.mock import AsyncMock

import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from aakash.exceptions import AakashPageAnalysisTimeout
from aakash.webeye.utils.page import AakashFrame


@pytest.mark.asyncio
async def test_safe_wait_for_animation_end_classifies_aakash_analysis_timeout(
    span_exporter: InMemorySpanExporter,
) -> None:
    frame = AsyncMock()
    frame.wait_for_load_state = AsyncMock()
    aakash_frame = AakashFrame(frame=frame)
    aakash_frame.wait_for_animation_end = AsyncMock(
        side_effect=AakashPageAnalysisTimeout("Aakash timed out trying to analyze the page")
    )

    await aakash_frame.safe_wait_for_animation_end(caller="test")

    span = next(
        (span for span in span_exporter.get_finished_spans() if span.name == "aakash.browser.wait_for_animation"),
        None,
    )
    assert span is not None
    assert (span.attributes or {}).get("animation_result") == "timeout"
