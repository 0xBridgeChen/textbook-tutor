#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
textbook-tutor 输入源探针

不读教材内容，只回答一个问题：**这份材料该怎么喂给 AI、讲义里该怎么定位？**

判定四类源：
    教材 PDF（有文本层）  → 可抽文本，页码可校准，能当主线
    教材 PDF（扫描版）    → 必须视觉读图，页码漂移不可假设为常数
    老师 PPT（.pptx）     → 能定顺序、定不了深度，必须补被省略的推导
    老师 PPT（.ppt 旧版） → 当前格式解析不了，需先转 pptx 或导出 PDF

零依赖（只用标准库），Windows / macOS / Linux 均可运行。

用法:
    python probe_input.py "数字电子技术基础.pdf"
    python probe_input.py "第三章.pptx"
    python probe_input.py "C:\\Users\\me\\Desktop\\信号与系统"      # 扫整个目录
    python probe_input.py . --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
import zlib
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SUPPORTED = {
    ".pdf": "pdf",
    ".pptx": "pptx",
    ".ppt": "ppt_legacy",
    ".docx": "docx",
    ".doc": "doc_legacy",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".webp": "image",
    ".md": "md",
}

PAGE_OBJ_RE = re.compile(rb"/Type\s*/Page[^s]")
FONT_RE = re.compile(rb"/Font")
IMAGE_RE = re.compile(rb"/Subtype\s*/Image")
TEXT_OP_RE = re.compile(rb"(?:\bTj\b|\bTJ\b)")
STREAM_RE = re.compile(rb"stream\r?\n")

MAX_STREAM = 4 << 20      # 单个流最多解压 4MB
MAX_STREAMS = 600         # 最多看 600 个流
MAX_SCAN_BYTES = 160 << 20  # 超过 160MB 的文件只扫前 160MB


# ---------------------------------------------------------------- PDF

def _pdf_text_ops(data: bytes) -> tuple[int, int]:
    """返回 (文字绘制算子数, 成功解压的流数)"""
    ops = 0
    streams = 0
    for m in STREAM_RE.finditer(data):
        start = m.end()
        end = data.find(b"endstream", start)
        if end == -1:
            continue
        raw = data[start:end]
        if not raw or len(raw) > MAX_STREAM:
            continue
        streams += 1
        if streams > MAX_STREAMS:
            break
        try:
            dec = zlib.decompress(raw)
        except zlib.error:
            continue
        ops += len(TEXT_OP_RE.findall(dec))
    return ops, streams


def analyze_pdf(path: Path) -> dict:
    info: dict = {"kind": "pdf"}
    size = path.stat().st_size
    with open(path, "rb") as f:
        data = f.read(MAX_SCAN_BYTES)
    pages = len(PAGE_OBJ_RE.findall(data))
    fonts = len(FONT_RE.findall(data))
    images = len(IMAGE_RE.findall(data))
    op_count, streams = _pdf_text_ops(data)
    encrypted = b"/Encrypt" in data

    info.update(
        size=size,
        pages=pages,
        fonts=fonts,
        images=images,
        text_ops=op_count,
        streams=streams,
        encrypted=encrypted,
    )

    if encrypted:
        info["verdict"] = "加密 PDF"
        info["advice"] = [
            "先去掉密码（另存为一份副本），否则抽不到文本，视觉读图也可能失败。",
            "没有解密能力时，请学生截图关键页，改走「拍照/截图」路线。",
        ]
        info["locator"] = "图号"
        info["density"] = "unknown"
        return info

    if op_count == 0:
        info["verdict"] = "扫描版 / 图片版 PDF（无文本层）"
        info["advice"] = [
            "不能抽文本，也不要指望「搜索关键词」，一律视觉读图。",
            "一次只读 3–5 页，读完立刻写，别攒；跨页推导容易断线。",
            "页码偏移不一定是常数（装订、插页、封面），每章各校准一次，失败就用「图 X.Y.Z」定位。",
            "全书先用 3 页试读，确认自己能读懂印刷体再开工，避免整章返工。",
        ]
        info["locator"] = "图号 / 节号"
        info["density"] = "scan"
        return info

    # 有文本层：按每页算子密度粗判"文字教材"还是"图文混排"
    per_page = op_count / pages if pages else 0
    if per_page < 3:
        info["verdict"] = "混合 PDF（文本层很薄，多数内容在图片里）"
        info["advice"] = [
            "抽文本只能拿到图注和标题，正文仍要视觉读图。",
            "把它当「扫描版」处理，但可以借用文本层做关键词定位。",
        ]
        info["locator"] = "图号 / 节号"
        info["density"] = "mixed"
        return info

    info["verdict"] = "文字型 PDF（有可用文本层）"
    info["advice"] = [
        "抽文本可行：先整章抽一遍，再按小节切块，避免逐页翻。",
        "页码偏移用校准器算，别手算：scripts/calibrate.py 62:84 99:121 136:158 --range 62-144",
        "图片区（电路图、波形）仍要视觉读图核对，抽文本会丢图。",
    ]
    info["locator"] = "印刷页码"
    info["density"] = "text"
    return info


# ---------------------------------------------------------------- PPTX

def analyze_pptx(path: Path) -> dict:
    info: dict = {"kind": "pptx", "size": path.stat().st_size}
    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError):
        info.update(verdict="打不开的 .pptx（可能是改名来的旧版文件）",
                    advice=["用 PowerPoint 另存为 pptx 再试，或直接导出 PDF。"],
                    locator="", density="unknown")
        return info

    with zf:
        names = zf.namelist()
        slide_names = sorted(
            (n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
            key=lambda n: int(re.search(r"(\d+)", n).group(1)),
        )
        notes = [n for n in names if n.startswith("ppt/notesSlides/notesSlide")]
        slides = []
        for n in slide_names:
            num = int(re.search(r"(\d+)", n).group(1))
            try:
                xml = zf.read(n).decode("utf-8", "replace")
            except (KeyError, OSError):
                continue
            texts = re.findall(r"<a:t[^>]*>(.*?)</a:t>", xml, re.S)
            joined = re.sub(r"<[^>]+>", "", "".join(texts))
            chars = len(re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]", joined))
            pics = xml.count("<a:blip")
            title = joined.strip().splitlines()[0][:24] if joined.strip() else ""
            slides.append({"slide": num, "chars": chars, "pics": pics, "title": title})

    if not slides:
        info.update(verdict="PPT 里没有可读的幻灯片页",
                    advice=["换一份文件，或导出 PDF。"], locator="", density="unknown")
        return info

    counts = [s["chars"] for s in slides]
    avg = sum(counts) / len(counts)
    pic_only = [s["slide"] for s in slides if s["chars"] < 15 and s["pics"] > 0]
    blank = [s["slide"] for s in slides if s["chars"] < 5 and s["pics"] == 0]

    # 整本几乎没有文字（个别页有 1 个字符也算没有）：老师把讲义截图贴进 PPT 了
    if avg < 3:
        pics = sum(s["pics"] for s in slides)
        info.update(
            slides=len(slides),
            notes=len(notes),
            avg_chars=0,
            max_chars=0,
            min_chars=0,
            pic_only=pic_only[:12],
            blank=blank[:12],
            detail=slides,
            verdict=f"图片版 PPT（{len(slides)} 张、{pics} 张图、零文字，等价于扫描 PDF）",
            density="scan",
            locator="Slide 编号",
            advice=[
                "整本没有文字层，抽不出任何正文，只能视觉读图，一次 3–5 张。",
                "它和扫描版 PDF 一样难读，但没页码——定位写「Slide 12」，别写页码。",
                "先问学生一句：「老师有没有发原始讲义 PDF？」有就拿 PDF，PPT 只当章节索引。",
                "读图时优先看每张里的标题行和图注，那是唯一的文字线索。",
            ],
        )
        return info

    if avg < 40:
        density, verdict = "sparse", "图为主 / 要点式 PPT（字太少，讲不了，只能当索引）"
    elif avg < 120:
        density, verdict = "outline", "要点式 PPT（每页几句话，推导被省略）"
    else:
        density, verdict = "dense", "文字较密的 PPT（可作主线，但仍需补推导）"

    info.update(
        slides=len(slides),
        notes=len(notes),
        avg_chars=round(avg, 1),
        max_chars=max(counts),
        min_chars=min(counts),
        pic_only=pic_only[:12],
        blank=blank[:12],
        detail=slides,
        verdict=verdict,
        density=density,
        locator="Slide 编号",
    )
    advice = [
        "定位一律写「Slide 12」，不要写页码——PPT 与教材页码没有固定偏移。",
        "每张 slide 补 2–3 步被省略的推导；PPT 上的结论句必须展开成教材级过程。",
        "优先读备注页（如果有），老师常把完整推导放在备注里。",
    ]
    if pic_only:
        advice.append(
            "第 " + "、".join(map(str, pic_only[:6])) + " 张几乎无文字，必须视觉读图，别凭标题猜。"
        )
    if blank:
        advice.append(
            "第 " + "、".join(map(str, blank[:6])) + " 张是空白/装饰页，别当成知识点。"
        )
    advice.append("必问学生一句：「这份 PPT 对应教材第几章？」——拿到映射才能定深度。")
    info["advice"] = advice
    return info


# ---------------------------------------------------------------- 其他

def analyze_legacy_ppt(path: Path) -> dict:
    return {
        "kind": "ppt_legacy",
        "size": path.stat().st_size,
        "verdict": "旧版二进制 .ppt，本协议解析不了",
        "locator": "",
        "density": "unknown",
        "advice": [
            "让老师或用 PowerPoint「另存为 .pptx」，最省事。",
            "或者直接「导出为 PDF」，然后按扫描版 PDF 处理（视觉读图）。",
            "WPS 也能另存，效果一样；不要在旧格式上硬啃。",
        ],
    }


def analyze_docx(path: Path) -> dict:
    try:
        with zipfile.ZipFile(path) as zf:
            xml = zf.read("word/document.xml").decode("utf-8", "replace")
    except Exception:
        return {"kind": "docx", "verdict": "打不开的 .docx", "advice": ["另存一份再试。"],
                "locator": "", "density": "unknown"}
    text = re.sub(r"<[^>]+>", "", xml)
    chars = len(re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]", text))
    return {
        "kind": "docx",
        "size": path.stat().st_size,
        "chars": chars,
        "verdict": "Word 文档" if chars > 200 else "Word 文档（内容很少，可能是空壳）",
        "locator": "章节号",
        "density": "text",
        "advice": [
            "Word 一般没有印刷页码，定位用「第 X 章 / 小节号」。",
            "公式若是图片，仍需视觉读图。",
        ],
    }


def analyze_image(path: Path) -> dict:
    return {
        "kind": "image",
        "size": path.stat().st_size,
        "verdict": "图片（作业照片 / 教材截图）",
        "locator": "题号",
        "density": "scan",
        "advice": [
            "先 OCR 再逐题复述题干，学生确认后才开讲。",
            "一道题一张图，别把整页作业塞进一张，识别率会掉。",
            "手写体连笔多时，宁可问「这个符号是 α 还是 a」。",
        ],
    }


def analyze_md(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {"kind": "md", "verdict": "读不了", "advice": [], "locator": "", "density": "unknown"}
    return {
        "kind": "md",
        "size": path.stat().st_size,
        "chars": len(text),
        "verdict": "已有讲义 / 笔记（Markdown）",
        "locator": "沿用原有编号",
        "density": "text",
        "advice": [
            "先跑体检：python scripts/check_note.py \"文件名.md\"",
            "续写时沿用原有模块编号与页码方案，不要中途换定位单位。",
        ],
    }


def analyze(path: Path) -> dict:
    kind = SUPPORTED.get(path.suffix.lower())
    if kind is None:
        return {"kind": "unknown", "verdict": f"不支持的格式 {path.suffix}", "advice": [], "locator": "", "density": "unknown"}
    info = {
        "pdf": analyze_pdf,
        "pptx": analyze_pptx,
        "ppt_legacy": analyze_legacy_ppt,
        "docx": analyze_docx,
        "doc_legacy": analyze_legacy_ppt,
        "image": analyze_image,
        "md": analyze_md,
    }[kind](path)
    info["path"] = str(path)
    info["name"] = path.name
    return info


# ---------------------------------------------------------------- 输出

def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def render(info: dict) -> None:
    print(f"\n=== {info['name']}  ({human_size(info.get('size', 0))}) ===")
    if info["kind"] in ("pdf", "pptx"):
        bits = []
        if info.get("pages"):
            bits.append(f"{info['pages']} 页")
        if info.get("slides"):
            bits.append(f"{info['slides']} 张")
            if info.get("notes"):
                bits.append(f"备注 {info['notes']} 页")
        if info.get("avg_chars") is not None:
            bits.append(f"平均 {info['avg_chars']} 字/张（{info['min_chars']}–{info['max_chars']}）")
        if bits:
            print("规模：" + "、".join(bits))
    print(f"判定：{info['verdict']}")
    if info.get("locator"):
        print(f"定位：{info['locator']}")
    if info.get("advice"):
        print("怎么办：")
        for i, a in enumerate(info["advice"], 1):
            print(f"  {i}. {a}")


def combine(infos: list[dict]) -> None:
    """多份材料一起给时，说清谁定顺序、谁定深度"""
    kinds = {i["kind"] for i in infos}
    has_textbook = bool(kinds & {"pdf", "docx"}) and any(
        i.get("density") in ("text", "scan", "mixed") and i["kind"] in ("pdf", "docx") for i in infos
    )
    has_ppt = "pptx" in kinds
    if has_textbook and has_ppt:
        print("\n--- 双源建议 ---")
        print("教材定深度，PPT 定顺序：")
        print("  · 模块一雷达表：按教材页码升序，加一列「老师强调」标 PPT 里点名的页。")
        print("  · 模块二标题：写「Slide 12–15（课本 P62–P68）」，两个编号都给。")
        print("  · 冲突时以老师讲法为准（判卷的是老师），但要在讲义里注明教材原文怎么写的。")
        print("  · 开工前先建 slide ↔ 教材页 映射表，一张 slide 对多页是常态。")


def main() -> int:
    ap = argparse.ArgumentParser(description="textbook-tutor 输入源探针：判定材料该怎么喂")
    ap.add_argument("path", nargs="+", help="文件或目录（目录会递归扫描 pdf/ppt/pptx/docx/图片）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    targets: list[Path] = []
    for raw in args.path:
        p = Path(raw)
        if p.is_dir():
            for q in sorted(p.rglob("*")):
                if q.is_file() and q.suffix.lower() in SUPPORTED and ".git" not in q.parts:
                    targets.append(q)
        elif p.is_file():
            targets.append(p)
        else:
            print(f"找不到：{p}", file=sys.stderr)
            return 2

    if not targets:
        print("目录里没有可识别的教材/课件文件（支持 pdf / pptx / ppt / docx / 图片 / md）")
        return 2

    infos = [analyze(p) for p in targets]

    if args.json:
        print(json.dumps(infos, ensure_ascii=False, indent=2))
        return 0

    for info in infos:
        render(info)
    if len(infos) > 1:
        combine(infos)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
