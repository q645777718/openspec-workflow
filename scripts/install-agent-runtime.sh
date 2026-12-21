#!/usr/bin/env bash
# 将 openspec-workflow 固定斜杠技能挂到 Cursor / ZCode（gstack 式：安装后 /sdd 等始终可见）
# 用法：
#   ./scripts/install-agent-runtime.sh
#   ./scripts/install-agent-runtime.sh --host cursor
#   ./scripts/install-agent-runtime.sh --host zcode
#   ./scripts/install-agent-runtime.sh --host sclaw  # SCNet 客户端（计算服务）
#   ./scripts/install-agent-runtime.sh --host all   # 默认（cursor + zcode）
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOST="all"

usage() {
  sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --host) HOST="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数: $1" >&2; usage; exit 2 ;;
  esac
done

# slug|相对源目录（相对 ROOT）
PINNED=(
  "sdd|runtime-skills/sdd"
  "workflow-conductor|runtime-skills/workflow-conductor"
  "cross-capability-probe|.opencode/skills/cross-capability-probe"
  "business-closed-loop-check|.opencode/skills/business-closed-loop-check"
)

install_one_root() {
  local skill_root="$1"
  mkdir -p "$skill_root"
  local entry slug src
  for entry in "${PINNED[@]}"; do
    slug="${entry%%|*}"
    src="$ROOT/${entry#*|}"
    if [[ ! -f "$src/SKILL.md" ]]; then
      echo "ERROR: 缺源技能 $src/SKILL.md" >&2
      exit 1
    fi
    if [[ "$(head -n1 "$src/SKILL.md")" != "---" ]]; then
      echo "ERROR: $src/SKILL.md 首行必须是 ---（frontmatter 必须在文件首行，否则 Cursor 不识别该 skill）" >&2
      exit 1
    fi
    if ! grep -q 'disable-model-invocation:[[:space:]]*true' "$src/SKILL.md"; then
      echo "ERROR: $src/SKILL.md 必须含 disable-model-invocation: true（否则斜杠不稳定）" >&2
      exit 1
    fi
    mkdir -p "$skill_root/$slug"
    rsync -a --delete "$src/" "$skill_root/$slug/"
    if [[ "${SCLAW_COMPAT:-0}" == "1" ]]; then
      # SCNet 客户端把 disable-model-invocation: true 理解为「对模型彻底隐藏」，
      # 与 Cursor/ZCode 的「斜杠可见」语义不同；安装副本去掉该标记，仓库源保持不动。
      sed -i.bak '/^disable-model-invocation:[[:space:]]*true[[:space:]]*$/d' "$skill_root/$slug/SKILL.md"
      rm -f "$skill_root/$slug/SKILL.md.bak"
    fi
    echo "  mounted $slug → $skill_root/$slug"
  done
}

sync_workflow_copy() {
  local dest="$1"
  mkdir -p "$dest"
  rsync -a --delete \
    --exclude '.git' \
    --exclude 'node_modules' \
    --exclude '.DS_Store' \
    "$ROOT/" "$dest/"
  # Cursor/ZCode 布局使用顶层 agents/；权威源仍是 .opencode/agents/
  mkdir -p "$dest/agents"
  rsync -a --delete "$ROOT/.opencode/agents/" "$dest/agents/"
  echo "  workflow → $dest"
}

# 仓库源技能默认写 ~/.cursor/…；ZCode 挂载后改写为本机路径，避免跨运行时隐式依赖
rewrite_skill_paths() {
  local skill_root="$1"
  local from_home="$2"   # e.g. ~/.cursor
  local to_home="$3"     # e.g. ~/.zcode
  local f
  shopt -s nullglob
  for f in "$skill_root"/*/SKILL.md; do
    # 仅改路径前缀；不碰 revision 标记
    if grep -q "$from_home" "$f" 2>/dev/null; then
      sed -i.bak \
        -e "s|${from_home}/openspec-workflow|${to_home}/openspec-workflow|g" \
        -e "s|${from_home}/skills/|${to_home}/skills/|g" \
        "$f"
      rm -f "${f}.bak"
    fi
  done
  shopt -u nullglob
}

do_cursor() {
  echo "== Cursor =="
  sync_workflow_copy "${HOME}/.cursor/openspec-workflow"
  install_one_root "${HOME}/.cursor/skills"
  # Cursor 文档亦认 ~/.agents/skills
  install_one_root "${HOME}/.agents/skills"
}

do_zcode() {
  echo "== ZCode =="
  sync_workflow_copy "${HOME}/.zcode/openspec-workflow"
  install_one_root "${HOME}/.zcode/skills"
  rewrite_skill_paths "${HOME}/.zcode/skills" "~/.cursor" "~/.zcode"
  # 兼容旧 openspec-sdd 入口：与改写后的 sdd 同内容（派生标记由规则集 revision 管）
  mkdir -p "${HOME}/.zcode/skills/openspec-sdd"
  rsync -a --delete "${HOME}/.zcode/skills/sdd/" "${HOME}/.zcode/skills/openspec-sdd/"
  echo "  alias openspec-sdd ← sdd（路径已改写为 ~/.zcode）"
}

do_sclaw() {
  echo "== SCNet 客户端（计算服务）=="
  SCLAW_COMPAT=1 install_one_root "${HOME}/.sclaw/agent/skills"
  # 副本中的 WORKFLOW_ROOT 惯例由技能运行时按环境解析；无 ~/.cursor/~/.zcode 路径需改写
}

case "$HOST" in
  cursor) do_cursor ;;
  zcode) do_zcode ;;
  sclaw) do_sclaw ;;
  all)
    do_cursor
    do_zcode
    ;;
  *)
    echo "未知 --host: $HOST（cursor|zcode|all）" >&2
    exit 2
    ;;
esac

echo ""
echo "OK. 固定斜杠：/sdd /workflow-conductor /cross-capability-probe /business-closed-loop-check"
echo "自检：python3 \"$ROOT/scripts/verify.py\" pinned-skills"
echo "若 Cursor 斜杠菜单未刷新：重载窗口后再输入 /"
