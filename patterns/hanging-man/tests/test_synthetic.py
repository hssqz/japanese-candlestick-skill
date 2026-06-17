# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言, __main__ 打印 "POS x/x NEG y/y" + 是否全绿
[POS]: hanging-man 第二层验证的合成层 (真实抽样在 verify-report.md)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 阈值速查: SMALL_BODY_R=0.34, SHADOW_MULT=2.0, TINY_SHADOW_R=0.10, LONG_SHADOW_R=0.30
# 几何: 上吊 = 伞形线(小实体居顶 + 长下影 >=2*实体 + 几乎无上影) + 趋势='up'

# ── 正例: 教科书典型上吊线 (上涨行情之后, trend='up') ──────────────────
POS = [
    # 阳伞: 实体 99->100(全幅 95~100.2), 下影 99-95=4 >> 2*body(2), 上影 0.2 极短
    ("典型阳伞: 长下影+小实体居顶+几无上影",
     [bar(99.0, 100.2, 95.0, 100.0)]),
    # 阴伞(颜色不限): 实体 100->99, 长下影 99-94=5, 上影 100.2-100=0.2
    ("典型阴伞: 黑实体亦有效",
     [bar(100.0, 100.2, 94.0, 99.0)]),
    # 实体极小近十字, 下影超长 (质量增强: 影越长实越小越有意义)
    ("近十字小实体 + 超长下影",
     [bar(50.05, 50.1, 45.0, 50.0)]),
    # 下影刚好达到实体 2 倍以上, 上影线完全为 0
    ("无上影 + 下影恰超 2 倍",
     [bar(30.6, 30.6, 29.0, 30.2)]),
]

# ── 负例: 随机 / 相似但不满足 ─────────────────────────────────────────
NEG = [
    # 形状是伞形, 但趋势向下 → 这是锤子线, 非上吊 (方向语义否决)
    ("下降趋势 → 应判为锤子非上吊",
     [bar(99.0, 100.2, 95.0, 100.0)], "down"),
    # trend=None (调用方未传方向) → 必须否决
    ("trend=None 否决",
     [bar(99.0, 100.2, 95.0, 100.0)], None),
    # flat 横盘 → 无上涨前提
    ("横盘趋势否决",
     [bar(99.0, 100.2, 95.0, 100.0)], "flat"),
    # 长上影线 (流星/倒锤形状) — 上影超标
    ("长上影线 (非伞形)",
     [bar(99.0, 104.0, 98.5, 99.5)], "up"),
    # 大实体 (body_r >= SMALL_BODY_R), 非小实体
    ("大实体非星形",
     [bar(95.0, 100.5, 94.5, 100.0)], "up"),
    # 下影线不足实体 2 倍 (lower < 2*body)
    ("下影不足 2 倍",
     [bar(99.0, 100.2, 98.0, 100.0)], "up"),
    # 实体居底 + 长上影 (倒挂, 实体在下端) → body_on_top 否决
    ("实体居底 (倒挂)",
     [bar(95.5, 100.0, 95.0, 96.0)], "up"),
    # 一字板退化: rng=0, 不应命中
    ("一字板退化",
     [bar(20.0, 20.0, 20.0, 20.0)], "up"),
    # 随机长实体阳线, 无影线特征
    ("随机大阳线",
     [bar(10.0, 12.0, 9.9, 11.8)], "up"),
    # 两端影线均长 (长腿十字形), 上影超 TINY_SHADOW_R
    ("长腿双影非伞形",
     [bar(50.0, 53.0, 45.0, 50.3)], "up"),
]

# ── 边界例: 刚好不满足阈值 (应判 False) ──────────────────────────────
BOUND = [
    # 上影比恰好 > TINY_SHADOW_R(0.10): 全幅10, 上影1.05 -> upper_r=0.105 > 0.10
    ("上影比 0.105 > 0.10 边界",
     [bar(98.95, 100.0, 90.0, 98.9)], "up"),
    # 下影恰好不足 2 倍: body=1.0, lower=1.99 < 2.0 (lower_r 仍 >=0.30 但倍数差临门一脚)
    ("下影 1.99 < 2*body=2.0 边界",
     [bar(100.0, 100.0, 97.01, 99.0)], "up"),
    # body_r 恰 = SMALL_BODY_R(0.34, 非严格小于) → 小实体不成立
    #   全幅 10, body=3.4 -> body_r=0.34; 上影0, 下影=10-3.4=6.6
    ("body_r = 0.34 边界 (非严格<)",
     [bar(96.6, 100.0, 90.0, 100.0)], "up"),
    # 下影恰 = 2*body (SHADOW_MULT 取 >=, 故等号应判 True): 反向边界, 这里造 1.99x 应 False
    #   body=0.5(99.5->100), 上影0, 下影=0.99 < 2*0.5=1.0 -> long_lower 否决
    ("下影 0.99 < 2*body=1.0 边界",
     [bar(99.5, 100.0, 99.01, 100.0)], "up"),
]


def run():
    pos_ok = neg_ok = 0
    fails = []
    for name, bars in POS:
        if detect(bars, trend="up"):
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
    print("ALL GREEN" if all_green else "HAS FAILURES")
    for f in fails:
        print("  " + f)
    return all_green


if __name__ == "__main__":
    ok = run()
    assert ok, "synthetic test failed"
    sys.exit(0 if ok else 1)
