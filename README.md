<div align="center">

# textbook-tutor

**大学工科教材「从零带读 → 考点分级 → 作业满分」的 AI 辅导协议**

把一本教材 + 一份作业清单，变成可以直接读、直接背、直接抄上卷面的讲义。

[![version](https://img.shields.io/badge/version-1.1.0-blue)](CHANGELOG.md)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![format](https://img.shields.io/badge/format-Markdown%20%2B%20LaTeX-lightgrey)](#)
[![deps](https://img.shields.io/badge/dependencies-none-brightgreen)](#)

</div>

<div align="center">
  <img src="assets/preview.png" alt="讲义效果预览" width="90%">
</div>

---

## 这是什么

它不是某门课的笔记，而是**生成讲义的一套通用规矩**——自带你的教材和作业清单，AI 会按统一协议对症下药，产出适配你这门课的讲义。

* **页码正序**：严格按教材印刷页码升序推进，作业题在对应小节末尾"物归原主"，绝不倒逼翻书。
* **作业先行**：先做一遍作业反推考点密度，再决定每页讲多深。
* **三色分级 + 零跳步**：🔴 默写级（≤30%）/ 🟡 理解会推 / ⚪ 扫读跳过；计算题禁止"显然""同理可得"。
* **三档输出**：`full`（五模块从零带读）/ `lite`（考前速通）/ `drill`（单题精讲），支持无 PDF、仅拍照等残缺输入降级（详见 [SKILL.md](SKILL.md) §9）。

---

## 快速上手

详细三步教程与话术模板见 **[QUICKSTART.md](QUICKSTART.md)**。

* **Gemini CLI**：`cp -r textbook-tutor ~/.gemini/config/skills/`
* **Claude Code**：`mkdir -p ~/.claude/skills/textbook-tutor && cp -r SKILL.md references subjects scripts ~/.claude/skills/textbook-tutor/`
* **网页聊天框（ChatGPT / 豆包 / 元宝等）**：将 [SKILL.md](SKILL.md) 粘贴为系统指令或首条消息，再发教材信息与作业即可。

内置零依赖质检脚本（可选）：

```bash
python scripts/calibrate.py 62:84 99:121 136:158 --range 62-144   # 校准印刷页与 PDF 页码偏移
python scripts/check_note.py "第三章.md"                            # 八道门讲义体检打分
```

---

## 仓库导航

| 路径 | 说明 |
| --- | --- |
| [SKILL.md](SKILL.md) | 协议主入口（核心规则 R1–R12、三档模式、降级策略） |
| [QUICKSTART.md](QUICKSTART.md) | 首次使用三步指南与常见故障救场话术 |
| [subjects/](subjects/) | 学科适配层（已内置数电、信号与系统、复变函数 + `_template.md`） |
| [references/](references/) | 工作流、输出格式规范、质量门禁与 13 个真实翻车案例 |
| [examples/](examples/) | `full` / `lite` 完整样例与课程配置模板 |
| [scripts/](scripts/) | `calibrate.py`（页码校准）与 `check_note.py`（质量体检） |

---

## 版权与贡献

* 仓库内**不含任何教材正文或 PDF**，`courses/` 目录仅用于本地存放个人讲义（已 `.gitignore`）。
* 协议与脚本以 **MIT** 发布，示例文档以 **CC BY 4.0** 发布，详见 [LICENSE](LICENSE)。
* 欢迎提交新学科适配或反模式案例，详见 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [CHANGELOG.md](CHANGELOG.md)。
