"""lessons/<回>/text.md と solutions/ からノートブックを作る。

    python scripts/build_notebooks.py              # 受講者版を notebooks/ に書く
    python scripts/build_notebooks.py --check      # notebooks/ が最新か確かめる（書かない）
    python scripts/build_notebooks.py --solutions DIR   # 模範解答版を DIR に書く（コミットしない）

notebooks/*.ipynb は生成物なので、手で編集しない。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from _lib import LessonError, Root, add_root_argument, build_notebook, notebook_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_root_argument(parser)
    parser.add_argument("lessons", nargs="*", help="作る回（省略するとすべて）")
    parser.add_argument("--check", action="store_true", help="書かずに、notebooks/ が最新かだけを確かめる")
    parser.add_argument("--solutions", type=Path, help="模範解答版を書く場所")
    args = parser.parse_args(argv)

    root = Root(args.root.resolve())
    lessons = args.lessons or root.lesson_ids()
    errors: list[str] = []

    if not args.lessons and not args.solutions:
        # 回が消えたのに受講者版だけ残っている、を見つける
        stale = sorted(p.stem for p in root.notebooks.glob("*.ipynb")) if root.notebooks.is_dir() else []
        for name in stale:
            if name not in lessons:
                errors.append(f"notebooks/{name}.ipynb に対応する lessons/{name}/ が無い")

    for lesson in lessons:
        try:
            if args.solutions:
                out = args.solutions / f"{lesson}.ipynb"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(notebook_text(build_notebook(root, lesson, solution=True)), encoding="utf-8")
                continue

            text = notebook_text(build_notebook(root, lesson, solution=False))
            out = root.notebooks / f"{lesson}.ipynb"
            if args.check:
                if not out.is_file():
                    errors.append(f"notebooks/{lesson}.ipynb が無い（build_notebooks.py を実行する）")
                elif out.read_text(encoding="utf-8") != text:
                    errors.append(f"notebooks/{lesson}.ipynb が古いか、手で編集されている（build_notebooks.py を実行する）")
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                if not out.is_file() or out.read_text(encoding="utf-8") != text:
                    out.write_text(text, encoding="utf-8")
                    print(f"書いた: notebooks/{lesson}.ipynb")
        except (LessonError, ValueError) as e:
            errors.append(f"{lesson}: {e}")

    for e in errors:
        print(f"NG {e}", file=sys.stderr)
    if not lessons:
        print("対象の回がまだ無い")
    elif not errors:
        print(f"OK ノートブック {len(lessons)} 本" + ("（最新）" if args.check else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
