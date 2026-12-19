# HANDOFF — 次のセッションへの引き継ぎ

> セッションは毎回新しく始まり、前の会話は残らない。次のセッションが最初に読むのがこのファイル
> （SessionStart フック `.claude/hooks/session-handoff.sh` が自動で表示する）。
> **作業を終えるときに、今の状態に書き直す（追記しない）。** 済んだことは消し、経緯はコミットメッセージと PR に書く。
> このリポジトリは公開する予定なので、作業の状態だけを書く。

最終更新: 2026-12-19（教材作成担当のスキルを追加）

## いまの状態

- リポジトリは **まだ private**。public に切り替える前の確認は済んだ（下の「済んだ確認」）
- ライセンスは MIT（`LICENSE`）。リポジトリ全体に適用する
- ステップ1（土台）・ステップ2（判定の仕組み）は済み。カーネルは凍結し、保護の hook が有効
- 第3回（03_functions）を作った（PR #4 でマージ済み）。Colab ではまだ確かめていない
- 教材作成担当のスキル（`.claude/skills/lesson-author/SKILL.md`、ニックネーム「パイディ」）を置いた。教材の作業はこの進め方に沿う
- main はルールセット `protect-main` で保護している：PR が必須（承認は 0）、CI の `check` が必須、削除と強制 push を禁止。main へ直接 push できないので、HANDOFF.md の更新も PR で取り込む

## 済んだ確認（public にする前）

- 履歴の中に個人情報・秘密情報は見つからなかった（コミットの作者は noreply のアドレス）
- Wikis・Projects はオフ、Automatically delete head branches はオン
- Actions：読み取りだけ、Actions による PR の作成と承認は不可、ほかのリポジトリからは使えない
- シークレット・変数・Environments・共同作業者・Webhooks・Deploy keys は空、Pages は無効
- CI（`ci.yml`）は `pull_request` で動き、`permissions: contents: read`。シークレットを使わない

## 進行中

- `claude/elegant-franklin-5e5f5l`：教材作成担当のスキルを追加（PR はこのブランチから作成。マージ待ち）

## 次にやること

1. public に切り替える（人間）：Settings → General → Danger Zone → Change visibility → Make public
2. 切り替えたあとにやること（人間。画面は public にしてから出るものがある）
   1. Settings → Actions → General：fork からの PR のワークフローの欄で **Require approval for all external contributors** を選ぶ（知らない人の PR で CI が勝手に動かないように）
   2. Settings → Security and quality → Advanced Security：**Private vulnerability reporting**・**Dependabot alerts**・**Secret scanning**（と Push protection）をオンにする
3. Colab で第3回を確かめる：https://colab.research.google.com/github/TrSaleMane/py2dl-course/blob/main/notebooks/03_functions.ipynb
   - 先頭の「採点の準備」のセル（リポジトリを clone する）がエラーなく動くか
   - 雛形のまま演習のセルを実行して、✗ と理由が出るか
   - 1つ正しく書いて実行して、✓ が出るか
   - 表示の崩れ・説明のわかりにくさ
4. 見つかった問題をステップ4で直す（README.md の「進め方」）

## 置き場所

- ルール：`CLAUDE.md`
- 着手の順番：`README.md` の「進め方」
- 回の一覧と前提関係：`curriculum.yaml`
- 命題・作品の書き方と検証の一覧：`checker/README.md`
