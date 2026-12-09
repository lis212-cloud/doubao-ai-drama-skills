# 设定圣经（bible.json）规范

一切生成都以这份文件为事实源。改设定先改这里，再回写 `bible.md`。字段空着就是缺陷，不是"占位"。

## 结构

```json
{
  "meta": {"title": "", "format": "feature|series|short|stage|audio", "genre": [], "tone": "",
           "target_length": "", "platform": "", "audience": "", "rating": ""},
  "logline": "",
  "theme": {"premise": "", "counter": "", "synthesis": ""},
  "world": {
    "era": "", "place": "", "power_structure": "",
    "rules": [{"rule": "", "consequence": ""}],
    "taboos": [],
    "verifiable_facts": [{"fact": "", "source": ""}]
  },
  "characters": [{
    "id": "C1", "name": "", "age": "", "identity": "",
    "want": "", "fear": "", "wound": "", "secret": "",
    "arc": {"from": "", "to": ""},
    "voice": {"sentence": "", "verbal_tics": [], "forbidden": [], "knowledge_limit": ""},
    "status": "alive", "death_scene": null,
    "relations": [{"to": "C2", "type": "", "tension": ""}]
  }],
  "timeline": [{"id": "T1", "when": "", "event": "", "scene": null}],
  "locations": [{"id": "L1", "name": "", "desc": "", "time_variants": []}],
  "props": [{"id": "P1", "name": "", "function": "", "states": [], "owner": ""}],
  "foreshadow": [{"id": "F1", "what": "", "setup_scene": null, "payoff_scene": null, "status": "planned|planted|paid"}],
  "info_asymmetry": [{"scene": null, "audience_knows": "", "character_knows": ""}],
  "motifs": [{"id": "M1", "image": "", "meaning": "", "appearances": []}]
}
```

## 字段要求

### logline

一句话，四要素齐全：**谁 + 想要什么 + 谁/什么在拦 + 失败会失去什么**。写不出"代价"就是还没有故事。

- 差：`一个保安发现大楼里有怪事。`
- 好：`夜班保安陈默想查清每晚三点放行的空白卡，物业要他闭嘴，查下去他会失去这份工和唯一肯作证的人。`

### theme 三句式

故事是正题与反题的辩论，合题落在结局的选择上。

| 字段 | 内容 | 例 |
| --- | --- | --- |
| premise | 主角起初相信的 | 装作没看见就能活下去 |
| counter | 对立面迫使她承认的 | 沉默也是一种签字 |
| synthesis | 结局用行动给出的答案 | 他签下自己的名字，认下不属于他的错 |

### characters

每个主要角色必填七项，缺一项人物就会飘：

1. `want`：要什么，必须是**具体、可拍摄**的东西（一张卡、一个名额、一句道歉），不是"自由""幸福"
2. `fear`：怕什么，决定他回避什么
3. `wound`：过去的伤口，解释他为什么这么怕
4. `secret`：他自己知道但不说的事，制造信息差
5. `arc`：从哪种人变成哪种人，两端都必须是**行为描述**，不是形容词
6. `voice`：语言指纹，见下
7. `relations`：每对关系额外写 `tension`（这层关系里随时会爆的是什么）

**语言指纹**必须能直接约束写作：

```json
"voice": {
  "sentence": "短句，一句话不超过 12 字，几乎不用形容词",
  "verbal_tics": ["登记一下", "按规矩来"],
  "forbidden": ["打情长句", "网络流行语", "主动道歉"],
  "knowledge_limit": "不懂网络技术，不提专业术语"
}
```

配角可以只填 want / identity / voice.sentence，但必须登记，否则脚本会报"未注册人物"。

`status` + `death_scene` 用于防止死者复活：`status` 改为 `dead` 时，`death_scene` 必填场号。

### world

- `rules`：一条规则 + 违反后果，两者都要能判定。`凌晨三点门禁会放行空白卡 → 放行后监控会缺 17 秒`
- `taboos`：这个世界里"不能提/不能做"的事，用来制造压迫
- `verifiable_facts`：**防幻觉的核心**。年代、职业流程、地域习俗、机构名称，每条必须有来源（查证链接、常识、或标注"待核"）。生成时若碰到未登记的具体事实，要么查证，要么模糊化（写成"那年冬天"而不是"1998 年 1 月"）

### foreshadow

伏笔不是"埋个谜"，是**一个物件/一句话/一个动作，在B场以完全不同的含义再出现一次**。

- `what`：写清具体形态，`登记本第三页出现自己的笔迹`
- `setup_scene` / `payoff_scene`：场号，必须落在总场数内
- `status`：`planned`（只有计划）→ `planted`（已写进正文）→ `paid`（已回收）
- 至少 3 条；超过 8 条就变成噪声，合并或删

### info_asymmetry

每场可选，但全剧至少 1/3 的场次要填：观众知道什么 / 角色知道什么。缺了它，戏只能靠角色互相喊。

### props

功能道具要有 `states`（空白→写满→被撕），状态变化本身就是戏。全剧核心道具不超过 3 件。

## 填写红线

- 形容词不算设定：`善良但倔强` 无法指导写作，`会把最后一个包子留给别人，但绝不先说软话` 可以
- 人物想要的东西必须是**外景能拍到**的
- 反派必须有一条自己站得住脚的理由，写不出就还不是反派，只是障碍
- 世界规则不许出现"看情况""因人而异"
- 所有场号引用必须真实存在，写完立刻跑 `continuity_check.py`
