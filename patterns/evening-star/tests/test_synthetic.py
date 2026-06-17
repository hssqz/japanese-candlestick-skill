# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 三元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: evening-star 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型黄昏星): 长阳 → 向上跳空小实体 → 阴线深扎第一根
#    a: 长阳, body_r 高;  b: 小实体且整体跳空于 a.c 之上;  c: 阴线, c.c < a.mid
# ============================================================================
POS = [
    # 经典: a长阳[100->110], b跳空小实体[111.5->112], c阴线收102 (< a.mid=105)
    [bar(100, 110.5, 99.5, 110), bar(111.5, 113, 111, 112), bar(111, 111.5, 101.5, 102)],
    # 双跳空理想形 + 星线为小阳线 (颜色不限, 影线撑开使 body_r<0.34)
    [bar(50, 60.2, 49.8, 60), bar(61, 62.5, 60.8, 61.3), bar(58.5, 59, 51, 52)],
    # 星线为小阴线; c 收盘恰好深扎过半
    [bar(20, 26.1, 19.9, 26), bar(26.8, 27.3, 26.5, 26.6), bar(25.5, 25.8, 22, 22.3)],
    # 高价股量级, 验证比值跨股通用
    [bar(1800, 1862, 1795, 1860), bar(1875, 1890, 1870, 1878), bar(1865, 1870, 1818, 1820)],
]

# ============================================================================
#  负例 (随机 / 相似但不满足某一要件)
# ============================================================================
NEG = [
    # 1) 第三根为阳线 (c 非阴) — 反而像上升三法/缺反转
    [bar(100, 110.5, 99.5, 110), bar(111.5, 113, 111, 112), bar(102, 108, 101.5, 107)],
    # 2) 第一根为阴线 (a 非长阳) — 母线方向错
    [bar(110, 110.5, 99.5, 100), bar(101.5, 103, 101, 102), bar(101, 101.5, 92, 93)],
    # 3) 中间无跳空 (b 实体与 a 收盘重叠, gap_up 失败)
    [bar(100, 110.5, 99.5, 110), bar(108, 112, 107, 109), bar(108, 108.5, 99, 100)],
    # 4) 中间是大实体 (b 非小实体星线)
    [bar(100, 110.5, 99.5, 110), bar(111, 122, 110.5, 121), bar(120, 121, 100, 101)],
    # 5) c 收盘未扎过 a 中点 (c.c=106 > a.mid=105, 深度不足)
    [bar(100, 110.5, 99.5, 110), bar(111.5, 113, 111, 112), bar(111, 111.5, 105.5, 106)],
    # 6) 纯随机三阳推进, 无星无反转
    [bar(30, 33, 29.8, 32.5), bar(32.6, 35, 32.4, 34.5), bar(34.6, 37, 34.4, 36.5)],
    # 7) 镜像启明星 (长阴→跳空下→长阳) 喂给黄昏星, 必须拒
    [bar(110, 110.5, 99.5, 100), bar(98.5, 99, 97, 97.5), bar(98, 108.5, 97.5, 108)],
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # a 实体比恰好略低于 LONG_BODY_R(0.60): rng=20, body=11.8 -> 0.59 < 0.60
    [bar(100, 110, 90, 111.8), bar(113, 114, 112.5, 113.5), bar(112, 112.5, 102, 103)],
    # b 实体比恰好等于 SMALL_BODY_R(0.34) — 用 < 严格, 等于即出局: rng=10,body=3.4
    [bar(100, 110.5, 99.5, 110), bar(111, 115, 111, 114.4), bar(113, 113.5, 102, 103)],
    # gap_up 临界: b 实体低点恰等于 a.c(110), min(b.o,b.c)=110 不 > 110 -> False
    [bar(100, 110.5, 99.5, 110), bar(110, 112, 109.5, 111), bar(110.5, 111, 101, 102)],
    # 深度临界: c.c 恰等于 a.mid(105), 不 < 105 -> False
    [bar(100, 110.5, 99.5, 110), bar(111.5, 113, 111, 112), bar(111, 111.5, 104.5, 105)],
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
    print("ALL GREEN" if all_green else "RED")
    return all_green


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
