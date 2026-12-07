"""Fail a push that changes model code but not the model's MODEL.md.

A model doc is ``MODEL.md`` in the folder that holds the model's code (skill
``write-docs``, section 8). A ``.py`` file changed under a folder with a
``MODEL.md`` needs that ``MODEL.md`` changed on the same branch.

pre-commit runs this as a pre-push hook: ``python3 scripts/check_model_doc.py --base origin/main``.
``--selftest`` checks the rule on a list of paths.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path, PurePosixPath

from check_changelog import changed_files

DOC = "MODEL.md"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check that MODEL.md changes with its model code."
    )
    parser.add_argument(
        "--base", default="origin/main", help="base ref to compare with"
    )
    parser.add_argument(
        "--selftest", action="store_true", help="run the built-in tests and exit"
    )
    args = parser.parse_args()
    if args.selftest:
        selftest()
        print("selftest OK")
        return 0
    try:
        changed: list[str] = changed_files(args.base)
    except subprocess.CalledProcessError as err:
        print(err.stderr, end="", file=sys.stderr)
        return err.returncode
    docs: list[str] = sorted(str(p) for p in Path().rglob(DOC))
    stale: list[str] = missing_docs(changed, docs)
    if not stale:
        print("check_model_doc: OK")
        return 0
    print(
        f"check_model_doc: model code changed since {args.base}, but not {', '.join(stale)}. "
        "Update the model doc in the same branch (skill write-docs, section 8).",
        file=sys.stderr,
    )
    return 1


def missing_docs(changed: list[str], docs: list[str]) -> list[str]:
    """Return each model doc whose folder has a changed .py file while the doc is unchanged."""
    stale: list[str] = []
    for doc in docs:
        folder: PurePosixPath = PurePosixPath(doc).parent
        code_changed: bool = any(
            path.endswith(".py") and folder in PurePosixPath(path).parents
            for path in changed
        )
        if code_changed and doc not in changed:
            stale.append(doc)
    return stale


def selftest() -> None:
    """Assert the rule on path lists, nested folders included."""
    docs: list[str] = ["models/churn/MODEL.md", "MODEL.md"]
    assert missing_docs([], docs) == []
    assert missing_docs(["models/churn/fit.py"], docs) == docs
    assert missing_docs(["models/churn/fit.py", "models/churn/MODEL.md"], docs) == [
        "MODEL.md"
    ]
    assert missing_docs(["models/churn/README.md"], docs) == []
    assert missing_docs(["models/churnx/fit.py"], ["models/churn/MODEL.md"]) == []
    assert missing_docs(["models/churn/sub/a.py"], ["models/churn/MODEL.md"]) == [
        "models/churn/MODEL.md"
    ]


if __name__ == "__main__":
    sys.exit(main())
