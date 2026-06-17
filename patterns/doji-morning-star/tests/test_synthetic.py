# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言, __main__ 打印 "POS x/x NEG y/y" + 是否全绿
[POS]: doji-morning-star 第二层验证的合成层 (真实抽样在 verify-report.md)
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例: 教科书典型十字启明星 (下降趋势中) ──────────────────────────
#   关键: 第二根 b 必须是十字线 (body_r < DOJI_BODY_R=0.10), 开≈收。
POS = [
    # a 长阴(50→40), b 十字(开=收=38.5, 全靠影线撑全幅), c 长阳深入 a.mid(45)以上
    ("典型: 长阴+下跳十字星+长阳深入",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(39.0, 46.5, 38.8, 46.0)]),
    # 长腿十字 (上下长影线, 实体几乎为零), c 大幅深入
    ("长腿十字星, c 大幅深入",
     [bar(100, 101, 80, 81), bar(77.5, 82, 73, 77.6), bar(78.0, 95, 77.8, 94)]),
    # 十字带极小实体(略阴, body_r 仍 <0.10), 跳空明显
    ("近完美十字(极小阴), 跳空明显",
     [bar(30, 30.4, 24, 24.2), bar(23.0, 23.8, 22.6, 22.95), bar(23.5, 28, 23.3, 27.8)]),
    # 实体重叠容差(图5.15): b 十字实体高点仅略低于 a.c, c 深入
    ("十字实体贴近 a 收盘但仍在其下",
     [bar(60, 60.5, 50, 50.2), bar(50.0, 51, 48.5, 50.05), bar(49.5, 57, 49.2, 56.5)]),
]

# ── 负例: 随机 / 相似但违反单一要件 ──────────────────────────────────
NEG = [
    # 趋势向上 → 方向语义否决 (即便形状像)
    ("上升趋势否决",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(39.0, 46.5, 38.8, 46.0)],
     "up"),
    # 第二根是"小实体"但非十字 (body_r≈0.2, 过启明星但不过十字启明星) ★ 本形态决定性区分
    ("b 小实体非十字(0.34>body_r>0.10)",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 37.9), bar(39.0, 46.5, 38.8, 46.0)],
     "down"),
    # a 不是长阴 (小实体)
    ("a 非长阴",
     [bar(42, 44, 39, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(39.0, 46.5, 38.8, 46.0)],
     "down"),
    # b 没有向下跳空 (十字实体高于 a.c)
    ("b 十字未下跳",
     [bar(50, 50.5, 39.5, 40.0), bar(41.0, 42, 40.0, 41.0), bar(42, 47, 41.5, 46.5)],
     "down"),
    # c 是阴线 (多头未夺权)
    ("c 为阴线",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(39, 39.5, 35, 35.5)],
     "down"),
    # c 阳但未深入 a 实体中点 (c.c <= a.mid=45)
    ("c 阳但深入不足",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(38.8, 44, 38.5, 43.5)],
     "down"),
    # 随机噪声: 三连阳横盘, 无任何启明星结构
    ("随机三连阳横盘",
     [bar(20, 21, 19.5, 20.8), bar(20.8, 21.5, 20.3, 21.2), bar(21.2, 22, 20.9, 21.6)],
     "flat"),
    # trend=None (调用方未传方向) → 必须否决
    ("trend=None 否决",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(39.0, 46.5, 38.8, 46.0)],
     None),
]

# ── 边界例: 刚好不满足阈值 (应判 False) ──────────────────────────────
# DOJI_BODY_R=0.10, LONG_BODY_R=0.60
BOUND = [
    # a 实体比恰好 < LONG_BODY_R (0.59 < 0.60) → 长阴不成立
    ("a 实体比 0.59 < 0.60",
     [bar(50, 51, 39.5, 43.218), bar(38.5, 39.5, 37.0, 38.5), bar(39.0, 46.5, 38.8, 46.0)],
     "down"),
    # b 实体比恰好 = DOJI_BODY_R (0.10, 非严格小于) → 十字不成立
    #   全幅=1.0 (38.0~39.0), 实体=0.10 (开38.5 收38.6) → body_r=0.10
    ("b 实体比 = 0.10 边界",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.0, 38.0, 38.6), bar(39.0, 46.5, 38.8, 46.0)],
     "down"),
    # c.c 恰好 = a.mid (45.0, 非严格大于) → 深入不足
    ("c.c = a.mid 边界",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 39.5, 37.0, 38.5), bar(38.8, 46, 38.5, 45.0)],
     "down"),
    # b 十字实体高点恰 = a.c (40.0, 非严格小于) → 未下跳
    ("b 实体高点 = a.c 边界",
     [bar(50, 50.5, 39.5, 40.0), bar(39.5, 40.5, 39.0, 40.0), bar(40.1, 47, 39.5, 46.5)],
     "down"),
]


def run():
    pos_ok = neg_ok = 0
    fails = []
    for name, bars in POS:
        if detect(bars, trend="down"):
            pos_ok += 1
        else:
            fails.append(f"POS 漏报: {name}")
    for name, bars, tr in NEG:
        if not detect(bars, trend=tr):
            neg_ok += 1
        else:
            fails.append(f"NEG 误报: {name}")
    for name, bars, tr in BOUND:
        if not detect(bars, trend=tr):
            neg_ok += 1
        else:
            fails.append(f"BOUND 误报: {name}")

    neg_total = len(NEG) + len(BOUND)
    print(f"POS {pos_ok}/{len(POS)} NEG {neg_ok}/{neg_total}")
    all_green = (pos_ok == len(POS)) and (neg_ok == neg_total)
    print("ALL GREEN" if all_green else "FAILED")
    for f in fails:
        print("  " + f)
    return all_green


if __name__ == "__main__":
    ok = run()
    assert ok, "synthetic test failed"
    sys.exit(0 if ok else 1)
