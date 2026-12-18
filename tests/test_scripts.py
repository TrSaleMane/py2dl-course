"""scripts/ のテスト。fixtures/sample_repo の写しをわざと壊し、壊したことを見つけられるかを確かめる。"""

import re
from pathlib import Path

import pytest

import build_notebooks
import check_curriculum
import run_notebooks
import verify_lessons
from _lib import LessonError, Root, parse_text

LESSON = "00_sample"


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} が {path} に無い"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def _verify(root: Path) -> list[str]:
    return verify_lessons.verify_lesson(Root(root), LESSON)


def test_fixture_is_clean(sample_repo):
    assert check_curriculum.check(Root(sample_repo)) == []
    assert _verify(sample_repo) == []
    assert build_notebooks.main(["--root", str(sample_repo), "--check"]) == 0


# ---- verify_lessons ----

def test_wrong_answer_that_passes(sample_repo):
    # 合格条件が足りず、誤答が通ってしまう
    _edit(sample_repo / "lessons" / LESSON / "challenge.yaml", "return x + 2", "return x * 2")
    errors = _verify(sample_repo)
    assert any("誤答「足し算で書いて 2 を足す」が通ってしまう" in e for e in errors)


def test_solution_that_fails(sample_repo):
    _edit(sample_repo / "lessons" / LESSON / "solutions" / "double.py", "x * 2", "x * 3")
    assert any("00_sample/double: 模範解答が通らない" in e for e in _verify(sample_repo))


def test_skeleton_that_passes(sample_repo):
    _edit(sample_repo / "lessons" / LESSON / "text.md", "def double(x):\n    pass", "def double(x):\n    pass\n    return x * 2")
    assert any("雛形のままで通ってしまう" in e for e in _verify(sample_repo))


def test_skeleton_without_pass(sample_repo):
    _edit(sample_repo / "lessons" / LESSON / "text.md", "def double(x):\n    pass", "def double(x):\n    raise NotImplementedError")
    errors = _verify(sample_repo)
    assert any("pass が無い" in e for e in errors)
    assert any("NotImplementedError を使っている" in e for e in errors)


@pytest.mark.parametrize("word", ["TODO", "FIXME", "NotImplementedError"])
def test_leftovers_in_solution(sample_repo, word):
    _edit(sample_repo / "lessons" / LESSON / "solutions" / "double.py", "return", f"# {word}\n    return")
    assert any(f"{word} が残っている" in e for e in _verify(sample_repo))


def test_missing_and_extra_exercise(sample_repo):
    _edit(sample_repo / "lessons" / LESSON / "text.md", "```exercise safe_div", "```exercise safe_divide")
    errors = _verify(sample_repo)
    assert any("演習 safe_div のセル" in e for e in errors)
    assert any("safe_divide が challenge.yaml に無い" in e for e in errors)


def test_missing_and_extra_solution(sample_repo):
    sol = sample_repo / "lessons" / LESSON / "solutions"
    (sol / "double.py").rename(sol / "twice.py")
    errors = _verify(sample_repo)
    assert any("solutions/double.py が無い" in e for e in errors)
    assert any("solutions/twice.py は challenge.yaml の演習に対応していない" in e for e in errors)


def test_broken_wrong_answer_code(sample_repo):
    # 未定義の名前は呼んだときにエラーになるだけなので、「落ちた誤答」とみなす（コードとしては動く）
    _edit(sample_repo / "lessons" / LESSON / "challenge.yaml", "return double(x)", "return undefined_name(x)")
    assert not any("のコードが動かない" in e for e in _verify(sample_repo))

    # 定義する時点で止まる誤答は、命題の書き誤りとして知らせる
    _edit(sample_repo / "lessons" / LESSON / "challenge.yaml", "def quadruple(x):\n              return undefined_name(x)", "quadruple = 1 / 0")
    assert any("誤答「1回しか使わない」のコードが動かない" in e for e in _verify(sample_repo))


def test_later_exercise_sees_earlier_solution(sample_repo):
    # quadruple の模範解答は double を使う。前の演習の模範解答を先に実行しているので通る
    from checker import evaluate_source

    root = Root(sample_repo)
    ch = root.challenge(LESSON)
    sol = (sample_repo / "lessons" / LESSON / "solutions")
    quad = (sol / "quadruple.py").read_text(encoding="utf-8")
    assert not evaluate_source(ch, "quadruple", quad).passed
    assert evaluate_source(ch, "quadruple", quad, [(sol / "double.py").read_text(encoding="utf-8")]).passed


# ---- check_curriculum ----

def _curriculum(root: Path, body: str) -> None:
    (root / "curriculum.yaml").write_text("status: fixed\nlessons:\n" + body, encoding="utf-8")


def _entry(lid, prereq, part="main"):
    return f"  - id: {lid}\n    title: {lid}\n    part: {part}\n    prerequisites: [{', '.join(prereq)}]\n"


def test_curriculum_errors(sample_repo):
    body = (
        _entry("00_sample", [])
        + _entry("01_a", ["00_sample"])
        + _entry("02_b", ["01_a", "00_sample"])          # 00 は 01 を通して含まれる
        + _entry("03_c", ["09_z"])                       # 存在しない
        + _entry("ex1", ["02_b"], part="extra")
        + _entry("ex2", ["ex1"], part="extra")           # 番外編どうし
        + _entry("04_d", ["ex1"])                        # 本編が番外編に依存
        + _entry("04_d", [])                             # 重なり
    )
    _curriculum(sample_repo, body)
    errors = check_curriculum.check(Root(sample_repo))
    joined = "\n".join(errors)
    assert "02_b: 前提の 00_sample は 01_a を通して含まれる" in joined
    assert "03_c: 前提の 09_z が無いか" in joined
    assert "ex2: 番外編どうしで依存している" in joined
    assert "04_d: 本編が番外編 ex1 に依存している" in joined
    assert "04_d: id が重なっている" in joined


def test_curriculum_vs_challenge(sample_repo):
    _curriculum(sample_repo, _entry("00_base", []) + _entry("00_sample", ["00_base"]))
    errors = check_curriculum.check(Root(sample_repo))
    assert any("prerequisites [] が curriculum.yaml の ['00_base'] と違う" in e for e in errors)


def test_folder_not_in_curriculum(sample_repo):
    (sample_repo / "lessons" / "99_extra").mkdir()
    assert any("lessons/99_extra/ が curriculum.yaml に無い" in e for e in check_curriculum.check(Root(sample_repo)))


def test_real_curriculum():
    assert check_curriculum.check(Root(Path(__file__).resolve().parent.parent)) == []


# ---- build_notebooks ----

def test_notebook_stale(sample_repo, capsys):
    _edit(sample_repo / "lessons" / LESSON / "text.md", "この回はカーネルのテストに使う。", "書き換えた。")
    assert build_notebooks.main(["--root", str(sample_repo), "--check"]) == 1
    assert "古いか、手で編集されている" in capsys.readouterr().err
    assert build_notebooks.main(["--root", str(sample_repo)]) == 0
    assert build_notebooks.main(["--root", str(sample_repo), "--check"]) == 0


def test_notebook_without_lesson(sample_repo, capsys):
    (sample_repo / "notebooks" / "99_old.ipynb").write_text("{}", encoding="utf-8")
    assert build_notebooks.main(["--root", str(sample_repo), "--check"]) == 1
    assert "99_old.ipynb に対応する" in capsys.readouterr().err


def test_build_is_deterministic(sample_repo, tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        assert build_notebooks.main(["--root", str(sample_repo), "--solutions", str(d)]) == 0
    assert (a / f"{LESSON}.ipynb").read_bytes() == (b / f"{LESSON}.ipynb").read_bytes()


def test_exercise_cell_shape(sample_repo):
    import json

    nb = json.loads((sample_repo / "notebooks" / f"{LESSON}.ipynb").read_text(encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    ex = [c for c in cells if c.startswith("# exercise:")]
    assert len(ex) == 4
    assert ex[0] == '# exercise: 00_sample/double\ndef double(x):\n    pass\n\ncheck("00_sample/double", double)'
    assert all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code")


def test_parse_text(tmp_path):
    p = tmp_path / "text.md"
    p.write_text("# t\n\n```python\nx = 1\n```\n\n````md\n```python\nnot a cell\n```\n````\n", encoding="utf-8")
    kinds = [b.kind for b in parse_text(p)]
    assert kinds == ["markdown", "code", "markdown"]
    p.write_text("```python\nx = 1\n", encoding="utf-8")
    with pytest.raises(LessonError, match="閉じていない"):
        parse_text(p)


# ---- run_notebooks（遅い） ----

@pytest.mark.slow
def test_notebooks_run(sample_repo, tmp_path):
    assert run_notebooks.verify_notebooks(Root(sample_repo), LESSON, tmp_path) == []


@pytest.mark.slow
def test_notebook_cell_error_is_caught(sample_repo, tmp_path):
    _edit(sample_repo / "lessons" / LESSON / "text.md", 'greet("Python")', 'greet(1)')
    errors = run_notebooks.verify_notebooks(Root(sample_repo), LESSON, tmp_path)
    assert any("模範解答版のノートブックがエラーで止まった" in e and "TypeError" in e for e in errors)
