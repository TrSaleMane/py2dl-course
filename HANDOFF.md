# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開されている。作業の状態だけを書く。

最終更新: 2026-12-19（第2回を Colab で確かめ、while の例を直した）

## いまの状態

- リポジトリは **public**。ライセンスは MIT（`LICENSE`）で、リポジトリ全体に適用する
- 切り替えたあとの設定（fork からの PR の CI に承認を求める、Private vulnerability reporting・Dependabot alerts・Secret scanning）も済んだ
- ステップ1〜4は済み、ステップ5（残りの回を作る）が進行中（README.md の「進め方」）
- できている回：第1回（01_variables）・第2回（02_control_flow）・第3回（03_functions）
  - 第2回・第3回は Colab で確かめ、問題は無かった（第2回は while の例の数だけ、出力が紛れないように直した）
  - 第1回は Colab で前半（triangle_area・add_texts まで）を確かめた。後半（format_time・`==` の例・is_even）はまだ
  - 第1回・第2回の命題は、エージェントの叩き台を人間が確認して確定した（2026-12-19）
- 模範解答は `lessons/<回>/solutions/<演習ID>.py` にある。CI（`scripts/check_all.py`）が、模範解答が通ること・誤答が落ちることを確かめている。模範解答入りのノートブックは作っていない
- 教材作成担当のスキル（`.claude/skills/lesson-author/SKILL.md`、ニックネーム「パイディ」）に沿って作業する
- main はルールセット `protect-main` で保護している：PR が必須（承認は 0）、CI の `check` が必須、削除と強制 push を禁止

## 進行中

- `claude/dazzling-hamilton-xcic2f`：第2回の while の例を直す（PR #9。マージ待ち）

## 次にやること

1. Colab で第1回の後半を確かめる（人間）：format_time・`==` の例・is_even（雛形のままで ✗ が出るか、正しく書いて ✓ が出るか）
   - https://colab.research.google.com/github/TrSaleMane/py2dl-course/blob/main/notebooks/01_variables.ipynb
2. 第4回（04_lists_dicts）の命題（challenge.yaml）を用意する。第1・2回と同じく、エージェントが叩き台を作り、人間が確認して確定する
3. 確定した回から、エージェントが `text.md` と `solutions/` を作る。`curriculum.yaml` の順に進める

## 報告したカーネルの気づき（直していない。直すかどうかは人間が決める）

- 演習に `properties`（「sum() を使わない」など）があると、雛形の `pass` でもその性質は通るので、「5 件中 4 件が通らなかった」のように1件が合格に数えられる
- 戻り値が `None` のときにも、そのケースの `hint`（別の誤りのためのヒント）が表示される

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
