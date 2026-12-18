"""CI と同じ検査を順に実行する。ローカルで「完了の条件」を確かめるときもこれを使う。

    python scripts/check_all.py           # すべて
    python scripts/check_all.py --fast    # ノートブックの実行を飛ばす（途中の確認用。完了の判断には使わない）

1つでも失敗すれば終了コード 1。
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fast", action="store_true", help="ノートブックの実行（run_notebooks.py）を飛ばす")
    args = parser.parse_args(argv)

    py = sys.executable
    steps = [
        ("依存グラフ", [py, "scripts/check_curriculum.py"]),
        ("命題と作品の突き合わせ", [py, "scripts/verify_lessons.py"]),
        ("受講者版が最新か", [py, "scripts/build_notebooks.py", "--check"]),
    ]
    if not args.fast:
        steps.append(("ノートブックの実行", [py, "scripts/run_notebooks.py"]))
    steps.append(("カーネルのテスト", [py, "-m", "pytest", "-q", "tests"] + (["-m", "not slow"] if args.fast else [])))

    failed = []
    for name, cmd in steps:
        print(f"\n== {name}: {' '.join(cmd[1:])}", flush=True)
        if subprocess.run(cmd, cwd=REPO).returncode != 0:
            failed.append(name)

    print()
    if failed:
        print("失敗: " + "、".join(failed))
        return 1
    print("すべて通った" + ("（--fast：ノートブックは実行していない）" if args.fast else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
