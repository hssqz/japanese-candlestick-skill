# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 二元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: harami-cross 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 携带趋势语义的样本: (bars, trend)
# ============================================================================
#  正例 (教科书典型十字孕线): 很长趋势实体 → 含于其内的十字 (开≈收)
#    顶部(up): 长白(阳)母线, 十字实体落在母线实体区间内
#    底部(down): 长黑(阴)母线, 十字实体落在母线实体区间内
# ============================================================================
POS = [
    # 顶部: a 长阳 o=100 c=120 (body_r=1.0), b 十字 o=c≈110 含于[100,120]
    ([bar(100, 121, 99, 120), bar(110, 112, 108, 110.1)], "up"),
    # 顶部: a 长阳, b 十字带长上下影线(影线越出 a 高低点亦无妨, 只要实体被含)
    ([bar(50, 71, 49, 70), bar(60, 80, 40, 60.2)], "up"),
    # 底部: a 长阴 o=120 c=100 (body_r=1.0), b 十字 o=c≈110 含于[100,120]
    ([bar(120, 121, 99, 100), bar(110, 113, 107, 110.05)], "down"),
    # 底部: a 长阴, b 为接近母线下沿的十字(仍含纳)
    ([bar(30, 31, 9, 10), bar(12, 14, 11, 12.05)], "down"),
    # 高价股量级, 验证比值跨股通用 (顶部长白 + 含纳十字)
    ([bar(1800, 1902, 1798, 1900), bar(1850, 1860, 1840, 1850.5)], "up"),
    # 顶部: 十字实体恰贴近 a 实体上沿但仍在内 (o=c=119 含于[100,120])
    ([bar(100, 121, 99, 120), bar(119, 122, 117, 119.05)], "up"),
]

# ============================================================================
#  负例 (随机 / 相似但缺一要件)
# ============================================================================
NEG = [
    # 1) b 不是十字 (大实体小阳) → 普通孕线, 非十字孕线
    ([bar(100, 121, 99, 120), bar(112, 118, 105, 117)], "up"),
    # 2) 实体未含纳: 十字实体在 a 实体上沿之外 (o=c=125 > a_top=120) → 跳空形态(类doji-star)
    ([bar(100, 121, 99, 120), bar(125, 127, 123, 125.05)], "up"),
    # 3) a 非长实体 (body_r 太小, 母线不够长)
    ([bar(100, 130, 70, 105), bar(102, 104, 100, 102.05)], "up"),
    # 4) 颜色不符趋势: up 趋势但 a 为长阴 (跌色) → 非"高高的白实体"
    ([bar(120, 121, 99, 100), bar(110, 112, 108, 110.05)], "up"),
    # 5) 颜色不符趋势: down 趋势但 a 为长阳 (涨色)
    ([bar(100, 121, 99, 120), bar(110, 112, 108, 110.05)], "down"),
    # 6) 无趋势 (flat): 几何成立也应拒
    ([bar(100, 121, 99, 120), bar(110, 112, 108, 110.1)], "flat"),
    # 7) trend=None 显式: 必须拒
    ([bar(100, 121, 99, 120), bar(110, 112, 108, 110.1)], None),
    # 8) 实体半含纳: 十字下沿低于 a 实体下沿 (b_bot=98 < a_bot=100) → 越界, 非孕
    ([bar(100, 121, 99, 120), bar(99, 100, 96, 98.05)], "up"),
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # b 实体比恰等于 DOJI_BODY_R(0.10): rng=10, body=1.0 -> 0.10, 用 < 严格 → 出局
    ([bar(100, 121, 99, 120), bar(110, 115, 105, 111.0)], "up"),
    # a 实体比恰低于 LONG_BODY_R(0.60): rng=20, body=11.9 -> 0.595 < 0.60 → 母线不够长
    ([bar(100, 120, 100, 111.9), bar(105, 107, 103, 105.05)], "up"),
    # contain 临界: 十字实体上沿越界 a 实体上沿 1 分 (b_top=120.01 > a_top=120) → 出局
    ([bar(100, 121, 99, 120), bar(120.01, 122, 118, 120.06)], "up"),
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
    print("ALL GREEN" if all_green else "FAILED")
    return all_green


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
