#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
页码偏移校准器

解决"印刷页码 ↔ PDF 页码"这一件最容易出错、又最影响体验的事。
你自己用的时候脑子里有账，换成别人用，这一步必须交给工具。

用法:
    # 三个锚点：印刷页:PDF页
    python calibrate.py 62:84 99:121 136:158

    # 校准完顺手出一张映射表
    python calibrate.py 62:84 99:121 136:158 --range 62-144

    # 已知偏移，直接查映射
    python calibrate.py --offset 22 --range 62-144

    # 看一个能用的示例
    python calibrate.py --demo

退出码: 0 = 可用；1 = 锚点互相矛盾；2 = 参数不对
"""

from __future__ import annotations

import argparse
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MIN_REASONABLE, MAX_REASONABLE = -10, 80


def parse_range(text: str) -> tuple[int, int]:
    nums = [int(n) for n in re.findall(r"\d+", text)]
    if len(nums) != 2:
        raise ValueError(f"页码范围写成 62-144 这种形式，收到：{text}")
    a, b = nums
    if a > b:
        a, b = b, a
    return a, b


def parse_pairs(tokens: list[str]) -> list[tuple[int, int]]:
    pairs = []
    for t in tokens:
        nums = re.findall(r"\d+", t)
        if len(nums) != 2:
            raise ValueError(f"锚点写成 印刷页:PDF页（如 62:84），收到：{t}")
        printed, pdf = int(nums[0]), int(nums[1])
        if printed <= 0 or pdf <= 0:
            raise ValueError(f"页码必须为正整数，收到：{t}")
        pairs.append((printed, pdf))
    return pairs


def analyse(pairs: list[tuple[int, int]]) -> int:
    offsets = [pdf - printed for printed, pdf in pairs]
    spread = max(offsets) - min(offsets)

    print("\n锚点核对")
    print("-" * 46)
    for (printed, pdf), off in zip(pairs, offsets):
        print(f"  印刷 P{printed:<5} → PDF P{pdf:<5}  偏移 {off:+d}")
    print("-" * 46)

    common = max(set(offsets), key=offsets.count)
    print(f"锚点数：{len(pairs)}    偏移取值：{sorted(set(offsets))}    众数：{common:+d}")

    if spread == 0 and len(pairs) >= 3:
        level, verdict = "高", f"{len(pairs)} 组锚点一致，全书可用 PDF = 印刷 {common:+d}"
    elif spread == 0:
        level, verdict = "中", (
            f"{len(pairs)} 组锚点一致（PDF = 印刷 {common:+d}），"
            "但只有 2 组，查不出书中途有没有漂移，建议补第三组"
        )
    elif spread <= 2:
        level, verdict = "中", (
            f"存在 {spread} 页漂移（常见于版权页/插页）。"
            f"建议每章各自校准，正文里改用「图 X.X 在 P??」按图定位"
        )
    else:
        level, verdict = "低", (
            f"偏移不一致（极差 {spread} 页），可能是锚点取错、混用了两本书，"
            "或扫描版中间夹了插页。请重取锚点，不要硬用"
        )

    print(f"判定：{verdict}")
    print(f"可信度：{level}")

    if not MIN_REASONABLE <= common <= MAX_REASONABLE:
        print(f"⚠ 偏移 {common:+d} 超出常见范围（{MIN_REASONABLE}~{MAX_REASONABLE}），"
              "很可能是把 PDF 页和印刷页填反了")

    if level == "低":
        advice = [
            "重取锚点：选首节标题、中间某张图、末节标题，各查一次实际 PDF 页",
            "仍不一致 → 放弃全书偏移，改为「以图号为准」并在文内标注",
            "确认两处锚点是不是同一本书（版次不同页码会差十几页）",
        ]
        print("\n下一步")
        for i, a in enumerate(advice, 1):
            print(f"  {i}. {a}")
        return 1

    if level == "中":
        print("\n下一步")
        print("  1. 每章开头各跑一次本工具（一章一组锚点）")
        print("  2. 讲义里页码与图号同时标，学生按图号也能翻到")
    return 0


def show_mapping(printed_range: tuple[int, int], offset: int) -> None:
    lo, hi = printed_range
    print("\n映射表（寄生在讲义顶部的「学习提示」里）")
    print("-" * 46)
    print(f"  PDF 页码 = 印刷页码 {offset:+d}")
    print(f"  本章印刷 P{lo}–P{hi}  ↔  PDF P{lo + offset}–P{hi + offset}")
    print("-" * 46)
    print("  抽样核对（按这个去翻，翻错说明偏移不可用）：")
    step = max(1, (hi - lo) // 3)
    for p in [lo, min(lo + step, hi), hi]:
        print(f"    印刷 P{p:<4} → PDF P{p + offset}")


def demo() -> int:
    print("示例：阎石《数字电子技术基础》第六版")
    print("学生随手查了三个地方，报给你：P62 在 PDF 第 84 页、P99 在第 121 页、P136 在第 158 页")
    pairs = [(62, 84), (99, 121), (136, 158)]
    code = analyse(pairs)
    show_mapping((62, 144), 84 - 62)
    return code


def main() -> int:
    ap = argparse.ArgumentParser(
        description="页码偏移校准器：印刷页 ↔ PDF 页",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例：python calibrate.py 62:84 99:121 136:158 --range 62-144",
    )
    ap.add_argument("anchors", nargs="*", help="锚点，格式 印刷页:PDF页，可给 2–6 组")
    ap.add_argument("--offset", type=int, help="已知偏移时直接给（PDF = 印刷 + offset）")
    ap.add_argument("--range", dest="page_range", help="要出映射表的印刷页码范围，如 62-144")
    ap.add_argument("--demo", action="store_true", help="跑一个示例")
    args = ap.parse_args()

    if args.demo:
        return demo()

    try:
        printed_range = parse_range(args.page_range) if args.page_range else None
    except ValueError as e:
        print(f"参数错误：{e}", file=sys.stderr)
        return 2

    if args.offset is not None:
        if not MIN_REASONABLE <= args.offset <= MAX_REASONABLE:
            print(f"⚠ 偏移 {args.offset:+d} 超出常见范围，请确认 PDF = 印刷 + 偏移 的方向",
                  file=sys.stderr)
        print(f"使用给定偏移：PDF = 印刷 {args.offset:+d}")
        if printed_range:
            show_mapping(printed_range, args.offset)
        return 0

    if not args.anchors:
        ap.print_help()
        return 2

    if len(args.anchors) == 1:
        print("至少给 2 组锚点才能判断一致性（1 组只能算出一个数，无法验证）",
              file=sys.stderr)

    try:
        pairs = parse_pairs(args.anchors)
    except ValueError as e:
        print(f"参数错误：{e}", file=sys.stderr)
        return 2

    code = analyse(pairs)
    if printed_range and code == 0:
        offsets = [pdf - printed for printed, pdf in pairs]
        show_mapping(printed_range, max(set(offsets), key=offsets.count))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
