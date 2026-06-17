# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 三元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: three-black-crows 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 阈值参照 (thresholds.py): SMALL_BODY_R=0.34 (实体下界), LONG_SHADOW_R=0.30 (下影上界)
# ============================================================================
#  正例 (教科书典型三只乌鸦):
#    连续三根黑(阴)蜡烛, 实体显著、收盘依次下降且贴近各自最低,
#    后两根开市落在前一根实体内(o<=prev.o)。
# ============================================================================
POS = [
    # 经典: 开市价都落在前根实体内 [a:110->100.5][b:108->97][c:103->92], 下影极小
    [bar(110, 110.5, 100, 100.5), bar(108, 108.5, 96.5, 97), bar(103, 103.5, 91.5, 92)],
    # 高价股量级(茅台级), 验证比值跨股通用
    [bar(1860, 1862, 1800, 1801), bar(1850, 1852, 1770, 1771), bar(1820, 1822, 1740, 1741)],
    # 更疲软变体: 后两根开市价低于前一根收盘(向下跳空), o<=prev.o 仍成立
    [bar(60, 60.3, 54, 54.2), bar(53, 53.2, 47, 47.1), bar(46, 46.2, 40, 40.1)],
    # 带上影(高开冲高回落)且下影中等(仍<0.30)但收盘仍处低位, 下降阵列完整
    [bar(50, 52, 44.5, 45), bar(48, 50, 41, 41.6), bar(44, 46, 37.5, 38.3)],
]

# ============================================================================
#  负例 (随机 / 相似但不满足某一要件)
# ============================================================================
NEG = [
    # 1) 第二根为阳线 (非全阴) — 阵列断裂
    [bar(110, 110.5, 100, 100.5), bar(98, 105, 97.5, 104), bar(103, 103.5, 91.5, 92)],
    # 2) 收盘未依次下降 (b.c=101 > a.c=100.5) — 非"依次下降"
    [bar(110, 110.5, 100, 100.5), bar(109, 109.5, 100.8, 101), bar(100, 100.5, 90, 91)],
    # 3) 第三根收盘远离最低(长下影, lower_r 大于 0.30) — 非"收在最低附近"
    [bar(110, 110.5, 100, 100.5), bar(108, 108.5, 96.5, 97), bar(103, 103.5, 85, 95)],
    # 4) 第二根高开破坏阵列(o=112 > a.o=110, 跳空高开) — 非"开在前实体内"
    [bar(110, 110.5, 100, 100.5), bar(112, 112.5, 99, 99.5), bar(101, 101.5, 91, 91.5)],
    # 5) 实体太小(十字/小实体, body_r < SMALL_BODY_R) — 非"实体显著的黑蜡烛"
    [bar(110, 116, 104, 108), bar(107, 113, 101, 105), bar(104, 110, 98, 102)],
    # 6) 纯随机三阳推进(白三兵), 必须拒
    [bar(30, 33, 29.8, 32.5), bar(32, 35, 31.8, 34.5), bar(34, 37, 33.8, 36.5)],
    # 7) 三长阳依次上升(白三兵)误喂三乌鸦, 必须拒
    [bar(100, 110.5, 99.5, 110), bar(105, 116, 104.5, 115), bar(110, 121, 109.5, 120)],
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False
# ============================================================================
BOUNDARY = [
    # 第三根 body_r 恰略低于 SMALL_BODY_R(0.34): rng=10, body=3.3 -> 0.33 < 0.34 → 出局
    # (下影 lower_r=0.10<0.30 与 step_down/open_in_body 均满足, 仅 body 一项触界)
    [bar(110, 110.5, 100, 100.5), bar(108, 108.5, 96.5, 97),
     bar(99.3, 105, 95, 96)],
    # 第三根 lower_r 恰等于 LONG_SHADOW_R(0.30): rng=10,lower=3.0 -> 0.30, 用 < 严格 → 出局
    [bar(110, 110.5, 100, 100.5), bar(108, 108.5, 96.5, 97),
     bar(99, 100, 90, 93)],
    # step_down 临界: b.c == a.c (100.5), 不 < → 出局
    [bar(110, 110.5, 100, 100.5), bar(109, 109.5, 100, 100.5),
     bar(100, 100, 90, 90.5)],
    # open_in_body 临界违背: c.o 恰高于 b.o 一点点(b.o=108,c.o=108.01) → 出局
    [bar(110, 110.5, 100, 100.5), bar(108, 108.5, 97.5, 98),
     bar(108.01, 108.5, 91, 91.5)],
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
