#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
textbook-tutor 讲义体检器

按 references/quality-gates.md 的八道门检查一份讲义 Markdown。
零依赖，Windows / macOS / Linux 均可直接运行。

用法:
    python check_note.py "第三章.md"
    python check_note.py "第三章.md" --verbose
    python check_note.py --all .
    python check_note.py "第三章.md" --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WEIGHTS = {"G1": 20, "G2": 20, "G3": 15, "G4": 10, "G5": 10, "G6": 10, "G7": 10, "G8": 5}
NAMES = {
    "G1": "模块齐全",
    "G2": "页码正序",
    "G3": "零跳步",
    "G4": "分级比例",
    "G5": "符号翻译",
    "G6": "渲染合规",
    "G7": "作业闭环",
    "G8": "文件卫生",
}

MODULE_RE = re.compile(r"^##\s*模块\s*([一二三四五])", re.M)
UNIT_RE = re.compile(r"^#\s*【")
H2_RE = re.compile(r"^##\s+", re.M)
PAGE_CN_RE = re.compile(r"第\s*(\d+)\s*页")
PAGE_EN_RE = re.compile(r"(?<![A-Za-z])P\.?\s*(\d+)(?![\d.])")
SLIDE_RE = re.compile(r"(?:Slide|幻灯片)\s*(\d+)", re.I)

FORBIDDEN_STEPS = ["显然", "同理可得", "化简得", "易得", "不难看出"]
ABSTRACT_SYMBOLS = ["f^{(-1)}", "T[{", "r_0(", "f^{(-1)}(t)"]


class Result:
    def __init__(self, gate: str, status: str, detail: str):
        self.gate = gate
        self.status = status  # PASS / WARN / FAIL / NA
        self.detail = detail

    @property
    def score(self) -> float:
        w = WEIGHTS[self.gate]
        if self.status == "PASS":
            return float(w)
        if self.status == "WARN":
            return w / 2.0
        if self.status == "FAIL":
            return 0.0
        return 0.0


def is_lite(text: str) -> bool:
    head = "\n".join(text.splitlines()[:8])
    return ("速通" in head) or ("极简" in head) or ("lite" in head.lower())


SKIP_DIRS = {"references", "subjects", ".github", "scripts", "tests", "courses"}
SKIP_NAMES = {
    "readme.md",
    "quickstart.md",
    "changelog.md",
    "contributing.md",
    "skill.md",
    "license",
}


def should_skip(path: Path) -> bool:
    """仓库自身的文档、课卡等非讲义文件，--all 时跳过"""
    if path.name.lower() in SKIP_NAMES or any(p in SKIP_DIRS for p in path.parts):
        return True
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:300]
    except OSError:
        return False
    return "textbook-tutor: ignore" in head


LOC_PATTERNS = [("P", PAGE_CN_RE), ("P", PAGE_EN_RE), ("S", SLIDE_RE)]


def first_loc(s: str) -> tuple[str, int] | None:
    """取行内最先出现的定位标记，返回 ("P", 页码) 或 ("S", slide 序号)。

    允许 `Slide 12–15（课本 P62–P68）` 这种"主 + 括号补充"的写法：
    谁在前面谁是主定位，后面的不计入混用判定。
    """
    best: tuple[int, str, int] | None = None
    for scheme, rx in LOC_PATTERNS:
        m = rx.search(s)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), scheme, int(m.group(1)))
    if best is None:
        return None
    return (best[1], best[2])


def _unit(scheme: str) -> str:
    return "页码" if scheme == "P" else "Slide 编号"


def module_sections(text: str) -> dict[str, str]:
    """返回 {模块名: 该模块正文}；多篇文档按出现顺序拼接"""
    marks = [(m.start(), m.group(1)) for m in MODULE_RE.finditer(text)]
    out: dict[str, list[str]] = {}
    for pos, name in marks:
        end = len(text)
        for later in (m.start() for m in H2_RE.finditer(text) if m.start() > pos):
            end = later
            break
        out.setdefault(name, []).append(text[pos:end])
    return {k: "\n".join(v) for k, v in out.items()}


def check_g1(text: str, lite: bool) -> Result:
    if lite:
        return Result("G1", "NA", "速通档不要求五模块")
    counts = {n: len(re.findall(rf"^##\s*模块\s*{n}", text, re.M)) for n in "一二三四五"}
    missing = [n for n in "一二三四五" if counts[n] == 0]
    if missing:
        return Result("G1", "FAIL", f"缺 模块{''.join(missing)}")
    units = len(UNIT_RE.findall(text))
    if len(set(counts.values())) != 1:
        return Result("G1", "WARN", f"各模块数量不一致 {counts}（篇数 {units}）")
    return Result("G1", "PASS", f"5 模块 × {counts['一']} 篇")


def check_g2(text: str, lite: bool) -> Result:
    if lite:
        return Result("G2", "NA", "速通档不排页码")
    secs = module_sections(text)
    body = secs.get("二", "")
    locs: list[tuple[str, int, str]] = []
    for line in body.splitlines():
        if line.startswith("###"):
            loc = first_loc(line)
            if loc is not None:
                locs.append((loc[0], loc[1], line.strip("# ").strip()[:40]))

    # 同一单位内部必须单调递增；跨单位不比较
    for (sa, a, _), (sb, b, lb) in zip(locs, locs[1:]):
        if sa == sb and b < a:
            return Result("G2", "FAIL", f"模块二{_unit(sa)}回退：{sa}{a} → {sb}{b}（{lb}）")

    # 雷达表
    table_locs: list[tuple[str, int, int]] = []
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("|"):
            loc = first_loc(line)
            if loc is not None:
                table_locs.append((loc[0], loc[1], i))
    for (sa, a, _), (sb, b, ln) in zip(table_locs, table_locs[1:]):
        if sa == sb and b < a:
            return Result("G2", "FAIL", f"雷达表{_unit(sa)}回退：{sa}{a} → {sb}{b}（第 {ln} 行）")

    schemes = {s for s, _, _ in locs} | {s for s, _, _ in table_locs}
    if not schemes:
        return Result("G2", "WARN", "模块二未发现页码或 Slide 编号，无法验证正序（PPT 版请写 Slide N）")
    if len(schemes) > 1:
        return Result(
            "G2",
            "WARN",
            f"页码与 Slide 编号混用（模块二 {len(locs)} 处、表格 {len(table_locs)} 行），学生要同时翻两个文件",
        )
    n = len(locs)
    return Result(
        "G2", "PASS", f"{_unit(next(iter(schemes)))}单调递增（模块二 {n} 段，表格 {len(table_locs)} 行）"
    )


def check_g3(text: str) -> Result:
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("#", "```")):
            continue
        for kw in FORBIDDEN_STEPS:
            if kw in line:
                hits.append((i, kw))
                break
    if not hits:
        return Result("G3", "PASS", "未发现跳步词")
    sample = "、".join(f"第{i}行「{k}」" for i, k in hits[:3])
    more = f" 等 {len(hits)} 处" if len(hits) > 3 else ""
    return Result("G3", "WARN", f"{sample}{more}，需人工确认是否真跳步")


def check_g4(text: str) -> Result:
    r = text.count("🔴")
    y = text.count("🟡")
    w = text.count("⚪")
    total = r + y + w
    if total < 5:
        return Result("G4", "WARN", f"分级标记仅 {total} 个，无法判断减负效果")
    pr, py, pw = r / total * 100, y / total * 100, w / total * 100
    detail = f"🔴 {pr:.0f}%  🟡 {py:.0f}%  ⚪ {pw:.0f}%"
    if pr > 30:
        return Result("G4", "FAIL", detail + "（🔴 超 30%，全员标红）")
    if pw < 15:
        return Result("G4", "FAIL", detail + "（⚪ 不足 15%，没给学生减负）")
    return Result("G4", "PASS", detail)


def check_g5(text: str) -> Result:
    bad = []
    for sym in ABSTRACT_SYMBOLS:
        idx = text.find(sym)
        if idx == -1:
            continue
        window = text[idx: idx + 120]
        if not re.search(r"[\u4e00-\u9fa5]{2,}", window):
            bad.append(sym)
    if bad:
        return Result("G5", "FAIL", "首次出现后 120 字内无中文解释：" + "、".join(bad))
    return Result("G5", "PASS", "未发现裸用怪记号")


def check_g6(text: str) -> Result:
    lines = text.splitlines()
    problems = []
    in_code = False
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                if stripped == "```":
                    problems.append(f"第{i}行：代码块未标注语言（字符画请用 ```text）")
            else:
                in_code = False
            continue
        if re.search(r"\*\*\s*\$[^$]+\$\s*\*\*", line):
            problems.append(f"第{i}行：**$…$** 会渲染成裸星号")
    if text.count("$$") % 2 != 0:
        problems.append("$$ 数量为奇数，公式块未闭合")
    if problems:
        head = "；".join(problems[:3])
        more = f" 等 {len(problems)} 处" if len(problems) > 3 else ""
        return Result("G6", "FAIL", head + more)
    return Result("G6", "PASS", "无裸星号 / 代码块均标语言 / $$ 成对")


def task_blocks(text: str) -> list[str]:
    """按 ### 📝 切出每道题（含其后的 > 引用与说明），到下一个 ### / ## / # 为止"""
    starts = [m.start() for m in re.finditer(r"^###\s*📝", text, re.M)]
    blocks = []
    for pos in starts:
        rest = text[pos + 3:]
        m = re.search(r"^#{1,3}\s", rest, re.M)
        blocks.append(rest[: m.start()] if m else rest)
    return blocks


def check_g7(text: str, lite: bool) -> Result:
    if lite:
        tags = text.count("🛠️")
        demo = text.count("🎯")
        if tags == 0 or demo == 0:
            return Result("G7", "FAIL", f"速通档需 🛠️套路 与 🎯满分示范（现 {tags}/{demo}）")
        return Result("G7", "PASS", f"套路 {tags} 个、满分示范 {demo} 个")
    blocks = task_blocks(text)
    if not blocks:
        return Result("G7", "FAIL", "未找到 ### 📝 作业题")
    no_flow, no_sheet = 0, 0
    for b in blocks:
        if not ("💡" in b or "思维流" in b or "思路" in b):
            no_flow += 1
        if not any(k in b for k in ("✍️", "**解**", "解：", "卷面")):
            no_sheet += 1
    n = len(blocks)
    if no_sheet:
        return Result("G7", "FAIL", f"{n} 道题中 {no_sheet} 道缺满分卷面")
    if no_flow:
        return Result("G7", "WARN", f"{n} 道题中 {no_flow} 道缺考场思维流")
    return Result("G7", "PASS", f"{n} 道题均含思维流与卷面")


def check_g8(path: Path) -> Result:
    root = path.parent
    junk = []
    for ext in ("*.png", "*.jpg", "*.jpeg"):
        for p in root.rglob(ext):
            rel = p.relative_to(root).as_posix()
            if rel.startswith(("scratch/", "assets/", ".git/")):
                continue
            junk.append(rel)
    if junk:
        head = "、".join(junk[:3])
        more = f" 等 {len(junk)} 张" if len(junk) > 3 else ""
        return Result("G8", "WARN", f"目录内有散落图片：{head}{more}（临时图请放 scratch/）")
    return Result("G8", "PASS", "目录内无散落图片")


def run(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    lite = is_lite(text)
    results = [
        check_g1(text, lite),
        check_g2(text, lite),
        check_g3(text),
        check_g4(text),
        check_g5(text),
        check_g6(text),
        check_g7(text, lite),
        check_g8(path),
    ]
    applicable = [r for r in results if r.status != "NA"]
    got = sum(r.score for r in applicable)
    full = sum(WEIGHTS[r.gate] for r in applicable)
    score = round(got / full * 100) if full else 0
    veto = [r.gate for r in results if r.gate in ("G1", "G2", "G3") and r.status == "FAIL"]
    passed = score >= 90 and not veto
    return {
        "file": str(path),
        "mode": "lite" if lite else "full",
        "results": [{"gate": r.gate, "name": NAMES[r.gate], "status": r.status, "detail": r.detail} for r in results],
        "score": score,
        "veto": veto,
        "passed": passed,
    }


def render(report: dict, verbose: bool) -> None:
    print(f"\n=== {Path(report['file']).name} ({report['mode']} 档) ===")
    for r in report["results"]:
        print(f"[{r['gate']}] {r['name']:<6} {r['status']:<4} {r['detail']}")
    verdict = "通过 ✅" if report["passed"] else "未通过 ❌"
    tail = ""
    if report["veto"]:
        tail = f"（一票否决：{', '.join(report['veto'])}）"
    print(f"得分 {report['score']} / 100 —— {verdict}{tail}")
    if not report["passed"] and not verbose:
        print("提示：加 --verbose 查看逐项修法，或读 references/quality-gates.md 第四节。")


def main() -> int:
    ap = argparse.ArgumentParser(description="textbook-tutor 讲义体检查器")
    ap.add_argument("path", nargs="?", help="要检查的 md 文件")
    ap.add_argument("--all", metavar="DIR", help="递归检查目录下所有 .md")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    targets: list[Path] = []
    if args.all:
        targets = [
            p
            for p in sorted(Path(args.all).rglob("*.md"))
            if ".git" not in p.parts and not should_skip(p)
        ]
    elif args.path:
        p = Path(args.path)
        if not p.is_file():
            print(f"找不到文件：{p}", file=sys.stderr)
            return 2
        targets = [p]
    else:
        ap.print_help()
        return 2

    if not targets:
        print("没有找到可检查的讲义（README / references / subjects 会自动跳过）")
        return 0

    reports = [run(p) for p in targets]
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for rep in reports:
            render(rep, args.verbose)
    return 0 if all(r["passed"] for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
