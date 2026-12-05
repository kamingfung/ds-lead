# Audit Agent Instructions

Run this audit on a set of agent instructions: a repository's `CLAUDE.md` or `AGENTS.md`, its skills and rules, or a personal setup such as `~/.claude/`. The goal is less text, with each rule held by the strongest enforcer that works (section Fix a Repeated Mistake at the Strongest Level in `SKILL.md`).

## 1. Inventory

1. List every instruction file with its size in bytes and when it loads: every session, on demand, or in one role only. Pass: the table covers every instruction file and every plugin the setup enables.
2. Compare each installed plugin with its source. Pass: the installed version or commit equals the source's latest, or the gap is reported.
3. List byte-identical copies: `find <dir> -type f -name '*.md' -exec shasum {} + | awk '{print $1}' | sort | uniq -d`. Pass: the command prints nothing, or each copy is reported.

## 2. Find Conflicts

1. Check each prose rule about an action against the setting that governs it, such as a rule to ask before a push against the permission `allow` and `ask` lists. Pass: every action rule matches its setting, or the mismatch is reported. A setting wins over prose.
2. Check each rule that overrides a plugin or hook against the text the plugin injects. Pass: no rule contradicts injected text, or the contradiction is reported.

## 3. Classify Each Rule

Give each rule one class:

| Class                                            | Action                                                          |
| ------------------------------------------------ | --------------------------------------------------------------- |
| Restates code, a type, a setting or another file | Delete it, or point to the source                               |
| A check can decide it                            | Move it to a setting, hook, lint or test, then delete the prose |
| Judgment                                         | Keep it, in one sentence                                        |

Pass: every rule has a class. Record each moved rule in the repository's enforcement table.

## 4. Ablate Only What Is Left

Test whether the remaining text changes behavior only when a rule is costly to keep and its effect is in doubt.

1. Write the prune rule before any run, such as "drop the text unless its median score beats the run without it by 2 points".
2. Run at least 3 fresh sessions per condition on commits that differ only in the text under test.
3. Check each transcript for which files the agent opened.
4. Grade the diffs and outputs blind, with branch names and commit IDs removed, by a separate judge model and by automated tests.

Pass: each tested text is kept or dropped by the rule written in step 1.

Keep each guardrail for a rare, costly event, such as a push, a merge or leaked data, out of the ablation. A few typical tasks never trigger it, so it scores as dead weight. Hold it with a setting or hook instead.

## 5. Report

Report the answer first, then the findings by severity: conflicts, then stale installs, then deletions and moves. Each finding names the file and line and the fix. Ask before you change a setting, a plugin install or another person's repository.
