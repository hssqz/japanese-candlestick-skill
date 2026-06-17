# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 三元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: three-white-soldiers 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 阈值参照 (thresholds.py): SMALL_BODY_R=0.34 (实体下界), LONG_SHADOW_R=0.30 (上影上界)
# ============================================================================
#  正例 (教科书典型红三兵/白三兵):
#    连续三根白(阳)蜡烛, 实体显著、收盘依次上升且贴近各自最高,
#    后两根开市落在前一根实体内(o>=prev.o)。
# ============================================================================
POS = [
    # 经典: 开市价都落在前根实体内 [a:100->109.5][b:105->114.5][c:110->119.5], 上影极小
    [bar(100, 110, 99.5, 109.5), bar(105, 115, 104.5, 114.5), bar(110, 120, 109.5, 119.5)],
    # 高价股量级(茅台级), 验证比值跨股通用
    [bar(1800, 1862, 1798, 1860), bar(1830, 1892, 1828, 1890), bar(1860, 1922, 1858, 1920)],
    # 稳健渐进变体: 后两根略高开但仍贴近前收盘, 且影线重叠, 不形成上升窗口
    [bar(40, 46.2, 39.8, 46), bar(46.1, 52.2, 45.8, 52), bar(52.1, 58.2, 51.8, 58)],
    # 带下影(低开走高)且上影中等(仍<0.30)但收盘仍处高位, 上升阵列完整
    [bar(45, 52, 44, 51.5), bar(48, 55, 47, 54.4), bar(52, 59, 51, 58.3)],
]

# ============================================================================
#  负例 (随机 / 相似但不满足某一要件)
# ============================================================================
NEG = [
    # 1) 第二根为阴线 (非全阳) — 阵列断裂
    [bar(100, 110, 99.5, 109.5), bar(112, 113, 105, 106), bar(110, 120, 109.5, 119.5)],
    # 2) 收盘未依次上升 (b.c=108.5 < a.c=109.5) — 非"依次上升"
    [bar(100, 110, 99.5, 109.5), bar(101, 109, 100.5, 108.5), bar(110, 120, 109.5, 119.5)],
    # 3) 第三根收盘远离最高(长上影, upper_r 大于 0.30) — 非"收在最高附近"
    [bar(100, 110, 99.5, 109.5), bar(105, 115, 104.5, 114.5), bar(110, 130, 109.5, 120)],
    # 4) 第二根低开破坏阵列(o=98 < a.o=100, 跳空低开) — 非"开在前实体内"
    [bar(100, 110, 99.5, 109.5), bar(98, 108, 97.5, 107.5), bar(108, 118, 107.5, 117.5)],
    # 5) 实体太小(十字/小实体, body_r < SMALL_BODY_R) — 非"实体显著的白蜡烛"
    [bar(100, 112, 96, 104), bar(103, 115, 99, 107), bar(106, 118, 102, 110)],
    # 6) 纯随机三阴推进(三只乌鸦), 必须拒
    [bar(36, 36.2, 32, 32.5), bar(34, 34.2, 30, 30.5), bar(32, 32.2, 28, 28.5)],
    # 7) 三长阴依次下降(三只乌鸦)误喂白三兵, 必须拒
    [bar(120, 121, 109.5, 110), bar(115, 116, 104.5, 105), bar(110, 111, 99.5, 100)],
    # 8) 三连阳但后两根形成完整上升窗口: 应交给 rising-window / gap 类, 不是白三兵
    [bar(40, 46.2, 39.8, 46), bar(47, 53.2, 46.8, 53), bar(54, 60.2, 53.8, 60)],
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # 第三根 body_r 恰略低于 SMALL_BODY_R(0.34): rng=10, body=3.3 -> 0.33 < 0.34 → 出局
    # (上影 upper_r=0.10<0.30 与 step_up/open_in_body 均满足, 仅 body 一项触界)
    [bar(100, 110, 99.5, 109.5), bar(105, 115, 104.5, 114.5),
     bar(110.7, 115, 105, 114)],
    # 第三根 upper_r 恰等于 LONG_SHADOW_R(0.30): rng=10,upper=3.0 -> 0.30, 用 < 严格 → 出局
    [bar(100, 110, 99.5, 109.5), bar(105, 115, 104.5, 114.5),
     bar(111, 120, 110, 117)],
    # step_up 临界: b.c == a.c (109.5), 不 < → 出局
    [bar(100, 110, 99.5, 109.5), bar(101, 110, 100.5, 109.5),
     bar(110, 120, 110, 119.5)],
    # open_in_body 临界违背: c.o 恰低于 b.o 一点点(b.o=105,c.o=104.99) → 出局
    [bar(100, 110, 99.5, 109.5), bar(105, 113, 104.5, 112),
     bar(104.99, 120, 104, 119.5)],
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
