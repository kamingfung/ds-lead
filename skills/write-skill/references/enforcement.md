# Enforcement Table

One row per rule that something other than the agent's memory should hold. `write-skill` asks for this table in section "Fix a Repeated Mistake at the Strongest Level". Read it when a mistake repeats, to see whether the rule has an enforcer. Add a row in the same change as a new check.

Enforcer values: **design** (the mistake cannot happen), **hook** (Claude Code runs it), **pre-commit** or **pre-push** (git runs it), **test** (pytest), **script** (a checker the agent runs by hand), **none: judgment** (no check can decide), **none: manual** (a check exists, but nobody runs it automatically).

| Rule                                                          | Where the rule lives                                    | Enforcer                                                                                                  |
| ------------------------------------------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| A skill pointer names a skill that exists                     | all skills                                              | pre-commit: `scripts/check_skill_refs.py`                                                                 |
| Every PR adds a changelog line                                | `CONTRIBUTING.md`                                       | pre-push: `scripts/check_changelog.py`                                                                    |
| No secret is committed                                        | none (no skill rule)                                    | pre-commit: gitleaks                                                                                      |
| Chart series colors stay apart for every color-vision type    | `make-chart`                                            | test: `skills/make-chart/test_chart_style.py`, `test_categorical_colors_stay_apart_for_every_vision_type` |
| A deck `.pptx` has one page per HTML slide, tabs included     | `make-deck`                                             | test: `test_tsx_holds_one_page_per_html_page`                                                             |
| A pptx gap between inline items is a real space, not a margin | `make-deck`, "Write HTML That Survives the pptx Export" | test: `test_grid4_number_is_followed_by_a_real_space`                                                     |
| A pptx badge is an inline block with a background             | `make-deck`, same section                               | test: `test_badge_is_an_inline_block_so_the_export_draws_its_own_pill`                                    |
| A pptx list has no empty indent where its bullet was dropped  | `make-deck`, same section                               | test: `test_pptx_pages_remove_the_list_indent_that_lost_its_bullet`                                       |
| A deck number comes from data and carries its source          | `make-deck`                                             | design: the kit fills every number from a `Num` with a source                                             |
| Push only once a unit of work is complete                     | `write-pr`, Push and Post                               | hook (optional): `hooks/ask_before_push.py` makes a person decide; completeness is none: judgment         |
| The deck theme and the chart palette share 11 colors          | `make-chart`, `make-deck`                               | pre-commit: `scripts/check_palette_sync.py`                                                               |
| A skill file stays within 200 lines                           | `write-skill`, Sizing Guidelines                        | pre-commit: `scripts/check_skill_files.py`                                                                |
| No two tracked files are byte-identical                       | `write-skill`, Write Skill Files Like Clean Code        | pre-commit: `scripts/check_skill_files.py`                                                                |
| Soundness before style in a review                            | `review-pr`, `references/standard.md`                   | none: judgment                                                                                            |
| A report title states the answer with its key number          | `make-report`                                           | script: `scripts/check_report.py` warns on the title; the agent runs it by hand                           |

## Next candidates

A rule marked "none" has no enforcer yet. Harden one when it is broken a second time, and run the new check on that real case first.
