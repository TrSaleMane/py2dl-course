"""演習を判定する本体。"""

from __future__ import annotations

import builtins
import json
import os
from dataclasses import dataclass, field
from typing import Any, Iterable

from .challenge import Case, Challenge, ChallengeError, Exercise, load_challenge
from .compare import _short, compare, type_name

MAX_SHOWN = 5

# 戻り値が None だったときの理由。この理由のケースには hint を付けない（hint は別の誤りのためのものなので）
NO_RETURN = "値が返ってこなかった（None）。return を書き忘れていないか"

_cache: dict[str, Challenge] = {}


@dataclass
class Failure:
    label: str
    reason: str
    hint: str | None = None


@dataclass
class CheckResult:
    exercise_id: str
    total: int
    failures: list[Failure] = field(default_factory=list)
    error: str | None = None  # 判定する前に止まった（コードが動かなかったなど）
    skipped: int = 0  # 確かめなかった性質（properties）の数。値が返ってこないうちは数えない

    @property
    def passed(self) -> bool:
        return self.error is None and not self.failures

    def __bool__(self) -> bool:
        return self.passed

    def message(self) -> str:
        if self.error is not None:
            return f"✗ {self.exercise_id}：{self.error}"
        if self.passed:
            return f"✓ {self.exercise_id}：{self.total} 件すべて通った"
        lines = [f"✗ {self.exercise_id}：{self.total} 件中 {len(self.failures)} 件が通らなかった"]
        for f in self.failures[:MAX_SHOWN]:
            lines.append(f"  ・{f.label}：{f.reason}")
            if f.hint:
                lines.append(f"    ヒント：{f.hint}")
        if len(self.failures) > MAX_SHOWN:
            lines.append(f"  ・ほかに {len(self.failures) - MAX_SHOWN} 件")
        if self.skipped:
            lines.append(f"  （値が返ってこないので、ほかの {self.skipped} 件はまだ確かめていない）")
        return "\n".join(lines)


def check(exercise_id: str, obj: Any) -> None:
    """受講者が呼ぶ。結果を表示する（戻り値は無い。セルの最後に置いても余計な表示が出ないように）。

    exercise_id は "<回>/<演習ID>"（例："03_functions/factorial"）。
    obj は受講者が書いた関数やクラス。
    """
    result = evaluate(exercise_id, obj)
    print(result.message())
    _report(result)


def find_exercise(exercise_id: str) -> tuple[Challenge, Exercise]:
    if not isinstance(exercise_id, str) or exercise_id.count("/") != 1:
        raise ChallengeError(
            f"演習の id は \"<回>/<演習ID>\" の形にする（例：\"03_functions/factorial\"）。{exercise_id!r} が渡された"
        )
    lesson, ex_id = exercise_id.split("/")
    if lesson not in _cache:
        _cache[lesson] = load_challenge(lesson)
    challenge = _cache[lesson]
    return challenge, challenge.exercise(ex_id)


def evaluate(exercise_id: str, obj: Any, challenge: Challenge | None = None) -> CheckResult:
    """判定して結果を返す（表示はしない）。"""
    if challenge is None:
        challenge, exercise = find_exercise(exercise_id)
    else:
        exercise = challenge.exercise(exercise_id.split("/")[-1])
    return _run(challenge, exercise, obj)


def evaluate_source(
    challenge: Challenge,
    exercise_id: str,
    source: str,
    prelude: Iterable[str] = (),
) -> CheckResult:
    """コード（模範解答・雛形・誤答）を実行し、定義されたものを判定する。検証スクリプトが使う。

    実行する順番は challenge の setup → prelude（それより前の演習の模範解答など）→ source。
    """
    exercise = challenge.exercise(exercise_id)
    ns = _base_namespace(challenge)
    for i, code in enumerate(prelude):
        try:
            exec(compile(code, f"<prelude {i}>", "exec"), ns)
        except Exception as e:  # noqa: BLE001
            return CheckResult(exercise.full_id, 0, error=f"前の演習のコードが動かなかった（{_exc(e)}）")
    try:
        exec(compile(source, f"<{exercise.full_id}>", "exec"), ns)
    except Exception as e:  # noqa: BLE001
        return CheckResult(exercise.full_id, 0, error=f"コードが動かなかった（{_exc(e)}）")
    if exercise.name not in ns:
        return CheckResult(exercise.full_id, 0, error=f"{exercise.name} が定義されていない")
    return _run(challenge, exercise, ns[exercise.name])


# ---- 判定 ----

def _base_namespace(challenge: Challenge) -> dict[str, Any]:
    ns: dict[str, Any] = {"__builtins__": builtins, "__name__": "__check__"}
    if challenge.setup:
        try:
            exec(compile(challenge.setup, f"<{challenge.lesson} setup>", "exec"), ns)
        except Exception as e:  # noqa: BLE001
            raise ChallengeError(f"{challenge.lesson} の setup が動かない（{_exc(e)}）") from e
    return ns


def _run(challenge: Challenge, exercise: Exercise, obj: Any) -> CheckResult:
    base = _base_namespace(challenge)
    result = CheckResult(exercise.full_id, len(exercise.cases))
    no_return = False
    for case in exercise.cases:
        reason = _run_case(case, base, exercise.name, obj)
        if reason == NO_RETURN:
            no_return = True
            result.failures.append(Failure(case.call, reason))
        elif reason:
            result.failures.append(Failure(case.call, reason, case.hint))
    # 値が返ってこない（雛形の pass のままなど）うちは、性質を確かめない。
    # 「max() を使わない」のような性質は、何もしない関数でも満たしてしまい、合格に数えられるため
    if no_return:
        result.skipped = len(exercise.properties)
        return result
    result.total += len(exercise.properties)
    for prop in exercise.properties:
        reason = _run_property(prop.code, base, exercise.name, obj)
        if reason:
            result.failures.append(Failure(prop.name, reason, prop.hint))
    return result


def _run_case(case: Case, base: dict[str, Any], name: str, obj: Any) -> str | None:
    if case.has_expected:
        expected = case.expected
    elif case.expected_expr is not None:
        try:
            expected = eval(case.expected_expr, dict(base))  # noqa: S307  命題が書いた式
        except Exception as e:  # noqa: BLE001
            raise ChallengeError(f"expected_expr {case.expected_expr!r} が動かない（{_exc(e)}）") from e
    else:
        expected = None

    ns = dict(base)
    ns[name] = obj
    try:
        actual = eval(case.call, ns)  # noqa: S307
    except Exception as e:  # noqa: BLE001
        if case.raises is not None:
            if type(e).__name__ == case.raises or _is_subclass_named(type(e), case.raises):
                return None
            return f"{case.raises} ではなく {_exc(e)} が出た"
        return f"エラーが出た（{_exc(e)}）"

    if case.raises is not None:
        return f"{case.raises} が出るはずが、{_short(actual)} が返ってきた"
    if actual is None and expected is not None:
        return NO_RETURN
    return compare(actual, expected, case.compare, case.rtol, case.atol)


def _run_property(code: str, base: dict[str, Any], name: str, obj: Any) -> str | None:
    ns = dict(base)
    ns[name] = obj
    try:
        exec(compile(code, "<property>", "exec"), ns)
    except AssertionError as e:
        return str(e) or "条件を満たさなかった"
    except Exception as e:  # noqa: BLE001
        return f"エラーが出た（{_exc(e)}）"
    return None


def _is_subclass_named(cls: type, name: str) -> bool:
    return any(c.__name__ == name for c in cls.__mro__)


def _exc(e: BaseException) -> str:
    msg = str(e)
    return f"{type_name(e)}: {msg}" if msg else type_name(e)


def _report(result: CheckResult) -> None:
    """検証スクリプト用。環境変数 PY2DL_CHECK_REPORT にファイルがあれば、結果を1行ずつ足す。"""
    path = os.environ.get("PY2DL_CHECK_REPORT")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"id": result.exercise_id, "passed": result.passed}, ensure_ascii=False) + "\n")
