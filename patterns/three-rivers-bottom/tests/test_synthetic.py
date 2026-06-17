# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect; 自造序列级 OHLC, 无外部数据
[OUTPUT]: __main__ 跑全部断言, 打印 "POS x/x NEG y/y" 与 "ALL GREEN", 全绿 exit 0
[POS]: three-rivers-bottom 的第一层合成验证 (序列级正反例 + 边界); Tushare 真实抽样另见 verify-report.md
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


# ----------------------------------------------------------------------------
#  序列构造工具: 给定收盘价折线, 派生合理 OHLC (小实体小影, 不喧宾夺主)
# ----------------------------------------------------------------------------
def bar(c, o=None, spread=0.2):
    # high/low 以收盘价为中心派生, 使折线拐点(close 极值)直接成为 high/low 序列的严格极值,
    # 避免 open=prev 把极值"抹平"成相邻两根并列 (那会让 swing 检测的 seg.count==1 失效)。
    o = c if o is None else o
    hi = c + spread
    lo = c - spread
    return {"open": o, "high": hi, "low": lo, "close": c}


def seq(closes):
    return [bar(c, o=(closes[i - 1] if i else c)) for i, c in enumerate(closes)]


def ramp(a, b, n):
    """从 a 走到 b 的 n 段, 返回 n 个中间点 (含 b, 不含 a) — 拼接时不产生重复端点,
       使波谷/波峰落在单独一根上, swing 检测的 seg.count==1 才成立。"""
    return [a + (b - a) * (i + 1) / n for i in range(n)]


def legs(start, *points):
    """start 起点 + 多段目标点, 拼成无重复端点的收盘折线。"""
    closes = [float(start)]
    cur = float(start)
    for tgt, n in points:
        closes += ramp(cur, tgt, n)
        cur = float(tgt)
    return closes


def three_rivers(base=100.0, valley=80.0, peak=88.0, lead=10):
    """前期下跌 → 三度探底(三谷近等深) → 谷间反弹 → 末端突破上行。
       每个 valley/peak 是折线拐点 = 单独一根 = 严格局部极值。"""
    closes = legs(
        base,
        (peak, lead),            # 前期下跌起点高位 → 第一次反弹平台上沿
        (valley, 6),             # 第一次探底 (谷0)
        (peak, 6),               # 反弹 (川0/川1之间高点)
        (valley * 1.01, 6),      # 第二次探底 (谷1, 近等深)
        (peak, 6),               # 反弹
        (valley * 0.99, 6),      # 第三次探底 (谷2, 近等深)
        (peak * 1.06, 8),        # 末端向上突破 (抬离底部水平)
    )
    return seq(closes)


# ============================================================================
#  正例 (序列级): 含三川底图形
# ============================================================================
POS = []

# P1 标准三川底: 三谷严格近等深
POS.append(("standard-three-rivers", three_rivers()))

# P2 三谷略有高低 (书: 不必恰好等深) — 中谷稍低, 仍在容差内
def _p2():
    return seq(legs(118,
        (90, 8),
        (80, 5),     # 谷0 ~80
        (90, 5),
        (78, 5),     # 谷1 ~78 (略低)
        (90, 5),
        (81, 5),     # 谷2 ~81
        (95, 7)))    # 突破
POS.append(("slightly-uneven-valleys", _p2()))

# P3 不同价位量级 (检验相对阈值跨量级通用)
POS.append(("low-priced-scale", three_rivers(base=22.0, valley=15.0, peak=17.0)))


# ============================================================================
#  负例 (序列级): 不应命中
# ============================================================================
NEG = []

# N1 单调下跌 (一路阴跌, 无反弹无三谷)
NEG.append(("monotonic-downtrend", seq(legs(120, (60, 47)))))

# N2 单调上涨
NEG.append(("monotonic-uptrend", seq(legs(60, (120, 47)))))

# N3 随机锯齿 (谷数不对/不等深)
def _rand():
    import random
    random.seed(7)
    return seq([100 + random.uniform(-12, 12) for _ in range(48)])
NEG.append(("random-jitter", _rand()))

# N4 只有两个谷 (双底, 谷数不足 3)
def _double():
    return seq(legs(118,
        (88, 8),
        (80, 5),     # 谷0
        (90, 5),
        (80, 5),     # 谷1
        (96, 10)))
NEG.append(("double-bottom-only-two-valleys", _double()))

# N5 三谷但深浅差异巨大 (一路下台阶, 非"同一底部水平")
def _staircase():
    return seq(legs(120,
        (100, 6),
        (92, 5),     # 谷0 ~92
        (100, 5),
        (80, 5),     # 谷1 ~80 (远低)
        (90, 5),
        (66, 5),     # 谷2 ~66 (再低)
        (78, 7)))
NEG.append(("descending-staircase-valleys", _staircase()))

# N6 三谷近等深但前期是上升 (顶部语境, 非底部反转)
def _uptrend_lead():
    return seq(legs(70,
        (95, 10),    # 前期上升
        (88, 5),     # 谷0
        (95, 5),
        (88, 5),     # 谷1
        (95, 5),
        (88, 5),     # 谷2
        (100, 7)))
NEG.append(("uptrend-lead-context", _uptrend_lead()))

# N7 三谷近等深、有反弹, 但末端不突破 (仍黏在底部, 未证实完成)
def _no_breakout():
    return seq(legs(118,
        (90, 8),
        (80, 5),     # 谷0
        (86, 5),     # 浅反弹
        (80, 5),     # 谷1
        (86, 5),     # 浅反弹
        (80, 5),     # 谷2
        (81, 6)))    # 末端不突破, 黏底
NEG.append(("no-breakout-tail", _no_breakout()))


# ============================================================================
#  边界
# ============================================================================
def boundary_checks():
    # 窗口太短 → False (不足 TRB_MIN_BARS)
    assert detect(three_rivers()[:20]) is False, "too-short window should be False"
    # 空序列 → False
    assert detect([]) is False, "empty should be False"
    # trend 显式 up 覆盖, 即便形似也判 False
    assert detect(three_rivers(), trend="up") is False, "explicit up trend should veto"
    # trend 显式 down 不阻挡正例
    assert detect(three_rivers(), trend="down") is True, "explicit down should pass positive"


# ============================================================================
#  跑测
# ============================================================================
def main():
    pos_hit = 0
    for name, s in POS:
        ok = detect(s)
        print(f"  POS [{name}] -> {ok}")
        assert ok is True, f"positive miss: {name}"
        pos_hit += 1

    neg_clean = 0
    for name, s in NEG:
        ok = detect(s)
        print(f"  NEG [{name}] -> {ok}")
        assert ok is False, f"false positive: {name}"
        neg_clean += 1

    boundary_checks()
    print("  boundary checks -> ok")

    print(f"POS {pos_hit}/{len(POS)} NEG {neg_clean}/{len(NEG)}")
    print("ALL GREEN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
