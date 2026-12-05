"""Tests for the Image block: a picture, such as a make-chart PNG, in a chart region."""

import struct
import zlib
from pathlib import Path

import pytest

from render_html import render_html, slide_pages
from spec import Bullet, Bullets, Deck, Image, Slide, validate
from theme import HOUSE

SOURCE: str = "Orders warehouse extract, 2025"
ALT: str = "Histogram of order sizes, peaking at 3 items"


def _png(folder: Path, width: int = 400, height: int = 200) -> str:
    def chunk(kind: bytes, data: bytes) -> bytes:
        body: bytes = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    rows: bytes = (b"\x00" + b"\xff" * 3 * width) * height  # white, filter byte 0
    path: Path = folder / "chart.png"
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )
    return str(path)


def _deck(image: Image) -> Deck:
    slide: Slide = Slide(
        "chart_2to1",
        "Most orders hold 3 items",
        lead="Order size, items per order, 2025",
        regions={
            "chart": image,
            "takeaways": Bullets((Bullet("Peak", "3 items"),), heading="Takeaways"),
        },
    )
    return Deck("Orders", "Orders", "2026-11-27", (slide,))


def test_chart_regions_accept_an_image(tmp_path: Path) -> None:
    validate(_deck(Image(_png(tmp_path), ALT, SOURCE)))


@pytest.mark.parametrize("name", ["missing.png", "chart.jpg"])
def test_validate_rejects_a_missing_or_non_png_image(tmp_path: Path, name: str) -> None:
    path: Path = tmp_path / name
    if name.endswith(".jpg"):
        path.write_bytes(b"\xff\xd8\xff")  # a JPEG header, not a PNG
    with pytest.raises(ValueError, match="image needs an existing .png file"):
        validate(_deck(Image(str(path), ALT, SOURCE)))


def test_validate_rejects_an_image_without_alt_text(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="image needs alt text"):
        validate(_deck(Image(_png(tmp_path), " ", SOURCE)))


def test_html_embeds_the_png_with_alt_text_and_lists_its_source(tmp_path: Path) -> None:
    html: str = render_html(_deck(Image(_png(tmp_path), ALT, SOURCE)), HOUSE)

    assert '<img src="data:image/png;base64,' in html
    assert f'alt="{ALT}"' in html
    assert f"Source: {SOURCE}" in html


def test_pptx_pages_embed_the_png_with_alt_text(tmp_path: Path) -> None:
    pages: list[str] = slide_pages(
        _deck(Image(_png(tmp_path, 400, 200), ALT, SOURCE)), HOUSE
    )

    assert '<img src="data:image/png;base64,' in pages[0]
    assert f'alt="{ALT}"' in pages[0]
