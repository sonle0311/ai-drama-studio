#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_NAME="ai-drama-studio"
AGY_PLUGIN_DIR="${HOME}/.gemini/config/plugins/${PLUGIN_NAME}"
AGENTS_SKILLS_DIR="${HOME}/.agents/skills"
CLAUDE_SKILLS_DIR="${HOME}/.claude/skills"

ACTION="install"
WITH_CLAUDE="auto"

usage() {
  cat <<EOF
AI Drama Studio (${PLUGIN_NAME}) Installer

Cách dùng:
  ./install.sh [--claude] [--no-claude] [--uninstall] [--help]

Mặc định cài đặt:
  1. Antigravity plugin:  ${AGY_PLUGIN_DIR} -> ${REPO_DIR}
  2. Universal skills:    ${AGENTS_SKILLS_DIR}/<skill> (13 kỹ năng, dùng chung cho Codex/Agent Skills)
  3. Claude Code skills:  ${CLAUDE_SKILLS_DIR}/<skill> (tự động nếu đã có ~/.claude hoặc truyền --claude)
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --uninstall) ACTION="uninstall"; shift ;;
    --claude) WITH_CLAUDE="yes"; shift ;;
    --no-claude) WITH_CLAUDE="no"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Tùy chọn không hợp lệ: $1" >&2; usage; exit 2 ;;
  esac
done

link_dir() {
  local src="$1"
  local dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [[ -L "$dst" ]]; then
    rm -f "$dst"
  elif [[ -e "$dst" ]]; then
    echo "Bỏ qua (đã tồn tại thư mục thật): $dst" >&2
    return 0
  fi
  ln -s "$src" "$dst"
}

unlink_if_ours() {
  local dst="$1"
  if [[ -L "$dst" ]]; then
    local target
    target="$(readlink "$dst")"
    if [[ "$target" == "${REPO_DIR}" || "$target" == "${REPO_DIR}/"* ]]; then
      rm -f "$dst"
      echo "Đã gỡ: $dst"
    fi
  fi
}

if [[ "$ACTION" == "uninstall" ]]; then
  unlink_if_ours "$AGY_PLUGIN_DIR"
  for skill_dir in "${REPO_DIR}/skills"/*; do
    [[ -d "$skill_dir" ]] || continue
    skill_name="$(basename "$skill_dir")"
    unlink_if_ours "${AGENTS_SKILLS_DIR}/${skill_name}"
    unlink_if_ours "${CLAUDE_SKILLS_DIR}/${skill_name}"
  done
  echo "Đã gỡ cài đặt ${PLUGIN_NAME}."
  exit 0
fi

# 1. Antigravity plugin
link_dir "$REPO_DIR" "$AGY_PLUGIN_DIR"
echo "✓ Antigravity plugin: ${AGY_PLUGIN_DIR} -> ${REPO_DIR}"

# 2. Universal ~/.agents/skills (Codex / Open Agents)
count=0
for skill_dir in "${REPO_DIR}/skills"/*; do
  [[ -d "$skill_dir" && -f "${skill_dir}/SKILL.md" ]] || continue
  skill_name="$(basename "$skill_dir")"
  link_dir "$skill_dir" "${AGENTS_SKILLS_DIR}/${skill_name}"
  count=$((count + 1))
done
echo "✓ Universal skills (~/.agents/skills): đã liên kết ${count} kỹ năng"

# 3. Claude Code (~/.claude/skills)
if [[ "$WITH_CLAUDE" == "yes" || ( "$WITH_CLAUDE" == "auto" && -d "${HOME}/.claude" ) ]]; then
  cc_count=0
  for skill_dir in "${REPO_DIR}/skills"/*; do
    [[ -d "$skill_dir" && -f "${skill_dir}/SKILL.md" ]] || continue
    skill_name="$(basename "$skill_dir")"
    link_dir "$skill_dir" "${CLAUDE_SKILLS_DIR}/${skill_name}"
    cc_count=$((cc_count + 1))
  done
  echo "✓ Claude Code skills (~/.claude/skills): đã liên kết ${cc_count} kỹ năng"
fi

echo ""
echo "Hoàn tất cài đặt ${PLUGIN_NAME} (13 kỹ năng + rules/AGENTS.md)."
echo "Bắt đầu kênh mới: hỏi agent khởi tạo dự án và chạy 'project_tool.py lock-channel' để khóa thể loại."
