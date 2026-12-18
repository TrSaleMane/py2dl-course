"""challenge.yaml を読み、形が正しいかを確かめる。

challenge.yaml は人間が書く命題である。ここでは中身を変えずに読み、書き方の誤りだけを指摘する。
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

LESSON_ID = re.compile(r"^[0-9a-z][0-9a-z_]*$")
EXERCISE_ID = re.compile(r"^[a-z][0-9a-z_]*$")
PY_NAME = re.compile(r"^[A-Za-z_][0-9A-Za-z_]*$")

COMPARE_MODES = ("exact", "approx")

_LESSON_KEYS = {"lesson", "title", "prerequisites", "objectives", "setup", "exercises"}
_EXERCISE_KEYS = {
    "id", "title", "name", "compare", "rtol", "atol",
    "cases", "properties", "wrong_answers",
}
_CASE_KEYS = {"call", "expected", "expected_expr", "raises", "compare", "rtol", "atol", "hint"}
_PROPERTY_KEYS = {"name", "code", "hint"}
_WRONG_KEYS = {"name", "code"}

_MISSING = object()


class ChallengeError(ValueError):
    """challenge.yaml の書き方の誤り。"""


@dataclass(frozen=True)
class Case:
    call: str
    expected: Any = _MISSING
    expected_expr: str | None = None
    raises: str | None = None
    compare: str = "exact"
    rtol: float = 1e-7
    atol: float = 0.0
    hint: str | None = None

    @property
    def has_expected(self) -> bool:
        return self.expected is not _MISSING


@dataclass(frozen=True)
class Property:
    name: str
    code: str
    hint: str | None = None


@dataclass(frozen=True)
class WrongAnswer:
    name: str
    code: str


@dataclass(frozen=True)
class Exercise:
    lesson: str
    id: str
    title: str
    name: str
    cases: tuple[Case, ...]
    properties: tuple[Property, ...]
    wrong_answers: tuple[WrongAnswer, ...]

    @property
    def full_id(self) -> str:
        return f"{self.lesson}/{self.id}"


@dataclass(frozen=True)
class Challenge:
    lesson: str
    title: str
    prerequisites: tuple[str, ...]
    objectives: tuple[str, ...]
    setup: str
    exercises: tuple[Exercise, ...]
    path: Path | None = field(default=None, compare=False)

    def exercise(self, exercise_id: str) -> Exercise:
        for ex in self.exercises:
            if ex.id == exercise_id:
                return ex
        known = "、".join(ex.id for ex in self.exercises) or "（無し）"
        raise ChallengeError(
            f"{self.lesson} に演習 {exercise_id!r} は無い。この回の演習: {known}"
        )


def lessons_root() -> Path:
    """lessons/ の場所。環境変数 PY2DL_LESSONS があればそれを使う（テスト用）。"""
    env = os.environ.get("PY2DL_LESSONS")
    if env:
        return Path(env)
    return Path(__file__).resolve().parent.parent / "lessons"


def load_challenge(lesson: str, root: Path | None = None) -> Challenge:
    """lessons/<lesson>/challenge.yaml を読んで確かめる。"""
    if not LESSON_ID.match(lesson):
        raise ChallengeError(f"回の id {lesson!r} の形が正しくない")
    path = (root or lessons_root()) / lesson / "challenge.yaml"
    if not path.is_file():
        raise ChallengeError(f"{path} が無い")
    with path.open(encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ChallengeError(f"{path} を YAML として読めない: {e}") from e
    challenge = parse_challenge(data, where=str(path))
    if challenge.lesson != lesson:
        raise ChallengeError(
            f"{path}: lesson が {challenge.lesson!r} になっている。フォルダ名 {lesson!r} と同じにする"
        )
    return Challenge(**{**challenge.__dict__, "path": path})


def parse_challenge(data: Any, where: str = "challenge.yaml") -> Challenge:
    _require_mapping(data, where)
    _check_keys(data, _LESSON_KEYS, where, required={"lesson", "title", "prerequisites", "objectives", "exercises"})

    lesson = data["lesson"]
    if not isinstance(lesson, str) or not LESSON_ID.match(lesson):
        raise ChallengeError(f"{where}: lesson {lesson!r} の形が正しくない")
    title = _str(data["title"], f"{where}: title")

    prereq = data["prerequisites"]
    if not isinstance(prereq, list) or not all(isinstance(p, str) for p in prereq):
        raise ChallengeError(f"{where}: prerequisites は回の id のリストにする")

    objectives = data["objectives"]
    if not isinstance(objectives, list) or not objectives or not all(
        isinstance(o, str) and o.strip() for o in objectives
    ):
        raise ChallengeError(f"{where}: objectives は1つ以上の文のリストにする")

    setup = data.get("setup", "") or ""
    if not isinstance(setup, str):
        raise ChallengeError(f"{where}: setup は Python のコード（文字列）にする")
    _compile(setup, f"{where}: setup", "exec")

    raw_exercises = data["exercises"]
    if not isinstance(raw_exercises, list) or not raw_exercises:
        raise ChallengeError(f"{where}: exercises は1つ以上の演習のリストにする")
    exercises = []
    seen: set[str] = set()
    for i, raw in enumerate(raw_exercises):
        ex = _parse_exercise(raw, lesson, f"{where}: exercises[{i}]")
        if ex.id in seen:
            raise ChallengeError(f"{where}: 演習の id {ex.id!r} が重なっている")
        seen.add(ex.id)
        exercises.append(ex)

    return Challenge(
        lesson=lesson,
        title=title,
        prerequisites=tuple(prereq),
        objectives=tuple(objectives),
        setup=setup,
        exercises=tuple(exercises),
    )


def _parse_exercise(raw: Any, lesson: str, where: str) -> Exercise:
    _require_mapping(raw, where)
    _check_keys(raw, _EXERCISE_KEYS, where, required={"id", "title", "name", "wrong_answers"})

    ex_id = raw["id"]
    if not isinstance(ex_id, str) or not EXERCISE_ID.match(ex_id):
        raise ChallengeError(f"{where}: id {ex_id!r} は英小文字・数字・_ で、英字から始める")
    where = f"{where}（{ex_id}）"
    title = _str(raw["title"], f"{where}: title")
    name = raw["name"]
    if not isinstance(name, str) or not PY_NAME.match(name):
        raise ChallengeError(f"{where}: name {name!r} は Python の名前にする")

    default_compare = _compare(raw.get("compare", "exact"), where)
    default_rtol = _number(raw.get("rtol", 1e-7), f"{where}: rtol")
    default_atol = _number(raw.get("atol", 0.0), f"{where}: atol")

    cases = []
    for i, c in enumerate(raw.get("cases") or []):
        cases.append(_parse_case(c, f"{where}: cases[{i}]", default_compare, default_rtol, default_atol))

    properties = []
    for i, p in enumerate(raw.get("properties") or []):
        pw = f"{where}: properties[{i}]"
        _require_mapping(p, pw)
        _check_keys(p, _PROPERTY_KEYS, pw, required={"name", "code"})
        code = _str(p["code"], f"{pw}: code")
        _compile(code, f"{pw}: code", "exec")
        properties.append(Property(name=_str(p["name"], f"{pw}: name"), code=code, hint=_opt_str(p.get("hint"), f"{pw}: hint")))

    if not cases and not properties:
        raise ChallengeError(f"{where}: cases か properties の少なくとも一方を書く")

    wrong = raw["wrong_answers"]
    if not isinstance(wrong, list) or not wrong:
        raise ChallengeError(f"{where}: wrong_answers（落ちるべき誤答）を1つ以上書く")
    wrong_answers = []
    for i, w in enumerate(wrong):
        ww = f"{where}: wrong_answers[{i}]"
        _require_mapping(w, ww)
        _check_keys(w, _WRONG_KEYS, ww, required={"name", "code"})
        code = _str(w["code"], f"{ww}: code")
        _compile(code, f"{ww}: code", "exec")
        wrong_answers.append(WrongAnswer(name=_str(w["name"], f"{ww}: name"), code=code))

    return Exercise(
        lesson=lesson,
        id=ex_id,
        title=title,
        name=name,
        cases=tuple(cases),
        properties=tuple(properties),
        wrong_answers=tuple(wrong_answers),
    )


def _parse_case(raw: Any, where: str, compare: str, rtol: float, atol: float) -> Case:
    _require_mapping(raw, where)
    _check_keys(raw, _CASE_KEYS, where, required={"call"})
    call = _str(raw["call"], f"{where}: call")
    _compile(call, f"{where}: call", "eval")

    kinds = [k for k in ("expected", "expected_expr", "raises") if k in raw]
    if len(kinds) != 1:
        raise ChallengeError(f"{where}: expected・expected_expr・raises のどれか1つだけを書く")

    expected_expr = raw.get("expected_expr")
    if expected_expr is not None:
        expected_expr = _str(expected_expr, f"{where}: expected_expr")
        _compile(expected_expr, f"{where}: expected_expr", "eval")
    raises = raw.get("raises")
    if raises is not None and (not isinstance(raises, str) or not PY_NAME.match(raises)):
        raise ChallengeError(f"{where}: raises は例外の名前（ValueError など）にする")

    return Case(
        call=call,
        expected=raw["expected"] if "expected" in raw else _MISSING,
        expected_expr=expected_expr,
        raises=raises,
        compare=_compare(raw.get("compare", compare), where),
        rtol=_number(raw.get("rtol", rtol), f"{where}: rtol"),
        atol=_number(raw.get("atol", atol), f"{where}: atol"),
        hint=_opt_str(raw.get("hint"), f"{where}: hint"),
    )


# ---- 小さな確認 ----

def _require_mapping(value: Any, where: str) -> None:
    if not isinstance(value, dict):
        raise ChallengeError(f"{where}: キーと値の組（マッピング）にする")


def _check_keys(value: dict, allowed: set[str], where: str, required: set[str]) -> None:
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise ChallengeError(f"{where}: 知らないキー {unknown}。使えるのは {sorted(allowed)}")
    missing = sorted(required - set(value))
    if missing:
        raise ChallengeError(f"{where}: {missing} が無い")


def _str(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ChallengeError(f"{where} は空でない文字列にする")
    return value


def _opt_str(value: Any, where: str) -> str | None:
    return None if value is None else _str(value, where)


def _number(value: Any, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ChallengeError(f"{where} は 0 以上の数にする")
    return float(value)


def _compare(value: Any, where: str) -> str:
    if value not in COMPARE_MODES:
        raise ChallengeError(f"{where}: compare は {COMPARE_MODES} のどれかにする（{value!r} になっている）")
    return value


def _compile(source: str, where: str, mode: str) -> None:
    if not source:
        return
    try:
        compile(source, where, mode)
    except SyntaxError as e:
        raise ChallengeError(f"{where} が Python として読めない: {e.msg}（{e.lineno} 行目）") from e
