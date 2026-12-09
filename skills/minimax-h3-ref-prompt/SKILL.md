---
name: minimax-h3-ref-prompt
display_name: "H3多参考提示词生成"
description: Minimax H3 Ref2VA 多参考分段提示词生成：读取剧本、角色/场景/道具设计卡、视觉约定与导演规划，产出基础与衍生资产清单、四视图图资规范、资产索引，按 15s 切分的 H3 六段式提示词（资产内联引用、Picture 多参考贴图编号、说话人音色在段内显式锁定、台词逐字进对白块、段尾锁定 Negative），以及每条约 2 秒的说话人参考音色干声与音频映射。画风可选预设或由用户参考画风图锚定，脱离画布、用外部软件逐段生成时每段自包含可直接粘贴。Use when 要做 MiniMax H3 / Ref2VA 多参考提示词、短剧资产板、四视图图资、15s 分段提示词、投产包、说话人参考音色与音频映射。
---

# H3多参考提示词生成

从剧本到可投产的 Minimax H3 Ref2VA 分段素材包：先定资产（角色/场景/道具四视图 + 索引），再按 15s 切段出多参考提示词，最后落参考音色干声与映射。所有规则写成可复用模板，不绑定具体剧集角色。

## 输入材料

开工前先核对是否齐备，缺哪类先向用户索取或从现有文档读取：

- **剧本**：场次、台词、说话人编号、动作节拍；台词必须逐字保留。
- **设计卡**：角色外观（脸型/发型/服装/鞋/身形）、场景空间与光向、道具形态与状态。
- **视觉约定**：画风质感、色调、镜头基调、禁用元素。
- **导演规划**：场次顺序、情绪节奏、场景复用关系。

## 总流程

1. **资产盘点与清单**：列角色、场景、道具、衍生资产（如夜景变体、角色佩戴态），区分基础资产与衍生资产；见 [references/asset-spec.md](references/asset-spec.md)。
2. **四视图图资规范**：按角色/场景/道具分别定图资口径、命名前缀、参考图用途边界与偏差校正；出图前先读资产规范。
3. **分段拆场**：按场次把剧本切成 15s 制作单元，台词满的单元可再拆 6a/6b；见 [references/h3-prompt.md](references/h3-prompt.md)。
4. **写 H3 六段式多参考提示词**：每段自包含（人物/场景/道具对应哪张参考图、哪个说话人、哪条音色都写在段内），套用 `assets/segment-template.md`。
5. **参考音色与音频映射**：为每个有台词的说话人做一条约 2 秒的参考干声，写进资产索引与段内人物定义；见 [references/voice-audio.md](references/voice-audio.md)。

## 产出契约

每个项目交付物固定为：

- **资产索引.md**：资产父子关系、复用说明、参考音频小节、版本记录、已知偏差。
- **第N集_H3视频提示词_15s分段.md**：逐段六段式提示词 + @资产映射 + Picture 编号 + 音色锁定 + 音频映射 + 偏差校正口径。
- **图资文件**：`角色_…`、`场景_…`、`道具_…` 四视图 PNG。
- **参考音频**：`音频_<说话人>_参考音色.wav`，每条约 2 秒。

## 硬性口径速览

- 画风：默认半写实 3D CG（奶油柔雾、柔和漫射光、阴影平滑、真实面部结构、清透淡妆、低饱和暖调、微光晕、细胶片颗粒、浅景深）；可在预设间自选，也可由用户参考画风图锚定质感；同剧角色/场景/道具统一画风，中途不混用。
- 台词逐字保留剧本原文，不删改、不补桥接句。
- 段内资产名写成 `@文件名`；`<Picture N>` 从 1 起与贴图顺序对应（先场景、再道具、后人物）。
- 说话人音色在段内人物定义中显式锁定，不能只放在全局表。
- 段尾 Negative 固定为：`hard sharp shadow, oversaturated, cartoon outline, heavy paint texture, plastic wax skin, deformed face, blurry eyes, harsh flash, extra fingers, watermark`。

## 参考文件导航

| 文件 | 何时读 |
| --- | --- |
| [references/asset-spec.md](references/asset-spec.md) | 列资产、出四视图图、定命名/索引/偏差时 |
| [references/style-presets.md](references/style-presets.md) | 选画风基线预设、查各画风正向词与 Negative 裁剪时 |
| [references/style-catalog.md](references/style-catalog.md) | 20 类漫剧画风归类对照、按题材找最接近编号时 |
| [references/h3-prompt.md](references/h3-prompt.md) | 拆 15s 单元、写六段式提示词、核对台词与贴图编号时 |
| [references/voice-audio.md](references/voice-audio.md) | 定说话人音色、生成约 2s 参考干声、做音频映射时 |
| [assets/segment-template.md](assets/segment-template.md) | 每写一段新 H3 提示词前复制套用 |

## 边界

- 本技能只产出图资规范、提示词文本与音频锚点；不直接生成成片视频。
- 输出分辨率由生成模型/外部软件档位决定，提示词只改善观感清晰度，不承诺 480p/720p 等原生像素规格。
- 不内置任何具体剧集的角色长相、台词或已有图片；这些按当次输入从设计卡/剧本取。
- 图资与音频是否落盘、用哪个生成模型，按当前会话可用额度与工具为准。
