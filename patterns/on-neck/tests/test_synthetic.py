#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule.detect(), ../../candle.trend_before(), ../../thresholds.ON_NECK_TOL,
         ROOT/scripts/fetch_qfq.load_qfq()
[OUTPUT]: 合成正反边界测试 + Tushare 真实抽样; exit 0 全绿 / exit 1 失败
[POS]: on-neck 第二层验证入口; 合成覆盖五类场景, 真实抽样覆盖三只 A 股
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""

import os
import sys

# ── sys.path 两层: on-neck/ 提供 rule, patterns/ 提供 candle/thresholds, scripts/ 提供 fetch_qfq ──
_HERE      = os.path.dirname(os.path.abspath(__file__))
_ON_NECK   = os.path.dirname(_HERE)                      # patterns/on-neck/
_PATTERNS  = os.path.dirname(_ON_NECK)                   # patterns/
_SCRIPTS   = os.path.normpath(os.path.join(_PATTERNS, "..", "scripts"))

sys.path.insert(0, _ON_NECK)
sys.path.insert(0, _PATTERNS)
sys.path.insert(0, _SCRIPTS)

from rule import detect
from thresholds import ON_NECK_TOL, LONG_BODY_R, SMALL_BODY_R


# ============================================================================
#  辅助构造器
#  命名约定: 所有参数/变量带 "a_" 或 "b_" 前缀, 彻底消除 al/a.l 歧义
# ============================================================================

def _bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


def _make_long_bear(a_open=100.0, a_low_delta=1.0):
    """
    构造教科书长阴 a:
      a_open=100, a_close=a_low+delta_上影(随机取0), a_h=a_open+1
      目标: body_r > LONG_BODY_R=0.60, bear=True
    最简设计: o=100, c=a_low, h=o+1, l=a_low-1 (下影=1)
      → rng = (o+1)-(a_low-1) = o-a_low+2
      → body = o-a_low  (阴线 c<o)
      → body_r = (o-a_low)/(o-a_low+2)
    令 a_low=85: body=15, rng=17, body_r=0.882 ✓
    返回 (bar_dict, actual_a_low)
    """
    a_low = a_open - 15.0   # 确保 body_r 充足
    a = _bar(a_open, a_open + 1.0, a_low - 1.0, a_low)
    return a, a_low - 1.0   # 注意: a.low = a_low - 1 (有下影)


def _make_small_bull_on_neck(a_actual_low, offset_frac=0.0):
    """
    构造教科书贴颈 b:
      b.open < a_actual_low (低开于 a.l)
      b.close = a_actual_low * (1 + offset_frac) (offset_frac 控制收市在颈线上下的偏移)
      body_r = (c-o)/(h-l) <= SMALL_BODY_R=0.34
    设计: b.o = a_actual_low - 2, b.c = a_actual_low*(1+offset_frac)
      body = b.c - b.o = a_actual_low*(1+offset_frac) - (a_actual_low - 2)
           = a_actual_low*offset_frac + 2
    令 rng = body / 0.30 (body_r≈0.30 << 0.34), h = b.c + (rng-body)*0.5 + 0.1, l = b.o - (rng-body)*0.5
    """
    b_o = a_actual_low - 2.0
    b_c = a_actual_low * (1.0 + offset_frac)
    body = b_c - b_o
    # 需 rng >= body / 0.34; 取 body/0.30 保留裕量
    rng  = body / 0.30
    slack = rng - body
    b_h  = b_c + slack * 0.5 + 0.1   # 上影≈slack/2
    b_l  = b_o - slack * 0.5          # 下影≈slack/2
    return _bar(b_o, b_h, b_l, b_c)


# ============================================================================
#  正例 (POS): 下降趋势 + 长阴 + 小白低开 + 收市贴颈, 必须命中
# ============================================================================

def make_pos_cases():
    cases = []

    # POS-1: 教科书原型 — b.c 恰等于 a.l (零偏移, 最干净贴颈)
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=0.0)
    cases.append(("POS-1 b.c 恰等于 a.l", [a, b], "down", True))

    # POS-2: b.c 在 a.l 上方 ON_NECK_TOL*50% (带内上偏)
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=ON_NECK_TOL * 0.50)
    cases.append(("POS-2 b.c 在 a.l 上方 TOL*50%", [a, b], "down", True))

    # POS-3: b.c 在 a.l 下方 ON_NECK_TOL*50% (带内下偏)
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=-ON_NECK_TOL * 0.50)
    cases.append(("POS-3 b.c 在 a.l 下方 TOL*50%", [a, b], "down", True))

    return cases


# ============================================================================
#  负例 (NEG): 各维度失败, 必须不命中
# ============================================================================

def make_neg_cases():
    cases = []

    # NEG-1: b 收进入 a 实体 (in-neck) — offset 超出 ON_NECK_TOL
    #   in-neck 定义: b.c > a.l + band (进入 a 黑色实体), 此处 offset = TOL*3 超带
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=ON_NECK_TOL * 3.0)
    cases.append(("NEG-1 b.c 进入 a 实体 (in-neck offset=TOL*3)", [a, b], "down", False))

    # NEG-1b: b.c 仍在 a.l 容差带内, 但已经越过 a.c 进入黑实体 → 应归 in-neck, 非 on-neck
    a = _bar(100.0, 101.0, 84.9, 85.0)
    b = _bar(84.0, 88.0, 83.5, 85.1)
    cases.append(("NEG-1b b.c 带内但进入黑实体", [a, b], "down", False))

    # NEG-2: b 收过 a 实体中点 (piercing line)
    a, a_low = _make_long_bear()
    a_open = a["open"]
    a_close = a["close"]
    a_mid = (a_open + a_close) / 2.0
    b_c_pierce = a_mid + 1.0
    b = _bar(a_low - 2.0, b_c_pierce + 1.0, a_low - 3.0, b_c_pierce)
    cases.append(("NEG-2 b.c 过中点 (piercing)", [a, b], "down", False))

    # NEG-3: b 为阴线 (黑色, 非白色)
    a, a_low = _make_long_bear()
    b = _bar(a_low + 0.5, a_low + 1.0, a_low - 2.0, a_low - 0.1)  # c < o → 阴线
    cases.append(("NEG-3 b 为阴线(非白)", [a, b], "down", False))

    # NEG-4: 趋势非下降 (trend='up')
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=0.0)
    cases.append(("NEG-4 趋势 up → False", [a, b], "up", False))

    # NEG-5: 趋势非下降 (trend=None)
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=0.0)
    cases.append(("NEG-5 趋势 None → False", [a, b], None, False))

    # NEG-6: a 非长阴 (body_r 不足 LONG_BODY_R)
    # o=100, c=97, h=102, l=95 → body=3, rng=7, body_r=0.43 < 0.60
    a_short = _bar(100.0, 102.0, 95.0, 97.0)
    a_low_short = 95.0
    b = _make_small_bull_on_neck(a_low_short, offset_frac=0.0)
    cases.append(("NEG-6 a 非长阴(body_r不足)", [a_short, b], "down", False))

    # NEG-7: b 非低开 (b.o > a.l, 未跳空低开)
    a, a_low = _make_long_bear()
    b_c = a_low  # 收在颈线
    b_o = a_low + 0.5   # 开市价高于 a.l → 不满足低开条件
    b = _bar(b_o, b_c + 0.5, b_o - 0.5, b_c)
    cases.append(("NEG-7 b 未低开 (b.o > a.l)", [a, b], "down", False))

    return cases


# ============================================================================
#  边界例 (EDGE): 精确临界点测试
# ============================================================================

def make_edge_cases():
    cases = []

    # EDGE-1: b.c 紧贴上临界内侧 (ON_NECK_TOL*99%) — 刚好在带内, 应命中
    #   注: 不取 offset_frac=ON_NECK_TOL 精确边界, 因浮点乘法可能超出 <=  判断
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=ON_NECK_TOL * 0.99)
    cases.append(("EDGE-1 b.c 紧贴上临界内侧 TOL*99%", [a, b], "down", True))

    # EDGE-2: b.c 超出上临界明显一点 (ON_NECK_TOL*1.5) → 带外, 应不命中
    a, a_low = _make_long_bear()
    b_c_over = a_low * (1 + ON_NECK_TOL * 1.5)
    b_o = a_low - 2.0
    body_over = b_c_over - b_o
    rng_over = body_over / 0.28
    slack_over = rng_over - body_over
    b = _bar(b_o, b_c_over + slack_over * 0.5, b_o - slack_over * 0.5, b_c_over)
    cases.append(("EDGE-2 b.c 超出上临界 TOL*1.5 → False", [a, b], "down", False))

    # EDGE-3: 趋势门控 trend='flat' → False (形态合法但趋势不对)
    a, a_low = _make_long_bear()
    b = _make_small_bull_on_neck(a_low, offset_frac=0.0)
    cases.append(("EDGE-3 趋势 flat → False (趋势门控)", [a, b], "flat", False))

    return cases


# ============================================================================
#  运行合成测试
# ============================================================================

def run_synthetic():
    pos_cases  = make_pos_cases()
    neg_cases  = make_neg_cases()
    edge_cases = make_edge_cases()

    all_cases = pos_cases + neg_cases + edge_cases

    pos_total = len(pos_cases)
    neg_total = len(neg_cases)
    pos_pass = pos_fail = neg_pass = neg_fail = 0
    failures = []

    for desc, bars, trend, expected in all_cases:
        got = detect(bars, trend=trend)
        ok  = (got == expected)
        if desc.startswith("POS"):
            if ok: pos_pass += 1
            else:  pos_fail += 1
        elif desc.startswith("NEG"):
            if ok: neg_pass += 1
            else:  neg_fail += 1
        if not ok:
            failures.append(f"  FAIL [{desc}]: detect={got}, expected={expected}")

    print(f"POS {pos_pass}/{pos_total}  NEG {neg_pass}/{neg_total}")
    for f in failures:
        print(f)

    return failures, pos_pass, pos_total, neg_pass, neg_total


# ============================================================================
#  真实抽样 (Tushare 前复权日线)
# ============================================================================

def run_real_sampling():
    from fetch_qfq import load_qfq
    from candle import trend_before

    CODES = ["600519.SH", "000001.SZ", "000002.SZ"]
    hits  = []

    for code in CODES:
        df = load_qfq(code)
        closes = df["close"].tolist()
        total  = len(df)

        for i in range(1, total):
            trend = trend_before(closes, i)
            if trend != "down":
                continue
            bar_a = {
                "open":  float(df.iloc[i - 1]["open"]),
                "high":  float(df.iloc[i - 1]["high"]),
                "low":   float(df.iloc[i - 1]["low"]),
                "close": float(df.iloc[i - 1]["close"]),
            }
            bar_b = {
                "open":  float(df.iloc[i]["open"]),
                "high":  float(df.iloc[i]["high"]),
                "low":   float(df.iloc[i]["low"]),
                "close": float(df.iloc[i]["close"]),
            }
            if detect([bar_a, bar_b], trend="down"):
                hits.append({
                    "code":   code,
                    "date_a": str(df.iloc[i - 1]["trade_date"]),
                    "date_b": str(df.iloc[i]["trade_date"]),
                    "a_open":  bar_a["open"],  "a_close": bar_a["close"],
                    "a_low":   bar_a["low"],
                    "b_open":  bar_b["open"],  "b_close": bar_b["close"],
                })

    print(f"\n真实抽样: {len(CODES)} 只股票, 共命中 {len(hits)} 处待入线")
    for h in hits[:10]:
        diff_pct = abs(h["b_close"] - h["a_low"]) / h["a_low"] * 100
        print(f"  {h['code']} {h['date_a']}/{h['date_b']}  "
              f"a[{h['a_open']:.2f}→{h['a_close']:.2f} L={h['a_low']:.2f}]  "
              f"b[{h['b_open']:.2f}→{h['b_close']:.2f}]  "
              f"贴颈偏差={diff_pct:.3f}%")
    if len(hits) > 10:
        print(f"  ... 另有 {len(hits)-10} 条 (略)")

    return hits


# ============================================================================
#  main
# ============================================================================

if __name__ == "__main__":
    failures, pos_pass, pos_total, neg_pass, neg_total = run_synthetic()
    hits = run_real_sampling()

    if failures:
        print("\n合成测试失败:")
        for f in failures:
            print(f)
        print("FAILED")
        sys.exit(1)
    else:
        print("\nALL GREEN")
        sys.exit(0)
