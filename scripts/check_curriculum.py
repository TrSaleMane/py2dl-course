"""curriculum.yaml（回どうしの依存グラフ）を検査する。

- 回の id が重ならない・形が正しい・part が main か extra
- prerequisites に書いた回が存在し、その回より前に並んでいる（循環しない）
- 推移的に含まれる回を書いていない（12 が 08 を書いたら、08 の前提の 06 は書かない）
- 本編は番外編に依存しない。番外編どうしは依存しない
- lessons/ にあるフォルダはすべて curriculum.yaml に載っている
- 各回の challenge.yaml の prerequisites が curriculum.yaml と同じ

    python scripts/check_curriculum.py
"""

from __future__ import annotations

import argparse
import sys

from _lib import Root, add_root_argument, load_curriculum
from checker.challenge import LESSON_ID, ChallengeError

PARTS = ("main", "extra")


def check(root: Root) -> list[str]:
    errors: list[str] = []
    try:
        data = load_curriculum(root)
    except (OSError, ValueError) as e:
        return [str(e)]
    if data.get("status") not in ("draft", "fixed"):
        errors.append("status は draft か fixed にする")

    entries = data["lessons"]
    seen: dict[str, dict] = {}
    for i, entry in enumerate(entries):
        where = f"lessons[{i}]"
        if not isinstance(entry, dict):
            errors.append(f"{where}: マッピングにする")
            continue
        unknown = set(entry) - {"id", "title", "part", "prerequisites"}
        if unknown:
            errors.append(f"{where}: 知らないキー {sorted(unknown)}")
        lid = entry.get("id")
        if not isinstance(lid, str) or not LESSON_ID.match(lid):
            errors.append(f"{where}: id {lid!r} の形が正しくない")
            continue
        where = lid
        if lid in seen:
            errors.append(f"{where}: id が重なっている")
            continue
        if not isinstance(entry.get("title"), str) or not entry["title"].strip():
            errors.append(f"{where}: title が無い")
        if entry.get("part") not in PARTS:
            errors.append(f"{where}: part は {PARTS} のどれかにする")
        prereq = entry.get("prerequisites")
        if not isinstance(prereq, list) or not all(isinstance(p, str) for p in prereq):
            errors.append(f"{where}: prerequisites は回の id のリストにする")
            prereq = []
        if len(set(prereq)) != len(prereq):
            errors.append(f"{where}: prerequisites に同じ回が2回ある")
        for p in prereq:
            if p == lid:
                errors.append(f"{where}: 自分自身を前提にしている")
            elif p not in seen:
                errors.append(f"{where}: 前提の {p} が無いか、{lid} より後ろに並んでいる")
        seen[lid] = {**entry, "prerequisites": [p for p in prereq if p in seen]}

    # 祖先（推移的な前提）
    ancestors: dict[str, set[str]] = {}
    for lid, entry in seen.items():
        acc: set[str] = set()
        for p in entry["prerequisites"]:
            acc |= {p} | ancestors.get(p, set())
        ancestors[lid] = acc

    for lid, entry in seen.items():
        prereq = entry["prerequisites"]
        for p in prereq:
            via = [q for q in prereq if q != p and p in ancestors.get(q, set())]
            if via:
                errors.append(f"{lid}: 前提の {p} は {via[0]} を通して含まれるので書かない")
        part = entry.get("part")
        for p in prereq:
            p_part = seen[p].get("part")
            if part == "main" and p_part == "extra":
                errors.append(f"{lid}: 本編が番外編 {p} に依存している")
            if part == "extra" and p_part == "extra":
                errors.append(f"{lid}: 番外編どうしで依存している（{p}）")

    # lessons/ との突き合わせ
    if root.lessons.is_dir():
        for folder in sorted(p for p in root.lessons.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
            lid = folder.name
            if lid not in seen:
                errors.append(f"lessons/{lid}/ が curriculum.yaml に無い")
                continue
            try:
                challenge = root.challenge(lid)
            except ChallengeError as e:
                errors.append(f"lessons/{lid}/challenge.yaml: {e}")
                continue
            want = set(seen[lid]["prerequisites"])
            got = set(challenge.prerequisites)
            if want != got:
                errors.append(
                    f"lessons/{lid}/challenge.yaml の prerequisites {sorted(got)} が curriculum.yaml の {sorted(want)} と違う"
                )
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_root_argument(parser)
    args = parser.parse_args(argv)
    root = Root(args.root.resolve())
    errors = check(root)
    for e in errors:
        print(f"NG {e}", file=sys.stderr)
    if not errors:
        n = len(load_curriculum(root)["lessons"])
        print(f"OK curriculum.yaml（{n} 回）")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
