# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言, __main__ 打印 "POS x/x NEG y/y" + 是否全绿
[POS]: abandoned-baby-bottom 第二层验证的合成层 (真实抽样在 verify-report.md)
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 阈值参照: LONG_BODY_R=0.60, DOJI_BODY_R=0.10
# 核心几何: a 长阴(low=La) -> b 十字孤岛(high < La 且 high < Lc) -> c 白实体(open > b.high)

# ── 正例: 教科书典型弃婴底 (下降趋势中) ──────────────────────────────
POS = [
    # a 长阴(50->40, La=39.5); b 十字孤岛(h=38<39.5, body≈0); c 白且 open=39>38
    ("典型: 长阴+下跳孤岛十字+上跳白",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 38.0, 37.0, 37.5), bar(39.0, 46.0, 39.0, 45.5)]),
    # 不同量级: a 长阴(100->81, La=80); b 孤岛十字(h=78<80, 79<c.low=78.5? 需 b.h<c.low)
    ("大量级: 孤岛十字全幅低于左右",
     [bar(100, 101, 80, 81), bar(76, 77, 75, 76.05), bar(78, 95, 77.5, 94)]),
    # b 严格十字(open=close), 上影下影对称但全幅仍在 a.low/c.low 之下
    ("严格十字孤岛",
     [bar(30, 30.4, 24, 24.0), bar(22.0, 22.4, 21.6, 22.0), bar(24.5, 29, 22.6, 28.8)]),
    # b 微小实体(body_r<=0.10, 非严格十字), 仍属十字范畴; 全幅孤立
    ("微小实体孤岛(变体)",
     [bar(60, 60.5, 50, 50.2), bar(47.0, 48.0, 46.5, 47.05), bar(50.5, 58, 48.5, 57.5)]),
]

# ── 负例: 相似但违反单一要件 ─────────────────────────────────────────
NEG = [
    # 趋势向上 → 方向语义否决
    ("上升趋势否决",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 38.0, 37.0, 37.5), bar(39.0, 46.0, 39.0, 45.5)],
     "up"),
    # trend=None → 否决
    ("trend=None 否决",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 38.0, 37.0, 37.5), bar(39.0, 46.0, 39.0, 45.5)],
     None),
    # a 不是长阴 (小实体)
    ("a 非长阴",
     [bar(42, 44, 39, 40.5), bar(37.5, 38.0, 37.0, 37.5), bar(39.0, 46.0, 39.0, 45.5)],
     "down"),
    # b 实体过大 (不是十字, body_r>0.10)
    ("b 实体过大(非十字)",
     [bar(50, 50.5, 39.5, 40.0), bar(38.0, 38.2, 37.0, 37.1), bar(39.0, 46.0, 39.0, 45.5)],
     "down"),
    # b 上影碰到 a (b.h >= a.low) → 不是孤岛 (这是启明星但非弃婴)
    ("b 上影接触 a(非孤岛)",
     [bar(50, 50.5, 39.5, 40.0), bar(38.5, 40.0, 38.0, 38.5), bar(41.0, 47.0, 40.5, 46.5)],
     "down"),
    # b 上影碰到 c (b.h >= c.low) → 不是孤岛
    ("b 上影接触 c(非孤岛)",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 39.0, 37.0, 37.5), bar(38.5, 46.0, 38.0, 45.5)],
     "down"),
    # c 不是白实体 (阴线)
    ("c 为阴线",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 38.0, 37.0, 37.5), bar(39.5, 40.0, 35.0, 35.5)],
     "down"),
    # c 没有向上跳空 (c.open <= b.high)
    ("c 未上跳",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 38.0, 37.0, 37.5), bar(37.8, 46.0, 37.5, 45.5)],
     "down"),
    # 随机三连阳横盘, 无任何弃婴结构
    ("随机三连阳横盘",
     [bar(20, 21, 19.5, 20.8), bar(20.8, 21.5, 20.3, 21.2), bar(21.2, 22, 20.9, 21.6)],
     "flat"),
]

# ── 边界例: 刚好不满足阈值 (应判 False) ──────────────────────────────
BOUND = [
    # a 实体比恰 0.59 < 0.60 → 长阴不成立
    ("a 实体比 0.59 < 0.60",
     [bar(50, 51, 39.5, 43.218), bar(37.5, 38.0, 37.0, 37.5), bar(39.0, 46.0, 39.0, 45.5)],
     "down"),
    # b 实体比恰 0.11 > 0.10 (DOJI_BODY_R) → 十字不成立
    # b: o=37.0 c=37.11 h=38.0 l=37.0 -> rng=1.0 body=0.11 body_r=0.11
    ("b 实体比 0.11 > 0.10",
     [bar(50, 50.5, 39.5, 40.0), bar(37.0, 38.0, 37.0, 37.11), bar(39.0, 46.0, 39.0, 45.5)],
     "down"),
    # b.h 恰 = a.low (39.5, 非严格小于) → 孤岛不成立 (上影刚好触碰)
    ("b.h = a.low 边界",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 39.5, 37.0, 37.5), bar(40.5, 47.0, 40.0, 46.5)],
     "down"),
    # c.open 恰 = b.high (38.0, 非严格大于) → 上跳不成立
    ("c.open = b.high 边界",
     [bar(50, 50.5, 39.5, 40.0), bar(37.5, 38.0, 37.0, 37.5), bar(38.0, 46.0, 37.8, 45.5)],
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
