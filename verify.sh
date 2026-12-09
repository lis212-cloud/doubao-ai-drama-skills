#!/usr/bin/env bash
# 自检：技能文件齐全 → 装到临时目录 → 在示例工程上跑通 6 个脚本 → 断言 0 必修
set -u
cd "$(dirname "$0")"
fail=0
ok(){ echo "  [ok] $1"; }
bad(){ echo "  [!!] $1"; fail=1; }

echo "[1/4] Python"
python3 -V >/dev/null 2>&1 && ok "$(python3 -V 2>&1)" || bad "缺少 python3"

echo "[2/4] 技能文件齐全"
for f in skills/auto-screenplay/SKILL.md \
         skills/auto-screenplay/scripts/init_project.py \
         skills/auto-screenplay/scripts/check_episode.py \
         skills/auto-screenplay/scripts/continuity_check.py \
         skills/auto-screenplay/scripts/check_seven.py \
         skills/auto-screenplay/scripts/build_asset_prompts.py \
         skills/auto-screenplay/scripts/export_screenplay.py \
         skills/minimax-h3-ref-prompt/SKILL.md \
         skills/minimax-h3-ref-prompt/assets/segment-template.md; do
  [ -f "$f" ] && ok "$f" || bad "缺 $f"
done

echo "[3/4] 安装到临时目录"
tmp=$(mktemp -d)
bash install.sh "$tmp/skills" >/dev/null 2>&1
[ -f "$tmp/skills/auto-screenplay/SKILL.md" ] && ok "auto-screenplay 安装成功" || bad "auto-screenplay 未装上"
[ -f "$tmp/skills/minimax-h3-ref-prompt/SKILL.md" ] && ok "minimax-h3-ref-prompt 安装成功" || bad "minimax-h3-ref-prompt 未装上"

echo "[4/4] 示例工程跑一遍"
proj="$tmp/proj"
python3 skills/auto-screenplay/scripts/init_project.py "$proj" --format short --episodes 2 >/dev/null 2>&1 \
  && ok "init_project 建库" || bad "init_project 失败"
cp -r examples/夜班/. "$proj"/ 2>/dev/null
out=$(python3 skills/auto-screenplay/scripts/continuity_check.py "$proj" 2>&1)
echo "$out" | grep -q "E 0" && ok "一审 continuity_check E0" || bad "一审有必修项：$out"
out=$(python3 skills/auto-screenplay/scripts/check_seven.py "$proj" 2>&1)
echo "$out" | grep -q "E 0" && ok "二审 check_seven E0" || bad "二审有必修项：$out"
out=$(python3 skills/auto-screenplay/scripts/check_episode.py "$proj" --ep 1 2>&1)
echo "$out" | grep -q "E 0" && ok "门禁 ep1 E0" || bad "门禁 ep1 有必修项：$out"
out=$(python3 skills/auto-screenplay/scripts/build_asset_prompts.py "$proj" 2>&1)
echo "$out" | grep -q "E 0" && ok "人物资产 E0" || bad "人物资产有必修项：$out"
out=$(python3 skills/auto-screenplay/scripts/export_screenplay.py "$proj" --ep 1 --out "$tmp/out" 2>&1)
{ [ -s "$tmp/out.md" ] || ls "$tmp/out"* >/dev/null 2>&1; } && ok "export_screenplay 出稿" || bad "导出失败：$out"

rm -rf "$tmp"
echo
[ $fail -eq 0 ] && echo "全部通过。" || echo "有失败项，见上。"
exit $fail
