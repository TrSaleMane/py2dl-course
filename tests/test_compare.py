import numpy as np
import pytest

from checker.compare import compare


@pytest.mark.parametrize(
    "actual, expected",
    [
        (1, 1),
        (np.int64(3), 3),
        (1.5, 1.5),
        (np.float64(1.5), 1.5),
        ("a", "a"),
        (True, True),
        (None, None),
        ([1, [2, "x"]], [1, [2, "x"]]),
        ((1, 2), (1, 2)),
        ({"a": [1]}, {"a": [1]}),
        ({1, 2}, {2, 1}),
        (np.array([1, 2]), np.array([1, 2])),
    ],
)
def test_exact_same(actual, expected):
    assert compare(actual, expected) is None


@pytest.mark.parametrize(
    "actual, expected, word",
    [
        (1.0, 1, "int"),          # 型変換の演習で、int と float を区別する
        (True, 1, "int"),         # bool は int として扱わない
        (1, True, "bool"),
        (1, 1.0, "float"),
        ("1", 1, "int"),
        (2, 1, "1 ではなく 2"),
        ((1, 2), [1, 2], "list"),
        ([1, 2, 3], [1, 2], "長さ"),
        ([1, 3], [1, 2], "[1]"),
        ({"a": 1}, {"a": 1, "b": 2}, "キー 'b'"),
        ({"a": 1, "b": 2}, {"a": 1}, "余分なキー"),
        ([1, 2], np.array([1, 2]), "NumPy の配列"),
        (np.array([[1, 2]]), np.array([1, 2]), "形"),
        (np.array([1, 3]), np.array([1, 2]), "値が違う"),
    ],
)
def test_exact_different(actual, expected, word):
    reason = compare(actual, expected)
    assert reason is not None and word in reason


def test_approx():
    assert compare([0.1 + 0.2], [0.3], "approx") is None
    assert compare(np.array([1.0, 2.0]), [1.0, 2.0], "approx") is None
    assert compare(0.30000001, 0.3, "approx", rtol=1e-6) is None
    assert "近い値" in compare(0.31, 0.3, "approx")
    assert "[1]" in compare([1.0, 2.5], [1.0, 2.0], "approx")
    assert "形" in compare([1.0, 2.0, 3.0], [1.0, 2.0], "approx")
    assert "NaN" in compare([float("nan")], [1.0], "approx")
    assert "None" in compare(None, 1.0, "approx")
    assert "数として扱えない" in compare("abc", 1.0, "approx")
