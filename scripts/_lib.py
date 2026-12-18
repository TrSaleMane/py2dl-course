"""scripts/ の共通部品。

text.md の書き方:
- ふつうの Markdown はマークダウンのセルになる
- ```python で囲んだコードは、コードのセルになる（受講者が実行する例）
  （セルにしたくないコードは ```py や ```text で書く。マークダウンの中に残る）
- ```exercise <演習ID> で囲んだコードは演習のセルになる。中身は受講者に渡す雛形で、`pass` を含める。
  模範解答は solutions/<演習ID>.py に置く。セルの先頭に `# exercise: <回>/<演習ID>`、
  末尾に `check("<回>/<演習ID>", <name>)` がビルドで付く
"""

from __future__ import annotations

import hashlib
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from checker.challenge import Challenge, ChallengeError, load_challenge  # noqa: E402

GITHUB_REPO = "TrSaleMane/py2dl-course"
CLONE_URL = f"https://github.com/{GITHUB_REPO}.git"

FORBIDDEN_IN_SOLUTIONS = ("TODO", "FIXME", "NotImplementedError")

_FENCE = re.compile(r"^(?P<fence>`{3,}|~{3,})\s*(?P<info>.*?)\s*$")


class LessonError(Exception):
    """回の作品（text.md・solutions/）の誤り。"""


# ---- リポジトリの場所 ----

@dataclass(frozen=True)
class Root:
    """curriculum.yaml・lessons/・notebooks/ を持つ場所。ふだんはリポジトリ、テストでは fixtures。"""

    path: Path

    @property
    def curriculum(self) -> Path:
        return self.path / "curriculum.yaml"

    @property
    def lessons(self) -> Path:
        return self.path / "lessons"

    @property
    def notebooks(self) -> Path:
        return self.path / "notebooks"

    def lesson_ids(self) -> list[str]:
        """lessons/ にあるフォルダを curriculum.yaml の順に並べる。"""
        if not self.lessons.is_dir():
            return []
        present = {p.name for p in self.lessons.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))}
        order = [entry["id"] for entry in load_curriculum(self)["lessons"]]
        return [i for i in order if i in present] + sorted(present - set(order))

    def challenge(self, lesson: str) -> Challenge:
        return load_challenge(lesson, root=self.lessons)


def add_root_argument(parser) -> None:
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO,
        help="curriculum.yaml・lessons/・notebooks/ のある場所（既定はこのリポジトリ）",
    )


def load_curriculum(root: Root) -> dict:
    with root.curriculum.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or not isinstance(data.get("lessons"), list):
        raise ValueError(f"{root.curriculum}: lessons のリストが無い")
    return data


# ---- text.md ----

@dataclass(frozen=True)
class Block:
    kind: str  # "markdown" / "code" / "exercise"
    text: str
    exercise_id: str | None = None
    line: int = 0


def parse_text(path: Path) -> list[Block]:
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks: list[Block] = []
    md: list[str] = []
    md_start = 1
    i = 0

    def flush_md(end_line: int) -> None:
        nonlocal md
        text = "\n".join(md).strip("\n")
        if text.strip():
            blocks.append(Block("markdown", text, line=md_start))
        md = []

    while i < len(lines):
        m = _FENCE.match(lines[i])
        if not m:
            if not md:
                md_start = i + 1
            md.append(lines[i])
            i += 1
            continue

        fence, info = m.group("fence"), m.group("info")
        start = i
        j = i + 1
        while j < len(lines):
            close = lines[j].strip()
            if close and set(close) == {fence[0]} and len(close) >= len(fence):
                break
            j += 1
        if j >= len(lines):
            raise LessonError(f"{path}:{start + 1}: コードブロックが閉じていない")
        body = "\n".join(lines[start + 1 : j])
        words = info.split()
        lang = words[0] if words else ""

        if lang == "python" and len(words) == 1:
            flush_md(start)
            if not body.strip():
                raise LessonError(f"{path}:{start + 1}: 空のコードブロック")
            blocks.append(Block("code", body.strip("\n"), line=start + 1))
        elif lang == "exercise":
            if len(words) != 2:
                raise LessonError(f"{path}:{start + 1}: ```exercise <演習ID> の形にする")
            flush_md(start)
            blocks.append(Block("exercise", body.strip("\n"), exercise_id=words[1], line=start + 1))
        else:
            if not md:
                md_start = start + 1
            md.extend(lines[start : j + 1])
        i = j + 1

    flush_md(len(lines))
    return blocks


def solution_path(root: Root, lesson: str, exercise_id: str) -> Path:
    return root.lessons / lesson / "solutions" / f"{exercise_id}.py"


def read_solution(root: Root, lesson: str, exercise_id: str) -> str:
    path = solution_path(root, lesson, exercise_id)
    if not path.is_file():
        raise LessonError(f"{path} が無い")
    return path.read_text(encoding="utf-8").strip("\n")


# ---- ノートブック ----

def setup_cell_source() -> str:
    return "\n".join(
        [
            "# 採点の準備：最初に1回だけ実行する（中身は読まなくてよい）",
            "import importlib.util, os, subprocess, sys",
            'if importlib.util.find_spec("checker") is None:',
            '    if not os.path.isdir("py2dl-course"):',
            f'        subprocess.run(["git", "clone", "-q", "--depth", "1", "{CLONE_URL}"], check=True)',
            '    sys.path.insert(0, os.path.abspath("py2dl-course"))',
            "from checker import check",
        ]
    )


def badge_cell_source(lesson: str) -> str:
    url = f"https://colab.research.google.com/github/{GITHUB_REPO}/blob/main/notebooks/{lesson}.ipynb"
    return f"[![Colab で開く](https://colab.research.google.com/assets/colab-badge.svg)]({url})"


def exercise_cell_source(lesson: str, exercise_id: str, name: str, body: str) -> str:
    full = f"{lesson}/{exercise_id}"
    return f'# exercise: {full}\n{body}\n\ncheck("{full}", {name})'


def build_notebook(root: Root, lesson: str, solution: bool):
    """text.md から受講者版（solution=False）か模範解答版（solution=True）のノートブックを作る。"""
    import nbformat
    from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

    challenge = root.challenge(lesson)
    text_path = root.lessons / lesson / "text.md"
    if not text_path.is_file():
        raise LessonError(f"{text_path} が無い")
    blocks = parse_text(text_path)

    cells = [new_markdown_cell(badge_cell_source(lesson)), new_code_cell(setup_cell_source())]
    for block in blocks:
        if block.kind == "markdown":
            cells.append(new_markdown_cell(block.text))
        elif block.kind == "code":
            cells.append(new_code_cell(block.text))
        else:
            try:
                ex = challenge.exercise(block.exercise_id)
            except ChallengeError as e:
                raise LessonError(f"{text_path}:{block.line}: {e}") from e
            body = read_solution(root, lesson, ex.id) if solution else block.text
            cells.append(new_code_cell(exercise_cell_source(lesson, ex.id, ex.name, body)))

    # 差分が安定するように、セルの id は位置から決める
    for i, cell in enumerate(cells):
        cell["id"] = hashlib.sha1(f"{lesson}:{i}".encode()).hexdigest()[:12]

    nb = new_notebook(cells=cells)
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "colab": {"provenance": []},
    }
    nbformat.validate(nb)
    return nb


def notebook_text(nb) -> str:
    import nbformat

    return nbformat.writes(nb) + "\n"
