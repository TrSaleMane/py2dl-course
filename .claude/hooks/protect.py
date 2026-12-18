#!/usr/bin/env python3
"""命題・カーネル・生成物を、エージェントがファイル編集のツールで書き換えられないようにする（PreToolUse フック）。

対象のツールは Edit・Write・MultiEdit・NotebookEdit。書き換えようとしたパスが守る対象なら、
終了コード 2 で止め、理由を Claude に返す。

守る対象（CLAUDE.md の「命題とカーネル」）
- 命題：curriculum.yaml、lessons/*/challenge.yaml
- カーネル：checker/、scripts/、tests/、.github/、.claude/hooks/、.claude/settings.json、requirements-dev.txt
- 生成物：notebooks/（scripts/build_notebooks.py で作る）

Bash からの書き込みまでは止められない。そこは CODEOWNERS のレビューで守る。
人間がこれらを変えるときは、Claude を通さずに編集するか、.claude/settings.json からこのフックを外す。
"""

from __future__ import annotations

import json
import os
import sys
from fnmatch import fnmatch
from pathlib import Path

PROPOSITIONS = ["curriculum.yaml", "lessons/*/challenge.yaml"]
KERNEL = [
    "checker/*",
    "scripts/*",
    "tests/*",
    ".github/*",
    ".claude/hooks/*",
    ".claude/settings.json",
    "requirements-dev.txt",
]
GENERATED = ["notebooks/*"]

TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def classify(rel: str) -> str | None:
    """守る対象なら種類を返す。fnmatch の * は / もまたぐので、"checker/*" は下の階層も含む。"""
    for kind, patterns in (("命題", PROPOSITIONS), ("カーネル", KERNEL), ("生成物", GENERATED)):
        if any(fnmatch(rel, p) for p in patterns):
            return kind
    return None


def relative(path: str, project: Path) -> str | None:
    p = Path(path)
    if not p.is_absolute():
        p = project / p
    try:
        return p.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        return None  # リポジトリの外


REASONS = {
    "命題": "命題（合格条件）は人間が書く。変えたい理由があれば、作業を止めて報告する",
    "カーネル": "カーネル（判定の仕組み）はレビュー後に凍結している。不具合は直さずに報告する",
    "生成物": "notebooks/ は生成物。lessons/ を直して python scripts/build_notebooks.py を実行する",
}


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if event.get("tool_name") not in TOOLS:
        return 0
    tool_input = event.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not path:
        return 0
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    rel = relative(path, project)
    if rel is None:
        return 0
    kind = classify(rel)
    if kind is None:
        return 0
    print(f"{rel} は{kind}なので編集しない。{REASONS[kind]}（CLAUDE.md の「命題とカーネル」）", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
