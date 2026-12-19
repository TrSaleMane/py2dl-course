# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開されている。作業の状態だけを書く。

最終更新: 2026-12-19（public への切り替えと、第3回の Colab での確認が済んだ）

## いまの状態

- リポジトリは **public**。ライセンスは MIT（`LICENSE`）で、リポジトリ全体に適用する
- 切り替えたあとの設定（fork からの PR の CI に承認を求める、Private vulnerability reporting・Dependabot alerts・Secret scanning）も済んだ
- ステップ1〜4は済み（README.md の「進め方」）。第3回（03_functions）は Colab で確かめ、問題は無かった
  - 採点の準備のセル（clone）が動く、正しく書くと ✓、誤ると ✗ と理由・ヒントが出ることを確かめた
- 模範解答は `lessons/<回>/solutions/<演習ID>.py` にある。CI（`scripts/check_all.py`）が、模範解答が通ること・誤答が落ちることを確かめている。模範解答入りのノートブックは作っていない
- 教材作成担当のスキル（`.claude/skills/lesson-author/SKILL.md`、ニックネーム「パイディ」）に沿って作業する
- main はルールセット `protect-main` で保護している：PR が必須（承認は 0）、CI の `check` が必須、削除と強制 push を禁止

## 進行中

- なし（このファイルの更新を PR で取り込み中なら、その PR だけ）

## 次にやること

1. ステップ5：残りの回を作る。`curriculum.yaml` の順に、まず第1回（01_variables）・第2回（02_control_flow）
   - 各回の `lessons/<回>/challenge.yaml`（命題）は人間が書く。置かれた回から、エージェントが `text.md` と `solutions/` を作る
   - 第1・2回は関数を習う前なので、演習の雛形で `def` の行を与え、受講者は中身だけを書く（CLAUDE.md）
2. 作った回は Colab で確かめる（見る点は第3回と同じ）

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
