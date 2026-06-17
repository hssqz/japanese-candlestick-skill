# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect (序列级底部 V 形反转判别)
[OUTPUT]: __main__ 跑合成正反例, 打印 "POS x/x NEG y/y" 与 "ALL GREEN", 全绿 exit 0
[POS]: tower-bottom 第二层合成验证; 序列级正例(造左塔长黑+小实体洼地+右塔长白)/
       负例(单调下跌/单调上涨/随机/缺右塔/缺洼地/无凹陷), 守住 GATED 闸门
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


# ============================================================================
#  合成工具: 把"收盘价轨迹 + 每根类型"翻译成 OHLC dict 序列
#  类型: 'B'=长黑塔, 'W'=长白塔, 's'=小实体过渡, 'd'=普通(随趋势)
# ============================================================================
def _bar(o, c, pad=0.15):
    """给定开收, 造合理影线 (影线 = 实体的 pad 倍, 保证 body_r 够大)。"""
    hi = max(o, c) + abs(c - o) * pad + 0.01
    lo = min(o, c) - abs(c - o) * pad - 0.01
    return {"open": round(o, 3), "high": round(hi, 3),
            "low": round(lo, 3), "close": round(c, 3)}


def _small_bar(center, width=0.3):
    """小实体: 实体很小, 影线相对大 => body_r 低 (洼地胶着)。"""
    o = center + width * 0.2
    c = center - width * 0.2
    hi = center + width
    lo = center - width
    return {"open": round(o, 3), "high": round(hi, 3),
            "low": round(lo, 3), "close": round(c, 3)}


# ---- 正例骨架: 下跌引导 → 左塔长黑 → 小实体洼地 → 右塔长白 (末端) ----
def make_tower_bottom(lead=12, basin=4, long_body=8.0):
    bars = []
    # 1) 下跌引导段 (slope down, 普通中阴线)
    px = 100.0
    for _ in range(lead):
        o = px
        c = px - 1.2
        bars.append(_bar(o, c))
        px = c
    # 2) 左塔: 一根长黑 (空方倾泻), 收在洼地附近
    o = px
    c = px - long_body
    bars.append(_bar(o, c))
    basin_level = c
    # 3) 中段小实体洼地 (在 basin_level 略下方胶着, 形成凹陷)
    for _ in range(basin):
        bars.append(_small_bar(basin_level - 0.4))
    # 4) 右塔: 一根长白 (多方夺权), 收回左塔上方, 末端完成
    o = basin_level - 0.2
    c = o + long_body
    bars.append(_bar(o, c))
    return bars


# ---- 负例骨架 ----
def make_monotonic_down(n=30):
    bars, px = [], 100.0
    for _ in range(n):
        o = px
        c = px - 1.0
        bars.append(_bar(o, c))
        px = c
    return bars


def make_monotonic_up(n=30):
    bars, px = [], 50.0
    for _ in range(n):
        o = px
        c = px + 1.0
        bars.append(_bar(o, c))
        px = c
    return bars


def make_random(n=30, seed=7):
    import random
    rng = random.Random(seed)
    bars, px = [], 80.0
    for _ in range(n):
        o = px
        c = px + rng.uniform(-1.5, 1.5)
        hi = max(o, c) + rng.uniform(0.1, 1.0)
        lo = min(o, c) - rng.uniform(0.1, 1.0)
        bars.append({"open": round(o, 3), "high": round(hi, 3),
                     "low": round(lo, 3), "close": round(c, 3)})
        px = c
    return bars


def make_no_right_tower():
    """有左塔长黑 + 洼地, 但右侧无长白 (始终小实体) — 形态未完成。"""
    bars = []
    px = 100.0
    for _ in range(12):
        o = px; c = px - 1.2; bars.append(_bar(o, c)); px = c
    o = px; c = px - 8.0; bars.append(_bar(o, c)); basin = c
    for _ in range(10):
        bars.append(_small_bar(basin - 0.4))
    return bars


def make_no_basin():
    """左塔长黑 + 紧接右塔长白, 中间无小实体洼地 (单日反包, 非塔形)。"""
    bars = []
    px = 100.0
    for _ in range(20):
        o = px; c = px - 1.2; bars.append(_bar(o, c)); px = c
    o = px; c = px - 8.0; bars.append(_bar(o, c)); basin = c
    o = basin - 0.2; c = o + 8.0; bars.append(_bar(o, c))
    return bars


def make_v_no_curvature_uptrend():
    """上涨末端的长黑+小实体+长白 — 趋势前提错(非下降), 应拒。"""
    b = make_tower_bottom()
    up = make_monotonic_up(20)
    return up + b[12:]   # 用上涨替换下跌引导


def make_basin_not_concave():
    """有左长黑右长白+中段小实体, 但小实体停在塔身实体上方 (无凹陷洼地)。"""
    bars = []
    px = 100.0
    for _ in range(12):
        o = px; c = px - 1.2; bars.append(_bar(o, c)); px = c
    o = px; c = px - 8.0; bars.append(_bar(o, c))
    # 小实体悬在左塔 open 附近(高处), 不下探 => 无凹陷
    high_level = o - 0.5
    for _ in range(4):
        bars.append(_small_bar(high_level))
    o2 = high_level; c2 = o2 + 8.0; bars.append(_bar(o2, c2))
    return bars


# ============================================================================
#  断言驱动
# ============================================================================
def run():
    pos = [
        ("标准底部 V 形反转 basin=4",            make_tower_bottom(lead=12, basin=4)),
        ("洼地长(basin=8) 数周整固",       make_tower_bottom(lead=14, basin=8)),
        ("洼地短(basin=2) 边界",           make_tower_bottom(lead=15, basin=2)),
        ("更长引导 lead=20",              make_tower_bottom(lead=20, basin=5)),
    ]
    neg = [
        ("单调下跌(无塔无右白)",   make_monotonic_down()),
        ("单调上涨",              make_monotonic_up()),
        ("随机游走 seed=7",       make_random(seed=7)),
        ("随机游走 seed=42",      make_random(30, 42)),
        ("缺右塔(形态未完成)",     make_no_right_tower()),
        ("缺中段洼地(单日反包)",   make_no_basin()),
        ("上涨末端伪塔(趋势前提错)", make_v_no_curvature_uptrend()),
        ("中段不凹陷(无洼地)",     make_basin_not_concave()),
    ]

    pos_hit = 0
    for name, bars in pos:
        ok = detect(bars)
        print(f"  [POS] {'HIT ' if ok else 'MISS'} {name} (n={len(bars)})")
        if ok:
            pos_hit += 1
        assert ok, f"正例漏报: {name}"

    neg_fp = 0
    for name, bars in neg:
        ok = detect(bars)
        print(f"  [NEG] {'FALSE+' if ok else 'ok   '} {name} (n={len(bars)})")
        if ok:
            neg_fp += 1
        assert not ok, f"负例误报: {name}"

    print(f"POS {pos_hit}/{len(pos)} NEG {len(neg) - neg_fp}/{len(neg)}")
    print("ALL GREEN")


if __name__ == "__main__":
    run()
