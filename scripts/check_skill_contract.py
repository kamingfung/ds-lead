#!/usr/bin/env python3
"""Fail when a skill breaks the repository contract.

Run it from the repository root:

    python3 scripts/check_skill_contract.py
    python3 scripts/check_skill_contract.py --selftest

The contract is the part a loader or a later edit can get wrong without a test:

- front matter parses as one-line YAML, with only ``name`` and ``description``,
  and ``name`` matches the skill folder
- the skill body has one level-1 heading
- ``README.md`` states the same skill count as ``skills/*/SKILL.md``
- a relative Markdown link points at a file in the repo
- citations live in ``SOURCES.md`` (author-year parentheses, ``et al.``,
  ``adapted from``, ``doi:``)
- a repo-root path in the enforcement table exists
- a skill does not tell the agent to run bare ``python``
"""

from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

ALLOWED_KEYS = ("name", "description")
README_COUNTS = (
    re.compile(r"badge/skills-(\d+)-"),
    re.compile(r'alt="(\d+) skills"'),
    re.compile(r"These (\d+) skills"),
)
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
AUTHOR_YEAR = re.compile(r"\([A-Z][^)\n]{0,120}(?:19|20)\d{2}")
ET_AL = re.compile(r"\bet al\.")
ADAPTED = re.compile(r"adapted from", re.IGNORECASE)
DOI = re.compile(r"\bdoi:", re.IGNORECASE)
# A command, not a ```python fence. `--python` is a uv flag and does not match.
BARE_PYTHON = re.compile(r"(?<![\w.-])python ")
ENFORCEMENT_PATH = re.compile(
    r"`((?:scripts|skills|hooks|docs|examples|\.github)/[A-Za-z0-9_./-]+)`"
)
SKIP_LINK_PREFIXES = ("http://", "https://", "mailto:")


def main() -> int:
    if "--selftest" in sys.argv:
        selftest()
        print("selftest OK")
        return 0
    root = Path.cwd()
    problems = contract_problems(root)
    if problems:
        print("\n".join(problems))
        print(f"check_skill_contract: {len(problems)} problem(s)")
        return 1
    print("check_skill_contract: OK")
    return 0


def contract_problems(root: Path) -> list[str]:
    """Return one message per contract break under ``root``."""
    problems: list[str] = []
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    if not skills:
        problems.append("skills/: no SKILL.md files")
    for path in skills:
        problems.extend(_frontmatter_problems(path, root))
        text = path.read_text(encoding="utf-8")
        body = text.split("---", 2)[2] if text.startswith("---\n") else text
        headings = _h1s(strip_fences(body))
        relative = path.relative_to(root)
        if len(headings) != 1:
            shown = ", ".join(headings) or "(none)"
            problems.append(f"{relative}: expected one level-1 heading, found {shown}")
    problems.extend(_readme_count_problems(root, len(skills)))
    problems.extend(_link_problems(root))
    problems.extend(_citation_problems(root))
    problems.extend(_enforcement_path_problems(root))
    problems.extend(_python_command_problems(root))
    return problems


def _frontmatter_problems(path: Path, root: Path) -> list[str]:
    relative = path.relative_to(root)
    fields, error = parse_frontmatter(path.read_text(encoding="utf-8"))
    if error:
        return [f"{relative}: {error}"]
    problems = []
    for key in fields:
        if key not in ALLOWED_KEYS:
            problems.append(
                f"{relative}: front matter key `{key}` is not allowed; "
                "use name and description (author and license live in plugin.json)"
            )
    for key in ALLOWED_KEYS:
        if key not in fields:
            problems.append(f"{relative}: front matter is missing `{key}`")
    name = fields.get("name", "")
    if name and name != path.parent.name:
        problems.append(
            f"{relative}: name `{name}` does not match the folder `{path.parent.name}`"
        )
    description = fields.get("description", "")
    if "description" in fields and not description.strip():
        problems.append(f"{relative}: description is empty")
    return problems


def parse_frontmatter(text: str) -> tuple[dict[str, str], str | None]:
    """Parse one-line ``name`` / ``description`` front matter.

    Returns ``(fields, error)``. An unquoted value that contains ``: `` is an
    error, because a YAML loader rejects it.
    """
    if not text.startswith("---\n"):
        return {}, "front matter must start with ---"
    end = text.find("\n---", 4)
    if end < 0:
        return {}, "front matter is missing its closing ---"
    fields: dict[str, str] = {}
    for number, line in enumerate(text[4:end].splitlines(), start=2):
        if not line.strip():
            continue
        if line[0] in " \t":
            return {}, f"line {number}: front matter values stay on one line"
        key, separator, raw = line.partition(":")
        if not separator or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key):
            return {}, f"line {number}: expected `key: value`"
        if key in fields:
            return {}, f"line {number}: duplicate key `{key}`"
        value, error = _unquote(raw.strip(), number)
        if error:
            return {}, error
        fields[key] = value
    return fields, None


def _unquote(value: str, number: int) -> tuple[str, str | None]:
    if value.startswith('"'):
        if len(value) < 2 or not value.endswith('"'):
            return "", f"line {number}: description quote is not closed"
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\"), None
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            return "", f"line {number}: description quote is not closed"
        return value[1:-1].replace("''", "'"), None
    if ": " in value:
        return "", (
            f"line {number}: quote this value; an unquoted colon is not valid YAML"
        )
    return value, None


def strip_fences(text: str) -> str:
    """Drop fenced code blocks so a heading inside an example is not a heading."""
    kept: list[str] = []
    fence: tuple[str, int] | None = None
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^(?P<mark>`{3,}|~{3,})", line)
        if marker:
            token = marker.group("mark")
            if fence is None:
                fence = (token[0], len(token))
            elif token[0] == fence[0] and len(token) >= fence[1]:
                fence = None
            else:
                kept.append(line)
            continue
        if fence is None:
            kept.append(line)
    return "".join(kept)


def _h1s(text: str) -> list[str]:
    return [
        line[2:].strip()
        for line in text.splitlines()
        if line.startswith("# ") and not line.startswith("## ")
    ]


def _readme_count_problems(root: Path, count: int) -> list[str]:
    readme = root / "README.md"
    if not readme.is_file():
        return ["README.md: missing, so the skill count cannot be checked"]
    text = readme.read_text(encoding="utf-8")
    problems = []
    for pattern in README_COUNTS:
        found = pattern.findall(text)
        if not found:
            problems.append(f"README.md: no skill count matching `{pattern.pattern}`")
        elif any(int(value) != count for value in found):
            problems.append(
                f"README.md: skill count {found} does not match {count} skill folders"
            )
    return problems


def _link_problems(root: Path) -> list[str]:
    problems = []
    for path in _markdown_files(root):
        for match in LINK.finditer(path.read_text(encoding="utf-8")):
            target = match.group(1)
            if target.startswith(SKIP_LINK_PREFIXES) or target.startswith("#"):
                continue
            path_part, _separator, _fragment = target.partition("#")
            if not path_part:
                continue
            resolved = (path.parent / path_part).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                problems.append(
                    f"{path.relative_to(root)}: link `{target}` leaves the repository"
                )
                continue
            if not resolved.exists():
                problems.append(
                    f"{path.relative_to(root)}: link `{target}` does not exist"
                )
    return problems


def _citation_problems(root: Path) -> list[str]:
    problems = []
    for path in sorted((root / "skills").rglob("*.md")):
        if path.name == "SOURCES.md":
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if (
                AUTHOR_YEAR.search(line)
                or ET_AL.search(line)
                or ADAPTED.search(line)
                or DOI.search(line)
            ):
                problems.append(
                    f"{path.relative_to(root)}:{number}: citation belongs in SOURCES.md"
                )
    return problems


def _enforcement_path_problems(root: Path) -> list[str]:
    path = root / "skills/write-skill/references/enforcement.md"
    if not path.is_file():
        return ["skills/write-skill/references/enforcement.md: missing"]
    problems = []
    for token in ENFORCEMENT_PATH.findall(path.read_text(encoding="utf-8")):
        if not (root / token).is_file():
            problems.append(
                f"skills/write-skill/references/enforcement.md: `{token}` does not exist"
            )
    return problems


def _python_command_problems(root: Path) -> list[str]:
    problems = []
    for path in sorted((root / "skills").rglob("*.md")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if BARE_PYTHON.search(line):
                problems.append(
                    f"{path.relative_to(root)}:{number}: run `python3`, not `python`"
                )
    return problems


def _markdown_files(root: Path) -> list[Path]:
    skipped = {".git", ".venv", "node_modules", "__pycache__"}
    return sorted(
        path
        for path in root.rglob("*.md")
        if not any(part in skipped for part in path.relative_to(root).parts)
    )


def selftest() -> None:
    """Check each rule on a tiny fake repository."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        skill = root / "skills" / "demo"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\n"
            "name: demo\n"
            'description: "Use when testing: the colon stays inside quotes."\n'
            "---\n\n"
            "# Demo\n\n"
            "See [the note](note.md) and [the web](https://example.com).\n\n"
            "```markdown\n"
            "# Not a real heading\n"
            "```\n",
            encoding="utf-8",
        )
        (skill / "note.md").write_text("# Note\n", encoding="utf-8")
        (skill / "SOURCES.md").write_text("See (Ada 2020) et al.\n", encoding="utf-8")
        (root / "README.md").write_text(
            'badge/skills-1- alt="1 skills"\n\nThese 1 skills help.\n',
            encoding="utf-8",
        )
        enforcement = root / "skills/write-skill/references"
        enforcement.mkdir(parents=True)
        (root / "scripts").mkdir()
        (root / "scripts" / "tool.py").write_text("print(1)\n", encoding="utf-8")
        (enforcement / "enforcement.md").write_text(
            "Run `scripts/tool.py`.\n", encoding="utf-8"
        )
        assert contract_problems(root) == [], contract_problems(root)

        (skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Use when testing: this breaks.\n---\n\n# Demo\n",
            encoding="utf-8",
        )
        assert any("unquoted colon" in item for item in contract_problems(root))

        (skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: ok\nauthor: Ada\n---\n\n# Demo\n",
            encoding="utf-8",
        )
        assert any("not allowed" in item for item in contract_problems(root))

        (skill / "SKILL.md").write_text(
            "---\nname: other\ndescription: ok\n---\n\n# Demo\n# Second\n",
            encoding="utf-8",
        )
        problems = contract_problems(root)
        assert any("does not match" in item for item in problems)
        assert any("level-1 heading" in item for item in problems)

        (skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: ok\n---\n\n# Demo\n\n"
            "See [gone](missing.md). Adapted from Ada et al. (Ada 1999), doi:10.1/x.\n"
            "```bash\npython script.py\n```\n",
            encoding="utf-8",
        )
        (root / "README.md").write_text(
            'badge/skills-9- alt="9 skills"\n\nThese 9 skills help.\n',
            encoding="utf-8",
        )
        (enforcement / "enforcement.md").write_text(
            "Run `scripts/missing.py`.\n", encoding="utf-8"
        )
        problems = "\n".join(contract_problems(root))
        for snippet in (
            "does not exist",
            "citation belongs",
            "does not match 1",
            "`scripts/missing.py`",
            "run `python3`",
        ):
            assert snippet in problems, snippet


if __name__ == "__main__":
    sys.exit(main())
