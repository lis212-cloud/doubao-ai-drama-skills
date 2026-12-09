# 豆包 AI 短剧双技能

两个可直接装进豆包办公（Doubao Work）的 Skill，串起来是一条完整的短剧生产线：**一句话创意 → 可拍剧本 → 15s 分段 H3 提示词 → 图资与音色资产**。

| 技能 | 干什么 | 输入 | 输出 |
| --- | --- | --- | --- |
| [`auto-screenplay`](skills/auto-screenplay/SKILL.md) | 全自动剧本流水线，带设定圣经、场次表、伏笔台账与确定性质检脚本 | 一句话创意 / 梗概 / 小说片段 | `bible.json`、`outline.json`、`scenes.csv`、分场剧本、人物资产提示词、质检报告 |
| [`minimax-h3-ref-prompt`](skills/minimax-h3-ref-prompt/SKILL.md) | MiniMax H3 **Ref2VA** 多参考分段提示词与投产包 | 剧本、设计卡、视觉约定、导演规划 | 资产索引、四视图图资规范、按 15s 切分的六段式提示词、说话人参考音色与音频映射 |

**两个技能的关系**：`auto-screenplay` 负责"故事对不对"，`minimax-h3-ref-prompt` 负责"能不能拍、能不能生成"。前者产出的事实层（人物卡、场次表、台词、画风参数）就是后者的输入源，不需要重新口述一遍。

完整衔接流程、字段映射表、四种典型工作流与踩坑清单见 **[docs/结合使用说明.md](docs/结合使用说明.md)**。

## 仓库结构

```
skills/
  auto-screenplay/
    SKILL.md                  # 主流程：立项→建库→结构→样片→批量→质检→交付
    references/               # intake / bible-schema / structure / format / qa / art-style
    scripts/                  # init_project、check_episode、continuity_check、check_seven、build_asset_prompts、export_screenplay
  minimax-h3-ref-prompt/
    SKILL.md                  # 主流程：资产盘点→四视图→分段→六段式提示词→音色映射
    references/               # asset-spec / h3-prompt / style-presets / style-catalog / voice-audio
    assets/segment-template.md # 每写一段新提示词前复制套用
    agents/                   # doubao.yaml / openai.yaml
docs/
  结合使用说明.md              # 双技能串联的完整落地手册
examples/
  夜班/                        # 能跑通的示例工程（3 场 × 2 集）：剧本 + 资产 + H3 分段
install.sh                     # 一键安装两个技能到用户技能目录
verify.sh                      # 自检：查文件 → 装临时目录 → 在示例上真跑 6 个脚本
DEPENDENCIES.md                # 依赖与环境说明（只需 Python 3，无第三方库）
文件清单.md                    # 逐文件字节数
```

## 安装

把 `skills/` 下两个目录分别拷进豆包办公的用户技能目录，重启会话后即可在技能列表中看到：

```bash
mkdir -p ~/.doubao/agent_mode/workspace/.user_skills
cp -r skills/auto-screenplay skills/minimax-h3-ref-prompt ~/.doubao/agent_mode/workspace/.user_skills/
```

或者一条命令装完（默认装到 `~/.doubao/agent_mode/workspace/.user_skills`，可传目标路径）：

```bash
bash install.sh
bash install.sh /你的/技能目录
```

`auto-screenplay` 的脚本需要 Python 3.8+，只用标准库，无第三方依赖（详见 `DEPENDENCIES.md`）：

```bash
python3 skills/auto-screenplay/scripts/init_project.py ./我的短剧 --title "夜班" --format short --episodes 12
```

## 快速跑一遍

```bash
# 1. 建项目骨架
python3 skills/auto-screenplay/scripts/init_project.py ./projects/夜班 --title "夜班" --format short --episodes 12

# 2. 打开技能对话：给一句话创意，让 auto-screenplay 立项 → 建库 → 结构 → 前 5 集样片

# 3. 样片通过后批量出稿，每集开写前过门禁
python3 skills/auto-screenplay/scripts/check_episode.py ./projects/夜班 --ep 3
python3 skills/auto-screenplay/scripts/continuity_check.py ./projects/夜班

# 4. 交给 minimax-h3-ref-prompt：出资产索引 + 15s 分段提示词 + 参考音色
```

想先看成品长什么样，直接翻 `examples/夜班/`：`bible.json`、`scenes/S001-S006.md`、`assets/character-prompts.json`、`h3/第01集_H3视频提示词_15s分段.md` 都是完整可读的。确认环境没问题就跑自检：

```bash
bash verify.sh
```

## 六个脚本各管什么

| 脚本 | 作用 | 关键参数 |
| --- | --- | --- |
| `init_project.py` | 建库：bible / outline / scenes.csv / reports / pilot-lock | `--format feature\|series\|short\|stage\|audio`、`--episodes N` |
| `continuity_check.py` | 一审：场次表与正文对不上、伏笔没回收、情绪峰值位置 | `--quiet` |
| `check_seven.py` | 二审：七要素完整性（人物/起因/经过/环境/时间/地点/结果） | — |
| `check_episode.py` | 门禁：单集开写前查计划卡与场次是否齐 | `--ep N` |
| `build_asset_prompts.py` | 出人物/场景/道具英文提示词，并自检字数与顺序 | `--init` 生成骨架 |
| `export_screenplay.py` | 导出成稿 | `--ep 1-5`、`--html`、`--split`、`--out` |

## 口径提醒

- **台词逐字保留**：H3 分段里的对白必须是剧本原文，不删改、不补桥接句。
- **画风只定一次**：`bible.json` 的 `meta.art_style` 定下后，角色/场景/道具四视图与提示词风格头统一取用，中途不混用介质。
- **分辨率不是提示词能承诺的**：480p/720p 由生成模型档位决定，提示词只影响观感清晰度。
- **本仓库不含任何具体剧集的角色长相、台词或成片**，只提供流程、规范与模板。

## 已知边界

- 两技能都不直接生成成片视频，产出的是提示词文本、图资规范与音频锚点。
- `auto-screenplay` 的脚本做结构与格式的确定性检查，创作判断仍需人来拍板。
- 图资与音频是否真正落盘，取决于当前会话可用的生成工具与额度。

## License

MIT
