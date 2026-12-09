# 示例工程：夜班（3 场 × 2 集 · 90 秒竖屏短剧）

一个能直接跑的最小工程，用来验证脚本和看懂文件形状。

## 它能证明什么

| 环节 | 命令 | 结果 |
| --- | --- | --- |
| 建库 | `init_project.py` | 生成 bible/outline/scenes.csv/reports/pilot-lock.md |
| 一审 | `continuity_check.py` | E 0 · W 1（F3 故意留白） |
| 二审 | `check_seven.py` | E 0 |
| 门禁 | `check_episode.py --ep 1` / `--ep 2` | 两集均可开写 |
| 人物资产 | `build_asset_prompts.py` | E 0 · 12 条英文提示词 |
| 导出 | `export_screenplay.py --ep 1` | 出成稿 |

## 文件

| 文件 | 内容 |
| --- | --- |
| `bible.json` | 3 角色（陈默/李队/小周）、3 地点、2 道具、3 伏笔、3 条世界规则、5 条可核事实 |
| `outline.json` | 2 集各 3 场，情绪值 3/7/5/6/9/7，峰值在第 5 场 83% |
| `scenes.csv` | 场次表，与 `scenes/*.md` 逐场对应 |
| `scenes/S001-S006.md` | 分场正文，标准格式（场号 + 内/外景 + 地点 + 日夜，角色顶格，括注） |
| `assets/character-prompts.json` | 12 条人物提示词（四视图/特写/表情表/服装变体），英文；跑 `build_asset_prompts.py` 会生成人读表 `character-prompts.md` |
| `h3/资产索引.md` | 基础资产 + 衍生资产 + 参考音色 + 版本记录 |
| `h3/第01集_H3视频提示词_15s分段.md` | 3 段 H3 提示词样例（S1-1 / S2-1 / S2-2） |
| `reports/*.md` | 实际跑出来的质检报告：一审、二审、两集门禁、人物资产 |

## 一个刻意的瑕疵

F3「柱子划痕」在 `bible.json` 里 `payoff_scene` 为 `null`，所以一审会报 1 条 W。这是故意的——**让你看到 W 长什么样**。真实项目里必须逐条回收或删除，W 不能留。

## 覆盖它跑自己的

```bash
mkdir 我的项目
python3 skills/auto-screenplay/scripts/init_project.py 我的项目 --format short --episodes 3
# 编辑 bible.json / outline.json / scenes.csv，再写 scenes/S001.md …
python3 skills/auto-screenplay/scripts/continuity_check.py 我的项目
```
