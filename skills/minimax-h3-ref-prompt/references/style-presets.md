# 画风预设对照清单

图像提示词用英文写正向词；Negative 按所选画风裁剪（通用崩坏项各画风保留）。同部剧只选一个预设，中途不混用。

## 通用保留项（所有画风 Negative 都留）

```text
deformed face, blurry eyes, harsh flash, extra fingers, watermark
```

`oversaturated`、`plastic wax skin`、`heavy paint texture` 是否保留，按画风观感判断：写实/3D 留，手绘/漫画面向可放宽。

---

## 1. 半写实 3D CG（基线预设）

**正向**
```text
realistic facial structure, soft diffused light, smooth shadows, translucent light makeup, low-saturation warm tone, subtle halo, fine film grain, shallow depth of field, clean high-end 3D render, clear bright eyes, cinematic composition
```

**Negative 冲突词**：保留 `cartoon outline`、`anime outline`、`heavy paint texture`、`plastic wax skin`。

**适用**：现代言情、都市、悬疑等偏电影感的半写实短剧。

## 2. 写实照片 / 真人感

**正向**
```text
photorealistic, real skin texture with pores and fine detail, natural daylight, true-to-life proportions, natural hair strands, soft depth of field, candid cinematic still, muted natural color, sharp focus on face
```

**Negative 冲突词**：去掉 `cartoon outline`、`anime outline`、`plastic wax skin`；保留 `deformed face, blurry eyes, extra fingers, watermark, heavy paint texture`。

**适用**：现实题材、纪实感、真人参考向。

## 3. 动漫 / 二次元平涂

**正向**
```text
anime illustration, clean cel shading, flat color blocks, crisp line art, big expressive eyes, cel highlights, clean white background, anime proportional stylization, soft flat lighting
```

**Negative 冲突词**：去掉 `cartoon outline`、`anime outline`、`heavy paint texture`；不要用 `realistic facial structure`、`real skin texture` 这类写实词。保留 `deformed face, blurry eyes, extra fingers, watermark`。

**适用**：二次元番剧风、校园轻喜剧、幻想题材。

## 4. 国风 / 新中式

**正向**
```text
Chinese ink-wash aesthetic, subtle brush texture, ink wash gradients, elegant traditional silhouette, soft rice-paper tone, muted mineral colors, delicate line work, poetic atmospheric haze, understated ornate details
```

**Negative 冲突词**：去掉 `cartoon outline`；`heavy paint texture` 视留白程度放宽；保留现代塑料感、写实皮肤类反向词。通用崩坏项保留。

**适用**：古装、仙侠、国风言情、古风虐恋。

## 5. 美漫 / 硬描边

**正向**
```text
American comic style, bold ink outlines, high contrast cel shading, graphic color blocks, confident line weight, comic panel composition, saturated but controlled color, sharp angular forms
```

**Negative 冲突词**：去掉 `cartoon outline`（本画风就要描边）；保留 `deformed face, blurry eyes, extra fingers, watermark`。

**适用**：动作、悬疑、强视觉张力题材。

## 6. 奶油漫剧 / 半写实言情 CG

**正向**
```text
soft semi-realistic CG, creamy misty render, pastel warm palette, diffused glow, smooth rounded features, gentle blush, hazy soft focus, romantic soft lighting, smooth skin with light makeup, dreamy film grain
```

**Negative 冲突词**：保留 `plastic wax skin` 但避免蜡感过重；去掉 `anime outline`；可放宽 `heavy paint texture`。通用崩坏项保留。

**适用**：甜宠、虐恋、言情向漫剧。

## 7. 半写实言情偶像 CG（暖/冷双变体）

介于真人与二次元之间的偶像向精致 CG：大眼、小脸、尖下巴，瓷感光滑皮肤带淡腮红，规整波浪卷发，柔光主光 + 轮廓光，浅景深背景散景，无硬描边。先定基底，再按场景挂暖色或冷色光色变体。

**基底正向**
```text
semi-realistic 3D CG, idol-style refined face, large luminous eyes, small pointed chin, smooth porcelain skin with light blush, glossy defined wavy hair, soft key light with rim light, shallow depth of field, dreamy bokeh, clean cinematic framing, no hard outline
```

**暖调日景变体（卧室/日常甜系）**
```text
warm morning bedroom, cream and blush pink palette, soft window daylight, airy bright interior, white linen, gentle backlight
```

**冷调夜场变体（舞台/冷艳）**
```text
cool blue-purple night stage, rim light, dark blurred audience bokeh, low-key lighting, reflective stage floor, dark blurred background
```

**Negative 冲突词**：放宽 `plastic wax skin`（本画风就要瓷感光滑）；去掉 `cartoon outline`、`anime outline`；通用崩坏项 `deformed face, blurry eyes, extra fingers, watermark` 保留。

**适用**：偶像、言情、甜宠、夜场舞台/都市日常；同一部剧基底一致，只换光色变体。

---

## 选用与记录

- **介质画风**（3D CG / 写实 / 动漫 / 国风…）由用户自选预设、参考画风图或视觉约定定。
- **光色变体由剧本推导**，不凭感觉选：先读剧本场次、导演规划与情绪基调，按下表对照。

| 剧本信号 | 光色变体倾向 |
| --- | --- |
| 日景、室内居家/卧室/校园、甜宠、松弛、暖色陈设 | 暖日常：奶油米白、粉棕、窗光通透 |
| 夜景、舞台/酒吧/街头/对峙、冷艳、虐心、低照度 | 冷夜场：蓝紫/深蓝、轮廓光、压暗背景散景 |
| 同剧跨日景与夜景 | 基底介质统一，按场次分别挂暖/冷变体，不混用介质 |

- 读不到时段或情绪明确信号时，先向用户确认，不要自行默认暖调。
- 20 类细分画风归类见 [style-catalog.md](style-catalog.md)；题材类编号只取氛围与配饰，介质另配。
- 用户给参考画风图时，先对照本清单判断最接近哪个预设，再按图微调正向词；索引里记录"参考图来源 + 最接近预设 + 目录编号 + 场次光色依据"。
- 提示词正文只写选中的预设词，不堆叠其他预设的介质词，避免画风打架。
- 出图后先看锚点：介质、线条、色调是否符合所选预设；跑偏就重出锚点，再派生其余视图。
