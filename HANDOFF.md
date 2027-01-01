# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開されている。作業の状態だけを書く。

最終更新: 2027-01-01（第8回の Colab での確認が済んだ。次は第9回の命題）

## いまの状態

- リポジトリは **public**。ライセンスは MIT（`LICENSE`）で、リポジトリ全体に適用する
- 切り替えたあとの設定（fork からの PR の CI に承認を求める、Private vulnerability reporting・Dependabot alerts・Secret scanning）も済んだ
- ステップ1〜4は済み、ステップ5（残りの回を作る）が進行中（README.md の「進め方」）
- できている回：第1回（01_variables）・第2回（02_control_flow）・第3回（03_functions）・第4回（04_lists_dicts）・第5回（05_classes）・第6回（06_numpy_arrays）・第7回（07_matmul）・第8回（08_numerical_diff）
  - 第1回〜第8回は Colab で確かめた。直したのは3点：第2回の while の例の数（出力が紛れないように）、第1回の「演習の書き方」に本体が空のときの IndentationError の説明を足した、第5回にクラスでよく出るエラー3つの読み方を足した。第4回・第6回は直すもの無し
  - 第7回は、演習5問がすべて通り、例のセルもエラーなく動いた（2026-12-29）
  - 第8回は、演習5問がすべて通り、式の表示と説明にも直すものは無かった（2027-01-01）
  - 第1回・第2回・第4回〜第8回の命題は、エージェントの叩き台を人間が確認して確定した（第8回は 2026-12-29）
- 模範解答は `lessons/<回>/solutions/<演習ID>.py` にある。CI（`scripts/check_all.py`）が、模範解答が通ること・誤答が落ちることを確かめている。模範解答入りのノートブックは作っていない
- 教材作成担当のスキル（`.claude/skills/lesson-author/SKILL.md`、ニックネーム「パイディ」）に沿って作業する
- main はルールセット `protect-main` で保護している：PR が必須（承認は 0）、CI の `check` が必須、削除と強制 push を禁止

## 進行中

- なし（HANDOFF の更新だけがブランチ `claude/happy-mendel-u38bto` にある。次の作業に取り込んで、一緒に PR にする）

## 次にやること

1. 第9回（09_probability）の命題（challenge.yaml）を用意する。エージェントが叩き台を作り、人間が確認して確定する
2. 確定した回から、エージェントが `text.md` と `solutions/` を作る。`curriculum.yaml` の順に進める
3. 第15回の命題を作るとき、重みの行列（2次元）の数値勾配をどう扱うかを決める（第8回の `numerical_gradient` は1次元だけ）

## 報告したカーネルの気づき（直していない。直すかどうかは人間が決める）

- クラスの演習（第5回など）で雛形が属性を持たないときは、`None` ではなく AttributeError になるので、ケースの `hint` がそのまま出る
- properties だけの演習（cases が無い）は、雛形の `pass` のままでも性質が合格に数えられうる（いまそういう演習は無い）

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
