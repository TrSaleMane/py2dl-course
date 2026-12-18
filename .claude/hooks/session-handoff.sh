#!/bin/bash
# セッションを始めたときに、前回の続きに要るものを表示する（SessionStart フック）。
#   1. HANDOFF.md（前回のセッションが書いた引き継ぎ）
#   2. 既定のブランチの最近のコミット
#   3. 既定のブランチに入っていないブランチ（前のセッションの作業が取り残されていないか）
#   4. 未完了の Issue（gh が使えるときだけ）
# ここで表示したものは Claude の文脈に入る。失敗しても止めない（常に exit 0）。
# 全リポジトリで同じ中身。直したら他のリポジトリにも同じ変更を入れる。

cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" 2>/dev/null || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

t() { if command -v timeout >/dev/null 2>&1; then timeout "$@"; else shift; "$@"; fi; }

echo "# 前回の続き（.claude/hooks/session-handoff.sh が表示）"
echo

if [ -f HANDOFF.md ]; then
  echo "## HANDOFF.md"
  sed -n '1,120p' HANDOFF.md
  [ "$(wc -l < HANDOFF.md)" -gt 120 ] && echo "…（120行より後は HANDOFF.md を開いて読む）"
else
  echo "## HANDOFF.md が無い。作業を終えるときに作る"
fi
echo

# 既定のブランチ（main / master）
t 20 git fetch --quiet origin '+refs/heads/*:refs/remotes/origin/*' 2>/dev/null
def=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#^origin/##')
if [ -z "$def" ]; then
  def=$(t 10 git ls-remote --symref origin HEAD 2>/dev/null | awk '/^ref:/{sub("refs/heads/","",$2); print $2}')
fi
[ -z "$def" ] && def=main
git rev-parse --verify -q "origin/$def" >/dev/null || exit 0

echo "## $def の最近のコミット"
git log --format='- %cs %s' -8 "origin/$def" 2>/dev/null
echo

# 既定のブランチに入っていないブランチ（新しい順、最大10本）
cur=$(git branch --show-current 2>/dev/null)
left=""
for ref in $(git for-each-ref --sort=-committerdate --format='%(refname:short)' refs/remotes/origin/ 2>/dev/null); do
  b=${ref#origin/}
  case "$b" in HEAD|"$def"|origin) continue ;; esac
  n=$(git rev-list --count "origin/$def..$ref" 2>/dev/null) || continue
  [ "${n:-0}" -eq 0 ] && continue
  # 中身がすでに既定のブランチと同じ（squash でマージ済み）なら出さない
  if git diff --quiet "origin/$def" "$ref" -- $(git diff --name-only "origin/$def...$ref" 2>/dev/null) 2>/dev/null; then
    continue
  fi
  mark=""; [ "$b" = "$cur" ] && mark="（今のブランチ）"
  left="$left- $b$mark: +$n コミット / $(git log -1 --format='%cs %s' "$ref")
"
done
if [ -n "$left" ]; then
  echo "## $def に入っていないブランチ（前のセッションの作業が残っていないか確かめる）"
  printf '%s' "$left" | head -10
  echo "（中身は git log origin/$def..origin/<ブランチ> で見る。続きをするなら、そのブランチを取り込んでから始める）"
  echo
fi

# 未完了の Issue
if command -v gh >/dev/null 2>&1; then
  slug=$(git remote get-url origin 2>/dev/null | sed -E 's#\.git$##; s#.*[:/]([^/]+/[^/]+)$#\1#')
  issues=$(t 15 gh api -X GET search/issues -f q="repo:$slug is:issue is:open" -f per_page=20 \
    --jq '.items[] | "- #\(.number) \(.title)\(if (.labels|length)>0 then " [" + (.labels|map(.name)|join(",")) + "]" else "" end)"' 2>/dev/null)
  if [ -n "$issues" ]; then
    echo "## 未完了の Issue"
    echo "$issues"
    echo
  fi
fi

echo "作業を終えるときは HANDOFF.md を今の状態に書き直して、コミットに入れる（CLAUDE.md の「セッションの引き継ぎ」）。"
exit 0
