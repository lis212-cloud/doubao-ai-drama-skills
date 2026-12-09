#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 scenes/ 下的分场稿合并成可交付的完整剧本：Markdown 主稿 + 可选 HTML / 分集文件。

用法:
    python export_screenplay.py <项目目录> [--ep 1-5] [--html] [--split] [--out 文件名]

产出:
    剧本_<片名>.md        完整剧本（封面 / 分集目录 / 人物表 / 场次索引 / 按集分章的正文）
    剧本_<片名>.html      带排版的阅读版（--html）
    剧本_<片名>_第01集.md  分集文件（--split，生产与送审更好用）
"""
import argparse
import csv
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from collections import OrderedDict
from datetime import date
from html import escape

CHARS_PER_PAGE = 900

FORMAT_CN = {
    "feature": "电影",
    "series": "剧集",
    "short": "竖屏短剧",
    "stage": "舞台剧",
    "audio": "广播剧",
}


def cell(value):
    """Markdown 表格单元格转义。"""
    return str(value).replace("|", "\\|")


def parse_eps(spec):
    """把 '3' / '1-5' / '1,2,7' 解析成集号字符串集合。"""
    eps = set()
    for part in str(spec).replace("，", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, _, b = part.partition("-")
            if a.strip().isdigit() and b.strip().isdigit():
                lo, hi = int(a), int(b)
                eps.update(str(i) for i in range(lo, hi + 1))
        elif part.isdigit():
            eps.add(str(int(part)))
    return eps or {str(spec)}


def read_csv(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
            if clean.get("场号"):
                try:
                    clean["_no"] = int(float(clean["场号"]))
                except ValueError:
                    clean["_no"] = 0
                rows.append(clean)
    return sorted(rows, key=lambda r: r["_no"])


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8-sig") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return default


def ep_meta_map(outline):
    """outline.json 里可选的 episodes 列表 → {集号: {title, hook, summary}}"""
    out = {}
    items = outline.get("episodes")
    if not isinstance(items, list):
        return out
    for item in items:
        if not isinstance(item, dict):
            continue
        try:
            no = str(int(item.get("no")))
        except (TypeError, ValueError):
            continue
        out[no] = item
    return out


def group_by_episode(rows, root):
    """按集分组，保持场号顺序；返回 OrderedDict[ep] -> dict"""
    groups = OrderedDict()
    for r in rows:
        ep = str(r.get("集") or "1")
        path = os.path.join(root, "scenes", f"S{r['_no']:03d}.md")
        if not os.path.exists(path):
            print(f"[warn] 缺场: S{r['_no']:03d}.md")
            continue
        with open(path, "r", encoding="utf-8-sig") as f:
            text = f.read().strip()
        g = groups.setdefault(ep, {"rows": [], "texts": [], "chars": 0, "secs": 0})
        g["rows"].append(r)
        g["texts"].append(text)
        g["chars"] += len(text)
        try:
            g["secs"] += int(float(r.get("时长秒") or 0))
        except ValueError:
            pass
    for ep, g in groups.items():
        g["minutes"] = round(g["secs"] / 60) if g["secs"] else max(1, round(g["chars"] / 420))
        g["pages"] = max(1, round(g["chars"] / CHARS_PER_PAGE))
    return groups


def ep_label(ep, meta=None):
    title = (meta or {}).get("title") or ""
    return f"第 {ep} 集" + (f"\u3000{title}" if title else "")


def cover(title, sub, bible, groups, rows, pages, minutes, ep_filter=None):
    lines = [f"# {title}", ""]
    if sub:
        lines += [f"*{sub}*", ""]
    if bible.get("logline"):
        lines += [f"**一句话故事**：{bible['logline']}", ""]
    scope = f"共 {len(groups)} 集 / {len(rows)} 场" if len(groups) > 1 else f"共 {len(rows)} 场"
    lines.append(f"版本：{date.today().isoformat()}\u3000｜\u3000{scope}\u3000｜\u3000约 {pages} 页 / {minutes} 分钟")
    lines += ["", "---", "", "## 人物表", ""]
    for c in bible.get("characters", []):
        line = f"- **{c.get('name', '')}**（{c.get('age', '')}，{c.get('identity', '')}）：{c.get('want', '')}"
        if c.get("arc", {}).get("from") and c.get("arc", {}).get("to"):
            line += f"\u3000弧光：{c['arc']['from']} → {c['arc']['to']}"
        lines.append(line)
    return lines


def episode_index(groups, meta_map):
    if len(groups) < 2:
        return []
    lines = ["", "## 分集目录", "",
             "| 集 | 集名 | 场次 | 场数 | 时长 | 集末钩子 |",
             "| --- | --- | --- | --- | --- | --- |"]
    for ep, g in groups.items():
        nos = [r["_no"] for r in g["rows"]]
        span = f"{min(nos)}-{max(nos)}" if nos else "-"
        m = meta_map.get(ep, {})
        lines.append(
            f"| {ep} | {cell(m.get('title', ''))} | {span} | {len(nos)} | "
            f"{g['minutes']}′ | {cell(m.get('hook', ''))} |"
        )
    return lines


def scene_index(rows):
    lines = ["", "## 场次索引", "",
             "| 场 | 集 | 场景 | 日夜 | 人物 | 功能 | 情绪 |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        lines.append(
            f"| {r['_no']} | {r.get('集', '1')} | {cell(r.get('内外', '') + r.get('地点', ''))} | "
            f"{cell(r.get('日夜', ''))} | {cell(r.get('人物ID', ''))} | "
            f"{cell(r.get('戏剧功能', ''))} | {cell(r.get('情绪值', ''))} |"
        )
    return lines


def body_by_episode(groups, meta_map, with_headers):
    blocks = []
    for ep, g in groups.items():
        if with_headers:
            m = meta_map.get(ep, {})
            blocks.append(f"## {ep_label(ep, m)}\n\n*{len(g['rows'])} 场 · 约 {g['minutes']} 分钟*")
            if m.get("summary"):
                blocks.append(f"> {m['summary']}")
        blocks.append("\n\n".join(g["texts"]))
        if with_headers and meta_map.get(ep, {}).get("hook"):
            blocks.append(f"> **集末钩子**：{meta_map[ep]['hook']}")
    return "\n\n".join(blocks)


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"已导出: {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--ep", default=None, help="集号，支持 3 或 1-5 区间")
    ap.add_argument("--html", action="store_true")
    ap.add_argument("--split", action="store_true", help="按集另出分集文件")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    root = os.path.abspath(args.project_dir)
    bible = load_json(os.path.join(root, "bible.json"), {})
    outline = load_json(os.path.join(root, "outline.json"), {})
    meta = bible.get("meta", {})
    title = meta.get("title") or os.path.basename(root)
    meta_map = ep_meta_map(outline)

    rows = read_csv(os.path.join(root, "scenes.csv"))
    if args.ep:
        eps = parse_eps(args.ep)
        rows = [r for r in rows if str(r.get("集") or "1") in eps]

    groups = group_by_episode(rows, root)
    if not groups:
        print("[warn] 没有可导出的场次")
        return 1

    total_chars = sum(g["chars"] for g in groups.values())
    total_sec = sum(g["secs"] for g in groups.values())
    pages = max(1, round(total_chars / CHARS_PER_PAGE))
    minutes = round(total_sec / 60) if total_sec else max(1, round(total_chars / 420))
    sub = " / ".join(
        x
        for x in [
            FORMAT_CN.get(meta.get("format", ""), meta.get("format", "")),
            "、".join(meta.get("genre", []) or []),
            meta.get("tone", ""),
        ]
        if x
    )

    safe_title = re.sub(r'[\\/:*?"<>|]', "_", title)
    multi = len(groups) > 1

    head = cover(title, sub, bible, groups, rows, pages, minutes)
    head += episode_index(groups, meta_map) + scene_index(rows) + ["", "---", "", ""]
    md = "\n".join(head) + body_by_episode(groups, meta_map, multi) + "\n"

    out_name = args.out or f"剧本_{safe_title}.md"
    out_path = os.path.join(root, out_name)
    write_text(out_path, md)

    if args.html:
        write_text(os.path.splitext(out_path)[0] + ".html",
                   build_html(title, sub, bible, groups, meta_map, pages, multi))

    if args.split:
        for ep, g in groups.items():
            ep_head = [f"# {title}\u3000{ep_label(ep, meta_map.get(ep))}", ""]
            ep_head.append(f"版本：{date.today().isoformat()}\u3000｜\u3000{len(g['rows'])} 场\u3000｜\u3000约 {g['pages']} 页 / {g['minutes']} 分钟")
            ep_head += ["", "---", "", ""]
            text = "\n".join(ep_head) + "\n\n".join(g["texts"]) + "\n"
            try:
                suffix = f"第{int(ep):02d}集"
            except ValueError:
                suffix = f"第{re.sub(r'[^0-9A-Za-z\u4e00-\u9fa5]', '', ep)}集"
            write_text(os.path.join(root, f"剧本_{safe_title}_{suffix}.md"), text)

    return 0


def build_html(title, sub, bible, groups, meta_map, pages, multi):
    eps_html = []
    for ep, g in groups.items():
        m = meta_map.get(ep, {})
        scenes = "".join(
            f'<section class="scene" id="s{r["_no"]}">{to_html(t)}</section>'
            for r, t in zip(g["rows"], g["texts"])
        )
        if multi:
            head = f'<h2 class="ep">{escape(ep_label(ep, m))}</h2>'
            if m.get("summary"):
                head += f'<p class="epsum">{escape(m["summary"])}</p>'
        else:
            head = ""
        hook = f'<p class="hook">集末钩子：{escape(m["hook"])}</p>' if m.get("hook") else ""
        eps_html.append(f'<div class="episode">{head}{scenes}{hook}</div>')

    chars = "".join(
        f"<li><b>{escape(c.get('name', ''))}</b>（{escape(str(c.get('age', '')))}，"
        f"{escape(c.get('identity', ''))}）{escape(c.get('want', ''))}</li>"
        for c in bible.get("characters", [])
    )
    toc = ""
    if multi:
        items = "".join(
            f'<li><a href="#ep{ep}">{escape(ep_label(ep, meta_map.get(ep)))}</a>'
            f'\u3000<span>{len(g["rows"])} 场 · {g["minutes"]}′</span></li>'
            for ep, g in groups.items()
        )
        toc = f'<h2>分集目录</h2><ol class="toc">{items}</ol>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<style>
:root{{--ink:#1b1b1b;--muted:#6b6b6b;--bg:#faf8f4;--paper:#fff;--line:#e6e1d8}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
font-family:"Source Han Serif SC","Songti SC",Georgia,serif;line-height:1.9}}
.wrap{{max-width:820px;margin:0 auto;padding:56px 28px 120px;background:var(--paper);
box-shadow:0 0 0 1px var(--line)}}
h1{{font-size:34px;margin:0 0 8px;letter-spacing:.02em}}
.sub{{color:var(--muted);font-size:14px;margin-bottom:28px}}
.logline{{border-left:3px solid #c9a227;padding:10px 16px;background:#fdfaf0;margin:24px 0;font-size:15px}}
h2{{font-size:16px;letter-spacing:.14em;color:var(--muted);font-weight:600;
margin:48px 0 16px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
h2.ep{{font-size:24px;letter-spacing:.06em;color:var(--ink);margin:64px 0 6px;border-bottom:2px solid var(--ink)}}
.epsum{{color:var(--muted);font-size:14px;margin:0 0 6px}}
.hook{{margin-top:18px;padding:10px 14px;background:#f6f3ea;border-left:3px solid #b9b1a0;font-size:13.5px;color:#4a453c}}
table{{width:100%;border-collapse:collapse;font-size:13.5px;font-family:system-ui,sans-serif}}
th,td{{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line)}}
th{{color:var(--muted);font-weight:600}}
.toc{{font-family:system-ui,sans-serif;font-size:14px;padding-left:20px}}
.toc li{{margin:6px 0}} .toc span{{color:var(--muted);font-size:12.5px}}
.toc a{{color:var(--ink);text-decoration:none;border-bottom:1px dotted #bbb}}
.scene{{margin:34px 0;page-break-inside:avoid}}
.scene p{{margin:0 0 14px;white-space:pre-wrap}}
.slug{{font-weight:700;letter-spacing:.04em;border-top:1px solid var(--line);padding-top:16px}}
.cue{{margin:16px 0 4px 0;font-weight:600;letter-spacing:.06em}}
.episode{{page-break-before:always}}
@media print{{body{{background:#fff}}.wrap{{box-shadow:none;max-width:none;padding:0}}}}
</style></head><body><div class="wrap">
<h1>{escape(title)}</h1>
<div class="sub">{escape(sub)}\u3000·\u3000{len(groups)} 集 / {sum(len(g["rows"]) for g in groups.values())} 场\u3000·\u3000约 {pages} 页</div>
{f'<div class="logline">{escape(bible.get("logline", ""))}</div>' if bible.get("logline") else ''}
{toc}
<h2>人物表</h2><ul>{chars}</ul>
<h2>正文</h2>
{''.join(eps_html)}
</div></body></html>"""


def to_html(text):
    out = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if re.match(r"^\d+\s*[.．、]?\s*(内景|外景|内外景|INT|EXT)", s, re.I):
            out.append(f'<p class="slug">{escape(s)}</p>')
        elif len(s) <= 16 and s[-1] not in "。！？…；，、：:.,!?;" and not s.startswith("（"):
            out.append(f'<p class="cue">{escape(s)}</p>')
        else:
            out.append(f"<p>{escape(s)}</p>")
    return "\n".join(out)


if __name__ == "__main__":
    sys.exit(main())
