# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開する予定なので、作業の状態だけを書く。

最終更新: 2026-12-18（ステップ3：第3回を作った。Colab ではまだ確かめていない）

## いまの状態

- リポジトリは private。Colab で確かめる前に public へ切り替える（Colab の採点の準備セルは、このリポジトリを clone して `checker` を読むので、public でないと動かない）
- ライセンスは MIT（`LICENSE`）。リポジトリ全体に適用する
- ステップ1（土台）・ステップ2（判定の仕組み）は済み。カーネルは凍結し、保護の hook が有効
- 第3回（03_functions）：`challenge.yaml`（人間が確定）・`text.md`・`solutions/`・`notebooks/03_functions.ipynb` を作った。`python scripts/check_all.py` は通る

## 進行中

- 第3回の PR #4（ブランチ `claude/relaxed-pascal-5qo8e9`）。マージ待ち

## 次にやること

1. PR #4 をマージする（人間）
2. public に切り替える（人間）。その前に決めること：main のブランチ保護をどこまで掛けるか（自分の PR は自分で承認できないので、「コードオーナーの承認を必須」にするとマージできなくなる）。CI（`CI / check`）を必須にするのは問題ない
3. Colab で `notebooks/03_functions.ipynb` を開き、採点の準備セル（clone）・各セル・`check()` の表示を確かめる。見つかった問題はステップ4で直す（README.md の「進め方」）

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
