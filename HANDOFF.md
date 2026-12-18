# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開する予定なので、作業の状態だけを書く。

最終更新: 2026-12-18（ステップ1：リポジトリの土台）

## いまの状態

- リポジトリは private。ステップ3で Colab を使って確かめる前に public へ切り替える
- ライセンスは MIT（`LICENSE`）。リポジトリ全体に適用する
- ステップ1の土台を作った：`CLAUDE.md`、`README.md`、`curriculum.yaml`（下書き）、`.github/CODEOWNERS`、`.gitignore`、`.gitattributes`、SessionStart フック

## 進行中

- ステップ1の PR #1（ブランチ `claude/hopeful-wright-djwfo1`）。マージ待ち

## 次にやること

1. **`curriculum.yaml` を人間が確認して確定する**（`status: draft` → `fixed`）。前提関係の決め方はファイル先頭のコメント
2. ステップ2：`checker/` と `scripts/`（カーネル）を作る。手順は README.md の「進め方」。人間がレビューしてマージしたあと、保護の hook（`.claude/hooks/protect.py`）を有効にする
3. public にする前に決めること：main のブランチ保護をどこまで掛けるか（自分の PR は自分で承認できないので、「コードオーナーの承認を必須」にするとマージできなくなる）

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
