# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 三元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: tri-star 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


def doji(level, half=1.0, drift=0.0):
    """构造一根十字线: 实体≈0(开收=level±drift), 上下影线各 half 宽。
       body_r = (2*drift) / (2*half + 2*drift) ; drift=0 即完美十字。"""
    o = level - drift
    c = level + drift
    hi = max(o, c) + half
    lo = min(o, c) - half
    return bar(o, hi, lo, c)


# ============================================================================
#  正例 (教科书典型三星): 三根十字线, 中间一根突出 (头肩顶/底)
#    顶部(trend='up'): 中峰高于左右肩;  底部(trend='down'): 中谷低于左右肩
# ============================================================================
POS = [
    # 顶部经典: 三完美十字, 中间(102)高于左右(100/100)  —— trend up
    ("up", [doji(100), doji(102), doji(100)]),
    # 顶部: 左右肩不等高, 中峰仍最高 (98 / 103 / 100)
    ("up", [doji(98), doji(103), doji(100)]),
    # 顶部: 十字带微小 drift 仍算十字 (body_r 远低于 0.10), 高价股量级
    ("up", [doji(1800, half=20, drift=0.5), doji(1830, half=20, drift=0.5), doji(1805, half=20, drift=0.5)]),
    # 底部镜像: 中谷(20)低于左右(23/22) —— trend down
    ("down", [doji(23), doji(20), doji(22)]),
    # 底部: 左右肩不等, 中谷仍最低 (25 / 19 / 24)
    ("down", [doji(25), doji(19), doji(24)]),
]

# ============================================================================
#  负例 (随机 / 相似但缺一要件)
# ============================================================================
NEG = [
    # 1) 中间不是最高 (单调上行三十字) — 顶部"头肩"失败
    ("up", [doji(100), doji(101), doji(103)]),
    # 2) 第二根有真实体 (非十字): body 大, 不构成三连十字
    ("up", [doji(100), bar(101, 105, 100, 105), doji(100)]),
    # 3) 第一根是长实体阳线 (非十字)
    ("up", [bar(95, 101, 94, 101), doji(102), doji(100)]),
    # 4) 第三根是长实体阴线 (非十字)
    ("up", [doji(100), doji(102), bar(101, 101.5, 94, 94.5)]),
    # 5) 三根十字但中间最低 — 顶部语义下应拒 (那是底部形态)
    ("up", [doji(102), doji(99), doji(101)]),
    # 6) 底部语义下中间最高 — down 趋势应拒 (那是顶部形态)
    ("down", [doji(100), doji(103), doji(101)]),
    # 7) 纯随机三根大实体推进, 无十字
    ("up", [bar(30, 33, 29.8, 32.5), bar(32.6, 35, 32.4, 34.5), bar(34.6, 37, 34.4, 36.5)]),
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # 1) 中间一根 body_r 恰等于 DOJI_BODY_R(0.10) — 用 < 严格, 等于即出局
    #    rng=10, body=1.0 -> body_r=0.10 (open=100,close=101,high=105.5,low=95.5)
    ("up", [doji(100), bar(100, 105.5, 95.5, 101), doji(100)]),
    # 2) 中峰与左肩齐平: b.mid == a.mid (100==100), 不 > 100 -> False
    ("up", [doji(100), doji(100), doji(99)]),
    # 3) 中峰与右肩齐平: b.mid == c.mid (101==101), 不 > 101 -> False
    ("up", [doji(99), doji(101), doji(101)]),
    # 4) 底部: 中谷与左肩齐平 (20==20), 不 < 20 -> False
    ("down", [doji(20), doji(20), doji(22)]),
]


def run():
    pos_hit = sum(1 for t, b in POS if detect(b, trend=t))
    neg_hit = sum(1 for t, b in NEG if detect(b, trend=t))
    bnd_hit = sum(1 for t, b in BOUNDARY if detect(b, trend=t))

    # 趋势门控: 几何完美的顶部三星, 喂非 up 趋势必须拒 (方向语义铁律)
    geom = POS[0][1]
    trend_block = (not detect(geom, trend="flat")) and (not detect(geom, trend=None))

    for i, (t, b) in enumerate(POS):
        assert detect(b, trend=t), f"POS[{i}] 漏报 (应命中, trend={t})"
    for i, (t, b) in enumerate(NEG):
        assert not detect(b, trend=t), f"NEG[{i}] 误报 (不应命中, trend={t})"
    for i, (t, b) in enumerate(BOUNDARY):
        assert not detect(b, trend=t), f"BOUNDARY[{i}] 误报 (阈值边界应拒, trend={t})"
    assert trend_block, "趋势门控失效: 无趋势竟命中"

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
