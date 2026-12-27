from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from aakash.core.script_generations.script_aakash_page import ScriptAakashPage
from aakash.core.script_generations.aakash_page import AakashPage
from aakash.core.script_generations.aakash_page_ai import AakashPageAi


class AiStub:
    pass


class ScrapedPageStub:
    def __init__(self) -> None:
        self._browser_state = SimpleNamespace(begin_navigation=MagicMock(), record_navigation_result=AsyncMock())


def build_navigation_page(
    page_type: type[AakashPage], scraped_page: ScrapedPageStub | SimpleNamespace, ai: AiStub | AakashPageAi
) -> tuple[AakashPage, MagicMock]:
    raw_page = MagicMock(spec=["goto", "url", "title", "on", "remove_listener", "context"])
    raw_page.goto = AsyncMock()
    raw_page.url = "about:blank"
    raw_page.title = AsyncMock(return_value="")
    with patch("aakash.core.script_generations.aakash_page.Page.__init__", return_value=None):
        if page_type is ScriptAakashPage:
            return ScriptAakashPage(scraped_page=scraped_page, page=raw_page, ai=ai), raw_page
        return page_type(page=raw_page, ai=ai), raw_page
