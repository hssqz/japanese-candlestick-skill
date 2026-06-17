# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自造 OHLC 正反例, 无外部数据
[OUTPUT]: 合成验证 — 正例100%命中 + 负例0误报 + 边界例; __main__ 打印 POS/NEG 统计
[POS]: engulfing-bullish 第二层合成测试; 与 verify-report.md 互证
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect

def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}

# ============================================================================
#  正例 (POSITIVE) — 教科书典型: 下降趋势 + a阴 b阳 + b实体吞没a实体
# ============================================================================
POS = [
    # 经典: a小黑实体(10->9), b长白实体开更低收更高(8->12), 全包
    ("classic",        [bar(10, 10.2, 8.8, 9), bar(8, 12.2, 7.8, 12)]),
    # a纺锤小黑(20->19.5), b开市最低收市最高的坚挺长白(19->21)
    ("small_a_big_b",  [bar(20, 20.3, 19.3, 19.5), bar(19, 21.0, 19.0, 21)]),
    # 边界最小吞没: b每端仅比a多0.01, 实体刚好严格大于a (最小真吞没)
    ("edge_min",       [bar(10, 10.5, 8.5, 9), bar(8.99, 11.0, 8.0, 10.01)]),
    # 十字线例外(原书第3条): a为十字(开≈收), b巨大白实体吞没
    ("doji_exception", [bar(15, 15.4, 14.6, 15.02), bar(14, 16.5, 13.8, 16)]),
    # b 上下影线很长但实体仍完全包住 a (吞没只论实体)
    ("long_shadows_b", [bar(30, 30.4, 29.0, 29.2), bar(29, 33.0, 26.0, 30.5)]),
]

# ============================================================================
#  负例 (NEGATIVE) — 相似但不满足任一铁律, 必须 0 误报
# ============================================================================
NEG = [
    # 无趋势(flat): 几何吞没成立但前提缺失
    ("no_trend",        [bar(10, 10.2, 8.8, 9), bar(8, 12.2, 7.8, 12)], "flat"),
    # 趋势反向(up): 下降趋势前提缺失
    ("wrong_trend_up",  [bar(10, 10.2, 8.8, 9), bar(8, 12.2, 7.8, 12)], "up"),
    # 颜色错: a阳 b阳 (第一根非阴非十字)
    ("a_is_bull",       [bar(9, 10.2, 8.8, 10), bar(8, 12.2, 7.8, 12)], "down"),
    # 颜色错: a阴 b阴 (第二根非阳)
    ("b_is_bear",       [bar(10, 10.2, 8.8, 9), bar(12, 12.2, 7.8, 8)], "down"),
    # 不吞没: b实体在a实体内部 (b.o>a.c 或 b.c<a.o)
    ("not_engulf_in",   [bar(12, 12.2, 9.8, 10), bar(10.5, 11.8, 10.2, 11.5)], "down"),
    # 部分吞没(刺透线非吞没): b收只到a实体中点上方, 但开未低于a收
    ("piercing_only",   [bar(12, 12.2, 9.8, 10), bar(9.9, 11.5, 9.7, 11.2)], "down"),
    # 随机噪声: 无规律
    ("random_noise",    [bar(50, 51, 49, 50.5), bar(50.3, 50.8, 49.5, 49.8)], "down"),
]

# ============================================================================
#  边界例 (BOUNDARY) — 刚好不满足, 测阈值/不等号严谨性
# ============================================================================
BOUNDARY_NEG = [
    # b.o 比 a.c 高 0.01 → 左端未包住 → 非吞没
    ("b_open_too_high", [bar(10, 10.5, 8.5, 9), bar(9.01, 11.0, 8.0, 10)], "down"),
    # b.c 比 a.o 低 0.01 → 右端未包住 → 非吞没
    ("b_close_too_low", [bar(10, 10.5, 8.5, 9), bar(9, 11.0, 8.0, 9.99)], "down"),
    # 十字例外下 b实体 不大于 a (body相等), 不算吞没
    ("doji_b_not_big",  [bar(15, 15.4, 14.6, 15.02), bar(15.02, 15.5, 14.9, 15.0)], "down"),
    # 完全等大平齐(b.o=a.c, b.c=a.o, body相等): 等大非吞没, 须拒
    ("exact_equal_tie", [bar(10, 10.5, 8.5, 9), bar(9, 11.0, 8.0, 10)], "down"),
]

def run():
    pos_ok = sum(1 for name, bars in POS if detect(bars, trend="down"))
    neg_ok = sum(1 for name, bars, tr in NEG if not detect(bars, trend=tr))
    bnd_ok = sum(1 for name, bars, tr in BOUNDARY_NEG if not detect(bars, trend=tr))

    print("== POSITIVE ==")
    for name, bars in POS:
        r = detect(bars, trend="down")
        print(f"  [{'OK ' if r else 'MISS'}] {name}: {r}")
    print("== NEGATIVE ==")
    for name, bars, tr in NEG:
        r = detect(bars, trend=tr)
        print(f"  [{'OK ' if not r else 'FP '}] {name} (trend={tr}): {r}")
    print("== BOUNDARY (expect all False) ==")
    for name, bars, tr in BOUNDARY_NEG:
        r = detect(bars, trend=tr)
        print(f"  [{'OK ' if not r else 'FP '}] {name}: {r}")

    n_pos, n_neg = len(POS), len(NEG) + len(BOUNDARY_NEG)
    hit_neg = neg_ok + bnd_ok
    print(f"\nPOS {pos_ok}/{n_pos} NEG {hit_neg}/{n_neg}")
    all_green = (pos_ok == n_pos) and (hit_neg == n_neg)
    print("ALL GREEN" if all_green else "FAILED")
    return all_green

if __name__ == "__main__":
    ok = run()
    # 同时用 assert 硬保证 (CI 友好)
    assert all(detect(bars, trend="down") for _, bars in POS), "POS miss"
    assert all(not detect(bars, trend=tr) for _, bars, tr in NEG), "NEG fp"
    assert all(not detect(bars, trend=tr) for _, bars, tr in BOUNDARY_NEG), "BND fp"
    sys.exit(0 if ok else 1)
