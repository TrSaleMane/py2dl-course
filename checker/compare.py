"""返ってきた値と期待した値を比べる。

- exact：型まで含めて同じか。int と float、bool と int、list と tuple は区別する。
  NumPy の配列どうしは形と値が同じか（dtype の細かい違いは問わない）。
- approx：数値として近いか。リスト・タプル・配列・数のどれでもよく、形が同じで
  np.allclose(actual, expected, rtol, atol) が成り立てば合格。NaN は不合格。

不合格のときは、受講者に見せる理由（日本語）を返す。
"""

from __future__ import annotations

from typing import Any


def _np():
    import numpy as np  # 第1〜5回では NumPy を使わないので、要るときだけ読む

    return np


def _is_ndarray(x: Any) -> bool:
    return type(x).__module__ == "numpy" and type(x).__name__ == "ndarray"


def _is_np_scalar(x: Any) -> bool:
    return type(x).__module__ == "numpy" and not _is_ndarray(x)


def type_name(x: Any) -> str:
    t = type(x)
    if t.__module__ in ("builtins",):
        return t.__name__
    return f"{t.__module__}.{t.__name__}"


def compare(actual: Any, expected: Any, mode: str = "exact", rtol: float = 1e-7, atol: float = 0.0) -> str | None:
    """同じとみなせれば None、違えば理由を返す。"""
    if mode == "approx":
        return _approx(actual, expected, rtol, atol)
    return _exact(actual, expected, path="")


def _where(path: str) -> str:
    return f"{path} が" if path else ""


def _exact(actual: Any, expected: Any, path: str) -> str | None:
    w = _where(path)

    if _is_ndarray(expected):
        if not _is_ndarray(actual):
            return f"{w}NumPy の配列ではなく {type_name(actual)} になっている"
        np = _np()
        if actual.shape != expected.shape:
            return f"{w}形が {expected.shape} ではなく {actual.shape} になっている"
        if not np.array_equal(actual, expected):
            return f"{w}値が違う"
        return None

    if expected is None:
        return None if actual is None else f"{w}None ではなく {_short(actual)} になっている"

    if isinstance(expected, bool):
        if not (isinstance(actual, bool) or (_is_np_scalar(actual) and type(actual).__name__ == "bool")):
            return f"{w}bool（True / False）ではなく {type_name(actual)} になっている"
        return None if bool(actual) == expected else f"{w}{expected} ではなく {bool(actual)} になっている"

    if isinstance(expected, int):
        if isinstance(actual, bool) or not (isinstance(actual, int) or _np_kind(actual) in "iu"):
            return f"{w}int（整数）ではなく {type_name(actual)} になっている"
        return None if actual == expected else f"{w}{expected} ではなく {_short(actual)} になっている"

    if isinstance(expected, float):
        if isinstance(actual, bool) or not (isinstance(actual, float) or _np_kind(actual) == "f"):
            return f"{w}float（小数）ではなく {type_name(actual)} になっている"
        return None if actual == expected else f"{w}{expected!r} ではなく {_short(actual)} になっている"

    if isinstance(expected, str):
        if not isinstance(actual, str):
            return f"{w}str（文字列）ではなく {type_name(actual)} になっている"
        return None if actual == expected else f"{w}{expected!r} ではなく {_short(actual)} になっている"

    if isinstance(expected, (list, tuple)):
        if type(actual) is not type(expected):
            return f"{w}{type(expected).__name__} ではなく {type_name(actual)} になっている"
        if len(actual) != len(expected):
            return f"{w}長さが {len(expected)} ではなく {len(actual)} になっている"
        for i, (a, e) in enumerate(zip(actual, expected)):
            reason = _exact(a, e, f"{path}[{i}]")
            if reason:
                return reason
        return None

    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return f"{w}dict（辞書）ではなく {type_name(actual)} になっている"
        missing = [k for k in expected if k not in actual]
        if missing:
            return f"{w}キー {_short(missing[0])} が無い"
        extra = [k for k in actual if k not in expected]
        if extra:
            return f"{w}余分なキー {_short(extra[0])} がある"
        for k, e in expected.items():
            reason = _exact(actual[k], e, f"{path}[{k!r}]")
            if reason:
                return reason
        return None

    if isinstance(expected, (set, frozenset)):
        if type(actual) is not type(expected):
            return f"{w}{type(expected).__name__} ではなく {type_name(actual)} になっている"
        return None if actual == expected else f"{w}{_short(expected)} ではなく {_short(actual)} になっている"

    # それ以外（自作のクラスなど）は == に任せる
    try:
        same = actual == expected
        if _is_ndarray(same):
            same = bool(same.all())
        same = bool(same)
    except Exception:
        same = False
    return None if same else f"{w}{_short(expected)} ではなく {_short(actual)} になっている"


def _np_kind(x: Any) -> str:
    if _is_np_scalar(x):
        kind = getattr(getattr(x, "dtype", None), "kind", "")
        return kind or "?"
    return "?"


def _approx(actual: Any, expected: Any, rtol: float, atol: float) -> str | None:
    np = _np()
    if actual is None:
        return "None が返ってきた（return を書き忘れていないか）"
    try:
        a = np.asarray(actual, dtype=float)
    except (TypeError, ValueError):
        return f"数として扱えない {type_name(actual)} が返ってきた"
    e = np.asarray(expected, dtype=float)
    if a.shape != e.shape:
        return f"形が {e.shape} ではなく {a.shape} になっている"
    if np.isnan(a).any():
        return "NaN（計算できなかった値）が含まれている"
    if np.allclose(a, e, rtol=rtol, atol=atol):
        return None
    if a.ndim == 0:
        return f"{float(e)!r} に近い値ではなく {float(a)!r} になっている"
    diff = np.abs(a - e)
    idx = np.unravel_index(int(np.argmax(diff)), diff.shape)
    pos = "".join(f"[{i}]" for i in idx)
    return f"{pos} が {float(e[idx])!r} に近い値ではなく {float(a[idx])!r} になっている（いちばん離れている所）"


def _short(x: Any, limit: int = 120) -> str:
    try:
        text = repr(x)
    except Exception:
        text = f"<{type_name(x)}>"
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"
