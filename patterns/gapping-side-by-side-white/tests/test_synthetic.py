# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自带合成 OHLC 正反例
[OUTPUT]: 合成验证脚本; __main__ 打印 "POS x/x NEG y/y" + ALL GREEN/FAILED, 全绿 exit 0
[POS]: gapping-side-by-side-white 第二层验证的合成层; 真实抽样在 verify-report.md 落盘
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── a: 窗口前基准线; b: 第一根白(跳空于a之上); c: 第二根白(与b并列) ──
# 典型: a 收于 ~100(高102), b 跳空到 105 开、110 收(低104>a.h=102), c 与 b 并列同开同长

# 正例 1: 教科书原型 — 向上窗口(b.l=104>a.h=102), 两白等长等开, 窗口未补
POS_TEXTBOOK = [bar(101, 102, 100, 101.5),
                bar(105, 110.5, 104, 110),
                bar(105, 110.5, 104.2, 110)]

# 正例 2: 实体大小略差(比 0.7>0.5)、开市价略错(<1%) 仍判正
POS_SIZE_DIFF = [bar(50, 51, 49, 50.5),
                 bar(54, 60.5, 53.5, 60),     # body=6
                 bar(54.3, 58.5, 53.8, 58.5)] # body=4.2, 比=0.7, 开差0.3/54<1%

# 正例 3: 高价股, 窗口小但影线确实不重叠
POS_HIGH_PX = [bar(200, 201, 199, 200.8),
               bar(202, 210, 201.5, 209),     # b.l=201.5 > a.h=201
               bar(202.1, 209.5, 201.6, 208.8)]

# 边界正例: 实体比恰好=0.50, 开市差恰好=1%, b.l 恰好略高于 a.h
POS_BOUNDARY = [bar(100, 102, 99, 101),
                bar(105, 113, 102.001, 113),  # body=8, b.l=102.001>a.h=102
                bar(106.05, 110.05, 102.2, 110.05)]  # body=4=0.5*8; 开差1.05/105=1.0%

# 负例 1: 无窗口 — b 影线与 a 重叠 (b.l=101 <= a.h=102)
NEG_NO_WINDOW = [bar(101, 102, 100, 101.5),
                 bar(101.5, 110, 101, 110),
                 bar(101.6, 110, 101.2, 110)]

# 负例 2: 第二根为黑线 (违反 both_white)
NEG_C_BLACK = [bar(101, 102, 100, 101.5),
               bar(105, 110.5, 104, 110),
               bar(110, 110.5, 104.2, 105)]  # c 开高收低 = 黑

# 负例 3: 大小不相当 — c 实体仅为 b 的 0.3 倍
NEG_SIZE = [bar(101, 102, 100, 101.5),
            bar(105, 110.5, 104, 110),       # body=5
            bar(105, 107, 104.2, 106.5)]     # body=1.5, 比=0.3<0.5

# 负例 4: 开市价不并列 — c 开高出 b 开 3%
NEG_OPEN = [bar(101, 102, 100, 101.5),
            bar(105, 110.5, 104, 110),
            bar(108.2, 113.2, 107.2, 113.2)] # 开差3.2/105≈3%>1%

# 负例 5: 窗口已被回补 — c.l 扎回 a.h 之下 (c.l=101.5 < a.h=102)
NEG_FILLED = [bar(101, 102, 100, 101.5),
              bar(105, 110.5, 104, 110),
              bar(105, 110.5, 101.5, 110)]   # c.l=101.5 进了窗口

# 趋势门控: 与正例完全相同的 K 线, 但趋势非 up → 必须拒绝
GATE_BARS = POS_TEXTBOOK


def run():
    pos = [
        ("textbook",  POS_TEXTBOOK),
        ("size_diff", POS_SIZE_DIFF),
        ("high_px",   POS_HIGH_PX),
        ("boundary",  POS_BOUNDARY),
    ]
    neg = [
        ("no_window", NEG_NO_WINDOW),
        ("c_black",   NEG_C_BLACK),
        ("size",      NEG_SIZE),
        ("open",      NEG_OPEN),
        ("filled",    NEG_FILLED),
    ]

    p_hit = 0
    for name, bars in pos:
        ok = detect(bars, trend="up")
        assert ok, f"POS[{name}] expected True, got False"
        p_hit += 1

    n_ok = 0
    for name, bars in neg:
        bad = detect(bars, trend="up")
        assert not bad, f"NEG[{name}] expected False, got True"
        n_ok += 1

    # 趋势门控: 形态成立但趋势不符 → 拒绝
    assert not detect(GATE_BARS, trend="down"), "GATE[down] expected False"
    assert not detect(GATE_BARS, trend="flat"), "GATE[flat] expected False"
    assert not detect(GATE_BARS, trend=None),   "GATE[None] expected False"

    print(f"POS {p_hit}/{len(pos)} NEG {n_ok}/{len(neg)}")
    return p_hit == len(pos) and n_ok == len(neg)


if __name__ == "__main__":
    try:
        green = run()
    except AssertionError as e:
        print("FAILED:", e)
        sys.exit(1)
    print("ALL GREEN" if green else "FAILED")
    sys.exit(0 if green else 1)
