import json

import pytest

from checker import ChallengeError, check, evaluate
from checker.challenge import parse_challenge


def test_pass_and_fail(lessons_env, capsys):
    check("00_sample/double", lambda x: x * 2)
    assert capsys.readouterr().out.startswith("✓ 00_sample/double：3 件すべて通った")

    check("00_sample/double", lambda x: x + 2)
    out = capsys.readouterr().out
    assert out.startswith("✗ 00_sample/double：3 件中 3 件が通らなかった")
    assert "ヒント：文字列も * 2 で2倍にできる" in out


def test_check_returns_nothing(lessons_env, capsys):
    # セルの最後に置いても True / False が余計に表示されないように
    assert check("00_sample/double", lambda x: x * 2) is None


def test_none_means_missing_return(lessons_env):
    res = evaluate("00_sample/double", lambda x: None)
    assert "return を書き忘れていないか" in res.failures[0].reason


def test_none_shows_no_case_hint(lessons_env):
    # hint は別の誤り（"ab" を文字列として扱えない）のためのもの。None のときには出さない
    res = evaluate("00_sample/double", lambda x: None)
    assert len(res.failures) == 3
    assert all(f.hint is None for f in res.failures)
    assert "ヒント" not in res.message()


def test_properties_skipped_while_no_return(lessons_env):
    # 雛形の pass のままなら、性質（入力を書き換えない）は合格に数えない
    def normalize(x):
        pass

    res = evaluate("00_sample/normalize", normalize)
    assert res.total == 2
    assert len(res.failures) == 2
    assert res.skipped == 1
    msg = res.message()
    assert msg.startswith("✗ 00_sample/normalize：2 件中 2 件が通らなかった")
    assert "ほかの 1 件はまだ確かめていない" in msg


def test_properties_counted_once_values_return(lessons_env):
    res = evaluate("00_sample/normalize", lambda x: x / x.max())
    assert res.total == 3
    assert res.skipped == 0


def test_exception_in_student_code(lessons_env):
    def double(x):
        raise RuntimeError("こわれた")

    res = evaluate("00_sample/double", double)
    assert not res.passed
    assert "RuntimeError: こわれた" in res.failures[0].reason


def test_raises(lessons_env):
    def no_raise(a, b):
        return a / b if b else 0.0

    res = evaluate("00_sample/safe_div", no_raise)
    assert "ValueError が出るはずが" in res.failures[0].reason

    res = evaluate("00_sample/safe_div", lambda a, b: a / b)
    assert "ZeroDivisionError" in res.failures[0].reason


def test_property_failure_message(lessons_env):
    def normalize(x):
        x -= x.min()
        x /= x.max()
        return x

    res = evaluate("00_sample/normalize", normalize)
    assert [f.label for f in res.failures] == ["入力の配列を書き換えない"]
    assert res.failures[0].reason == "入力の配列が書き換わっている"


def test_bad_ids(lessons_env):
    with pytest.raises(ChallengeError, match="<回>/<演習ID>"):
        check("double", lambda x: x)
    with pytest.raises(ChallengeError, match="この回の演習"):
        check("00_sample/nope", lambda x: x)
    with pytest.raises(ChallengeError, match="が無い"):
        check("99_missing/x", lambda x: x)


def test_report(lessons_env, monkeypatch, tmp_path, capsys):
    report = tmp_path / "r.jsonl"
    monkeypatch.setenv("PY2DL_CHECK_REPORT", str(report))
    check("00_sample/double", lambda x: x * 2)
    check("00_sample/double", lambda x: x)
    lines = [json.loads(line) for line in report.read_text(encoding="utf-8").splitlines()]
    assert lines == [
        {"id": "00_sample/double", "passed": True},
        {"id": "00_sample/double", "passed": False},
    ]


def _minimal(**exercise):
    ex = {
        "id": "f",
        "title": "t",
        "name": "f",
        "cases": [{"call": "f()", "expected": 1}],
        "wrong_answers": [{"name": "w", "code": "def f(): return 0"}],
    }
    ex.update(exercise)
    return {"lesson": "00_x", "title": "t", "prerequisites": [], "objectives": ["o"], "exercises": [ex]}


def test_parse_minimal():
    ch = parse_challenge(_minimal())
    assert ch.exercises[0].full_id == "00_x/f"


@pytest.mark.parametrize(
    "change, message",
    [
        ({"wrong_answers": []}, "wrong_answers"),
        ({"cases": [], "properties": []}, "cases か properties"),
        ({"cases": [{"call": "f()"}]}, "どれか1つだけ"),
        ({"cases": [{"call": "f()", "expected": 1, "raises": "ValueError"}]}, "どれか1つだけ"),
        ({"cases": [{"call": "f(", "expected": 1}]}, "Python として読めない"),
        ({"compare": "close"}, "compare"),
        ({"rtol": -1}, "0 以上"),
        ({"id": "Bad"}, "英小文字"),
        ({"name": "1f"}, "Python の名前"),
        ({"extra": 1}, "知らないキー"),
    ],
)
def test_parse_errors(change, message):
    with pytest.raises(ChallengeError, match=message):
        parse_challenge(_minimal(**change))


def test_parse_duplicate_exercise():
    data = _minimal()
    data["exercises"].append(dict(data["exercises"][0]))
    with pytest.raises(ChallengeError, match="重なっている"):
        parse_challenge(data)
