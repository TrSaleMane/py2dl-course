"""py2dl-course の採点関数。

受講者はノートブックの演習セルで次のように呼ぶ。

    check("03_functions/factorial", factorial)

合格条件は lessons/<回>/challenge.yaml にあり、ここではそれを読んで判定するだけである。
challenge.yaml の書き方は checker/README.md にある。
"""

from .core import CheckResult, check, evaluate, evaluate_source
from .challenge import ChallengeError, load_challenge, lessons_root

__all__ = [
    "check",
    "evaluate",
    "evaluate_source",
    "CheckResult",
    "ChallengeError",
    "load_challenge",
    "lessons_root",
]
