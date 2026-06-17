#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule.py 的 detect(); 依赖 ROOT/scripts/fetch_qfq.py 的 load_qfq(); 依赖 ROOT/patterns/candle.py 的 trend_before()
[OUTPUT]: 合成正反例断言 + Tushare 真实抽样命中统计
[POS]: upside-gap-two-crows 的第二层合成验证; 正例覆盖教科书完美形态, 负例覆盖每项硬判据的单独失效
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os
import sys

# ── 路径注入: 找到 patterns/ 和 scripts/ ──────────────────────────────────────
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PATTERNS_DIR = os.path.join(ROOT, "patterns")
SCRIPTS_DIR  = os.path.join(ROOT, "scripts")
RULE_DIR     = os.path.join(PATTERNS_DIR, "upside-gap-two-crows")

for p in (RULE_DIR, PATTERNS_DIR, SCRIPTS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from rule import detect


# ============================================================================
#  合成 bar 工具
# ============================================================================
def bar(o, h, l, c):
    """构造最小 OHLC 字典。"""
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (POS): 教科书完美形态 + 边界情形
#  形态结构:
#    a: 长白实体  (body_r >= 0.50, bull)
#    b: 小黑实体, min(b.o, b.c) > a.c  (向上跳空, 缺口未接触)
#    c: 小黑实体, c.o > b.o, c.c < b.c (吞没 b 实体位置), c.c > a.c (缺口未补)
# ============================================================================
POS_CASES = []

# --- POS-1: 教科书完美形态 ---
# a: 100→108, range=8, body=8, body_r=1.0 (长白)
# b: 110→107, range=5, body=3, body_r=0.6 (黑, min=107 > 108=a.c → 跳空)
# c: 111→105, range=8, body=6, body_r=0.75 (黑, c.o=111>b.o=110 ✓, c.c=105<b.c=107 ✓, c.c=105>a.c=108? 不对!)
# 修正: a.c=100, b整体在101以上, c.c仍>a.c=100
# a: 100→108, body=8, range=8, body_r=1.0
# b: 110→107, 高=111, 低=106.5, body=3, range=4.5, body_r=0.667 (黑, min(110,107)=107>108? 不对, 107<108)
# 需要 min(b.o, b.c) > a.c=108: b开和b收都要>108
# a.c=100, b跳空后: b.o=110, b.c=109 (黑), min=109>100=a.c ✓; c.o=111>b.o=110 ✓, c.c=105<b.c=109 ✓, c.c=105>a.c=100 ✓
POS_CASES.append({
    "desc": "POS-1 教科书完美形态",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白, body=10, range=13, body_r≈0.77
        bar(o=110, h=113, l=108, c=109),   # b: 小黑, body=1, range=5, body_r=0.2; min(110,109)=109>100 ✓
        bar(o=111, h=114, l=103, c=105),   # c: 黑, body=6, range=11, body_r≈0.55; c.o=111>b.o=110 ✓; c.c=105<b.c=109 ✓; c.c=105>a.c=100 ✓
    ],
    "trend": "up",
    "expected": True,
})

# --- POS-2: b实体较大(体_r=0.45 刚好<0.5), 仍满足条件 ---
POS_CASES.append({
    "desc": "POS-2 b实体接近阈值上限",
    "bars": [
        bar(o=100, h=115, l=98,  c=112),   # a: 长白, body=12, range=17, body_r≈0.71
        bar(o=120, h=124, l=115, c=116),   # b: 小黑, body=4, range=9, body_r≈0.44; min=116>112 ✓
        bar(o=122, h=126, l=113, c=114),   # c: 黑, body=8, range=13, body_r≈0.62; c.o=122>b.o=120 ✓; c.c=114<b.c=116 ✓; c.c=114>a.c=112 ✓
    ],
    "trend": "up",
    "expected": True,
})

# --- POS-3: 边界 — c.c 仅略高于 a.c (缺口勉强未补) ---
POS_CASES.append({
    "desc": "POS-3 边界缺口仅差0.1未补",
    "bars": [
        bar(o=100, h=115, l=98,  c=110),   # a: 长白, body=10, range=17, body_r≈0.59
        bar(o=115, h=118, l=112, c=113),   # b: 小黑, body=2, range=6, body_r≈0.33; min=113>110 ✓
        bar(o=116, h=119, l=110.2, c=110.1),  # c: 黑, c.o=116>b.o=115 ✓; c.c=110.1<b.c=113 ✓; c.c=110.1>a.c=110 ✓
    ],
    "trend": "up",
    "expected": True,
})

# --- POS-4: 第1根大白线 body_r 恰好等于 UGTC_LONG_R=0.50 ---
POS_CASES.append({
    "desc": "POS-4 a.body_r 恰好=0.50",
    "bars": [
        bar(o=100, h=112, l=98,  c=106),   # a: body=6, range=14, body_r≈0.43 — 偏低, 改一下
        # a: body=6, range=12 → body_r=0.50; o=100, c=106, l=99, h=111
        bar(o=100, h=111, l=99,  c=106),   # a: body=6, range=12, body_r=0.50 ✓
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>106 ✓
        bar(o=111, h=115, l=107, c=108),   # c: 黑, c.o=111>b.o=110 ✓; c.c=108<b.c=109 ✓; c.c=108>a.c=106 ✓
    ],
    "trend": "up",
    "expected": True,
})

# ============================================================================
#  注: POS-4 bars 有 4 个元素 (因误操作), 修正为正确的 3 根
# ============================================================================
# 覆盖 POS-4 使用正确的 3-bar 结构
POS_CASES[-1] = {
    "desc": "POS-4 a.body_r 恰好=0.50 (body=6, range=12)",
    "bars": [
        bar(o=100, h=111, l=99,  c=106),   # a: body=6, range=12, body_r=0.50 ✓
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>106 ✓
        bar(o=111, h=115, l=107, c=108),   # c: 黑, c.o=111>b.o=110 ✓; c.c=108<b.c=109 ✓; c.c=108>a.c=106 ✓
    ],
    "trend": "up",
    "expected": True,
}

# --- POS-5: 边界吞没 — c 仅微弱吞没 b ---
POS_CASES.append({
    "desc": "POS-5 c 仅微弱吞没 b (c.o=b.o+0.1, c.c=b.c-0.1)",
    "bars": [
        bar(o=100, h=115, l=98,  c=110),   # a: 长白
        bar(o=115, h=118, l=112, c=113),   # b: 小黑; min=113>110 ✓
        bar(o=115.1, h=119, l=111, c=112.9),  # c: 黑, c.o=115.1>b.o=115 ✓; c.c=112.9<b.c=113 ✓; c.c=112.9>a.c=110 ✓
    ],
    "trend": "up",
    "expected": True,
})


# ============================================================================
#  负例 (NEG): 每项硬判据单独失效
# ============================================================================
NEG_CASES = []

# --- NEG-1: trend != 'up' → 趋势门控失败 ---
NEG_CASES.append({
    "desc": "NEG-1 trend=flat → 趋势门控失败",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),
        bar(o=110, h=113, l=108, c=109),
        bar(o=111, h=114, l=103, c=105),
    ],
    "trend": "flat",
    "expected": False,
})

# --- NEG-2: trend='down' → 趋势门控失败 ---
NEG_CASES.append({
    "desc": "NEG-2 trend=down → 顶部反转不在下降趋势中出现",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),
        bar(o=110, h=113, l=108, c=109),
        bar(o=111, h=114, l=103, c=105),
    ],
    "trend": "down",
    "expected": False,
})

# --- NEG-3: a 是熊线 (非白) → 第1根条件失败 ---
NEG_CASES.append({
    "desc": "NEG-3 a 是黑线 (非白) → 第1根必须是白线",
    "bars": [
        bar(o=100, h=115, l=89,  c=90),    # a: 黑线 (c<o)
        bar(o=100, h=113, l=108, c=109),
        bar(o=111, h=114, l=103, c=105),
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-4: a 实体太小 (body_r<0.50) → 第1根不是"长白" ---
NEG_CASES.append({
    "desc": "NEG-4 a.body_r=0.20 → 非长白",
    "bars": [
        bar(o=100, h=115, l=89,  c=102),   # a: bull, body=2, range=26, body_r≈0.077 — 太小
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>102 ✓
        bar(o=111, h=114, l=103, c=105),   # c
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-5: gap 未跳空 — min(b.o,b.c) <= a.c ---
NEG_CASES.append({
    "desc": "NEG-5 b未向上跳空 (b.c=99.5 < a.c=100)",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白, a.c=100
        bar(o=102, h=105, l=98,  c=99),    # b: 黑, min(102,99)=99 < 100 → 缺口补上
        bar(o=103, h=107, l=97,  c=98),    # c
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-6: b 是白线 (牛线) → 第2根必须是黑线 ---
NEG_CASES.append({
    "desc": "NEG-6 b 是白线 → 第2根必须是小黑",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白
        bar(o=109, h=113, l=108, c=111),   # b: 白线 (c>o), min(109,111)=109>100 ✓ 但非黑
        bar(o=112, h=115, l=103, c=105),   # c: 黑
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-7: c 不吞没 b — c.o <= b.o (c 开市不高于 b 开市) ---
NEG_CASES.append({
    "desc": "NEG-7 c.o=b.o (未高于b开市) → c 未吞没 b",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>100 ✓
        bar(o=110, h=114, l=103, c=105),   # c: c.o=110 = b.o=110 → 不满足 c.o > b.o
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-8: c 不吞没 b — c.c >= b.c (c 收市不低于 b 收市) ---
NEG_CASES.append({
    "desc": "NEG-8 c.c=b.c=109 (未低于b收市) → c 未吞没 b",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>100 ✓
        bar(o=111, h=114, l=107, c=109),   # c: c.c=109 = b.c=109 → 不满足 c.c < b.c
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-9: 缺口被补 — c.c <= a.c (第3根收市价跌至第1根收市价之下或等于) ---
NEG_CASES.append({
    "desc": "NEG-9 c.c=a.c=100 → 缺口已补 (gap_unfilled=False)",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白, a.c=100
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>100 ✓
        bar(o=111, h=114, l=98,  c=100),   # c: c.c=100 = a.c=100 → gap_unfilled=False
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-10: c 是白线 (牛线) → 第3根也必须是黑线 ---
NEG_CASES.append({
    "desc": "NEG-10 c 是白线 → 第3根必须是小黑",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白
        bar(o=110, h=113, l=108, c=109),   # b: 小黑; min=109>100 ✓
        bar(o=111, h=116, l=109, c=115),   # c: 白线 (c>o) → 非黑
    ],
    "trend": "up",
    "expected": False,
})

# --- NEG-11: trend=None (未传趋势) → 趋势门控失败 ---
NEG_CASES.append({
    "desc": "NEG-11 trend=None → 默认趋势门控失败",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),
        bar(o=110, h=113, l=108, c=109),
        bar(o=111, h=114, l=103, c=105),
    ],
    "trend": None,
    "expected": False,
})

# --- NEG-12: b 实体太大 (body_r>0.50) → b 不是"小黑" ---
NEG_CASES.append({
    "desc": "NEG-12 b.body_r=0.80 → b 实体过大,非小黑",
    "bars": [
        bar(o=90,  h=102, l=89,  c=100),   # a: 长白
        bar(o=115, h=116, l=108, c=109),   # b: 黑, body=6, range=8, body_r=0.75 > 0.50 → 太大
        bar(o=116, h=118, l=103, c=105),   # c: 黑, c.o=116>b.o=115 ✓; c.c=105<b.c=109 ✓; c.c=105>100 ✓
    ],
    "trend": "up",
    "expected": False,
})


# ============================================================================
#  运行合成用例
# ============================================================================
def run_synthetic():
    pos_pass = 0
    pos_total = len(POS_CASES)
    neg_pass = 0
    neg_total = len(NEG_CASES)
    all_ok = True

    print("=" * 60)
    print("  向上跳空两只乌鸦 — 合成正反例验证")
    print("=" * 60)

    print("\n── 正例 (POS) ──")
    for case in POS_CASES:
        result = detect(case["bars"], trend=case["trend"])
        ok = (result == case["expected"])
        status = "PASS" if ok else "FAIL"
        if ok:
            pos_pass += 1
        else:
            all_ok = False
        mark = "✓" if ok else "✗"
        print(f"  [{status}] {mark} {case['desc']} → detect={result}")

    print("\n── 负例 (NEG) ──")
    for case in NEG_CASES:
        result = detect(case["bars"], trend=case["trend"])
        ok = (result == case["expected"])
        status = "PASS" if ok else "FAIL"
        if ok:
            neg_pass += 1
        else:
            all_ok = False
        mark = "✓" if ok else "✗"
        print(f"  [{status}] {mark} {case['desc']} → detect={result}")

    print()
    print(f"POS {pos_pass}/{pos_total}  NEG {neg_pass}/{neg_total}")
    return all_ok, pos_pass, pos_total, neg_pass, neg_total


# ============================================================================
#  真实市场数据抽样 (第二层验证)
# ============================================================================
def run_real_data():
    """滑窗扫描真实日线, 统计向上跳空两只乌鸦命中数。"""
    try:
        from fetch_qfq import load_qfq
        from candle import trend_before
    except ImportError as e:
        print(f"[SKIP] 真实数据扫描跳过 (import 失败: {e})")
        return 0

    codes = ["600519.SH", "000001.SZ", "000002.SZ"]
    total_hits = 0
    sample_hits = []

    print("\n" + "=" * 60)
    print("  真实市场数据抽样 (Tushare 前复权日线)")
    print("=" * 60)

    for code in codes:
        try:
            df = load_qfq(code)
        except Exception as e:
            print(f"  [SKIP] {code}: {e}")
            continue

        closes = df["close"].tolist()
        hits_this = 0

        for i in range(2, len(df)):
            # 三根 bar: i-2, i-1, i
            trend = trend_before(closes, i - 2)  # 以第1根为基准判趋势
            if trend != "up":
                continue

            bars = [
                {"open": df.at[i-2, "open"], "high": df.at[i-2, "high"],
                 "low": df.at[i-2, "low"],  "close": df.at[i-2, "close"]},
                {"open": df.at[i-1, "open"], "high": df.at[i-1, "high"],
                 "low": df.at[i-1, "low"],  "close": df.at[i-1, "close"]},
                {"open": df.at[i,   "open"], "high": df.at[i,   "high"],
                 "low": df.at[i,   "low"],  "close": df.at[i,   "close"]},
            ]

            if detect(bars, trend="up"):
                hits_this += 1
                total_hits += 1
                if len(sample_hits) < 5:
                    sample_hits.append({
                        "code": code,
                        "date": df.at[i, "trade_date"],
                        "a_close": bars[0]["close"],
                        "b_open": bars[1]["open"], "b_close": bars[1]["close"],
                        "c_open": bars[2]["open"], "c_close": bars[2]["close"],
                    })

        print(f"  {code}: {len(df)} bars → 命中 {hits_this} 次")

    print(f"\n  总命中: {total_hits} 次 (3 只股票, 形态本身极罕见, 少量命中属正常)")
    if sample_hits:
        print("\n  样本命中 (最多5条):")
        for h in sample_hits:
            print(f"    {h['code']} {h['date']}: "
                  f"a.c={h['a_close']:.2f} | "
                  f"b=[{h['b_open']:.2f},{h['b_close']:.2f}] | "
                  f"c=[{h['c_open']:.2f},{h['c_close']:.2f}]")
    else:
        print("  (无命中样本 — 形态极罕见，在所选股票/时间段内未出现，符合原书描述)")

    return total_hits


# ============================================================================
#  入口
# ============================================================================
if __name__ == "__main__":
    all_ok, pos_pass, pos_total, neg_pass, neg_total = run_synthetic()

    real_hits = run_real_data()

    print("\n" + "=" * 60)
    if all_ok:
        print(f"  ALL GREEN  |  POS {pos_pass}/{pos_total}  NEG {neg_pass}/{neg_total}  |  真实命中 {real_hits}")
        sys.exit(0)
    else:
        print(f"  FAILED     |  POS {pos_pass}/{pos_total}  NEG {neg_pass}/{neg_total}")
        sys.exit(1)
