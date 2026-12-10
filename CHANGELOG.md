# Changelog

What changed for a user of the `ds-lead` plugin, newest release first. A release is a Semantic Versioning tag `vMAJOR.MINOR.PATCH` on `main`; [CONTRIBUTING.md](CONTRIBUTING.md) says which number to bump. "Unreleased" lists what is merged to `main` but not yet tagged. Every pull request (PR) adds one line under Unreleased.

## Unreleased

- `make-deck`, `make-report`, `make-chart`: new shared [layout rules](skills/make-deck/layout.md) (align, scale, group, space), with a workflow, three gotchas and a 25 to 35 percent whitespace rule of thumb that fits slides and posters, not dense tables or dashboards. Each skill's review step points to it. No skill is added, so no trigger changes.
- `make-deck`: `Theme` gains `taupe`, `camel` and `light_grey` (the chart `--grey`), and `scripts/check_palette_sync.py` now checks them against `make-chart/palette.css` (14 shared colors, was 11). No existing color changes.
- `worktrees`: your own worktrees now live in `<repo>-worktrees/<branch>`, the same folder the Claude desktop app uses (it adds a `-<suffix>`), instead of `<repo>.worktrees/`. Leave every worktree you did not create alone. Existing `<repo>.worktrees/` folders keep working; move them with `git worktree move`.
- `make-chart`: two new neutral colors, `--taupe` and `--camel`, and a color-pairing table in the palette README (four partners for each of 11 base colors), with a test that every token in it exists. No existing color changes.
- `make-deck`: open-slide is now the only way to write a `.pptx`. `render_openslide.export_pptx` wraps the HTML pages in an open-slide project and exports them, so the pptx has the layout of the HTML deck. Charts and diagrams are pictures, not native charts, so they have no "Edit Data". `render_pptx.py`, `points()` and the python-pptx and Pillow dependencies are gone, and a rebuilt `.pptx` no longer has identical bytes. The export needs Node, npm and Chrome. `deck.css` now holds slide styles only; `viewer.css` holds the HTML viewer's. The gallery and the food-supply example are regenerated, and `deck-gallery/gallery.pptx` is rebuilt.
- `make-deck`: the pptx export installs open-slide from a committed lockfile, gives each call its own slide id so parallel exports do not clash, stops its dev server with SIGKILL when SIGTERM fails, and fails at once when the server exits. A test exports a 2-slide deck and skips when node, npm or Chrome is missing.
- `make-deck`: new `SKILL.md` section "Write HTML That Survives the pptx Export" and three tests keep three export losses fixed: a number glued to its heading, a badge drawn inside its tag text, and an empty list indent. The pptx also drops a list indent where open-slide drops the bullet.
- `make-deck`: the `RECOMMENDED` badge on a card is an inline block, so a pptx draws it as its own pill beside the tag.
- `session`: the progress file gains an append-only Results section that logs each analysis result with its date and data snapshot, so a result that moves with the data stays traceable. `write-docs`: new section 8, Model Docs, defines one `MODEL.md` per model folder; new pre-push check `scripts/check_model_doc.py` fails a branch that changes model code without its `MODEL.md`. `plan-work`: new step 3 and section Oracle Sizing, a go or no-go on the impact of a perfect model.
- `worktrees`: names the app-managed folder `<repo>-worktrees/<branch>-<suffix>` as an exception next to `.claude/worktrees/`, so agents leave it alone and create their own in `<repo>.worktrees/`.
- `plan-training`: the four reference files pass Prettier, so the pre-push check no longer rewrites them. No content change.
- `defaults` loads under a YAML parser. `plan-training` and `review-pr` keep citations in `SOURCES.md`. The README skill count matches the 16 skills. A check fails when skill front matter, that count, a relative link, a citation outside `SOURCES.md`, or a path in the enforcement table is wrong. ([#22](https://github.com/kamingfung/ds-lead/pull/22))
- Claude Code installs the plugin from `.claude-plugin/marketplace.json`; before, `claude plugin update` could not find it. `coding`: a deliberate-simplification comment may carry a tag word.
- `write-docs`: no longer triggers on a PR description (`write-pr`) or a chat reply (`debrief`), so each case has one skill.
- `write-skill`: an audit procedure for a set of agent instructions (inventory, conflicts, classification, ablation, report) in `references/audit.md`.
- `solve`: Step 1 gives each assumption a verdict (Keep, Discard or Investigate) and makes every Investigate a tree branch. Step 2 checks "team X does it" analogies against X's constraints. Step 3 drops any design component the success criterion does not need.

## v1.2.0 (2026-11-27)

One new `make-deck` block and a decisions log: no skill was removed or renamed.

- `make-deck`: new `Image` block puts a PNG, such as a `make-chart` histogram, in any chart region. The HTML embeds it, and the pptx centers it at its own aspect ratio, with its alt text and its source in the footer. `SKILL.md` gains a table of what a pptx reader can edit: "Edit Data" works only on the five chart kinds. ([#15](https://github.com/kamingfung/ds-lead/pull/15))
- New `docs/decisions.md` records repository-wide decisions with the options rejected and why. Its first entries explain why deck charts stay native PowerPoint charts and not `make-chart` pictures. `make-deck`: new tests fail when a chart kind lacks a label or a pptx builder. ([#14](https://github.com/kamingfung/ds-lead/pull/14))

## v1.1.0 (2026-11-27)

Docs, checks and fixes since the first release: no skill was removed or renamed.

- `workflows`: each workflow now opens with an arrow chain of its steps and a line for each branch, so an agent sees the path before the numbered steps.
- `make-chart`, `make-deck`: new `scripts/check_palette_sync.py`, run by pre-commit when `palette.css` or `theme.py` changes, fails when the 11 colors the deck and the charts share differ.
- `defaults` now covers only the challenge posture and reply style, so it loads less on every task. Parallel Work and Briefs moved into `defaults/references/delegation.md`; Remote Writes and Traceability moved into `write-pr` as "Push and Post" and "Tracker Issue" (its description now also triggers before a push or PR comment); the description is one case. `workflows` and `session` point to the new homes.
- New `hooks/` folder with an optional Claude Code hook, `ask_before_push.py`, that makes every `git push` and `gh pr` or `gh issue` write ask the user first; it backs the `defaults` rule "push only once a unit of work is complete" and does not turn on at install. `write-skill` now links `references/enforcement.md`, a table of which rule has which enforcer (hook, test, pre-commit, or judgment). New pre-commit check `scripts/check_skill_files.py` fails on a skill Markdown file over 200 lines or two tracked files with the same bytes. `coding` (Prove It Works) gains the rule "write a repeatable result as a script and run it". `write-skill` drops the section "Front Matter and Loading", which listed Claude and Kiro file formats, and the other Claude and Kiro wording and the section "Pointer files".
- `coding`: `python-pipeline.md` now points to the repository's English variant rule, matching `SKILL.md`.
- Removed every remaining mention of the deleted `check-backtest` skill: the README table, install line and workflow picture, `THIRD_PARTY_NOTICES.md`, and a broken link in `workflows` (step 5 now points to `write-pr`, Results). The README's "Customize colors and fonts" section no longer points to deleted deck files.
- `make-deck`: a waterfall now labels a decrease below its bar and an increase above it, in both the HTML and the `.pptx` renderer, as `make-chart` does; the example and gallery are regenerated.
- `coding`: the language rule now says to match the repository's English variant instead of requiring American English, and the logging examples say "step" for a pipeline unit. `plugin.json`: the author name is Ka Ming Fung.
- `plan-training`: the active lecture template sizes each phase as a share of the session, with minutes shown for a 50-minute class as an example.
- `plan-work`: step 1 now names the approver (the Accountable role in RACI) plus the people to consult and inform, and the plan template has `Consulted` and `Informed` lines.
- `make-chart`: removed `skills/make-chart/LICENSE`, a byte-identical copy of the root `LICENSE`.
- `write-skill`: new section "Write Skill Files Like Clean Code": name what a file does, keep one source of truth for values, avoid duplicate files, keep reference data with its owner, use a parameter for what varies, simplify, and check a claim before you write it.
- `coding`, `debrief`, `review-pr`, `solve`, `workflows`, `write-docs`, `write-pr`, `defaults`, `make-deck`: moved every citation out of the skill files into a `SOURCES.md` beside each skill, which lists which idea, number or quote comes from which source; the skill text no longer carries attributions, so the agent loads less. `write-skill` has the rule.
- `make-chart`: added `README.md` with the palette's provenance (Okabe-Ito hue roles, measured color distances) and the steps to change it; a test now fails when two series colors come too close under any color-vision simulation; the function list moved from `SKILL.md` into the `chart_style.py` docstring.
- `make-deck`: `render_pptx` writes the same bytes for the same deck, so a rebuild no longer shows `.pptx` files as changed.

## v1.0.0 (2026-11-27)

First release: 16 agent skills for data science work that ends in a decision.

- **Plan, frame and deliver:** `plan-work`, `plan-training`, `solve`, `debrief`, `make-report`, `make-chart` and `write-docs`. Each skill cites its public sources in a Sources section.
- **Decks:** `make-deck` builds a deck from one `Deck` spec with 24 layouts. An HTML renderer and a native, editable `.pptx` renderer (python-pptx) place the same boxes. Every number carries its source into the footer and the `Backup · Sources` slides.
- **Charts:** `make-chart` gives 15 matplotlib recipes on a colorblind-safe palette, with axis and gridline rules.
- **Build and review:** `coding`, `worktrees`, `review-pr` and `write-pr`.
- **How the agent works:** `defaults`, `workflows`, `session` and `write-skill`.
- Examples: `examples/global-food-supply` (a deck, a `.pptx` and a one-page report built from public Our World in Data CSVs), `examples/deck-gallery` (every layout) and `examples/make-chart` (every recipe).
- `scripts/check_skill_refs.py`: a pre-commit check that fails when a skill points to a skill that does not exist.
- pre-commit config: ruff, prettier and gitleaks. MIT license.
