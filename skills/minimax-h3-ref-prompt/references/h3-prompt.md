# H3 多参考提示词规范（六段式）

## 1. 分段规则

- 每场按动作节拍切成 15s 制作单元；单元编号 `场次-序号`（如 S1-1、S1-2）。
- 台词过满的单元，在台词边界再拆 `6a/6b`，不切半句、不拦腰断词。
- 每个单元的镜头数按节拍定；机位、朝向、人物站位、运镜都要写清。

## 2. 六段式固定顺序

段名不可换序，空项写 `N/A`：

1. **subject_definitions**：本单元出现的人物/场景/道具逐条定义，编号 `Subject 1…`；写外观、空间、声音；人物声音必须带音色要点。
2. **summary**：本单元时长、镜数、地点、核心动作与对白一句话。
3. **retention_analysis**：逐对象 `fully_preserved` 保留项 + 动作链；注明哪些物件落地后不再抱起、哪些不擦不移。
4. **detailed_description**：表演前置段 + 逐镜头时间戳 + 台词。
5. **overall_soundscape**：环境音、动作音效、设备底噪、远处背景声。
6. **non_diegetic_music**：无配乐写 `N/A`。

## 3. 多参考贴图编号

- 贴图顺序：**先场景、再道具、后人物**；`<Picture N>` 从 1 起，与顺序一一对应。
- 定义里写"完全参照 `<Picture N>`"，并注明：忽略其浅灰影棚背景、多视图排版与文字标注；只取空间/外观/形态。
- 段内资产名同时写 `@文件名`，保证单独抽出本段粘贴到外部软件时自包含。

## 4. 台词与对白格式

- 台词逐字复制剧本，不改字、不删字、不补桥接句。
- 对白写法：

```text
陈可 (S2) says: <d>[中文]开场词，念熟。今晚八点，一个字都别错。</d>
```

- 台词后的小动作（说完嘴唇合上、手指蹭箱沿）写在 `<d>` 块之后。
- 压低声/气声等表演状态在动作里注明，**不改身份音色**。

## 5. 表演前置（整段通用）

在 detailed_description 开头先写一段全员表演基调，可直接套：

> Acting direction for the whole sequence: nobody stands idle or poses for the camera. Every character is always occupied with some small piece of business — handling an object, finishing a movement, glancing at something off-topic. In every exchange one character acts while the other reacts, and reactions arrive a beat late, the way real people respond while their attention is still somewhere else. Small involuntary gestures (swallowing, shifting weight, thumb rubbing an edge, a delayed look-up) matter more than polished facial expressions.

## 6. 镜头与时间戳

- 第一镜：`[Shot 1] 0–7s`；第二镜：`At 00:07.000`。
- 机位（桌后/桌前、高度）、朝向（面朝画面左/右）、人物站位（画左/画右）、运镜（固定 / 缓推 5%）逐项写清。

## 7. 保留项写法

```text
<Subject 1>：fully_preserved 齐肩内扣黑发、空气刘海、米白针织衫、浅蓝牛仔裤、白帆布鞋；动作：抱箱侧身进门 → 弯腰把箱放到地上 → 抬头看陈可。
```

## 8. 段尾 Negative（按画风裁剪）

3D CG 基线每段最后一行写：

```text
Negative: hard sharp shadow, oversaturated, cartoon outline, heavy paint texture, plastic wax skin, deformed face, blurry eyes, harsh flash, extra fingers, watermark
```

选动漫/国风等其他画风时，把与目标画风冲突的反向词从 Negative 拿掉（详见 asset-spec.md 第 6 节）；`deformed face, blurry eyes, extra fingers, watermark` 等通用崩坏项各画风都保留。

## 9. 画质与分辨率口径

- **实际分辨率（480p / 720p / 1080p）由生成模型或外部软件的输出档位、采样参数决定，提示词无法提升像素规格**。不要在提示词里写 480p / 720p 当成画质保证。
- 提示词只能影响观感清晰度：对焦清晰、五官/服装/道具细节可见、光线干净、边缘利落，避免运动模糊与虚焦。
- 观感正向词（可挂在 detailed_description 画面基调）：`sharp focus, clear facial features, fine fabric and object detail, clean edge definition, soft but readable lighting, no motion blur`。
- 观感负向词：`blurry, out of focus, motion blur, smeared face, low detail, hazy overexposure`。
- 想要原生 480p：在外部软件生成参数里选对应分辨率档；模型档位不足时，后期超分放大属补细节，不是原生分辨率。

## 10. 单段自检

抽出任意一段，核对：

- 人物/场景/道具的 `<Picture N>` 与 `@文件名` 齐全；
- 说话人音色在本段人物定义内，不只在全局表；
- 台词与剧本逐字一致；
- 无跨场景串场陈设；
- Negative 在段尾；
- 参考图背景/版式/标注未被带入成片；
- 未把分辨率档位写进提示词当画质承诺。
