<!-- textbook-tutor: ignore （本文件是课卡，不是讲义，体检器请跳过） -->

# 课卡样例（Course Config）

每门课开新对话第一件事：把这张卡填好，粘在对话开头或存到课程目录。
AI 只缺这三样，其余信息它应该自己去 `subjects/` 查。

---

## 课卡模板

```yaml
course: 数字电子技术基础
textbook: 阎石 主编《数字电子技术基础》第六版（高等教育出版社）
page_offset: 22            # PDF = 印刷 + 22，P1 已抽 P62/P99/P136 三处复核
scope: 第三章 门电路，印刷 P62–P144
homework: [3.2, 3.3, 3.5, 3.7(b)(d), 3.9, 3.11, 3.12]
exam: 闭卷；大题 60 分（功耗/上拉电阻/波形），概念选择 40 分
mode: full                 # full | lite | drill
pace: 每轮 3–5 页，讲完接一道题
output: 章节名.md（同目录），需要 PDF 时用 _md2pdf/md2pdf.mjs
```

---

## 填写要点

| 字段 | 别写什么 | 要写什么 |
| --- | --- | --- |
| `textbook` | "数电教材" | 书名 + 作者 + 版次 + 出版社，不同版次页码差十几页 |
| `page_offset` | 猜一个 | P1 抽三处算出来的值，或写"以图号定位" |
| `scope` | "第三章" | 印刷页码区间；章节号单独写在 `chapter` |
| `homework` | 全部课后题 | **老师实际布置的**题号，含小题括号 |
| `exam` | "考试" | 闭卷/开卷、题型与分值、是否可用计算器 |
| `mode` | 不填 | 明确 full/lite/drill，避免 AI 自作主张写短或写长 |

---

## 第二门课：信号与系统

```yaml
course: 信号与线性系统分析
textbook: 吴大正 等《信号与线性系统分析》第五版（高等教育出版社）
page_offset: 13
scope: 第二章 连续系统的时域分析，印刷 P41–P77
homework: [题 2.5, 题 2.13 同型题]
exam: 闭卷；双零分离与卷积为大题主战场
mode: full
extra: 同步老师 PPT（第二章 Slide 1–82），PPT 与课本冲突以课本为准并挂勘误
```

## 第三门课：复变函数

```yaml
course: 复变函数
textbook: 王锦森《复变函数》第二版
page_offset: 待复核
scope: 第三章 复变函数的积分
homework: 老师布置的 8 道积分题
exam: 闭卷；全是套路题，时间紧
mode: lite
extra: 需要一份可打印的模板卡（参数化 5 步 / 闭路 3 步 / 调和函数 2 模板）
```
