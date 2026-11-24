#!/usr/bin/env bash
# 隔离工作区（git worktree）安全辅助：创建 / 检查写集 / 清理。
# 默认不删除任何工作区、不推送远端。
#
# 用法：
#   scripts/worktree_iso.sh create --task T01 --path ../wt-T01 [--repo DIR] [--base HEAD] [--dry-run]
#   scripts/worktree_iso.sh check  --path ../wt-T01 [--allow "src/a/,tests/a/"] [--dry-run]
#   scripts/worktree_iso.sh clean  --path ../wt-T01 --confirm [--dry-run]
#   scripts/worktree_iso.sh list [--repo DIR]
set -euo pipefail

SCRIPT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CMD="${1:-}"
shift || true

TASK=""
WT=""
BASE="HEAD"
REPO=""
ALLOW=""
CONFIRM=0
DRY=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --task) TASK="${2:-}"; shift 2 ;;
    --path) WT="${2:-}"; shift 2 ;;
    --base) BASE="${2:-}"; shift 2 ;;
    --allow) ALLOW="${2:-}"; shift 2 ;;
    --repo) REPO="${2:-}"; shift 2 ;;
    --confirm) CONFIRM=1; shift ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

# 安装到目标仓 .openspec-workflow 时，git 仓库根是父目录；否则脚本所在目录就是仓库根。
if [[ -z "${REPO}" ]]; then
  if [[ "$(basename "${SCRIPT_ROOT}")" == ".openspec-workflow" ]]; then
    REPO="$(cd "${SCRIPT_ROOT}/.." && pwd)"
  else
    REPO="${SCRIPT_ROOT}"
  fi
fi
ROOT="${REPO}"

run() {
  if [[ "$DRY" == "1" ]]; then
    echo "DRY-RUN: $*"
  else
    "$@"
  fi
}

need_git() {
  git -C "$ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1 || {
    echo "ERROR: 不是 git 工作区：$ROOT" >&2; exit 2; }
}

case "$CMD" in
  create)
    need_git
    [[ -n "${TASK}" && -n "${WT}" ]] || { echo "create 需要 --task 与 --path" >&2; exit 2; }
    [[ ! -e "${WT}" ]] || { echo "ERROR: 目标已存在：${WT}（拒绝覆盖）" >&2; exit 2; }
    echo "task=${TASK} base=$BASE path=${WT}"
    run git -C "$ROOT" worktree add -b "iso/${TASK}-$(date +%s)" "${WT}" "$BASE"
    echo "OK: 只在该 worktree 内修改分配给 ${TASK} 的写集；完成后先跑本票测试。"
    echo "写集检查：scripts/worktree_iso.sh check --path ${WT} --allow '<write_set>'"
    ;;
  check)
    [[ -n "${WT}" ]] || { echo "check 需要 --path" >&2; exit 2; }
    [[ -d "${WT}" ]] || { echo "ERROR: 工作区不存在：${WT}" >&2; exit 2; }
    changes="$( { git -C "${WT}" diff --name-only; git -C "${WT}" diff --cached --name-only; \
                   git -C "${WT}" ls-files --others --exclude-standard; } | sort -u )"
    if [[ -z "$changes" ]]; then
      echo "OK: 无未提交改动"
      exit 0
    fi
    echo "改动文件："
    echo "$changes" | sed 's/^/  /'
    if [[ -z "$ALLOW" ]]; then
      echo "WARN: 未提供 --allow 写集前缀；仅列出改动，不做越界判定。" >&2
      exit 0
    fi
    bad=0
    IFS=',' read -ra prefixes <<< "$ALLOW"
    while IFS= read -r path; do
      ok=0
      for p in "${prefixes[@]}"; do
        p="${p#"${p%%[![:space:]]*}"}"; p="${p%"${p##*[![:space:]]}"}"
        [[ -z "$p" ]] && continue
        p="${p%/}"
        case "$path" in "$p"|"$p"/*) ok=1; break ;; esac
      done
      if [[ "$ok" == "0" ]]; then
        echo "OUT-OF-WRITE-SET: $path" >&2
        bad=1
      fi
    done <<< "$changes"
    [[ "$bad" == "0" ]] || { echo "FAIL: 存在越界修改；请拆分任务或调整写集。" >&2; exit 1; }
    echo "OK: 所有改动都在声明的写集内"
    ;;
  clean)
    need_git
    [[ -n "${WT}" ]] || { echo "clean 需要 --path" >&2; exit 2; }
    [[ "$CONFIRM" == "1" ]] || {
      echo "REFUSED: 清理工作区需显式 --confirm；默认不删除用户工作区。" >&2; exit 2; }
    [[ -d "${WT}" ]] || { echo "ERROR: 工作区不存在：${WT}" >&2; exit 2; }
    if [[ -n "$(git -C "${WT}" status --porcelain)" ]]; then
      echo "REFUSED: 工作区有未提交改动；请先合并/保留产物。" >&2
      exit 2
    fi
    echo "将删除 worktree：${WT}（不删除远端分支，不推送）"
    run git -C "$ROOT" worktree remove "${WT}"
    ;;
  list)
    need_git
    git -C "$ROOT" worktree list
    ;;
  *)
    sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
