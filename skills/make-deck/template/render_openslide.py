"""Export a deck to .pptx through open-slide, the only pptx path of this kit.

``render_html`` draws every slide as absolutely placed HTML on a 1280 x 720 canvas. This module
wraps those same pages in an open-slide project (a 1920 x 1080 canvas, scaled 1.5 x) and drives
open-slide's "Export as PPTX". The pptx therefore has the layout of the HTML deck. Text, boxes and
tables are native shapes; each chart and diagram is a picture.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import uuid
import urllib.request
from pathlib import Path

from render_html import deck_css, slide_pages
from spec import Deck
from theme import Theme

HERE: Path = Path(__file__).resolve().parent
CLI_VERSION: str = "2.0.1"
SCALE: float = 1.5  # open-slide's canvas is 1920 x 1080; the kit's is 1280 x 720
CACHE: Path = (
    Path(os.environ.get("MAKE_DECK_HOME", Path.home() / ".cache" / "make-deck"))
    / f"open-slide-{CLI_VERSION.replace('.', '-')}"
)

PAGE_TSX: str = """\
import type { Page, SlideMeta } from '@open-slide/core';

export const meta: SlideMeta = { title: %(title)s };

const CSS = %(css)s;
const PAGES: string[] = %(pages)s;

const page = (html: string): Page => () => (
  <div style={{ width: 1920, height: 1080, overflow: 'hidden', position: 'relative' }}>
    <style>{CSS}</style>
    <div
      style={{ width: 1280, height: 720, transform: 'scale(%(scale)s)', transformOrigin: '0 0' }}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  </div>
);

export default PAGES.map(page) satisfies Page[];
"""

# The slide styles are made for the HTML viewer, which hides every .slide but one.
# open-slide drops list bullets, so a bulleted list would keep an empty indent: remove the indent.
EMBED_CSS: str = (
    ".slide{position:relative;display:block}\nul{list-style:none;padding-left:0}\n"
)


def render_openslide(deck: Deck, theme: Theme) -> str:
    """Return the ``index.tsx`` source of an open-slide slide: one page per HTML slide.

    A tabbed slide gives one page per tab. Sources slides come last, as in the HTML deck.
    """
    return PAGE_TSX % {
        "title": json.dumps(deck.title, ensure_ascii=False),
        "css": json.dumps(deck_css(theme) + EMBED_CSS, ensure_ascii=False),
        "pages": json.dumps(slide_pages(deck, theme), ensure_ascii=False),
        "scale": SCALE,
    }


def export_pptx(deck: Deck, theme: Theme, out_path: Path) -> None:
    """Write the deck to ``out_path`` as a .pptx, through a headless Chrome and open-slide.

    The first call scaffolds the project into ``CACHE`` (needs network, node and npm). Chrome must
    be installed; set ``CHROME`` to its executable when it is not in a standard place.
    """
    chrome: str | None = find_chrome()
    if chrome is None:
        raise RuntimeError("Chrome not found. Set CHROME to its executable.")
    project: Path = _project()
    # One slide id per call, so two parallel exports in the shared project do not clobber each other.
    slide_id: str = f"deck-{uuid.uuid4().hex[:8]}"
    slide_dir: Path = project / "slides" / slide_id
    slide_dir.mkdir(parents=True, exist_ok=True)
    (slide_dir / "index.tsx").write_text(
        render_openslide(deck, theme), encoding="utf-8"
    )
    web_port: int = _free_port()
    out_path = Path(out_path).resolve()
    with tempfile.TemporaryDirectory(prefix="make-deck-pptx-") as tmp:
        server: subprocess.Popen[bytes] = subprocess.Popen(
            ["npm", "run", "dev", "--", "--port", str(web_port)],
            cwd=project,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        try:
            url: str = f"http://localhost:{web_port}/s/{slide_id}"
            _wait_for(url, server)
            subprocess.run(
                ["node", str(HERE / "export_pptx.mjs"), url, tmp, str(_free_port())],
                check=True,
                env={**os.environ, "CHROME": chrome},
            )
            made: list[Path] = sorted(Path(tmp).glob("*.pptx"))
            out_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(made[0]), out_path)
        finally:
            _stop(server)
            shutil.rmtree(slide_dir, ignore_errors=True)


def _project() -> Path:
    """Return the cached open-slide project, scaffolding it on first use."""
    if not (CACHE / "package.json").exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["npx", "-y", f"@open-slide/cli@{CLI_VERSION}", "init", CACHE.name],
            cwd=CACHE.parent,
            check=True,
        )
        # init resolves the dependency ranges of the day; install the versions this kit was tested with.
        for name in ("package.json", "package-lock.json"):
            shutil.copy(HERE / "open-slide-project" / name, CACHE / name)
        subprocess.run(["npm", "ci"], cwd=CACHE, check=True)
    return CACHE


def find_chrome() -> str | None:
    """Return the Chrome executable: ``CHROME``, a standard install path, or one on the PATH."""
    candidates: list[str | None] = [
        os.environ.get("CHROME"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ]
    return next((c for c in candidates if c and Path(c).exists()), None)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for(url: str, server: subprocess.Popen[bytes], seconds: int = 90) -> None:
    deadline: float = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError(
                f"open-slide dev server exited with code {server.returncode}"
            )
        try:
            urllib.request.urlopen(url, timeout=2).close()
            return
        except OSError:
            time.sleep(0.5)
    raise RuntimeError(f"open-slide did not serve {url} within {seconds} s")


def _stop(server: subprocess.Popen[bytes]) -> None:
    """End npm and its child, the dev server; they share one process group."""
    if sys.platform == "win32":
        server.terminate()
        return
    group: int = server.pid  # start_new_session made the server its own group leader
    try:
        os.killpg(group, signal.SIGTERM)
        server.wait(timeout=10)
    except ProcessLookupError:
        pass
    except subprocess.TimeoutExpired:
        os.killpg(group, signal.SIGKILL)
        server.wait()
