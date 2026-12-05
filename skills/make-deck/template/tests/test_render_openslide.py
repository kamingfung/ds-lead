"""Tests for the open-slide page of a deck: the TSX source, not the node export."""

import json
import re

from gallery import gallery_deck
from render_html import slide_pages
from render_openslide import render_openslide
from spec import Deck
from theme import HOUSE


def _pages(tsx: str) -> list[str]:
    """Read back the PAGES array that the TSX holds as one JSON literal."""
    match: re.Match[str] | None = re.search(r"const PAGES: string\[\] = (.*);\n", tsx)
    assert match is not None
    return json.loads(match.group(1))


def test_tsx_holds_one_page_per_html_page() -> None:
    deck: Deck = gallery_deck()

    assert _pages(render_openslide(deck, HOUSE)) == slide_pages(deck, HOUSE)


def test_tsx_scales_the_1280_canvas_to_open_slides_1920_canvas() -> None:
    tsx: str = render_openslide(gallery_deck(), HOUSE)

    assert "width: 1280, height: 720, transform: 'scale(1.5)'" in tsx
    assert "width: 1920, height: 1080" in tsx


def test_tsx_styles_come_from_the_deck_css_without_the_viewer_rules() -> None:
    tsx: str = render_openslide(gallery_deck(), HOUSE)

    assert "--ink: #3b1a18;" in tsx
    assert ".slide{position:relative;display:block}" in tsx
    assert ".viewport" not in tsx and "@media print" not in tsx


def test_a_tabbed_slide_gives_one_page_per_tab_and_no_tab_bar() -> None:
    pages: list[str] = slide_pages(gallery_deck(), HOUSE)

    assert not any("tab-bar" in page for page in pages)
    assert sum(1 for page in pages if 'data-layout="tabs"' in page) == 2
