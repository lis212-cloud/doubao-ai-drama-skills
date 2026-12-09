#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""集前门禁：开写某一集之前，先核对剧情计划与世界观是否自洽。

用法:
    python check_episode.py <项目目录> --ep 3

读取: bible.json（人物 / 地点 / 世界规则 / 伏笔）、outline.json（本集计划卡）、scenes.csv
产出: reports/ep-<N>-precheck.md；有 E 时退出码 1，表示"先修再写"。

设计意图：剧情崩坏几乎都发生在开写之前——人物不该在这、规则在这集被打破、
该收的伏笔还没埋。写完再发现，返工的是整集。
"""
import argparse
import csv
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8-sig") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return default


def read_csv(path):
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
                continue
            try:
                clean["_emo"] = float(clean.get("情绪值") or 0)
            except ValueError:
                clean["_emo"] = 0.0
            rows.append(clean)
    return rows


def split_ids(cell):
    return [p for p in re.split(r"[|，,;；/、\s]+", str(cell or "").strip()) if p]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--ep", required=True)
    args = ap.parse_args()

    root = os.path.abspath(args.project_dir)
    ep = str(int(args.ep)) if str(args.ep).isdigit() else str(args.ep)

    bible = load_json(os.path.join(root, "bible.json"), {})
    outline = load_json(os.path.join(root, "outline.json"), {})
    rows = read_csv(os.path.join(root, "scenes.csv"))

    errs, warns, infos = [], [], []

    chars = bible.get("characters") or []
    by_id = {c.get("id"): c for c in chars if c.get("id")}
    names = {c.get("name"): c for c in chars if c.get("name")}
    locs = bible.get("locations") or []
    loc_ids = {l.get("id") for l in locs if l.get("id")}
    loc_names = {l.get("name") for l in locs if l.get("name")}
    rules = (bible.get("world") or {}).get("rules") or []
    rule_ids = {r.get("id") for r in rules if isinstance(r, dict) and r.get("id")}
    fs = bible.get("foreshadow") or []
    fs_by_id = {f.get("id"): f for f in fs if f.get("id")}

    # ---------- 本集计划卡 ----------
    items = outline.get("episodes") if isinstance(outline.get("episodes"), list) else []
    plan = next((e for e in items if isinstance(e, dict) and str(e.get("no")) == ep), None)
    if not plan:
        errs.append(f"outline.episodes 里没有第 {ep} 集的计划卡，先补计划再写。")
        plan = {}

    ep_rows = [r for r in rows if str(r.get("集") or "1") == ep]
    if not ep_rows:
        errs.append(f"scenes.csv 里没有第 {ep} 集的场次，先排场次表。")
    else:
        nos = [r["_no"] for r in ep_rows]
        if nos != list(range(min(nos), min(nos) + len(nos))):
            errs.append(f"第 {ep} 集场号不连续：{nos}。")
        infos.append(f"本集 {len(nos)} 场（{min(nos)}-{max(nos)}），"
                     f"预计 {round(sum(int(float(r.get('时长秒') or 0)) for r in ep_rows) / 60) or '—'} 分钟。")

        span = plan.get("scenes")
        if isinstance(span, list) and len(span) == 2:
            if [int(span[0]), int(span[1])] != [min(nos), max(nos)]:
                warns.append(f"计划卡场次区间 {span} 与实际 {min(nos)}-{max(nos)} 不一致。")

    # ---------- 世界观 ----------
    used_rules = plan.get("rules_used") or []
    if not used_rules:
        warns.append("计划卡没写 rules_used：开写前先列出本集依赖的世界规则，避免当场改设定。")
    for rid in used_rules:
        if rule_ids and rid not in rule_ids:
            errs.append(f"rules_used 引用了不存在的规则“{rid}”。")

    used_locs = plan.get("locations") or []
    for lid in used_locs:
        if loc_ids or loc_names:
            if lid not in loc_ids and lid not in loc_names:
                errs.append(f"本集地点“{lid}”未登记进 locations。")
    for r in ep_rows:
        loc = r.get("地点")
        if loc and (loc_ids or loc_names) and loc not in loc_names and loc not in loc_ids:
            warns.append(f"第 {r['_no']} 场地点“{loc}”未登记进 locations，可能临时造景。")

    # ---------- 人物 ----------
    plan_chars = plan.get("chars") or []
    for cid in plan_chars:
        if cid not in by_id and cid not in names:
            errs.append(f"本集计划出场人物“{cid}”不在 characters 里。")
    first_no = min((r["_no"] for r in ep_rows), default=0)
    for c in chars:
        ds = c.get("death_scene")
        if c.get("status") in ("dead", "死亡") and ds and first_no and int(ds) < first_no:
            if c.get("id") in plan_chars or c.get("name") in plan_chars:
                errs.append(f"人物“{c.get('name')}”已在第 {ds} 场死亡，不能再排进第 {ep} 集。")
    if plan_chars:
        infos.append(f"本集涉及人物 {len(plan_chars)} 位。")

    # ---------- 剧情：伏笔与时间 ----------
    close = plan.get("threads_close") or []
    for fid in close:
        f = fs_by_id.get(fid)
        if not f:
            errs.append(f"本集要收的伏笔“{fid}”未登记。")
            continue
        if f.get("status") == "planned":
            errs.append(f"伏笔“{fid}”还没埋（status=planned），本集不能收。")
        if f.get("status") == "paid":
            errs.append(f"伏笔“{fid}”已经回收过，不能收第二次。")
        pp = f.get("payoff_scene")
        if pp not in (None, "") and ep_rows and not (min(r["_no"] for r in ep_rows) <= int(pp) <= max(r["_no"] for r in ep_rows)):
            warns.append(f"伏笔“{fid}”原计划在第 {pp} 场回收，不在本集范围内；确认是有意提前收。")
    open_ = plan.get("threads_open") or []
    for fid in open_:
        if fid not in fs_by_id:
            errs.append(f"本集要埋的伏笔“{fid}”未登记。")
    if not close and not open_:
        warns.append("本集既没埋也没收伏笔，容易变成空转集；如果确实不需要，在计划卡写 threads_open: [] 并说明理由。")

    if not plan.get("time"):
        warns.append("计划卡没写本集时间（第几夜/哪一天），跨集时间容易对不上。")
    if not plan.get("hook"):
        warns.append("本集缺集末钩子，结尾会没有推进力。")
    if not plan.get("title"):
        warns.append("本集缺集名。")

    # ---------- 节奏预判 ----------
    if ep_rows:
        emos = [r["_emo"] for r in ep_rows]
        avg = sum(emos) / len(emos)
        infos.append(f"情绪均值 {avg:.1f}，峰值 {max(emos)}。")
        if avg < 3:
            warns.append(f"本集情绪均值只有 {avg:.1f}，整集偏平，检查是否缺少冲突。")
        run, prev, start = 1, None, None
        for r in ep_rows:
            if prev is not None and r["_emo"] == prev:
                run += 1
                if run == 3:
                    warns.append(f"第 {start}-{r['_no']} 场情绪值连续 3 场相同（{prev}），节奏会闷。")
            else:
                run, start = 1, r["_no"]
            prev = r["_emo"]
        if len(ep_rows) > 45:
            warns.append(f"本集 {len(ep_rows)} 场，超出常规体量（建议 ≤45），预算与时长会失控。")

    # ---------- 与上一集接续 ----------
    prev_rows = [r for r in rows if str(r.get("集") or "1") == str(int(ep) - 1)] if ep.isdigit() else []
    if prev_rows and ep_rows:
        last, first = prev_rows[-1], ep_rows[0]
        if last.get("地点") == first.get("地点") and last.get("日夜") == first.get("日夜"):
            warns.append("本集首场与上集末场的地点、日夜完全相同，开场可能重复交代。")

    # ---------- 输出 ----------
    verdict = "先修再写" if errs else ("可开写，注意 W" if warns else "可开写")
    lines = [f"# 第 {ep} 集 · 开写前校验", "",
             f"**结论：{verdict}**（E {len(errs)} / W {len(warns)} / I {len(infos)}）", "",
             f"- 集名：{plan.get('title') or '—'}",
             f"- 梗概：{plan.get('summary') or '—'}",
             f"- 时间：{plan.get('time') or '—'}",
             f"- 集末钩子：{plan.get('hook') or '—'}", ""]

    def block(title, items_):
        lines.append(f"## {title}")
        lines.extend([f"- {i}" for i in items_] if items_ else ["无。"])
        lines.append("")

    block("E · 必修（不清零不许开写）", errs)
    block("W · 应修", warns)
    block("I · 提示", infos)

    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    out = os.path.join(root, "reports", f"ep-{ep}-precheck.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"第 {ep} 集：{verdict}  E {len(errs)} / W {len(warns)}  →  {out}")
    for e in errs:
        print(f"  [E] {e}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
