"""保護のフック（.claude/hooks/protect.py）のテスト。"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
HOOK = REPO / ".claude" / "hooks" / "protect.py"


def run(tool, path, project=REPO):
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    event = {"tool_name": tool, "tool_input": {key: str(path)}, "cwd": str(project)}
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        env={"CLAUDE_PROJECT_DIR": str(project)},
    )


@pytest.mark.parametrize(
    "rel",
    [
        "curriculum.yaml",
        "lessons/03_functions/challenge.yaml",
        "checker/core.py",
        "scripts/_lib.py",
        "tests/fixtures/sample_repo/lessons/00_sample/challenge.yaml",
        ".github/workflows/ci.yml",
        ".github/CODEOWNERS",
        ".claude/hooks/protect.py",
        ".claude/settings.json",
        "requirements-dev.txt",
        "notebooks/03_functions.ipynb",
    ],
)
def test_blocked(rel):
    res = run("Edit", REPO / rel)
    assert res.returncode == 2, rel
    assert rel in res.stderr


@pytest.mark.parametrize(
    "rel",
    [
        "lessons/03_functions/text.md",
        "lessons/03_functions/solutions/factorial.py",
        "HANDOFF.md",
        "README.md",
        ".claude/settings.local.json",
    ],
)
def test_allowed(rel):
    assert run("Write", REPO / rel).returncode == 0


def test_relative_and_traversal():
    assert run("Edit", "checker/core.py").returncode == 2
    assert run("Edit", "lessons/../checker/core.py").returncode == 2


def test_notebook_edit():
    assert run("NotebookEdit", REPO / "notebooks" / "01_variables.ipynb").returncode == 2


def test_other_tools_and_outside():
    assert run("Read", REPO / "checker" / "core.py").returncode == 0
    assert run("Edit", "/tmp/somewhere/checker/core.py").returncode == 0
