# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開する予定なので、作業の状態だけを書く。

最終更新: 2026-12-18（ステップ2：判定の仕組み）

## いまの状態

- リポジトリは private。ステップ3で Colab を使って確かめる前に public へ切り替える（Colab の採点の準備セルは、このリポジトリを clone して `checker` を読むので、public でないと動かない）
- ライセンスは MIT（`LICENSE`）。リポジトリ全体に適用する
- ステップ1（土台）はマージ済み。`curriculum.yaml` は確定（`status: fixed`）
- ステップ2のカーネルを作った：`checker/`（採点関数・書き方は `checker/README.md`）、`scripts/`（`check_all.py` が CI と同じ検査を実行）、`tests/`（テスト用の回 `00_sample` を含む）、`.github/workflows/ci.yml`、`requirements-dev.txt`
- 保護の hook `.claude/hooks/protect.py` は書いたが、まだ有効にしていない（`.claude/settings.json` に登録していない）

## 進行中

- ステップ2の PR #2（ブランチ `claude/relaxed-pascal-5qo8e9`）。人間のレビュー待ち

## 次にやること

1. ステップ2の PR をレビューしてマージする（人間）。マージしたらカーネルは凍結
2. 保護の hook を有効にする：`.claude/settings.json` の `PreToolUse`（matcher `Edit|Write|MultiEdit|NotebookEdit`）に `python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/protect.py"` を登録する。settings.json もカーネルなので、人間が行うか、人間の指示で行う
3. ステップ3：第3回の `challenge.yaml`（人間）を書き、text.md・solutions/ を作って Colab で確かめる。手順は README.md の「進め方」
4. public にする前に決めること：main のブランチ保護をどこまで掛けるか（自分の PR は自分で承認できないので、「コードオーナーの承認を必須」にするとマージできなくなる）。CI（`CI / check`）を必須にするのは問題ない

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
