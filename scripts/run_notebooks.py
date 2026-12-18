"""ノートブックを最初から最後まで実行して確かめる（Colab で受講者が動かすのと同じ流れ）。

- 模範解答版：エラーなく最後まで動き、すべての演習の check() が通る
- 受講者版（雛形のまま）：すべての演習の check() が呼ばれ、どれも通らない
  （雛形のあとのセルがエラーになるのはかまわない）

ノートブックは一時フォルダに作って実行する。checker はこのリポジトリのものを使う。

    python scripts/run_notebooks.py [回 ...]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from _lib import REPO, LessonError, Root, add_root_argument, build_notebook

TIMEOUT = 600  # 1セルあたりの秒数


def run(nb, workdir: Path, report: Path, lessons_dir: Path, allow_errors: bool) -> str | None:
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError

    env_backup = dict(os.environ)
    os.environ["PY2DL_CHECK_REPORT"] = str(report)
    os.environ["PY2DL_LESSONS"] = str(lessons_dir)
    os.environ["PYTHONPATH"] = os.pathsep.join(
        [str(REPO)] + ([os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else [])
    )
    os.environ.setdefault("MPLBACKEND", "Agg")
    try:
        client = NotebookClient(
            nb,
            timeout=TIMEOUT,
            kernel_name="python3",
            allow_errors=allow_errors,
            resources={"metadata": {"path": str(workdir)}},
        )
        client.execute()
    except CellExecutionError as e:
        return _first_lines(str(e), 25)
    except Exception as e:  # noqa: BLE001  カーネルが起動しないなど
        return f"    ノートブックを実行できなかった（{type(e).__name__}: {e}）"
    finally:
        os.environ.clear()
        os.environ.update(env_backup)
    return None


def read_report(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def verify_notebooks(root: Root, lesson: str, tmp: Path) -> list[str]:
    errors: list[str] = []
    try:
        challenge = root.challenge(lesson)
        solution_nb = build_notebook(root, lesson, solution=True)
        student_nb = build_notebook(root, lesson, solution=False)
    except (LessonError, ValueError) as e:
        return [str(e)]
    want = [ex.full_id for ex in challenge.exercises]

    # 模範解答版
    report = tmp / f"{lesson}.solution.jsonl"
    err = run(solution_nb, tmp, report, root.lessons, allow_errors=False)
    if err:
        errors.append(f"模範解答版のノートブックがエラーで止まった\n{err}")
    else:
        results = read_report(report)
        called = [r["id"] for r in results]
        for ex_id in want:
            n = called.count(ex_id)
            if n == 0:
                errors.append(f"模範解答版で {ex_id} の check() が呼ばれていない")
            elif n > 1:
                errors.append(f"模範解答版で {ex_id} の check() が {n} 回呼ばれている")
        for r in results:
            if r["id"] not in want:
                errors.append(f"模範解答版でこの回に無い演習 {r['id']} の check() が呼ばれている")
            elif not r["passed"]:
                errors.append(f"模範解答版で {r['id']} が通らない")

    # 受講者版
    report = tmp / f"{lesson}.student.jsonl"
    run(student_nb, tmp, report, root.lessons, allow_errors=True)
    results = read_report(report)
    called = {r["id"] for r in results}
    for ex_id in want:
        if ex_id not in called:
            errors.append(f"受講者版で {ex_id} の check() が呼ばれていない（演習セルの前でエラーになっていないか）")
    for r in results:
        if r["passed"]:
            errors.append(f"受講者版（雛形のまま）で {r['id']} が通ってしまう")
    return errors


def _first_lines(text: str, n: int) -> str:
    lines = text.splitlines()
    out = "\n".join("    " + line for line in lines[:n])
    return out + ("\n    …" if len(lines) > n else "")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_root_argument(parser)
    parser.add_argument("lessons", nargs="*", help="確かめる回（省略するとすべて）")
    args = parser.parse_args(argv)
    root = Root(args.root.resolve())
    lessons = args.lessons or root.lesson_ids()
    if not lessons:
        print("対象の回がまだ無い")
        return 0

    failed = 0
    with tempfile.TemporaryDirectory(prefix="py2dl-") as d:
        for lesson in lessons:
            work = Path(d) / lesson
            work.mkdir()
            errors = verify_notebooks(root, lesson, work)
            if errors:
                failed += 1
                for e in errors:
                    print(f"NG {lesson}: {e}", file=sys.stderr)
            else:
                print(f"OK {lesson}（模範解答版・受講者版とも実行した）")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
