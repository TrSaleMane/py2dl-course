"""各回の作品（text.md・solutions/）が命題（challenge.yaml）を満たすかを、ノートブックを動かさずに確かめる。

回ごとに次を見る。
- challenge.yaml が書き方どおりか
- text.md の演習（```exercise）と challenge.yaml の演習が1対1に対応している
- 演習ごとに solutions/<演習ID>.py があり、余分なファイルが無い
- 模範解答に TODO・FIXME・NotImplementedError が残っていない
- 雛形が `pass` を含み、NotImplementedError を使っていない
- 模範解答が全ケースに通る
- 雛形と、落ちるべき誤答（wrong_answers）が、どれも落ちる

演習は challenge.yaml の順に、setup → それより前の演習の模範解答 → 判定するコード の順に実行する。

    python scripts/verify_lessons.py [回 ...]
"""

from __future__ import annotations

import argparse
import contextlib
import io
import re
import sys

from _lib import FORBIDDEN_IN_SOLUTIONS, LessonError, Root, add_root_argument, parse_text, solution_path
from checker import ChallengeError
from checker import evaluate_source as _evaluate_source


def evaluate_source(*args, **kwargs):
    """判定するコードの print は表示しない（誤答が print するものなど）。"""
    with contextlib.redirect_stdout(io.StringIO()):
        return _evaluate_source(*args, **kwargs)


def verify_lesson(root: Root, lesson: str) -> list[str]:
    errors: list[str] = []
    try:
        challenge = root.challenge(lesson)
    except ChallengeError as e:
        return [str(e)]

    lesson_dir = root.lessons / lesson
    text_path = lesson_dir / "text.md"
    if not text_path.is_file():
        return [f"{text_path} が無い"]
    try:
        blocks = parse_text(text_path)
    except LessonError as e:
        return [str(e)]

    # text.md の演習と challenge.yaml の演習
    skeletons: dict[str, str] = {}
    for b in blocks:
        if b.kind != "exercise":
            continue
        if b.exercise_id in skeletons:
            errors.append(f"{text_path}:{b.line}: 演習 {b.exercise_id} が2回出てくる")
        skeletons[b.exercise_id] = b.text
    want = [ex.id for ex in challenge.exercises]
    for ex_id in want:
        if ex_id not in skeletons:
            errors.append(f"text.md に演習 {ex_id} のセル（```exercise {ex_id}）が無い")
    for ex_id in skeletons:
        if ex_id not in want:
            errors.append(f"text.md の演習 {ex_id} が challenge.yaml に無い")

    # solutions/
    sol_dir = lesson_dir / "solutions"
    if sol_dir.is_dir():
        for p in sorted(sol_dir.iterdir()):
            if p.name.startswith(".") or p.name == "__pycache__":
                continue
            if p.suffix != ".py" or p.stem not in want:
                errors.append(f"solutions/{p.name} は challenge.yaml の演習に対応していない")

    solutions: dict[str, str] = {}
    for ex_id in want:
        path = solution_path(root, lesson, ex_id)
        if not path.is_file():
            errors.append(f"solutions/{ex_id}.py が無い")
            continue
        code = path.read_text(encoding="utf-8")
        for word in FORBIDDEN_IN_SOLUTIONS:
            if word in code:
                errors.append(f"solutions/{ex_id}.py に {word} が残っている")
        solutions[ex_id] = code

    for ex_id, skel in skeletons.items():
        if not re.search(r"^\s*pass\s*(#.*)?$", skel, re.M):
            errors.append(f"演習 {ex_id} の雛形に pass が無い")
        if "NotImplementedError" in skel:
            errors.append(f"演習 {ex_id} の雛形に NotImplementedError を使っている（pass にする）")

    if errors:
        return errors

    # 動かして確かめる
    prelude: list[str] = []
    for ex in challenge.exercises:
        try:
            ok = evaluate_source(challenge, ex.id, solutions[ex.id], prelude)
            if not ok.passed:
                errors.append(f"{ex.full_id}: 模範解答が通らない\n{_indent(ok.message())}")

            skel = evaluate_source(challenge, ex.id, skeletons[ex.id], prelude)
            if skel.error is not None:
                errors.append(f"{ex.full_id}: 雛形が動かない（{skel.error}）")
            elif skel.passed:
                errors.append(f"{ex.full_id}: 雛形のままで通ってしまう")

            for wrong in ex.wrong_answers:
                res = evaluate_source(challenge, ex.id, wrong.code, prelude)
                if res.error is not None:
                    errors.append(f"{ex.full_id}: 誤答「{wrong.name}」のコードが動かない（{res.error}）")
                elif res.passed:
                    errors.append(f"{ex.full_id}: 誤答「{wrong.name}」が通ってしまう（合格条件が足りない）")
        except ChallengeError as e:
            errors.append(f"{ex.full_id}: {e}")
        prelude.append(solutions[ex.id])
    return errors


def _indent(text: str) -> str:
    return "\n".join("    " + line for line in text.splitlines())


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
    for lesson in lessons:
        errors = verify_lesson(root, lesson)
        if errors:
            failed += 1
            for e in errors:
                print(f"NG {lesson}: {e}", file=sys.stderr)
        else:
            n = len(root.challenge(lesson).exercises)
            print(f"OK {lesson}（演習 {n}）")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
