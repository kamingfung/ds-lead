---
name: make-deck
description: "deck formatting and creation standards for any slide deck: a title-only outline first, action titles, 3 to 5 key numbers up front, the right visual for each relationship, a source for every number, and a three-pass review; when data is involved, build the deck from data with the kit, which writes HTML and a .pptx, exported through open-slide, from one spec."
---

# Make a Deck

The deck kit lives in `template/`. It takes one `Deck` spec, places each slide in one of 24 layouts on a 1280 × 720 canvas, and writes an HTML deck and a `.pptx`. The pptx is the HTML pages exported through [open-slide](https://open-slide.dev/docs) (MIT licensed), so it has the layout of the HTML deck. open-slide is the only way to write a `.pptx`: do not write one with python-pptx or another library. Layout names and regions are in [page-types.md](page-types.md). Colors, type and chart rules are in [style.md](style.md). The four layout rules are in [layout.md](layout.md).

## When to Use

- Use this skill for any slide deck: a readout, a workshop or an executive summary.
- Build the deck from data when it carries numbers. Every number then comes from a `Num` with a source.
- Write HTML first. Add a `.pptx` when someone asks for it. Both come from the same spec and the same pages.

## Step 1: Outline Titles First

1. Write every slide title as a full-sentence claim before you write any body text.
2. Read the titles alone. Check that they tell the story in order.
3. Pick a layout for each slide with the table in Step 2.

## Step 2: Pick the Layout by Relationship

| Message                             | Layout                                                                | Chart or block             |
| ----------------------------------- | --------------------------------------------------------------------- | -------------------------- |
| Change over time                    | `chart_3to1`                                                          | `line`                     |
| Bridge between two totals           | `chart_2to1`                                                          | `waterfall`                |
| Part of a whole                     | `chart_1to1`                                                          | `stacked100`               |
| Gain and loss by item               | `chart_table`                                                         | `diverging_bar`            |
| A chart PowerPoint cannot draw      | any chart layout                                                      | `Image` (a make-chart PNG) |
| Scenarios                           | `tabs`                                                                | `column` (two per tab)     |
| One headline figure                 | `big_number`                                                          | `Num`                      |
| 3 or 4 headline figures             | `kpi_split` or `cards3`                                               | `Tile` or `Card`           |
| Detail                              | `table`                                                               | `Table`                    |
| Prioritization                      | `matrix`                                                              | `Matrix`                   |
| A process                           | `flow`                                                                | `Flow`                     |
| A loop                              | `cycle`                                                               | `Cycle`                    |
| A plan                              | `gantt`                                                               | `Gantt`                    |
| Drivers                             | `tree`                                                                | `Tree`                     |
| History of decisions                | `timeline`                                                            | `Timeline`                 |
| Options                             | `options3`                                                            | `Card` (three)             |
| Workshop question                   | `discussion`                                                          | `Bullets` and `Panel`      |
| Opening, divider, prose, references | `cover`, `section`, `brief`, `two_col`, `grid4`, `note`, `references` | Text and bullets, no chart |

## What a pptx Reader Can Edit

open-slide turns the text, boxes and tables of each page into native PowerPoint objects. It turns each SVG, such as a chart or a diagram, into one picture. A chart has no "Edit Data".

| Block                                                                            | In the pptx                       | To change it                                                                          |
| -------------------------------------------------------------------------------- | --------------------------------- | ------------------------------------------------------------------------------------- |
| `Chart` (all five kinds), `Flow`, `Cycle`, `Matrix`, `Gantt`, `Tree`, `Timeline` | One picture of the SVG.           | Change the spec and rebuild.                                                          |
| `Image`                                                                          | Picture.                          | Redraw the PNG with `make-chart` and rebuild.                                         |
| `Table`                                                                          | Text boxes and rules, not a grid. | Edit the cells in PowerPoint.                                                         |
| Text, `Bullets`, `Card`, `Tile`, `Num`, `Panel`                                  | Text boxes and shapes.            | Edit the text in PowerPoint. A number typed there no longer matches its `Num` source. |

## Step 3: Build From Data

1. Compute each number as `Num(value, fmt, source)`. Set `fmt` to a Python format spec such as `,.0f` or `+.1%`, with an optional unit after a space. Set `source` to a query id, run id or file, with its pull date.
2. Build each slide as `Slide(layout, title, kicker=..., lead=..., regions={...})`. Name the regions as [page-types.md](page-types.md) lists them.
3. Collect the slides in `Deck(title, short_title, as_of, slides)`.
4. Call `validate(deck)`. It raises `ValueError` and names the slide number when a region has the wrong block type, too many items or no required block.
5. Write the string from `render_html(deck, HOUSE)` to an `.html` file.
6. Call `export_pptx(deck, HOUSE, Path("deck.pptx"))` from `render_openslide`. Do this only when someone asks for a pptx. It needs Node, npm and Chrome. The first call installs open-slide 2.0.1 into `~/.cache/make-deck/`, with the dependency versions in `template/open-slide-project/package-lock.json` (`npm ci`) (set `MAKE_DECK_HOME` to move it; set `CHROME` when Chrome is not in a standard place). Each call takes about 15 seconds.
7. Print the PDF with the headless Chrome command in `examples/deck-gallery/README.md`.

The footer source line and the `Backup · Sources` slides come from the `Num` sources. You do not write them by hand. To see every layout, run `python3 gallery.py <dir>` from `template/` with `PYTHONPATH=.`. The command writes a sample deck with one slide per layout.

## Write HTML That Survives the pptx Export

open-slide turns the DOM into shapes. It keeps an element's box, background and text. It drops CSS that has no PowerPoint form. Follow these rules in `deck.css` and `render_html.py`; the tests in `test_render_openslide.py` guard them.

- Make a gap between two inline items a real space character. A `margin` on an inline span is dropped, so "1Before" runs together.
- Give a pill or badge `display:inline-block` and a background. The export then draws it as its own shape beside the text. A plain inline span merges into its parent's text.
- Do not rely on list bullets or `padding-left` for a list. The export drops the bullet and keeps the indent, so `render_openslide.py` removes both for the pptx only.
- After any CSS change, rebuild `examples/deck-gallery/gallery.pptx` and look at the slides it affects.

## Two Modes

- **Readout**: a result for decision-makers. Use the full anatomy, with 3 to 5 key numbers up front.
- **Workshop**: a working session. Lead with graphics: `discussion`, `flow`, `cycle`, `timeline` and `options3`. Use one headline number at most. Question titles are allowed.

## Content Rules

- The title states the point in a full sentence.
- On chart layouts, the lead line is the chart title: metric, unit and window. The lead line is bold.
- Give each slide one message.
- Use at most 4 bullets per card or panel.
- Every number is a `Num`. Never type a number by hand.
- `Num.text()` writes a true minus sign (−) for negative values. Do not type a hyphen for a negative number.
- Name each term at its first use.

## Review in Three Passes

1. Story: read the titles alone. They should read as the summary of the deck.
2. Numbers: check that every figure has a source. The `Backup · Sources` slides list each one.
3. Design: apply [layout.md](layout.md) (align, scale, group, space). Open the HTML and the pptx. Check that no text overflows and that labels are clear. Open the pptx in PowerPoint and compare each page with the HTML.

## Files

| File                  | Holds                                                                                                                              |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `theme.py`            | `Theme` tokens (colors, fonts, type sizes), the `HOUSE` theme and `fit_px`.                                                        |
| `spec.py`             | `Num`, the blocks, `Slide`, `Deck`, `validate` and the `Backup · Sources` slides.                                                  |
| `layouts.py`          | The canvas, the header and footer boxes and the 24 layouts in `LAYOUTS`.                                                           |
| `charts.py`           | Chart data and the five SVG chart kinds: `line`, `column`, `waterfall`, `diverging_bar` and `stacked100`.                          |
| `render_html.py`      | `render_html(deck, theme)`, which returns one self-contained HTML page.                                                            |
| `deck.css`            | Styles for every slide. The pptx pages use only this file.                                                                         |
| `viewer.css`          | Styles for the HTML viewer only: the stage, the current slide, the print rules.                                                    |
| `deck.js`             | Keyboard, swipe and tab navigation for the HTML deck.                                                                              |
| `render_openslide.py` | `render_openslide(deck, theme)`, which returns an open-slide page, and `export_pptx(deck, theme, path)`, which writes the `.pptx`. |
| `export_pptx.mjs`     | Drives headless Chrome to click open-slide's "Export as PPTX". `export_pptx` runs it.                                              |
| `gallery.py`          | The sample deck with one slide per layout, and the command that writes it.                                                         |

The pptx export needs no Python package. The tests live in `template/tests/`; they check the open-slide page and stub the export.
