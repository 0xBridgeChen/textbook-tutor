<div align="center">

# textbook-tutor

**大学工科教材「从零带读 → 考点分级 → 作业满分」的 AI 辅导协议**

把一本教材 + 一份作业清单，变成可以直接读、直接背、直接抄上卷面的讲义。

[![version](https://img.shields.io/badge/version-1.1.0-blue)](CHANGELOG.md)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![format](https://img.shields.io/badge/format-Markdown%20%2B%20LaTeX-lightgrey)](#)
[![deps](https://img.shields.io/badge/dependencies-none-brightgreen)](#)

</div>

---

## 这是什么

大多数"AI 帮我学这门课"的产出，都停在两个地方：要么是**考前浓缩速成**（跳过课本、直接刷题型），要么是**顺着目录讲一遍**（讲的人很流畅，做题的人还是不会）。

textbook-tutor 是一条写在文件里的**教学协议**：它约束 AI 必须按教材印刷页码顺页带读、必须先把作业做一遍再决定讲什么、必须把课本黑话翻译成工程模型、必须把每道题写成阅卷老师愿意给满分的卷面。

它不是一门课的笔记，而是**生成笔记的那套规矩**。同一套规矩已经在三门课上跑通：

| 课程 | 教材 | 产出 |
| --- | --- | --- |
| 数字电子技术基础 | 阎石·第六版 | 第三章 / 第四章 / 第五章，含 ASCII 电路透视图 |
| 信号与线性系统分析 | 吴大正·第五版 | 第一章 / 第二章，课本 + PPT 双线对齐 |
| 复变函数 | 王锦森·第二版 | 一～四章 + 速通版 + 模板卡 |

---

## 三个核心机制

**1. 页码正序，而不是考点正序**

作业题号会骗人：题 3.11 考 TTL（P108）、3.12 考 CMOS（P92）。按题号讲，学生就得在书里来回翻。协议强制按**印刷页码升序**推进，作业题在对应小节末尾"物归原主"。

**2. 作业先行，反推详略**

开章前先把每道作业题做一遍，记下"这题卡在哪一页的哪条理论"，得到一张考点密度图。出现 3 次的页码必须写到能背，一次都没出现的直接标 ⚪ 扫读跳过。**没做过作业的人，讲不出考点。**

**3. 三色分级 + 零跳步**

🔴 默写级 / 🟡 理解会推 / ⚪ 扫读跳过，且 🔴 不得超过 30%（全篇标红 = 没有重点）。计算题禁止"显然""同理可得"，定积分必须走"拆项 → 原函数 → 上限减下限 → 合并"四步。

---

## 目录结构

```text
textbook-tutor/
├── SKILL.md                  # 协议入口：完成定义、三档模式、R1–R12 硬规则、降级策略、门禁
├── QUICKSTART.md             # 陌生人三步跑通：给书 → 给作业 → 试跑一小块，含故障话术
├── references/
│   ├── workflow.md           # P0 建课卡 → P6 复盘，每步的输入/输出/通过条件
│   ├── output-spec.md        # full / lite / drill 三套骨架、ASCII 图符号表、LaTeX 规范
│   ├── quality-gates.md      # 八道门 + 100 分评分细则 + 常见扣分速查
│   └── anti-patterns.md      # 13 个真实翻车案例：现象 → 根因 → 规则 → 自检问句
├── subjects/
│   ├── digital-circuits.md   # 数电：二极管钳位、CMOS/OD/TTL 模型、功耗与上拉电阻
│   ├── signals-and-systems.md# 信号：冲激平衡、卷积限、双零分离、零跳步五红线
│   ├── complex-analysis.md   # 复变：参数化 5 步、闭路 3 步、调和函数 2 模板
│   └── _template.md          # 新课程适配模板（只写通用协议之外的东西）
├── examples/
│   ├── sample-full-note.md   # 五模块完整样例（数电 §3.1–3.2）
│   ├── sample-lite-note.md   # 速通样例（复变 积分章）
│   └── course-config.example.md  # 课卡：一门课只填 8 行
└── scripts/
    ├── check_note.py         # 零依赖讲义体检器（八道门，可打分）
    └── calibrate.py          # 页码偏移校准器（印刷页 ↔ PDF 页，拒绝自相矛盾的锚点）
```

> `courses/` 是本地目录，用来放你自己的课程讲义，已在 `.gitignore` 中排除——**工具进版本库，教材内容不进**。结构示例：`courses/数电/第三章.md`。

---

## 安装

`SKILL.md` 是纯 Markdown，任何能读文件或吃长提示词的宿主都能用。

**Claude Code / Claude Skills**

```bash
mkdir -p ~/.claude/skills/textbook-tutor
cp -r SKILL.md references subjects scripts ~/.claude/skills/textbook-tutor/
```

**Gemini CLI**

```bash
cp -r textbook-tutor ~/.gemini/config/skills/
```

**Codex / Cursor / 任意 AGENTS.md 体系**

把 `SKILL.md` 的内容并入项目根的 `AGENTS.md`，并把 `subjects/<course>.md` 放在旁边，文内用相对路径引用。

**只有聊天框（ChatGPT / 豆包 / 元宝）**

把 `SKILL.md` 全文粘贴为自定义指令或首条消息，再贴课卡。超过长度限制时只贴 §1–§5 与 §7，细则按需再贴。

---

## 快速开始

第一次用，直接看 **[QUICKSTART.md](QUICKSTART.md)**：三步、每步都有可直接复制的话术和失败救场。下面只是压缩版：

1. **登记教材**：报教材版次 + 三个页码锚点（`62:84`），先算准 PDF 偏移。
2. **交作业**：题号清单最好；只有照片就先让它复述题干求确认；什么都没有就明说"重点分级是推测的"。
3. **只跑一小块**：3–5 页 + 一道题，交稿前体检：

```bash
python scripts/calibrate.py 62:84 99:121 136:158 --range 62-144   # 页码偏移
python scripts/check_note.py "第三章.md"                            # 讲义质量
```

```text
[G1] 模块齐全   PASS 5 模块 × 4 篇
[G2] 页码正序   PASS 页码范围单调递增（模块二 21 段，表格 25 行）
[G3] 零跳步    PASS 未发现跳步词
[G4] 分级比例   FAIL 🔴 60%  🟡 16%  ⚪ 24%（🔴 超 30%，全员标红）
[G6] 渲染合规   FAIL 第61行：**$…$** 会渲染成裸星号 等 13 处
[G7] 作业闭环   WARN 11 道题中 6 道缺考场思维流
得分 72 / 100 —— 未通过 ❌
```

上面这段输出，是在一份**真实课程笔记**（数电第三章，4 篇 11 题）上跑出来的。上一版没有这些东西：满屏 🔴、13 处公式加粗错渲染、一半的题只给答案不给思路。体检器就是为了让这些问题在交付前暴露。

---

## 三档模式

| 档位 | 什么时候用 | 长什么样 |
| --- | --- | --- |
| **full 带读** | 第一次学、零基础 | 五模块：雷达表 → 顺页精讲 → 套路总结 → 作业实战 → 自检卡 |
| **lite 速通** | 考前两小时、复习 | 考点 → 套路 → 满分示范 → 口诀 → 失效条件 |
| **drill 单题** | 只贴了一道题 | 题目 → 30 秒思路 → 零跳步作答 |

lite 不是 full 的删减版：省的是推导展开，**不省符号定义与判据**，并且每个口诀下面必须有一行"什么时候失效"。

---

## 给别人用：他自带教材，工具对症下药

这套东西不是"我的笔记"，是一个**生成器**：谁都可以带自己的书和自己的作业进来，拿到属于自己的讲义。

| 使用者带来的 | 工具要处理的 | 产出 |
| --- | --- | --- |
| 教材 PDF（任意版次） | 三处锚点反算页码偏移；对不上就改按图号定位 | 页码与印刷书严格对齐的阅读路径 |
| 老师布置的作业（题号或照片） | 先做一遍，反推每节该讲到什么深度 | 只讲考的那些页，其余标 ⚪ 跳过 |
| 他的考试形态（闭卷/开卷、大题占比） | 决定 full / lite / drill 哪个档 | 能背的稿，或能翻的卡 |

**陌生人最容易翻车的三处，都已经写进流程**：

1. **页码算错** → `scripts/calibrate.py`：给 2–6 组锚点，锚点自相矛盾时直接拒绝，不给"看起来对"的偏移。
2. **作业看不懂** → 先 OCR 再逐题复述求确认，识别置信度低时不开工。
3. **质量随缘** → `scripts/check_note.py` 打分，低于 90 按失败的门回炉，而不是"再改改措辞"。

缺什么都能跑，但必须当面明示退化了什么——见 `SKILL.md` §9「输入残缺与陌生用户」。

---

## 适用范围

**适合**：工科本科课程（数电、模电、信号与系统、复变、高数、大物、电路），以课本 + 课后作业为主线，目标是作业与期末拿分。

**不适合**：考研数学的题型归纳、纯概念科普、需要实验操作的课程（它不会替你接线）、以及**任何需要提交的作业本身**——这个工具产出的讲义是给你自己学的。

---

## 版权与学术诚信

- 仓库内**不含任何教材正文或 PDF**。所有示例都是原创改写，页码定位需要你自己持有对应教材。
- `SKILL.md` 与 `references/` 以 MIT 发布；`examples/` 下的示例以 CC BY 4.0 发布，可自由改写为自己的课程笔记。
- 请勿把生成的讲义当作作业/论文直接提交。它是一条学习路径，不是代写服务。

---

## Roadmap

- [x] v1.0：三档模式、12 条硬规则、八道门体检器、三门课适配层
- [x] v1.1：陌生人可用（`QUICKSTART.md` 三步跑通、`calibrate.py` 页码校准、`SKILL.md` §9 降级策略）
- [ ] v1.2：`check_note.py --fix`（自动修 `**$…$**`、补代码块语言）
- [ ] v1.3：新增 `subjects/analog-circuits.md`、`subjects/advanced-math.md`
- [ ] v1.4：课件（PPT）对齐检查：PDF 页码与 Slide 编号双向映射
- [ ] v2.0：把"考点密度图"做成可视化（每页被几道题引用）

---

## 发布到 GitHub

```bash
cd textbook-tutor
git init
git add .
git commit -m "feat: textbook-tutor v1.1.0 — 从零带读与作业满分的 AI 辅导协议"
git branch -M main
git remote add origin https://github.com/<你的用户名>/textbook-tutor.git
git push -u origin main
```

仓库描述建议：`A textbook-first AI tutoring protocol: page-ordered reading, exam-tiered highlights, and zero-skip full-mark solutions for engineering courses.`

Topics：`ai-tutor` `study-notes` `prompt-engineering` `claude-skills` `engineering-education` `markdown` `latex` `chinese`

打 tag 发首个 Release：`git tag v1.1.0 && git push origin v1.1.0`。

---

## Contributing

欢迎两种贡献：**新学科适配**（照 `subjects/_template.md` 写，附一份真实产出的体检截图）和**新反模式**（照 `references/anti-patterns.md` 的"现象 → 根因 → 规则 → 自检"四段写）。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

<div align="center">

**English** · A textbook-first AI tutoring protocol for engineering students: page-ordered reading (never reordered by homework numbers), three-tier exam highlighting (memorize / derive / skip), and zero-skip full-mark solutions. Ships as a plain-Markdown skill plus a dependency-free linter (`scripts/check_note.py`) that scores any generated note against eight quality gates. No textbook content included.

MIT License · 详见 [LICENSE](LICENSE)

</div>
