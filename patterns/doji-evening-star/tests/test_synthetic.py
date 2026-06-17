# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 三元组
[OUTPUT]: 合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与全绿与否
[POS]: doji-evening-star 第二层验证的合成层; 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型十字黄昏星): 长阳 → 向上跳空十字线 → 阴线深扎第一根
#    a: 长阳, body_r >= 0.60;  b: 十字线 body_r <= 0.10 且跳空于 a.c 之上;
#    c: 阴线, c.c < a.mid
# ============================================================================
POS = [
    # 经典: a长阳[100->110], b向上跳空十字[112开≈收], c阴线收102 (< a.mid=105)
    [bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.05), bar(111, 111.5, 101.5, 102)],
    # 双向跳空理想形 (近弃婴顶), 十字实体几乎为零
    [bar(50, 60.2, 49.8, 60), bar(62, 63.5, 61, 62.0), bar(58.5, 59, 51, 52)],
    # 十字线为极微阴 (开略高于收), 颜色无关; c 收盘恰好深扎过半
    [bar(20, 26.1, 19.9, 26), bar(27, 27.6, 26.6, 26.97), bar(25.5, 25.8, 22, 22.3)],
    # 高价股量级, 验证比值跨股通用; 十字 body_r 远小于 0.10
    [bar(1800, 1862, 1795, 1860), bar(1880, 1895, 1872, 1880.5), bar(1865, 1870, 1818, 1820)],
]

# ============================================================================
#  负例 (随机 / 相似但违反单一要件)
# ============================================================================
NEG = [
    # 1) 第三根为阳线 (c 非阴) — 缺反转
    [bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.05), bar(102, 108, 101.5, 107)],
    # 2) 第一根为阴线 (a 非长阳) — 母线方向错
    [bar(110, 110.5, 99.5, 100), bar(101.5, 103, 101, 102), bar(101, 101.5, 92, 93)],
    # 3) 中间无跳空 (十字实体低点与 a 收盘重叠, gap_up 失败)
    [bar(100, 110.5, 99.5, 110), bar(108.5, 110, 107, 108.55), bar(108, 108.5, 99, 100)],
    # 4) 中间是小实体但非十字 (body_r≈0.30 > 0.10) — 这是常规黄昏星, 非十字版
    [bar(100, 110.5, 99.5, 110), bar(112, 114, 111, 113.2), bar(112, 112.5, 100, 101)],
    # 5) 中间是大实体 (b 非十字)
    [bar(100, 110.5, 99.5, 110), bar(112, 123, 111.5, 122), bar(120, 121, 100, 101)],
    # 6) c 收盘未扎过 a 中点 (c.c=106 > a.mid=105, 深度不足)
    [bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.05), bar(111, 111.5, 105.5, 106)],
    # 7) 纯随机三阳推进, 无星无反转
    [bar(30, 33, 29.8, 32.5), bar(32.6, 35, 32.4, 34.5), bar(34.6, 37, 34.4, 36.5)],
    # 8) 镜像十字启明星 (长阴→跳空下十字→长阳) 喂给黄昏星, 必须拒
    [bar(110, 110.5, 99.5, 100), bar(98, 99, 96.5, 98.05), bar(98, 108.5, 97.5, 108)],
]

# ============================================================================
#  边界例: 刚好卡在阈值上 → 按判别式严格性裁定
# ============================================================================
BOUNDARY = [
    # 1) b 实体比恰等于 DOJI_BODY_R(0.10): rng=10, body=1.0 -> 0.10, 用 <= 故命中(True)
    #    a.mid=105, c.c=102<105; gap_up: min(b)=111>110 ✓
    [bar(100, 110.5, 99.5, 110), bar(111.5, 116, 106, 112.5), bar(111, 111.5, 102, 102)],
    # 2) b 实体比略超 DOJI_BODY_R(0.11 > 0.10) -> 出局(False): rng=10, body=1.1
    [bar(100, 110.5, 99.5, 110), bar(111.5, 116, 106, 112.6), bar(111, 111.5, 102, 102)],
    # 3) a 实体比恰好略低于 LONG_BODY_R(0.60): rng=20, body=11.8 -> 0.59 -> False
    [bar(100, 110, 90, 111.8), bar(113.5, 114.5, 112.5, 113.55), bar(112, 112.5, 102, 103)],
    # 4) gap_up 临界: b 实体低点恰等于 a.c(110), min=110 不 > 110 -> False
    [bar(100, 110.5, 99.5, 110), bar(110, 112, 108, 110.05), bar(110.5, 111, 101, 102)],
    # 5) 深度临界: c.c 恰等于 a.mid(105), 不 < 105 -> False
    [bar(100, 110.5, 99.5, 110), bar(112, 113.5, 110.8, 112.05), bar(111, 111.5, 104.5, 105)],
]

# 边界例的期望真值 (与索引对应)
BOUNDARY_EXPECT = [True, False, False, False, False]


def run():
    pos_hit = sum(1 for b in POS if detect(b, trend="up"))
    neg_hit = sum(1 for b in NEG if detect(b, trend="up"))

    # 趋势门控: 即便几何完美, 非上升趋势必须拒 (方向语义铁律)
    trend_block = (not detect(POS[0], trend="down")
                   and not detect(POS[0], trend="flat")
                   and not detect(POS[0], trend=None))

    # 正例必须全中
    for i, b in enumerate(POS):
        assert detect(b, trend="up"), f"POS[{i}] 漏报 (应命中)"
    # 负例必须全拒
    for i, b in enumerate(NEG):
        assert not detect(b, trend="up"), f"NEG[{i}] 误报 (应拒绝)"
    # 边界例按预期真值裁定
    for i, (b, exp) in enumerate(zip(BOUNDARY, BOUNDARY_EXPECT)):
        assert detect(b, trend="up") == exp, f"BOUNDARY[{i}] 期望 {exp}"
    # 趋势门控必须生效
    assert trend_block, "趋势门控失效: 非上升趋势竟然命中"

    print(f"POS {pos_hit}/{len(POS)} NEG {len(NEG) - neg_hit}/{len(NEG)}")
    print(f"BOUNDARY {sum(1 for (b, e) in zip(BOUNDARY, BOUNDARY_EXPECT) if detect(b, trend='up') == e)}/{len(BOUNDARY)}")
    print("trend-gate OK" if trend_block else "trend-gate FAIL")


if __name__ == "__main__":
    try:
        run()
        print("ALL GREEN")
        sys.exit(0)
    except AssertionError as e:
        print(f"FAILED: {e}")
        sys.exit(1)
