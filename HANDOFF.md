# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開されている。作業の状態だけを書く。

最終更新: 2026-12-20（カーネルの気づき2件を直す叩き台の PR を出した）

## いまの状態

- リポジトリは **public**。ライセンスは MIT（`LICENSE`）で、リポジトリ全体に適用する
- 切り替えたあとの設定（fork からの PR の CI に承認を求める、Private vulnerability reporting・Dependabot alerts・Secret scanning）も済んだ
- ステップ1〜4は済み、ステップ5（残りの回を作る）が進行中（README.md の「進め方」）
- できている回：第1回（01_variables）・第2回（02_control_flow）・第3回（03_functions）・第4回（04_lists_dicts）・第5回（05_classes）・第6回（06_numpy_arrays）
  - 第1回〜第6回は Colab で確かめた。直したのは3点：第2回の while の例の数（出力が紛れないように）、第1回の「演習の書き方」に本体が空のときの IndentationError の説明を足した、第5回にクラスでよく出るエラー3つの読み方を足した。第4回・第6回は直すもの無し
  - 第1回・第2回・第4回・第5回・第6回の命題は、エージェントの叩き台を人間が確認して確定した（第6回は 2026-12-20）
- 模範解答は `lessons/<回>/solutions/<演習ID>.py` にある。CI（`scripts/check_all.py`）が、模範解答が通ること・誤答が落ちることを確かめている。模範解答入りのノートブックは作っていない
- 教材作成担当のスキル（`.claude/skills/lesson-author/SKILL.md`、ニックネーム「パイディ」）に沿って作業する
- main はルールセット `protect-main` で保護している：PR が必須（承認は 0）、CI の `check` が必須、削除と強制 push を禁止

## 進行中

- カーネルの修正の叩き台（ブランチ `claude/compassionate-franklin-j3pw9v`、PR #17）。人間のレビューとマージ待ち。カーネルの変更なので、マージするかどうかは人間が決める

## 次にやること

1. 第7回（07_matmul）の命題（challenge.yaml）を用意する。エージェントが叩き台を作り、人間が確認して確定する
2. 確定した回から、エージェントが `text.md` と `solutions/` を作る。`curriculum.yaml` の順に進める

## 報告したカーネルの気づき

- 次の2件は、上の PR で直す（マージされたら、この節から消す）
  - 演習に `properties` があると、雛形の `pass` でもその性質が合格に数えられる → 値が返ってこないうちは性質を確かめず、件数にも数えない
  - 戻り値が `None` のときにも、そのケースの `hint` が表示される → `None` のときは hint を出さない
- 残っている気づき（直していない）：クラスの演習（第5回など）で雛形が属性を持たないときは `None` ではなく AttributeError になるので、ケースの hint がそのまま出る

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
