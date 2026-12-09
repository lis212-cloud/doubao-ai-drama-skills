#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""七要素二次质检：人物 / 起因 / 经过 / 环境 / 时间 / 地点 / 结果。

用法:
    python check_seven.py <项目目录>

读取: bible.json（seven_elements + characters + world）、scenes.csv
产出: reports/seven-elements.md；有 E 时退出码 1。

一审看写法（continuity_check 的结构/格式/伏笔/节奏），二审看故事立不立得住：
七个要素缺一个，剧本就是残的；七个都在但互相不咬合，就是散的。
"""
import argparse
import csv
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ELEMENTS = [
    ("characters", "人物"),
    ("cause", "起因"),
    ("process", "经过"),
    ("environment", "环境"),
    ("time", "时间"),
    ("place", "地点"),
    ("result", "结果"),
]
PROCESS_KEYS = [("setup", "开端"), ("develop", "发展"), ("climax", "高潮"), ("resolution", "结局")]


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


def text(v):
    return str(v or "").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    args = ap.parse_args()
    root = os.path.abspath(args.project_dir)

    bible = load_json(os.path.join(root, "bible.json"), {})
    rows = read_csv(os.path.join(root, "scenes.csv"))
    seven = (bible.get("seven_elements") or {}) if isinstance(bible.get("seven_elements"), dict) else {}

    errs, warns, infos = [], [], []
    table = []

    chars = bible.get("characters") or []
    by_id = {c.get("id"): c for c in chars if c.get("id")}

    # ---------- 人物 ----------
    c7 = seven.get("characters") or {}
    lead = text(c7.get("lead"))
    antag = text(c7.get("antagonist"))
    support = c7.get("supporting") or []
    if not chars:
        errs.append("人物：一个角色都没有，先把主角写出来。")
    else:
        lead_c = by_id.get(lead)
        if not lead:
            errs.append("人物：未指定主角（seven_elements.characters.lead 填人物 ID）。")
        elif not lead_c:
            errs.append(f"人物：主角 ID“{lead}”不在 characters 里。")
        else:
            miss = [k for k in ("want", "fear", "wound") if not text(lead_c.get(k))]
            if miss:
                errs.append(f"人物：主角“{lead_c.get('name')}”缺 {', '.join(miss)}，动机立不住。")
            if not (lead_c.get("arc") or {}).get("from") or not (lead_c.get("arc") or {}).get("to"):
                warns.append(f"人物：主角“{lead_c.get('name')}”没写弧光起止，结尾会没有变化。")
        if antag:
            a = by_id.get(antag)
            if not a:
                errs.append(f"人物：对手 ID“{antag}”不在 characters 里。")
            elif not text(a.get("want")):
                warns.append(f"人物：对手“{a.get('name')}”没有自己的欲望，只是障碍不是人。")
        else:
            warns.append("人物：没指定对手，冲突可能是散的。")
        if len(chars) < 3:
            warns.append(f"人物：只登记了 {len(chars)} 个角色，关系网太薄（建议主角+对手+至少 1 个会变的人）。")
        main_count = len([c for c in chars if text(c.get("want"))])
        infos.append(f"人物：登记 {len(chars)} 人，有明确欲望的 {main_count} 人，配角 {len(support)} 人。")

    # ---------- 起因 ----------
    cause = seven.get("cause") or {}
    inc, root_cause = text(cause.get("inciting")), text(cause.get("root"))
    if not inc:
        errs.append("起因：没写激励事件（inciting），故事不知道从哪一刻开始。")
    if not root_cause:
        warns.append("起因：只写了近因，没写远因（root）——为什么是这个人、这个时候，没有交代。")

    # ---------- 经过 ----------
    proc = seven.get("process") or {}
    empty = [label for k, label in PROCESS_KEYS if not text(proc.get(k))]
    if empty:
        errs.append(f"经过：缺 {'、'.join(empty)}，故事链条断了。")
    climax_scene = proc.get("climax_scene")
    if climax_scene in (None, "") and rows:
        warns.append("经过：未标高潮场号（process.climax_scene），无法和情绪峰值对照。")

    # ---------- 环境 ----------
    env = seven.get("environment") or {}
    nat, soc = text(env.get("natural")), text(env.get("social"))
    if not nat:
        errs.append("环境：自然环境空缺（天气/地貌/季节/光线条件），场景会没有质感。")
    if not soc:
        errs.append("环境：社会环境空缺（阶层/职业/规矩/谁说话算数），冲突会没有压力来源。")

    # ---------- 时间 ----------
    t = seven.get("time") or {}
    if not text(t.get("era")):
        errs.append("时间：没写年代/时期。")
    if not text(t.get("span")):
        warns.append("时间：没写故事跨度（几天/几个月/几年），节奏没法校准。")
    if text(t.get("era")) and not (t.get("key_dates") or []):
        warns.append("时间：没登记关键时间点，跨场时间跳跃容易出错。")

    # ---------- 地点 ----------
    p = seven.get("place") or {}
    if not text(p.get("main")):
        errs.append("地点：没写主场景。")
    locs = bible.get("locations") or []
    if text(p.get("main")) and locs:
        names = " ".join(text(l.get("name")) for l in locs)
        if text(p.get("main")) not in names:
            warns.append(f"地点：主场景“{p.get('main')}”没登记进 locations。")
    if rows:
        used = {text(r.get("地点")) for r in rows if text(r.get("地点"))}
        if len(used) > 8:
            warns.append(f"地点：已用 {len(used)} 个场景，超出常规预算（长片建议 ≤8，剧集按集控制）。")

    # ---------- 结果 ----------
    res = seven.get("result") or {}
    outcome, cost = text(res.get("outcome")), text(res.get("cost"))
    if not outcome:
        errs.append("结果：没写结局落点（最后发生了什么、谁得到了什么）。")
    if not cost:
        warns.append("结果：没写代价。没有代价的结局等于没结束。")
    if outcome and inc and outcome == inc:
        errs.append("结果：结局与起因写成了同一句，因果链没有推进。")

    # ---------- 七要素咬合 ----------
    if rows and climax_scene not in (None, ""):
        try:
            cs = int(climax_scene)
            peak = max(rows, key=lambda r: r["_emo"])
            if peak["_no"] != cs:
                warns.append(
                    f"咬合：经过写的高潮在第 {cs} 场，情绪峰值却在第 {peak['_no']} 场（{peak['_emo']}）。"
                )
            pos = cs / max(r["_no"] for r in rows)
            if not (0.7 <= pos <= 0.98):
                warns.append(f"咬合：高潮落在全剧 {pos:.0%} 处，理想 75%-90%。")
        except (TypeError, ValueError):
            warns.append("经过：climax_scene 不是有效场号。")

    if text(t.get("era")) and text(env.get("natural")) and text(t.get("era")) not in text(env.get("natural")):
        infos.append("提示：环境描写里没体现年代特征，可补一处时代细节（器物/语言/规矩）。")

    # ---------- 输出 ----------
    labels = dict(ELEMENTS)
    summary = {
        "characters": f"主角 {lead or '—'}；对手 {antag or '—'}；共 {len(chars)} 人",
        "cause": inc[:40] + ("…" if len(inc) > 40 else ""),
        "process": " / ".join(text(proc.get(k)) or "—" for k, _ in PROCESS_KEYS),
        "environment": f"自然：{nat or '—'}；社会：{soc or '—'}",
        "time": f"{text(t.get('era')) or '—'}；跨度 {text(t.get('span')) or '—'}",
        "place": text(p.get("main")) or "—",
        "result": outcome[:40] + ("…" if len(outcome) > 40 else ""),
    }

    lines = ["# 七要素质检（二审）", "",
             f"- 结果：E {len(errs)} · W {len(warns)} · I {len(infos)}", "",
             "| 要素 | 内容 | 判定 |", "| --- | --- | --- |"]
    for key, label in ELEMENTS:
        mark = "×" if any(e.startswith(label) for e in errs) else ("!" if any(w.startswith(label) for w in warns) else "✓")
        lines.append(f"| {label} | {summary[key].replace('|', '/')} | {mark} |")
    lines.append("")

    def block(title, items):
        lines.append(f"## {title}")
        lines.extend([f"- {i}" for i in items] if items else ["无。"])
        lines.append("")

    block("E · 必修", errs)
    block("W · 应修", warns)
    block("I · 提示", infos)

    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    out = os.path.join(root, "reports", "seven-elements.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"七要素：E {len(errs)} / W {len(warns)} / I {len(infos)}  →  {out}")
    for e in errs:
        print(f"  [E] {e}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
