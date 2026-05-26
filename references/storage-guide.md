# 存档规范与格式说明 (Storage Guide)

<!-- @类型: 参考指南 -->
<!-- @目的: 规范英语对话学习笔记的存储路径、文件命名、内容格式和索引维护 -->

> **用途**: 定义存档文件的存放位置、命名约定和 Markdown 结构模板
> **版本**: v1.0.0

## 1. 存档路径约定

默认存档目录结构：

```
<workspace>/
└── outputs/
    └── english_coach/
        ├── INDEX.md                          # 汇总索引（所有会话的目录）
        ├── session_20260526_1430_rounds_1_10.md    # 第 1–10 轮笔记
        ├── session_20260526_1500_rounds_11_20.md   # 第 11–20 轮笔记
        └── ...
```

- **输出目录默认**: `outputs/english_coach/`
- **如果 `outputs/` 不存在**: 在用户工作区根目录下创建
- **如果用户指定了路径**: 优先使用用户指定的路径

## 2. 文件命名约定

```
session_{YYYYMMDD}_{HHMM}_rounds_{start}_{end}.md
```

| 部分 | 格式 | 说明 |
|---|---|---|
| `session` | 固定前缀 | 标识为学习笔记 |
| `{YYYYMMDD}` | 日期 | 存档日期 |
| `{HHMM}` | 时间 | 存档时间（24小时制） |
| `rounds_{start}_{end}` | 轮次范围 | 本轮段覆盖的对话轮次 |

示例：`session_20260526_1430_rounds_11_20.md`

## 3. 单次存档 Markdown 模板

```markdown
# English Study Notes — Rounds {start}–{end}

> 📅 Saved: {timestamp}  |  Topic: {topic}
> 📊 {N} new words  |  {M} corrections  |  {K} grammar points

---

## 📝 Your Messages & Corrections

<details open>
<summary>Click to expand/collapse</summary>

### Round {N}
> **You said:** {original}
> **Better:** {corrected}
> *{explanation}*

### Round {N+1}
> **You said:** {original}
> ✅ *Looks good!*

</details>

## 🆕 New Vocabulary

<details>
<summary>Click to expand — {N} words</summary>

| Word/Phrase | Meaning (中文) | Example |
|---|---|---|
| **{word}** | {中文释义} | {例句} |

</details>

## 🔧 Grammar Focus

<details>
<summary>Click to expand — {N} points</summary>

1. {grammar point}

</details>

---

## ⚡ Quick Review Card

Copy these and try to use them in your next conversation:

- **Words to use:** *word1*, *word2*, *word3*
- **Grammar to practice:** {key grammar point}
```

## 4. 索引文件 (INDEX.md) 格式

```markdown
# 📚 English Study Notes — Index

> All your saved study sessions. Click any link to review.

| Date | Session | Topic |
|---|---|---|
| 2026-05-26 14:30 | [Rounds 1–10](session_20260526_1430_rounds_1_10.md) | Travel |
| 2026-05-26 15:00 | [Rounds 11–20](session_20260526_1500_rounds_11_20.md) | Technology |
```

- 新条目插入到表头下方（倒序排列，最新在最上面）
- 如果 INDEX.md 不存在，自动创建

## 5. 数据输入格式 (JSON)

`save_notes.py` 接受的 JSON 输入格式：

```json
{
  "topic": "Travel",
  "user_messages": [
    "I go to Beijing last month.",
    "The food was very delicious and I like it."
  ],
  "corrections": [
    {
      "index": 0,
      "corrected": "I went to Beijing last month.",
      "note": "Past tense: go → went"
    }
  ],
  "vocabulary": [
    {
      "word": "itinerary",
      "meaning": "行程表",
      "example": "We planned a detailed itinerary for our trip."
    }
  ],
  "grammar_points": [
    "Past simple vs present perfect: Use past simple for completed actions at a specific time in the past.",
    "Article usage: Don't forget 'the' before specific nouns."
  ]
}
```

## 6. 使用折叠块的注意事项

- **用户消息区** (`# Your Messages & Corrections`): 使用 `<details open>` 默认展开，因为这是用户最关心的内容
- **词汇表** (`# New Vocabulary`): 使用 `<details>` 默认折叠，因为词汇量可能较大
- **语法要点** (`# Grammar Focus`): 使用 `<details>` 默认折叠
- 这样设计是为了在 Trae 中保持对话页面的简洁，同时信息完整不丢失

## 7. 回顾激发策略

每次存档完成后，AI 应该在对话中做到：

1. **告知数量**: "这次积累了 8 个新词、3 个纠正"
2. **挑出亮点**: 选 1-2 个最值得关注的点（高频错误、地道表达）
3. **给出路径**: 告知具体的文件路径
4. **正向语气**: 用"你进步了"而非"你需要复习"
