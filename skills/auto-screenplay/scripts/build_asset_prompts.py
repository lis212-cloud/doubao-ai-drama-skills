#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人物资产提示词包：生成骨架、校验、导出人读表。

用法:
    python build_asset_prompts.py <项目目录> [--init]

读取: bible.json（人物 + meta.art_style）
       assets/character-prompts.json（不存在时按人物卡生成骨架）
产出: assets/character-prompts.md（分角色提示词表，可直接投喂出图工具）
      reports/assets.md（校验结果）

分级: E 缺角色/缺提示词；W 提示词非英文、锚点缺失、负面词不全、过短。
"""
import argparse
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REQUIRED_PROMPT_KEYS = [
    ("character_sheet", "三视图（正/侧/背 + 表情条，白底）"),
    ("front_closeup", "正面特写（定妆）"),
    ("expression_sheet", "六表情表"),
    ("wardrobe", "服装变体"),
]
ANCHOR_KEYS = ["age_range", "build", "hair", "eyes", "skin", "marks", "default_outfit"]
NEGATIVE_MUST = ["extra fingers", "deformed hands", "watermark", "text", "blurry"]
CJK = re.compile(r"[\u4e00-\u9fa5]")


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8-sig") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as exc:
            print(f"[E] {os.path.basename(path)} 解析失败: {exc}")
            return default


def skeleton(bible):
    style = (bible.get("meta") or {}).get("art_style") or {}
    chars = []
    for c in bible.get("characters", []):
        if not c.get("name"):
            continue
        chars.append({
            "id": c.get("id"),
            "name": c.get("name"),
            "role": c.get("identity", ""),
            "anchors": {
                "age_range": c.get("age", ""),
                "build": "",
                "hair": "",
                "eyes": "",
                "skin": "",
                "marks": "",
                "default_outfit": "",
            },
            "prompts": {k: "" for k, _ in REQUIRED_PROMPT_KEYS},
            "negative": "extra fingers, deformed hands, extra limbs, bad anatomy, "
                        "watermark, text, logo, blurry, lowres, inconsistent face",
            "consistency_notes": "",
        })
    return {
        "art_style": {
            "style": style.get("style", ""),
            "palette": style.get("palette", ""),
            "lighting": style.get("lighting", ""),
            "render": style.get("render", ""),
            "reference": style.get("reference", ""),
            "source_images": style.get("source_images", []),
            "extracted": style.get("extracted", {}),
        },
        "global_negative": "extra fingers, deformed hands, extra limbs, bad anatomy, "
                           "watermark, text, logo, blurry, lowres, jpeg artifacts",
        "characters": chars,
    }


def style_prefix(pack):
    s = pack.get("art_style") or {}
    bits = [s.get("style"), s.get("render"), s.get("lighting"), s.get("palette")]
    return ", ".join(b for b in bits if b)


def validate(pack, bible, root="."):
    errs, warns = [], []
    chars = pack.get("characters") or []
    by_name = {c.get("name"): c for c in chars if c.get("name")}

    for c in bible.get("characters", []):
        nm = c.get("name")
        if not nm:
            continue
        main = bool(c.get("want")) or c.get("status", "alive") == "alive"
        if nm not in by_name:
            if main:
                errs.append(f"角色“{nm}”没有资产条目。")
            continue
        item = by_name[nm]
        for key, label in REQUIRED_PROMPT_KEYS:
            val = (item.get("prompts") or {}).get(key) or ""
            if not val.strip():
                errs.append(f"“{nm}”缺 {label} 提示词（{key}）。")
                continue
            if CJK.search(val):
                warns.append(f"“{nm}”的 {key} 含中文，出图模型按英文更稳，建议改写为英文。")
            if len(val.split()) < 20:
                warns.append(f"“{nm}”的 {key} 只有 {len(val.split())} 个词，信息量偏少。")

        anchors = item.get("anchors") or {}
        miss = [k for k in ANCHOR_KEYS if not str(anchors.get(k) or "").strip()]
        if miss:
            warns.append(f"“{nm}”一致性锚点缺失：{', '.join(miss)}（跨图会变脸）。")

        neg = (item.get("negative") or "") + " " + (pack.get("global_negative") or "")
        low = neg.lower()
        lack = [w for w in NEGATIVE_MUST if w not in low]
        if lack:
            warns.append(f"“{nm}”负面提示词缺：{', '.join(lack)}。")

    if not (pack.get("art_style") or {}).get("style"):
        warns.append("art_style.style 为空，所有提示词会缺少统一的风格头。")

    style = pack.get("art_style") or {}
    imgs = style.get("source_images") or []
    ext = style.get("extracted") or {}
    if imgs:
        filled = [k for k, v in ext.items() if str(v or "").strip()]
        if not filled:
            warns.append(f"有 {len(imgs)} 张参考图，但 extracted 全空——图还没解析成参数。")
        elif len(filled) < 4:
            warns.append(f"参考图参数只解析了 {len(filled)} 项（建议 ≥4 项：medium/line/color/light/texture/composition）。")
        missing = [p for p in imgs if not os.path.exists(p if os.path.isabs(p) else os.path.join(root, p))]
        if missing:
            warns.append(f"参考图路径不存在：{', '.join(missing)}（请归档到 assets/style-refs/）。")
    return errs, warns


def write_md(path, pack, bible):
    title = (bible.get("meta") or {}).get("title", "")
    s = pack.get("art_style") or {}
    lines = [f"# {title} · 人物资产提示词", ""]
    lines.append("**美术风格**：" + "\u3000｜\u3000".join(
        x for x in [s.get("style"), s.get("render"), s.get("lighting"), s.get("palette")] if x))
    if s.get("reference"):
        lines.append(f"**风格参考**：{s['reference']}（只提参数，不喂原片）")
    if s.get("source_images"):
        lines.append(f"**参考图**：{', '.join(s['source_images'])}")
    ext = s.get("extracted") or {}
    if any(ext.values()):
        lines.append("**提取要点**：" + "；".join(f"{k}={v}" for k, v in ext.items() if v))
    lines += ["", f"**全局负面词**：{pack.get('global_negative', '')}", ""]

    prefix = style_prefix(pack)
    for c in pack.get("characters") or []:
        lines += [f"## {c.get('name', '')}\u3000{c.get('role', '')}", ""]
        a = c.get("anchors") or {}
        lines.append("**一致性锚点**：" + "；".join(
            f"{k}={a.get(k, '')}" for k in ANCHOR_KEYS if a.get(k)))
        if c.get("consistency_notes"):
            lines.append(f"**锁定要点**：{c['consistency_notes']}")
        lines += ["", "| 资产 | 提示词 |", "| --- | --- |"]
        for key, label in REQUIRED_PROMPT_KEYS:
            val = (c.get("prompts") or {}).get(key, "")
            full = ", ".join(x for x in [val, prefix] if x) or "（待填写）"
            lines.append(f"| {label} | {full.replace('|', '/')} |")
        lines += ["", f"**负面**：{c.get('negative', '')}", ""]

    lines += ["---", "", "## 拼装规则（每次出图固定顺序）", "",
              "1. 主体与景别（谁、全身/半身/特写、视角）",
              "2. 一致性锚点（年龄感、体型、发色发型、瞳色、肤色、标志特征）",
              "3. 服装与道具（本场状态）",
              "4. 光线与场景（时间、光源方向、环境）",
              "5. 风格头（画风、渲染、色调、画质）",
              "6. 负面词（手部、水印、文字、畸形）", "",
              "先出正面全身锚点图，其余视图与表情以它为参考图，保证同一张脸。", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--init", action="store_true", help="按人物卡重建骨架（会覆盖已有提示词）")
    args = ap.parse_args()

    root = os.path.abspath(args.project_dir)
    bible = load_json(os.path.join(root, "bible.json"), {})
    if not bible:
        print("找不到 bible.json，先建库。")
        return 2

    adir = os.path.join(root, "assets")
    os.makedirs(adir, exist_ok=True)
    pack_path = os.path.join(adir, "character-prompts.json")

    if args.init or not os.path.exists(pack_path):
        pack = skeleton(bible)
        with open(pack_path, "w", encoding="utf-8") as f:
            json.dump(pack, f, ensure_ascii=False, indent=2)
        print(f"已生成骨架: {pack_path}" + ("（覆盖）" if args.init else ""))
    else:
        pack = load_json(pack_path, {})

    errs, warns = validate(pack, bible, root)
    write_md(os.path.join(adir, "character-prompts.md"), pack, bible)

    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    report = ["# 人物资产自检", "", f"- 角色 {len(pack.get('characters') or [])} 个"
              f" · 结果 E {len(errs)} / W {len(warns)}", ""]
    report += ["## E · 必修"] + ([f"- {e}" for e in errs] or ["无。"]) + [""]
    report += ["## W · 应修"] + ([f"- {w}" for w in warns] or ["无。"]) + [""]
    with open(os.path.join(root, "reports", "assets.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    print(f"E {len(errs)} / W {len(warns)}  →  reports/assets.md；人读表 assets/character-prompts.md")
    for e in errs:
        print(f"  [E] {e}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
