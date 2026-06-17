# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect; 自造序列级 OHLC
[OUTPUT]: __main__ 跑合成正反例, 打印 "POS x/x NEG y/y" + "ALL GREEN", 全绿 exit 0
[POS]: inverse-three-buddha 第二层验证的合成层; 序列级正例(三谷头肩底)/负例(单调/随机/谷数错/不等肩)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rule import detect  # noqa: E402


# ── 把一条收盘价折线包成 OHLC dict 序列 (high/low 给一点抖动, 保证 swing 可辨) ──
def _bar(c, prev):
    o = prev
    h = max(o, c) + abs(c) * 0.004
    l = min(o, c) - abs(c) * 0.004
    return {"open": o, "high": h, "low": l, "close": c}


def _to_bars(closes):
    bars = []
    prev = closes[0]
    for c in closes:
        bars.append(_bar(c, prev))
        prev = c
    return bars


# ── 正例: 三个波谷, 中谷最低、两肩近似, 末端突破颈线 ──
def _inverse_three_buddha(shoulder=100.0, head=92.0, peak=108.0, end=110.0):
    """左肩谷→反弹峰→头谷(更低)→反弹峰→右肩谷→收尾突破颈线。每段线性插值, 谷间留足 swing_k 邻域。"""
    def ramp(a, b, steps):
        return [a + (b - a) * i / steps for i in range(1, steps + 1)]

    seq = [shoulder + 6]                       # 下降入场
    seq += ramp(shoulder + 6, shoulder, 5)     # 跌向左肩
    seq += ramp(shoulder, peak, 6)             # 反弹到峰1 (颈线候选)
    seq += ramp(peak, head, 7)                 # 跌向头 (最低)
    seq += ramp(head, peak - 1, 7)             # 反弹到峰2
    seq += ramp(peak - 1, shoulder, 6)         # 跌向右肩 (≈左肩)
    seq += ramp(shoulder, end, 6)              # 突破颈线收尾
    return _to_bars(seq)


def main():
    pos = []
    neg = []

    # ===== 正例 =====
    # P1 标准对称头肩底
    pos.append(("standard", _inverse_three_buddha()))
    # P2 两肩轻微参差 (仍在容差内: 100 vs 104, 约4%)
    b = _inverse_three_buddha(shoulder=100.0, head=90.0, peak=108.0, end=111.0)
    pos.append(("symmetric-tight", b))
    # P3 不同价位量级 (验证相对阈值跨股通用)
    pos.append(("scaled-up", _inverse_three_buddha(shoulder=50.0, head=44.0, peak=56.0, end=58.0)))
    # P4 边界: 头仅略低于肩, 末端刚好站上颈线
    pos.append(("boundary-just-break", _inverse_three_buddha(shoulder=100.0, head=96.0, peak=106.0, end=106.5)))

    # ===== 负例 =====
    # N1 单调上升趋势 (无谷)
    neg.append(("monotonic-up", _to_bars([100 + i for i in range(40)])))
    # N2 单调下降趋势 (无回升突破)
    neg.append(("monotonic-down", _to_bars([140 - i for i in range(40)])))
    # N3 随机游走 (固定种子, 多半无干净头肩底)
    random.seed(7)
    rw = [100.0]
    for _ in range(45):
        rw.append(rw[-1] + random.uniform(-2, 2))
    neg.append(("random-walk", _to_bars(rw)))
    # N4 只有两个谷 (双底, 谷数不对)
    def double_bottom():
        def ramp(a, b, s):
            return [a + (b - a) * i / s for i in range(1, s + 1)]
        seq = [106]
        seq += ramp(106, 96, 5) + ramp(96, 106, 6) + ramp(106, 96, 6) + ramp(96, 110, 6)
        return _to_bars(seq)
    neg.append(("double-bottom", double_bottom()))
    # N5 三谷但中谷不最低 (头肩位置错: 左肩最低)
    def wrong_head():
        def ramp(a, b, s):
            return [a + (b - a) * i / s for i in range(1, s + 1)]
        seq = [108]
        seq += ramp(108, 88, 5) + ramp(88, 106, 6) + ramp(106, 96, 7) + ramp(96, 106, 7) + ramp(106, 94, 6) + ramp(94, 112, 6)
        return _to_bars(seq)
    neg.append(("head-not-lowest", wrong_head()))
    # N6 三谷+中谷最低但末端不突破颈线 (筑底未确认)
    nb = _inverse_three_buddha(shoulder=100.0, head=92.0, peak=108.0, end=99.0)  # end 低于颈线峰
    neg.append(("no-neck-break", nb))
    # N7 两肩严重不等高 (左肩100 右肩118, 远超容差) -> 升阶非头肩底
    def lopsided():
        def ramp(a, b, s):
            return [a + (b - a) * i / s for i in range(1, s + 1)]
        seq = [106]
        seq += ramp(106, 100, 5) + ramp(100, 108, 6) + ramp(108, 90, 7) + ramp(90, 120, 7) + ramp(120, 118, 6) + ramp(118, 130, 6)
        return _to_bars(seq)
    neg.append(("lopsided-shoulders", lopsided()))
    # N8 三谷与颈线突破齐备, 但左肩前没有可辨下跌 -> 非底部反转
    def no_pretrend():
        def ramp(a, b, s):
            return [a + (b - a) * i / s for i in range(1, s + 1)]
        seq = [101]
        seq += ramp(101, 100, 5) + ramp(100, 108, 6) + ramp(108, 92, 7) + ramp(92, 107, 7) + ramp(107, 100, 6) + ramp(100, 110, 6)
        return _to_bars(seq)
    neg.append(("no-pretrend", no_pretrend()))
    # N9 形似三谷, 但窗口更早已有更低点 -> 候选头不是底部锚点
    def lower_low_before_left():
        def ramp(a, b, s):
            return [a + (b - a) * i / s for i in range(1, s + 1)]
        seq = [90]
        seq += ramp(90, 84, 5) + ramp(84, 110, 7)
        seq += ramp(110, 100, 6) + ramp(100, 112, 6) + ramp(112, 94, 7)
        seq += ramp(94, 111, 7) + ramp(111, 101, 6) + ramp(101, 116, 6)
        return _to_bars(seq)
    neg.append(("lower-low-before-left", lower_low_before_left()))
    # N10 右肩明显高过左肩, 是单边上行中的回调集合, 不是头肩底
    def rising_right_shoulder():
        def ramp(a, b, s):
            return [a + (b - a) * i / s for i in range(1, s + 1)]
        seq = [112]
        seq += ramp(112, 100, 6) + ramp(100, 116, 6) + ramp(116, 92, 7)
        seq += ramp(92, 118, 7) + ramp(118, 106, 6) + ramp(106, 122, 6)
        return _to_bars(seq)
    neg.append(("rising-right-shoulder", rising_right_shoulder()))

    # ===== 评测 =====
    pos_hit = 0
    for name, bars in pos:
        ok = detect(bars)
        print(f"  POS [{name}]: {'HIT' if ok else 'MISS'}")
        if ok:
            pos_hit += 1
        else:
            print(f"      ^ EXPECTED HIT but MISS")

    neg_ok = 0
    for name, bars in neg:
        ok = detect(bars)
        print(f"  NEG [{name}]: {'FALSE-POSITIVE' if ok else 'clean'}")
        if not ok:
            neg_ok += 1
        else:
            print(f"      ^ EXPECTED clean but FALSE-POSITIVE")

    print(f"POS {pos_hit}/{len(pos)} NEG {neg_ok}/{len(neg)}")

    if pos_hit == len(pos) and neg_ok == len(neg):
        print("ALL GREEN")
        sys.exit(0)
    else:
        print("NOT GREEN")
        sys.exit(1)


if __name__ == "__main__":
    main()
