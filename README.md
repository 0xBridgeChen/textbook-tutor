<div align="center">

# textbook-tutor

**大学工科教材「从零带读 → 考点分级 → 作业满分」的 AI 辅导协议**

[![version](https://img.shields.io/badge/version-1.3.0-blue)](#)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

</div>

<div align="center">
  <img src="assets/preview.png" alt="讲义效果预览" width="90%">
</div>

---

## 这是什么

它不是某门课的现成笔记，而是一套**给 AI 用的教学规程（Skill）**。你提供自己的教材和作业清单，AI 会严格按这套规程生成适配你这门课的讲义：

* **页码正序**：严格按教材印刷页码从小到大带读，绝不按作业题号倒逼翻书。
* **作业先行**：先对照作业反推考点密度，只讲真正考的内容，非考点直接标 ⚪ 扫读跳过。
* **零跳步作答**：每道作业题都附带「考场思维流 + 满分卷面」，公式代入与推导不跳步。

---

## 怎么使用

### 1. 安装 / 导入
* **支持 Skill 的工具**（Antigravity / Gemini CLI / Claude Code）：将本项目放到对应的 `skills/` 目录下即可自动识别。
* **普通网页 AI**（ChatGPT / 豆包 / DeepSeek 等）：直接把 [SKILL.md](SKILL.md) 的内容复制发送给 AI 作为规则。

### 2. 对话开局只需发 3 件事
1. **教材与版次**（例如：《数字电子技术基础》阎石第六版，有电子版可附 3 个页码对照）
2. **本次学习范围**（例如：第三章 P62–P90，或 §3.1–§3.3）
3. **老师布置的作业题号 / 题目截图**

> 没有电子版页码、只有 PPT 或手写拍照也都能用，AI 会自动降级为按图号/节号定位。

---

## 文件说明

| 路径 | 作用 |
| --- | --- |
| [SKILL.md](SKILL.md) | 全部规则：13 条硬规则、三档模式、五模块骨架、八道门、输入源适配（**读这一个文件即可工作**） |
| [scripts/](scripts/) | 可选增强：`probe_input.py` 判材料形态、`calibrate.py` 算页码偏移、`check_note.py` 讲义打分 |

---

> 仓库内**不含任何教材原文、PDF 或个人课程讲义**，以 [MIT](LICENSE) 协议开源。
