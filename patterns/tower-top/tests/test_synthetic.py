# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect (序列级顶部 V 形反转判别)
[OUTPUT]: __main__ 跑合成正反例, 打印 "POS x/x NEG y/y" 与 "ALL GREEN", 全绿 exit 0
[POS]: tower-top 第二层合成验证; 序列级正例(造左塔长白+小实体过渡区+右塔长黑)/
       负例(单调上涨/单调下跌/随机/缺右塔/缺过渡区/无凸起), 守住 GATED 闸门
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


# ============================================================================
#  合成工具: 把"收盘价轨迹 + 每根类型"翻译成 OHLC dict 序列
#  类型: 'W'=长白塔, 'B'=长黑塔, 's'=小实体过渡, 'd'=普通(随趋势)
# ============================================================================
def _bar(o, c, pad=0.15):
    """给定开收, 造合理影线 (影线 = 实体的 pad 倍, 保证 body_r 够大)。"""
    hi = max(o, c) + abs(c - o) * pad + 0.01
    lo = min(o, c) - abs(c - o) * pad - 0.01
    return {"open": round(o, 3), "high": round(hi, 3),
            "low": round(lo, 3), "close": round(c, 3)}


def _small_bar(center, width=0.3):
    """小实体: 实体很小, 影线相对大 => body_r 低 (过渡区胶着)。"""
    o = center - width * 0.2
    c = center + width * 0.2
    hi = center + width
    lo = center - width
    return {"open": round(o, 3), "high": round(hi, 3),
            "low": round(lo, 3), "close": round(c, 3)}


# ---- 正例骨架: 上涨引导 → 左塔长白 → 小实体过渡区 → 右塔长黑 (末端) ----
def make_tower_top(lead=12, basin=4, long_body=8.0):
    bars = []
    # 1) 上涨引导段 (slope up, 普通中阳线)
    px = 100.0
    for _ in range(lead):
        o = px
        c = px + 1.2
        bars.append(_bar(o, c))
        px = c
    # 2) 左塔: 一根长白 (多方冲锋), 收在峰顶附近
    o = px
    c = px + long_body
    bars.append(_bar(o, c))
    peak_level = c
    # 3) 中段小实体过渡区 (在 peak_level 略上方胶着, 形成凸起)
    for _ in range(basin):
        bars.append(_small_bar(peak_level + 0.4))
    # 4) 右塔: 一根长黑 (空方夺权), 收回左塔下方, 末端完成
    o = peak_level + 0.2
    c = o - long_body
    bars.append(_bar(o, c))
    return bars


# ---- 负例骨架 ----
def make_monotonic_up(n=30):
    bars, px = [], 100.0
    for _ in range(n):
        o = px
        c = px + 1.0
        bars.append(_bar(o, c))
        px = c
    return bars


def make_monotonic_down(n=30):
    bars, px = [], 150.0
    for _ in range(n):
        o = px
        c = px - 1.0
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
    """有左塔长白 + 过渡区, 但右侧无长黑 (始终小实体) — 形态未完成。"""
    bars = []
    px = 100.0
    for _ in range(12):
        o = px; c = px + 1.2; bars.append(_bar(o, c)); px = c
    o = px; c = px + 8.0; bars.append(_bar(o, c)); peak = c
    for _ in range(10):
        bars.append(_small_bar(peak + 0.4))
    return bars


def make_no_basin():
    """左塔长白 + 紧接右塔长黑, 中间无小实体过渡区 (单日反包, 非塔形)。"""
    bars = []
    px = 100.0
    for _ in range(14):
        o = px; c = px + 1.2; bars.append(_bar(o, c)); px = c
    o = px; c = px + 8.0; bars.append(_bar(o, c)); peak = c
    o = peak + 0.2; c = o - 8.0; bars.append(_bar(o, c))
    return bars


def make_v_no_curvature_downtrend():
    """下跌末端的长白+小实体+长黑 — 趋势前提错(非上升), 应拒。"""
    b = make_tower_top()
    down = make_monotonic_down(20)
    return down + b[12:]   # 用下跌替换上涨引导


def make_basin_not_convex():
    """有左长白右长黑+中段小实体, 但小实体停在塔身实体下方 (无凸起峰)。"""
    bars = []
    px = 100.0
    for _ in range(12):
        o = px; c = px + 1.2; bars.append(_bar(o, c)); px = c
    o = px; c = px + 8.0; bars.append(_bar(o, c))
    # 小实体悬在左塔 open 附近(低处), 不上探 => 无凸起
    low_level = o + 0.5
    for _ in range(4):
        bars.append(_small_bar(low_level))
    o2 = low_level; c2 = o2 - 8.0; bars.append(_bar(o2, c2))
    return bars


def make_reclaimed_after_right_tower():
    """右塔长黑一度出现, 但随后收盘重新站回右塔开盘上方 -> 反转被否决。"""
    bars = make_tower_top()
    right_open = bars[-1]["open"]
    bars.append(_bar(bars[-1]["close"], right_open + 1.0))
    bars.append(_bar(right_open + 0.8, right_open + 1.4))
    return bars


def make_nearly_reclaimed_after_right_tower():
    """右塔后收盘几乎收回右塔开盘位(0.5%内) -> 空方确认不足, 反转被否决。"""
    bars = make_tower_top()
    right_open = bars[-1]["open"]
    bars.append(_bar(bars[-1]["close"], right_open * 0.998))
    return bars


def make_tiny_local_tower():
    """塔身相对本窗口中位实体够长, 但不足价格自身 2% -> 只是局部小波动。"""
    return make_tower_top(lead=12, basin=4, long_body=1.5)


# ============================================================================
#  断言驱动
# ============================================================================
def run():
    pos = [
        ("标准顶部 V 形反转 basin=4",            make_tower_top(lead=12, basin=4)),
        ("过渡区长(basin=8) 数周整固",     make_tower_top(lead=14, basin=8)),
        ("过渡区短(basin=2) 边界",         make_tower_top(lead=15, basin=2)),
        ("更长引导 lead=20",              make_tower_top(lead=20, basin=5)),
    ]
    neg = [
        ("单调上涨(无塔无右黑)",   make_monotonic_up()),
        ("单调下跌",              make_monotonic_down()),
        ("随机游走 seed=7",       make_random(seed=7)),
        ("随机游走 seed=42",      make_random(30, 42)),
        ("缺右塔(形态未完成)",     make_no_right_tower()),
        ("缺中段过渡(单日反包)",   make_no_basin()),
        ("下跌末端伪塔(趋势前提错)", make_v_no_curvature_downtrend()),
        ("中段不凸起(无峰顶)",     make_basin_not_convex()),
        ("右塔后重新站回塔顶",     make_reclaimed_after_right_tower()),
        ("右塔后几乎收回塔顶",     make_nearly_reclaimed_after_right_tower()),
        ("低波动微型塔",           make_tiny_local_tower()),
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
