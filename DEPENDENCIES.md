# 依赖与运行环境

## 一句话

只有 Python 3，且只用标准库。不需要 pip install，不需要联网跑脚本。

## 必需

| 项 | 要求 | 说明 |
| --- | --- | --- |
| Python | 3.8 及以上（实测 3.10/3.11/3.12 正常） | 6 个脚本全部只用 `argparse` / `json` / `csv` / `pathlib` / `re` / `datetime` 等标准库 |
| 文件系统 | 可写 | 脚本要在项目目录下写 `reports/`、`assets/`、`h3/` |
| 编码 | UTF-8 | 所有 md/json/csv 都是 UTF-8，Windows 上用 VS Code 打开勿转 GBK |

检查一句：
```bash
python3 -V
```

## 不需要

- 不需要 `pip`、`requirements.txt`、虚拟环境
- 不需要 API Key、不需要 base_url
- 不需要 Node、不需要 ffmpeg

## 外部能力（脚本之外，按需）

两个技能的运行分两层：本地脚本层 + 外部生成层。

**本地脚本层（auto-screenplay，6 个 .py）** —— 建库、质检、资产包、导出，全离线。

**外部生成层（要出图/出片/出声时才用）** —— 技能本身不调用任何 API，它只产出提示词与规范，实际生成由你在用的软件完成（即梦 / Seedance / 可灵 / ComfyUI / 剪映等均可）。因此：

- 出四视图、场景图、道具图：用任意文生图工具，把 `assets/*.md` 里的提示词整段贴过去
- 出 15s 分段视频：用支持多参考图的图生视频工具，把 `h3/` 里的提示词 + `@文件名` 的图一起给
- 出参考音色：用任意 TTS 克隆，按 `h3/资产索引.md` 的音色要点录 2 秒干净人声

## 目录约定

```
你的项目/
├── bible.json            # 建库产物，人物/地点/规则/伏笔的单一事实源
├── outline.json          # 分集计划卡
├── scenes.csv            # 场次表：集/场/地点/日夜/人物
├── scenes/               # S001.md … 分场正文
├── reports/              # 质检报告（脚本自动写）
├── assets/               # 人物/场景/道具提示词（脚本自动写）
├── assets/style-refs/    # 你自己的画风参考图
└── h3/                   # H3 分段提示词与资产索引（H3 技能写）
```

## 常见环境问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `python3: command not found` | 系统只有 `python` | 用 `python` 代替，或装 python3 |
| 脚本报 `KeyError: 'episodes'` | bible.json 手改坏了 | 回退到 `init_project.py` 生成的版本再改 |
| 输出乱码 | 终端非 UTF-8 | `export LANG=zh_CN.UTF-8`，Windows 用 `chcp 65001` |
| 路径带空格报错 | 未加引号 | 给路径加引号：`python3 ... "带空格/的项目"` |
