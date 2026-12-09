#!/usr/bin/env bash
# 一键安装：把两个技能装进豆包办公的用户技能目录。
# 用法：bash install.sh            安装到默认目录
#       bash install.sh /目标目录   安装到指定技能根目录
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${1:-$HOME/.doubao/agent_mode/workspace/.user_skills}"

mkdir -p "$DEST"
for s in auto-screenplay minimax-h3-ref-prompt; do
  rm -rf "$DEST/$s"
  cp -r "$HERE/skills/$s" "$DEST/$s"
  echo "installed: $DEST/$s"
done

echo
echo "检查 Python（auto-screenplay 的脚本只用标准库）:"
python3 --version || echo "  未找到 python3，脚本需 Python 3.8+"
echo
echo "完成。重启会话后，在技能列表里即可看到 auto-screenplay 与 minimax-h3-ref-prompt。"
echo "试跑： python3 \"$DEST/auto-screenplay/scripts/init_project.py\" ./projects/夜班 --title \"夜班\" --format short --episodes 12"
