# 美术风格与人物资产提示词

这部分决定"这个剧本将来长什么样"。剧本先立，美术随后，但风格必须在 ① 就定下来——同一句台词，写实镜头和赛璐璐动画是两种拍法。

## 参考图优先（有图就不问选项）

用户丢一张或几张图过来说"要这种"，**别再拿四选一回去问**。先把图读懂，把风格拆成可写进提示词的参数。

读图六看，按顺序：

| 看什么 | 抓什么 | 落到哪个字段 |
| --- | --- | --- |
| 媒介与技术痕迹 | 实拍 / 3DCG / 2D 赛璐璐 / 厚涂 / 水彩 / 版画 / 像素；胶片颗粒、镜头畸变、景深 | `render` |
| 线条 | 有无描线、线宽粗细、是否闭合、是否草图感 | `extracted.line` |
| 上色 | 平涂 / 渐变 / 厚涂 / 网点；饱和度与明度区间 | `palette` |
| 光影 | 光源数量与方向、硬光软光、有无体积光/丁达尔、反射与轮廓光 | `lighting` |
| 色彩 | 主色 3 个 + 点缀色 1 个，给近似 hex；冷暖倾向 | `palette` |
| 构图与镜头 | 焦段（广角/长焦）、机位高度、留白比例、画幅比 | `extracted.composition` |

产出的形态：

```json
"art_style": {
  "style": "semi-realistic CG, anime-influenced",
  "palette": "#1b2a33 / #c9a227 / #7a8f8a, 冷调为主，暖金点缀",
  "lighting": "single window light from left, soft falloff, faint volumetric haze",
  "render": "digital painting, soft brush edges, subtle grain, 8k",
  "reference": "用户提供 3 张参考图（古风室内）",
  "source_images": ["assets/style-refs/ref-01.jpg", "assets/style-refs/ref-02.jpg"],
  "extracted": {
    "medium": "2D 数字厚涂，非实拍",
    "line": "无描线，边缘靠色块收",
    "color": "低饱和，暗部偏青，高光暖金",
    "light": "单一侧光，软，无硬边投影",
    "texture": "轻纸纹，无明显胶片颗粒",
    "composition": "中景偏长焦，人物占比 1/3，大量留白"
  }
}
```

判读纪律：

- **只写看得见的**。不猜导演意图、不写"表达了孤独"
- 拿不准就标"不确定"，不要编一个精确 hex
- 多张图：取**交集**作基线，差异写成"可变范围"（如"饱和度 40-60%"）
- 用户给的是真人剧照/成片截图 → 只提炼参数，**不做图生图复刻**；主体、构图、标志性元素一律不照搬，这是避免缝合与侵权的底线

## 风格测试（锁风格前必做一次）

按提炼出的参数，用主角 `front_closeup` 出 **3 张**（正面定妆 / 半身 / 一张场景空镜），一起给用户：

- 三张里两张像、一张不像 → 不像的那张说明参数漏了某项，补锚点再出
- 三张都不像 → 参数抓错了，回参考图重读，别在错的参数上继续加词
- 用户点头 → 把参数锁进 `bible.json`，`decisions.md` 记"风格已锁定，来源：参考图 x 张"

## 风格确认（无参考图时）

固定四选一，用户也可自由描述，按描述提炼成参数：

| 选项 | style | render / 质感 | 典型用法 |
| --- | --- | --- | --- |
| 写实电影感 | cinematic realism | 35mm film grain, shallow depth of field, natural light | 现实题材、悬疑、文艺片 |
| 3D 国漫 | Chinese 3D animation, Xuanji style | volumetric light, subsurface skin, stylized proportions | 仙侠、玄幻、国漫剧集 |
| 半写实言情 CG | semi-realistic CG, soft illustration | soft rim light, delicate skin, pastel palette | 言情、都市、虐恋 |
| 日式赛璐璐 | anime cel shading, clean lineart | flat color, crisp shadow, key light from window | 校园、轻喜剧、二次元 |

存进 `bible.json`：

```json
"meta": {
  "art_style": {
    "style": "cinematic realism",
    "palette": "desaturated teal and amber",
    "lighting": "single practical source, hard shadows",
    "render": "35mm film grain, shallow depth of field, 8k",
    "reference": "《夜班》概念稿 / 导演给的参考片"
  }
}
```

`reference` 只记"风格来自哪三部作品"，**不许把原片画面塞进提示词**，否则就是缝合。

## 人物提示词六段式（顺序固定，不许打乱）

```
1 主体与景别  →  2 一致性锚点  →  3 服装道具  →  4 光线场景  →  5 风格头  →  6 负面词
```

示例（写实电影感，43 岁夜班保安）：

```
full body character sheet, front view, 43-year-old Chinese man,
stocky build, short greying crew cut, deep-set tired eyes, sallow skin,
small scar above left eyebrow, navy security uniform with unbuttoned collar,
flat white background, soft even studio light,
cinematic realism, 35mm film grain, shallow depth of field, 8k
negative: extra fingers, deformed hands, extra limbs, bad anatomy, watermark, text, blurry
```

要点：

- **提示词用英文**（出图模型对英文锚点更稳），中文只写在 `consistency_notes` 里给自己看
- 锚点必须写**可判定的物理特征**：发色发型、瞳色、肤色、体型、年龄感、一处标志（痣/疤/眼镜/耳饰/纹身）
- 情感词无效：写 `tired eyes, dark circles`，不写 `sad`
- 一张图里只解决一件事：三视图就别加场景，特写就别加全身

## 四类资产

| key | 用途 | 关键约束 |
| --- | --- | --- |
| `character_sheet` | 三视图（正/侧/背 + 表情条） | 白底、orthographic、同一比例、不裁切 |
| `front_closeup` | 定妆照 / 海报脸 | 半身、眼神对镜头、单一光源 |
| `expression_sheet` | 六表情（平静/警觉/压抑的怒/疲偃/惊/空） | 头部统一角度、格间距均匀 |
| `wardrobe` | 服装变体（日常/工作/关键场次） | 同一张脸、同体型，只换服装 |

## 一致性策略（防脸崩的唯一有效办法）

1. **先出正面全身锚点图**，之后所有视图、表情、服装都以它为参考图（image reference），不要每次从文本重生成
2. 锚点写进每一条提示词，一字不改
3. 换场景时只改"光线 + 场景"一段，其余五段原样复制
4. 每个角色固定 1 个种子/参考图 ID，记在 `consistency_notes`
5. 出现脸崩就回退到锚点图重生成，不要在崩掉的图上继续修

## 常见崩坏与修法

| 现象 | 原因 | 修法 |
| --- | --- | --- |
| 每张脸都不一样 | 锚点没写全 / 没挂参考图 | 补齐 7 项锚点，挂正面全身图 |
| 手指畸形 | 负面词缺手部 | 负面加 `extra fingers, deformed hands, fused fingers` |
| 服装每场都在变 | 服装段没锁 | 把默认服装写进锚点，变体单列 |
| 画风一半写实一半插画 | 风格头不统一 | 风格头单独存一份，所有提示词末尾追加 |
| 年龄忽大忽小 | 只写"中年" | 写具体年龄 + 皮肤与发际线特征 |
| 表情僵 | 表情表角度不一 | 统一 `same head angle, front-facing` |

## 与剧本的接口

- 人物资产从 `bible.json` 的 `characters` 自动起骨架：`python scripts/build_asset_prompts.py <项目目录> --init`
- 每写完一集，回头检查该集新出场角色是否都有资产条目（脚本会报 E）
- 场景与道具提示词按同样六段式写，但只给"反复出现"的场景做资产，一次性的场景现写
