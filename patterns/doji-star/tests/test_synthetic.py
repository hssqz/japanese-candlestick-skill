# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 二元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: doji-star 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 携带趋势语义的样本: (bars, trend)
# ============================================================================
#  正例 (教科书典型十字星): 较大趋势蜡烛 → 跳空的十字 (开≈收)
#    顶部(up): 长阳后, 十字向上跳空于 a.c 之上
#    底部(down): 长阴后, 十字向下跳空于 a.c 之下 ("雨滴")
# ============================================================================
POS = [
    # 顶部: a 长阳[100->110], b 十字向上跳空 o=c≈112 (body_r≈0)
    ([bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.1)], "up"),
    # 顶部: 十字带长上下影线(长腿十字), 实体仍极小, 整体高于 a.c
    ([bar(50, 60.2, 49.8, 60), bar(62, 65, 59.5, 62.05)], "up"),
    # 底部("雨滴"): a 长阴[110->100], b 十字向下跳空 o=c≈98
    ([bar(110, 110.5, 99.5, 100), bar(98, 99.2, 96.5, 97.95)], "down"),
    # 底部: 十字为墓碑形(长上影), 实体极小, 整体低于 a.c
    ([bar(30, 30.5, 23.8, 24), bar(22, 25, 21.8, 22.05)], "down"),
    # 高价股量级, 验证比值跨股通用 (顶部)
    ([bar(1800, 1862, 1795, 1860), bar(1880, 1895, 1875, 1881)], "up"),
    # a 为阴线但处于上升趋势中也算"较大蜡烛"(颜色不参与) — 十字须跳过整个 a 实体上沿
    ([bar(110, 111, 99.5, 100.5), bar(112, 113.5, 111.5, 112.05)], "up"),
]

# ============================================================================
#  负例 (随机 / 相似但缺一要件)
# ============================================================================
NEG = [
    # 1) b 不是十字 (大实体小阳), 只是普通星线 → 非 doji
    ([bar(100, 110.5, 99.5, 110), bar(112, 116, 111.5, 115.5)], "up"),
    # 2) 无跳空: 十字实体落在 a 收盘之下/重叠 (up 但十字 o=c=108 < a.c=110)
    ([bar(100, 110.5, 99.5, 110), bar(108, 109.5, 106.5, 108.05)], "up"),
    # 3) a 自身也是十字 (body_r 太小, 非"较大蜡烛")
    ([bar(100, 110, 99, 100.3), bar(112, 113, 111, 112.05)], "up"),
    # 4) 无趋势 (flat): 几何成立也应拒
    ([bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.1)], "flat"),
    # 5) 方向反: 下降趋势却向上跳空 (down 但十字在 a.c 之上, gap 方向不符)
    ([bar(110, 110.5, 99.5, 100), bar(102, 103.5, 101, 102.05)], "down"),
    # 6) 方向反: 上升趋势却向下跳空 (up 但十字在 a.c 之下)
    ([bar(100, 110.5, 99.5, 110), bar(98, 99.5, 96.5, 98.05)], "up"),
    # 7) 纯随机推进, b 为普通阳线无十字
    ([bar(30, 33, 29.8, 32.5), bar(33, 35, 32.8, 34.5)], "up"),
    # 8) trend=None 显式: 必须拒
    ([bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.1)], None),
    # 9) 仅高于 a 收盘但仍与 a 阴实体重叠: 是普通十字, 不是十字星
    ([bar(110, 111, 99.5, 100.5), bar(103, 104.5, 101.5, 103.05)], "up"),
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # b 实体比恰等于 DOJI_BODY_R(0.10): rng=10, body=1.0 -> 0.10, 用 < 严格 → 出局
    ([bar(100, 110.5, 99.5, 110), bar(112, 117, 107, 113.0)], "up"),
    # a 实体比恰低于 SMALL_BODY_R(0.34): rng=20, body=6.7 -> 0.335 < 0.34 → a 不够大
    ([bar(100, 110, 90, 106.7), bar(112, 113.5, 110.8, 112.05)], "up"),
    # gap 临界(up): 十字实体低点恰等于 a.c(110), min(b.o,b.c)=110 不 > 110 → False
    ([bar(100, 110.5, 99.5, 110), bar(110, 112, 108, 110.0)], "up"),
    # gap 临界(down): 十字实体高点恰等于 a.c(100), max(b.o,b.c)=100 不 < 100 → False
    ([bar(110, 110.5, 99.5, 100), bar(100, 102, 98, 100.0)], "down"),
]


def run():
    pos_hit = sum(1 for b, t in POS if detect(b, trend=t))
    neg_hit = sum(1 for b, t in NEG if detect(b, trend=t))
    bnd_hit = sum(1 for b, t in BOUNDARY if detect(b, trend=t))

    # 趋势门控: 几何完美的正例[0]在 flat/None 下必须拒 (方向语义铁律)
    geo = POS[0][0]
    trend_block = not detect(geo, trend="flat") and not detect(geo, trend=None)

    for i, (b, t) in enumerate(POS):
        assert detect(b, trend=t), f"POS[{i}] 漏报 (应命中)"
    for i, (b, t) in enumerate(NEG):
        assert not detect(b, trend=t), f"NEG[{i}] 误报 (不应命中)"
    for i, (b, t) in enumerate(BOUNDARY):
        assert not detect(b, trend=t), f"BOUNDARY[{i}] 误报 (阈值边界应拒)"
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
