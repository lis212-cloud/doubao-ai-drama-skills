#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""剧本一致性 / 格式 / 节奏 / 伏笔 的确定性自检。纯标准库，跨平台。

用法:
    python continuity_check.py <项目目录> [--quiet]

读取: bible.json, scenes.csv, scenes/S###.md
输出: reports/continuity.md，控制台摘要；有 E 级问题时退出码为 1。

问题分级:
    E  必须修（结构缺失、人物越界、场号断裂、伏笔失效）
    W  应当修（格式偏差、节奏塌陷、台词直白、文学化描写）
    I  提示（统计与建议）
"""
import argparse
import csv
import difflib
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from collections import Counter

HEADER_RE = re.compile(
    r"^\s*(\d+)\s*[.．、]?\s*(内景|外景|内外景|INT\.?|EXT\.?)\s*[.．、,，]?\s*(.+?)\s*"
    r"(?:[-－—–]{1,2}\s*)?(日|夜|晨|清晨|黄昏|傍晚|凌晨|DAY|NIGHT)\s*$",
    re.IGNORECASE,
)
CUE_RE = re.compile(r"^([\u4e00-\u9fa5A-Za-z0-9·]{1,10})(（[^）]{0,20}）)?$")
END_PUNCT = "。！？…；，、：:.,!?;"
LITERARY = [
    "仿佛", "似乎", "宛如", "心里想", "内心", "回忆涌上", "不禁", "思绪",
    "眼神里透着", "空气中弥漫", "仿佛在诉说", "意味深长地", "若有所思",
]
DIRECT_EMOTION = [
    "我很痛苦", "我好难过", "我恨你", "我爱你", "我很生气", "我很伤心",
    "我太开心了", "我很害怕", "我很绝望", "我崩溃了",
]
TIME_WORDS = {"日", "夜", "晨", "清晨", "黄昏", "傍晚", "凌晨", "DAY", "NIGHT"}


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8-sig") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as exc:
            print(f"[E] {os.path.basename(path)} 不是合法 JSON: {exc}")
            return default


def split_ids(cell):
    if not cell:
        return []
    parts = re.split(r"[|，,;；/、\s]+", str(cell).strip())
    return [p for p in parts if p]


def read_scenes_csv(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
            if not clean.get("场号"):
                continue
            try:
                clean["_no"] = int(float(clean["场号"]))
            except ValueError:
                clean["_no"] = -1
            try:
                clean["_emo"] = float(clean.get("情绪值") or 0)
            except ValueError:
                clean["_emo"] = 0.0
            rows.append(clean)
    rows.sort(key=lambda r: r["_no"])
    return rows


def is_cue(line):
    s = line.strip()
    if not s or len(s) > 16 or s[-1] in END_PUNCT:
        return False
    if HEADER_RE.match(s):
        return False
    return bool(CUE_RE.match(s))


def parse_scene(text):
    """返回 (header_line, header_match, cues, dialogue_lines, action_lines)"""
    lines = text.splitlines()
    header_line, hm = "", None
    body_start = 0
    for i, line in enumerate(lines):
        if line.strip():
            header_line = line.strip()
            hm = HEADER_RE.match(header_line)
            body_start = i + 1
            break
    cues, dialogue, action = [], [], []
    i = body_start
    while i < len(lines):
        s = lines[i].strip()
        nxt = next((l.strip() for l in lines[i + 1:] if l.strip()), "")
        if s and is_cue(s) and nxt and not is_cue(nxt):
            cues.append(CUE_RE.match(s).group(1))
            i += 1
            while i < len(lines) and lines[i].strip() and not is_cue(lines[i].strip()):
                dialogue.append(lines[i].strip())
                i += 1
            continue
        if s and not s.startswith("（") and s[-1] not in "）)":
            action.append(s)
        i += 1
    return header_line, hm, cues, dialogue, action


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    root = os.path.abspath(args.project_dir)
    if not os.path.isdir(root):
        print(f"目录不存在: {root}")
        return 2

    bible = load_json(os.path.join(root, "bible.json"), {})
    rows = read_scenes_csv(os.path.join(root, "scenes.csv"))
    scene_dir = os.path.join(root, "scenes")

    errors, warns, infos = [], [], []

    # ---------- 人物索引 ----------
    chars = bible.get("characters") or []
    char_by_id = {c.get("id"): c for c in chars if c.get("id")}
    names = {}
    for c in chars:
        if c.get("name"):
            names[c["name"]] = c
    known_name_list = sorted(names, key=len, reverse=True)

    # ---------- 1. 结构完整性 ----------
    if not rows:
        errors.append("scenes.csv 为空或缺失，无法校验场次结构。")
    nos = [r["_no"] for r in rows]
    if nos:
        expect = list(range(1, max(nos) + 1))
        missing = [n for n in expect if n not in nos]
        dups = [n for n, cnt in Counter(nos).items() if cnt > 1]
        if missing:
            errors.append(f"场号断裂：缺少第 {missing} 场。")
        if dups:
            errors.append(f"场号重复：{sorted(dups)}。")
        if nos != sorted(nos):
            infos.append("场次表已按场号重排后校验。")

    files = {}
    if os.path.isdir(scene_dir):
        for fn in os.listdir(scene_dir):
            m = re.fullmatch(r"S(\d{1,4})\.md", fn, re.IGNORECASE)
            if m:
                files[int(m.group(1))] = os.path.join(scene_dir, fn)
    for r in rows:
        if r["_no"] not in files:
            errors.append(f"第 {r['_no']} 场在场次表中，但缺少 scenes/S{r['_no']:03d}.md。")
    for n in files:
        if n not in nos:
            errors.append(f"scenes/S{n:03d}.md 存在，但场次表中没有第 {n} 场。")

    # 集内连续
    if rows and "集" in rows[0]:
        by_ep = {}
        for r in rows:
            by_ep.setdefault(r.get("集") or "1", []).append(r["_no"])
        for ep, lst in by_ep.items():
            if lst and lst != list(range(min(lst), min(lst) + len(lst))):
                warns.append(f"第 {ep} 集场号不连续：{lst}。")

    # 分集元数据
    outline = load_json(os.path.join(root, "outline.json"), {})
    raw_eps = outline.get("episodes")
    eps_meta = {
        str(e.get("no")): e for e in raw_eps if isinstance(e, dict) and e.get("no") is not None
    } if isinstance(raw_eps, list) else {}
    if rows:
        csv_eps = sorted({str(r.get("集") or "1") for r in rows}, key=lambda x: (len(x), x))
        fmt = (bible.get("meta") or {}).get("format", "")
        if len(csv_eps) > 1 or fmt in ("series", "short"):
            if not eps_meta:
                warns.append("outline.json 缺少 episodes 分集元数据，导出后没有分集目录与集名。")
            for ep in csv_eps:
                m = eps_meta.get(ep)
                if not m:
                    warns.append(f"第 {ep} 集在场次表中存在，但未在 outline.episodes 登记。")
                    continue
                if not m.get("title"):
                    warns.append(f"第 {ep} 集缺集名（title）。")
                if not m.get("hook"):
                    warns.append(f"第 {ep} 集缺集末钩子（hook）。")

    # ---------- 2. 格式与文本质量 ----------
    parsed = {}
    for r in rows:
        no = r["_no"]
        path = files.get(no)
        if not path:
            continue
        with open(path, "r", encoding="utf-8-sig") as f:
            text = f.read()
        header, hm, cues, dialogue, action = parse_scene(text)
        parsed[no] = {"header": header, "cues": cues, "dialogue": dialogue, "action": action}
        if not hm:
            errors.append(f"第 {no} 场首行不是合法场景标题：“{header[:40]}”（应形如 `1. 内景 出租屋 - 夜`）。")
        else:
            if int(hm.group(1)) != no:
                errors.append(f"第 {no} 场：标题场号写成 {hm.group(1)}。")
            loc_csv = r.get("地点", "")
            if loc_csv and loc_csv.replace(" ", "") not in hm.group(3).replace(" ", ""):
                warns.append(f"第 {no} 场：标题地点“{hm.group(3)}”与场次表“{loc_csv}”不一致。")
            dn_csv = r.get("日夜", "")
            if dn_csv and dn_csv != hm.group(4):
                warns.append(f"第 {no} 场：标题日夜“{hm.group(4)}”与场次表“{dn_csv}”不一致。")
        for a in action:
            hit = [w for w in LITERARY if w in a]
            if hit:
                warns.append(f"第 {no} 场存在文学化/不可拍摄描写（{'、'.join(hit)}）：“{a[:30]}…”")
                break
        for d in dialogue:
            hit = [w for w in DIRECT_EMOTION if w in d]
            if hit:
                warns.append(f"第 {no} 场台词直陈情绪（{'、'.join(hit)}）：“{d[:30]}…”")
                break

    # ---------- 3. 人物 ----------
    appeared = {}
    for r in rows:
        ids = split_ids(r.get("人物ID"))
        for cid in ids:
            if cid not in char_by_id:
                errors.append(f"第 {r['_no']} 场引用未注册人物 ID“{cid}”，请先写入 bible.json。")
        for c in chars:
            nm = c.get("name")
            if not nm:
                continue
            body = ""
            if r["_no"] in parsed:
                p = parsed[r["_no"]]
                body = " ".join(p["cues"] + p["action"] + p["dialogue"])
            if nm in body:
                appeared.setdefault(nm, []).append(r["_no"])
        if r["_no"] in parsed and parsed[r["_no"]]["cues"]:
            for cue in parsed[r["_no"]]["cues"]:
                if not any(k in cue for k in known_name_list):
                    warns.append(f"第 {r['_no']} 场对白角色“{cue}”未在人物表登记（疑似临时角色或误写）。")

    for c in chars:
        nm, status = c.get("name"), c.get("status", "alive")
        ds = c.get("death_scene")
        if status in ("dead", "死亡") and ds and nm:
            late = [n for n in appeared.get(nm, []) if n > int(ds)]
            if late:
                errors.append(f"人物“{nm}”在第 {ds} 场死亡后仍出现于第 {late} 场。")
        if nm and nm not in appeared:
            warns.append(f"人物“{nm}”已登记但全稿未出场，确认是否遗漏或应删除。")

    # ---------- 4. 伏笔 ----------
    fs = bible.get("foreshadow") or []
    fs_ids = {f.get("id") for f in fs if f.get("id")}
    total = max(nos) if nos else 0
    for f in fs:
        fid = f.get("id") or "?"
        sp, pp, st = f.get("setup_scene"), f.get("payoff_scene"), f.get("status", "planned")
        if sp in (None, "") and st != "planned":
            warns.append(f"伏笔 {fid} 状态为 {st} 但未记录埋设场次。")
        if pp in (None, "") and st == "paid":
            errors.append(f"伏笔 {fid} 标记已回收，但未记录回收场次。")
        for label, v in (("埋设", sp), ("回收", pp)):
            if v not in (None, "") and total and int(v) > total:
                errors.append(f"伏笔 {fid} 的{label}场次 {v} 超出总场数 {total}。")
        if sp not in (None, "") and pp not in (None, "") and int(pp) < int(sp):
            errors.append(f"伏笔 {fid} 回收场次早于埋设场次。")
    for r in rows:
        for col in ("伏笔埋", "伏笔收"):
            for fid in split_ids(r.get(col)):
                if fid not in fs_ids:
                    errors.append(f"第 {r['_no']} 场 {col} 引用了未登记的伏笔“{fid}”。")
    dangling = [
        f.get("id")
        for f in fs
        if f.get("id")
        and not f.get("payoff_scene")
        and (f.get("setup_scene") not in (None, "") or f.get("status") in ("planted", "paid"))
    ]
    if dangling:
        warns.append(f"尚未回收的伏笔：{', '.join(str(d) for d in dangling)}（第 2 幕结束前必须逐条安排回收或删除）。")

    # ---------- 5. 节奏 ----------
    emos = [(r["_no"], r["_emo"]) for r in rows if r.get("情绪值")]
    for no, e in emos:
        if e < 0 or e > 10:
            errors.append(f"第 {no} 场情绪值 {e} 越界（0-10）。")
    run, prev, start = 1, None, None
    for no, e in emos:
        if prev is not None and e == prev:
            run += 1
            if run == 4:
                warns.append(f"第 {start}-{no} 场情绪值连续 {run} 场为 {e}，节奏塌陷，需要变化或合并。")
        else:
            run, start = 1, no
        prev = e
    if emos:
        peak_no, peak_v = max(emos, key=lambda x: x[1])
        pos = peak_no / total if total else 0
        infos.append(f"情绪峰值：第 {peak_no} 场（{peak_v}），位于全剧 {pos:.0%} 处。")
        if peak_no != total and not (0.70 <= pos <= 0.74) and not (0.75 <= pos <= 0.90):
            pass
        if peak_no != total and not (0.70 <= pos <= 0.98):
            warns.append(f"情绪峰值出现在 {pos:.0%} 处，理想区间 75%-90%，检查高潮位置。")
        if peak_v < 7:
            warns.append(f"全剧最高情绪值仅 {peak_v}，缺少真正的情绪高点。")

    # ---------- 6. 雷同 ----------
    for prev_no, cur_no in zip(nos, nos[1:]):
        if prev_no in parsed and cur_no in parsed:
            a = " ".join(parsed[prev_no]["dialogue"])
            b = " ".join(parsed[cur_no]["dialogue"])
            if a and b and difflib.SequenceMatcher(None, a, b).ratio() > 0.7:
                warns.append(f"第 {prev_no} 场与第 {cur_no} 场台词高度相似，疑似重复桥段。")

    # ---------- 输出 ----------
    lines = ["# 剧本自检报告", ""]
    lines.append(f"- 场次：{len(rows)} 场 / 登记人物 {len(chars)} 人 / 伏笔 {len(fs)} 条")
    lines.append(f"- 结果：E {len(errors)} · W {len(warns)} · I {len(infos)}")
    lines.append("")

    def block(title, items):
        lines.append(f"## {title}")
        if not items:
            lines.append("无。")
        else:
            for it in items:
                lines.append(f"- {it}")
        lines.append("")

    block("E · 必修", errors)
    block("W · 应修", warns)
    block("I · 提示", infos)

    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    out = os.path.join(root, "reports", "continuity.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    if not args.quiet:
        print(f"E {len(errors)} / W {len(warns)} / I {len(infos)}  →  {out}")
        for e in errors:
            print(f"  [E] {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
