# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 三元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: advance-block 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 阈值参照 (thresholds.py): SMALL_BODY_R=0.34, AB_SHRINK_R=0.66, AB_UPPER_R=0.25
# ============================================================================
#  正例 (教科书典型前方受阻):
#    上升趋势 + 三根白(阳)蜡烛收盘依次升、开在前实体内, 后两根显示乏力:
#    要么实体逐根缩水(末根<=首根*0.66), 要么后两根带相对较长的看跌上影。
# ============================================================================
POS = [
    # 衰退证据 A — 实体递缩: a.body=10, b.body=6, c.body=3 (3<=10*0.66), 上影极小
    [bar(100, 110.3, 99.5, 110), bar(108, 114.3, 107.5, 114), bar(113, 116.3, 112.5, 116)],
    # 衰退证据 A 高价股量级(茅台级)验证比值跨股通用: body 18->10->5
    [bar(1800, 1819, 1798, 1818), bar(1815, 1826, 1813, 1825), bar(1823, 1829, 1821, 1828)],
    # 衰退证据 B — 后两根上影渐长: a 几乎无影; b upper_r≈0.29; c upper_r≈0.42, 收盘依次升
    #   a: o=100 c=110 h=110.3 l=99.5
    #   b: o=106 c=111 h=113 l=105 -> rng=8 upper=2 -> 0.25, body=5, c>a.c
    #   c: o=110 c=113 h=118 l=109.5 -> rng=8.5 upper=5 -> 0.588, c>b.c
    [bar(100, 110.3, 99.5, 110), bar(106, 113, 105, 111), bar(110, 118, 109.5, 113)],
    # 兼有 A+B: 实体缩(10->5->3) 且后两根带长上影
    #   a: o=100 c=110 h=110.3 l=99.5
    #   b: o=108 c=113 h=116 l=107.5 -> rng=8.5 upper=3 -> 0.353, body=5
    #   c: o=112 c=115 h=119 l=111.5 -> rng=7.5 upper=4 -> 0.533, body=3 (<=10*0.66)
    [bar(100, 110.3, 99.5, 110), bar(108, 116, 107.5, 113), bar(112, 119, 111.5, 115)],
]

# ============================================================================
#  负例 (随机 / 相似但不满足某一要件)
# ============================================================================
NEG = [
    # 1) 健康白三兵: 三根实体饱满近等大、上影极小 — 无衰退证据, 必须拒
    [bar(100, 110.3, 99.5, 110), bar(108, 118.3, 107.5, 118), bar(116, 126.3, 115.5, 126)],
    # 2) 第二根为阴线 (非全白) — 骨架断裂
    [bar(100, 110.3, 99.5, 110), bar(112, 113, 104, 105), bar(106, 116.3, 105.5, 116)],
    # 3) 收盘未依次上升 (c.c=112 < b.c=114) — 非"依次上升"
    [bar(100, 110.3, 99.5, 110), bar(108, 114.3, 107.5, 114), bar(110, 112.3, 109.5, 112)],
    # 4) 第二根跳空高开破坏骨架(b.o=112 > a.c=110, 开在前实体外) — 非"开在前实体内"
    [bar(100, 110.3, 99.5, 110), bar(112, 116, 111.5, 115), bar(113, 117, 112.5, 116.5)],
    # 5) 实体太小(十字, body_r < SMALL_BODY_R) — 非"实体显著的白蜡烛"
    [bar(100, 116, 99, 104), bar(103, 119, 102, 107), bar(106, 122, 105, 110)],
    # 6) 三只乌鸦(三阴依次下降)误喂前方受阻, 必须拒
    [bar(110, 110.5, 100, 100.5), bar(108, 108.5, 96.5, 97), bar(103, 103.5, 91.5, 92)],
    # 7) 实体微缩但不显著(c.body=8 > a.body*0.66=6.6) 且无长上影 — 健康范围, 必须拒
    #    a.body=10, b.body=9, c.body=8 (严格递缩但 8>6.6), 上影极小
    [bar(100, 110.3, 99.5, 110), bar(108, 117.3, 107.5, 117), bar(115, 123.3, 114.5, 123)],
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # 实体递缩临界违背: c.body 恰略大于 a.body*AB_SHRINK_R(=6.6) → 出局
    #   a.body=10, b.body=8, c.body=6.7 (>6.6), 上影极小、无长上影
    [bar(100, 110.3, 99.5, 110), bar(108, 116.3, 107.5, 116),
     bar(114, 121.0, 113.5, 120.7)],
    # 上影临界违背: 后两根 upper_r 恰略低于 AB_UPPER_R(0.25), 且实体不显著缩 → 出局
    #   b: o=106 c=115 h=117 l=105.5 -> rng=11.5 upper=2 -> 0.174
    #   c: o=113 c=122 h=124 l=112.5 -> rng=11.5 upper=2 -> 0.174
    #   实体 a=10 b=9 c=9: 未显著缩 (c.body 9 > 6.6)
    [bar(100, 110.3, 99.5, 110), bar(106, 117, 105.5, 115),
     bar(113, 124, 112.5, 122)],
    # step_up 临界: b.c == c.c (114), 不 < → 出局 (即便实体已缩)
    [bar(100, 110.3, 99.5, 110), bar(108, 114.3, 107.5, 114),
     bar(110, 114.3, 109.5, 114)],
]


def run():
    pos_hit = sum(1 for b in POS if detect(b, trend="up"))
    neg_hit = sum(1 for b in NEG if detect(b, trend="up"))
    bnd_hit = sum(1 for b in BOUNDARY if detect(b, trend="up"))

    # 趋势门控: 即便几何完美, 非上升趋势必须拒 (方向语义铁律)
    trend_block = not detect(POS[0], trend="down") and not detect(POS[0], trend="flat") \
                  and not detect(POS[0], trend=None)

    # 正例必须全中
    for i, b in enumerate(POS):
        assert detect(b, trend="up"), f"POS[{i}] 漏报 (应命中)"
    # 负例 + 边界例必须全拒
    for i, b in enumerate(NEG):
        assert not detect(b, trend="up"), f"NEG[{i}] 误报 (不应命中)"
    for i, b in enumerate(BOUNDARY):
        assert not detect(b, trend="up"), f"BOUNDARY[{i}] 误报 (阈值边界应拒)"
    assert trend_block, "趋势门控失效: 非 up 趋势竟命中"

    neg_total = len(NEG) + len(BOUNDARY)
    neg_miss = neg_hit + bnd_hit
    print(f"POS {pos_hit}/{len(POS)} NEG {neg_total - neg_miss}/{neg_total}")
    print(f"trend-gate: {'OK' if trend_block else 'FAIL'}")
    all_green = pos_hit == len(POS) and neg_miss == 0 and trend_block
    print("ALL GREEN" if all_green else "FAILED")
    return all_green


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
