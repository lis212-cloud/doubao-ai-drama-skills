#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""初始化一个剧本项目骨架（设定圣经 / 大纲 / 场次表 / 场景目录 / 报告目录）。

用法:
    python init_project.py <项目目录> --title "片名" --format feature [--episodes 1]

format 取值: feature(电影) | series(剧集) | short(竖屏短剧) | stage(舞台剧) | audio(广播剧)
已存在的文件不会被覆盖。
"""
import argparse
import csv
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from datetime import date

YUNING = "utf-8"

FORMAT_CN = {
    "feature": "电影",
    "series": "剧集",
    "short": "竖屏短剧",
    "stage": "舞台剧",
    "audio": "广播剧",
}

BIBLE_TEMPLATE = {
    "meta": {
        "title": "",
        "format": "feature",
        "genre": [],
        "tone": "",
        "target_length": "",
        "platform": "",
        "audience": "",
        "rating": "",
        "art_style": {
            "style": "",
            "palette": "",
            "lighting": "",
            "render": "",
            "reference": "",
            "source_images": [],
            "extracted": {
                "medium": "",
                "line": "",
                "color": "",
                "light": "",
                "texture": "",
                "composition": "",
            },
        },
    },
    "logline": "",
    "theme": {"premise": "", "counter": "", "synthesis": ""},
    "world": {
        "era": "",
        "place": "",
        "rules": [{"id": "R1", "rule": "", "consequence": ""}],
        "taboos": [],
        "power_structure": "",
        "verifiable_facts": [{"fact": "", "source": ""}],
    },
    "characters": [
        {
            "id": "C1",
            "name": "",
            "age": "",
            "identity": "",
            "want": "",
            "fear": "",
            "wound": "",
            "secret": "",
            "arc": {"from": "", "to": ""},
            "voice": {
                "sentence": "",
                "verbal_tics": [],
                "forbidden": [],
                "knowledge_limit": "",
            },
            "status": "alive",
            "death_scene": None,
            "relations": [{"to": "C2", "type": "", "tension": ""}],
        }
    ],
    "timeline": [{"id": "T1", "when": "", "event": "", "scene": None}],
    "locations": [{"id": "L1", "name": "", "desc": "", "time_variants": []}],
    "props": [{"id": "P1", "name": "", "function": "", "states": [], "owner": ""}],
    "foreshadow": [
        {"id": "F1", "what": "", "setup_scene": None, "payoff_scene": None, "status": "planned"}
    ],
    "seven_elements": {
        "characters": {"lead": "", "antagonist": "", "supporting": [], "note": ""},
        "cause": {"inciting": "", "root": ""},
        "process": {"setup": "", "develop": "", "climax": "", "climax_scene": None, "resolution": ""},
        "environment": {"natural": "", "social": ""},
        "time": {"era": "", "span": "", "key_dates": []},
        "place": {"main": "", "secondary": []},
        "result": {"outcome": "", "cost": ""},
    },
    "info_asymmetry": [{"scene": None, "audience_knows": "", "character_knows": ""}],
    "motifs": [{"id": "M1", "image": "", "meaning": "", "appearances": []}],
}

OUTLINE_TEMPLATE = {
    "structure_model": "three_act",
    "episode_count": 1,
    "episodes": [
        {
            "no": 1,
            "title": "",
            "summary": "",
            "hook": "",
            "scenes": [],
            "time": "",
            "chars": [],
            "locations": [],
            "rules_used": [],
            "threads_open": [],
            "threads_close": [],
        }
    ],
    "acts": [
        {
            "id": "A1",
            "name": "第一幕",
            "function": "",
            "episode": 1,
            "beats": [
                {
                    "id": "B1",
                    "scene": 1,
                    "summary": "",
                    "conflict": "",
                    "new_info": "",
                    "emotion": 3,
                    "turn": False,
                    "foreshadow_setup": [],
                    "foreshadow_payoff": [],
                }
            ],
        }
    ],
    "rhythm_targets": {"peak_position": "0.75-0.9", "max_flat_run": 3},
}

SCENES_HEADER = [
    "场号",
    "集",
    "内外",
    "地点",
    "日夜",
    "人物ID",
    "戏剧功能",
    "情绪值",
    "时长秒",
    "伏笔埋",
    "伏笔收",
]


def write_if_absent(path, content):
    if os.path.exists(path):
        print(f"  skip (已存在): {os.path.basename(path)}")
        return False
    with open(path, "w", encoding=YUNING, newline="") as f:
        f.write(content)
    print(f"  created: {os.path.basename(path)}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--title", default="未命名剧本")
    ap.add_argument("--format", default="feature", choices=list(FORMAT_CN))
    ap.add_argument("--episodes", type=int, default=1)
    args = ap.parse_args()

    root = os.path.abspath(args.project_dir)
    os.makedirs(root, exist_ok=True)
    for sub in ("scenes", "reports", os.path.join("assets", "style-refs")):
        os.makedirs(os.path.join(root, sub), exist_ok=True)

    bible = json.loads(json.dumps(BIBLE_TEMPLATE))
    bible["meta"]["title"] = args.title
    bible["meta"]["format"] = args.format
    bible["meta"]["target_length"] = FORMAT_CN[args.format]
    if args.format == "series":
        bible["meta"]["target_length"] = f"{args.episodes} 集"

    outline = json.loads(json.dumps(OUTLINE_TEMPLATE))
    outline["episode_count"] = args.episodes
    outline["episodes"] = [
        {
            "no": i, "title": "", "summary": "", "hook": "", "scenes": [],
            "time": "", "chars": [], "locations": [], "rules_used": [],
            "threads_open": [], "threads_close": [],
        }
        for i in range(1, args.episodes + 1)
    ]

    print(f"初始化项目: {root}")
    write_if_absent(
        os.path.join(root, "bible.json"),
        json.dumps(bible, ensure_ascii=False, indent=2) + "\n",
    )
    write_if_absent(
        os.path.join(root, "outline.json"),
        json.dumps(outline, ensure_ascii=False, indent=2) + "\n",
    )
    write_if_absent(
        os.path.join(root, "bible.md"),
        "# 设定圣经（人读版）\n\n> 与 bible.json 同步维护；改动先改 json，再回写本文件。\n\n"
        "## 一句话故事\n\n## 主题命题\n\n## 世界规则\n\n## 人物表\n\n## 时间线\n\n"
        "## 场景与道具\n\n## 伏笔台账\n\n## 信息差设计\n\n"
        "## 七要素速览\n\n| 要素 | 内容 |\n| --- | --- |\n"
        "| 人物 | |\n| 起因 | |\n| 经过 | |\n| 环境 | |\n| 时间 | |\n| 地点 | |\n| 结果 | |\n",
    )
    write_if_absent(
        os.path.join(root, "outline.md"),
        "# 结构大纲\n\n## Logline\n\n## 分幕/分集梗概\n\n## 节奏曲线\n\n## 本稿禁用桥段\n",
    )
    write_if_absent(
        os.path.join(root, "decisions.md"),
        "# 自动决策台账\n\n> 每一处未询问用户、由系统代为决定的事项记在这里，"
        "含决定、理由、可回滚方式。用户后续可整条推翻。\n\n"
        f"| 日期 | 决定 | 理由 | 影响范围 |\n| --- | --- | --- | --- |\n"
        f"| {date.today().isoformat()} | 项目初始化 | 用户未指定，采用默认 | 全局 |\n",
    )

    write_if_absent(
        os.path.join(root, "reports", "pilot-lock.md"),
        "# 样片锁定基线\n\n> 用户通过样片（前 5 集/场）后填写，批量生成时逐批比对，防止越写越飘。\n\n"
        "## 语感基线\n\n- 每场平均字数：\n- 对白占比：\n- 平均句长：\n\n"
        "## 节奏基线\n\n- 每集场数：\n- 钩子位置：\n- 静场间隔：\n\n"
        "## 禁用表达\n\n- \n\n## 锁定日期\n\n",
    )

    scenes_csv = os.path.join(root, "scenes.csv")
    if not os.path.exists(scenes_csv):
        with open(scenes_csv, "w", encoding=YUNING, newline="") as f:
            csv.writer(f).writerow(SCENES_HEADER)
        print("  created: scenes.csv")

    print("\n下一步：填写 bible.json（设定圣经）→ outline.json（结构）→ scenes.csv（场次表）→ scenes/S001.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
