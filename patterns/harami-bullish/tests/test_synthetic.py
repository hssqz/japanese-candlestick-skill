# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例 + 趋势门控断言; __main__ 打印 POS/NEG 计数与 ALL GREEN/FAILED
[POS]: harami-bullish 第二层验证的合成测试; GATED 闸门 = 正例100%命中 且 负例0误报
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例 (教科书典型: 下降趋势 + 长黑母线 + 小实体子线被实体包纳) ──
POS = [
    # 母黑(100->90, body_r=1.0), 子白小实体(93->96)含于[90,100]; 影线可超出母线范围
    # B: h=103,l=83 → rng=20, body=3, body_r=0.15 <= 0.34; 实体[93,96]含于a.[90,100]
    ("母黑子白·标准孕线", [bar(100, 100, 89, 90), bar(93, 103, 83, 96)], "down"),
    # 母黑长实体(body_r=0.8), 子黑小实体(95->93)含于[90,100]
    ("母黑子黑·同色孕线", [bar(100, 101, 89, 90), bar(95, 99, 88, 93)], "down"),
    # 子线影线超出母线低点(low=85<90)仍属孕线(影线可超)
    ("子影超母低·影线放宽", [bar(100, 100, 90, 90), bar(94, 97, 85, 96)], "down"),
    # 子线收缩为接近十字(small body), 实体含于母线
    ("子近十字·极小实体", [bar(100, 100, 88, 90), bar(95, 98, 91, 95.5)], "down"),
]

# ── 负例 (相似但违反单一要件) ──
NEG = [
    # 母线非长黑(短实体 body_r 小): 违反长黑母线
    ("母线非长黑", [bar(96, 100, 89, 94), bar(94, 97, 92, 95)], "down"),
    # 母线是阳线: 违反"黑"
    ("母线为阳", [bar(90, 100, 89, 100), bar(94, 97, 92, 95)], "down"),
    # 子线实体超出母线上沿(c=102>100): 违反母包子
    ("子实体超母上沿", [bar(100, 102, 89, 90), bar(95, 103, 94, 102)], "down"),
    # 子线实体超出母线下沿(c=88<90): 违反母包子
    ("子实体超母下沿", [bar(100, 100, 85, 90), bar(95, 99, 84, 88)], "down"),
    # 子线大实体(body_r>SMALL): 不是"小"实体 -> 吞没/普通,非孕线
    ("子线大实体", [bar(100, 100, 60, 62), bar(98, 99, 64, 65)], "down"),
    # 趋势为上升: 方向门控否决(看涨孕线只在下降底部)
    ("趋势上升门控", [bar(100, 100, 89, 90), bar(93, 97, 92, 96)], "up"),
    # 趋势横盘: 方向门控否决
    ("趋势横盘门控", [bar(100, 100, 89, 90), bar(93, 97, 92, 96)], "flat"),
    # trend=None: 方向语义形态无趋势上下文,拒绝
    ("无趋势上下文", [bar(100, 100, 89, 90), bar(93, 97, 92, 96)], None),
]

# ── 边界例 (阈值临界) ──
BOUNDARY = [
    # 母线 body_r 恰好 == LONG_BODY_R(0.60): 含于"长黑"(>=) -> 正例
    # rng=10, body=6 -> body_r=0.60
    ("母 body_r==0.60 临界", [bar(100, 102, 92, 94), bar(96, 100, 92, 97)], "down", True),
    # 子线实体上沿恰好 == 母线开市价(100): 边界含纳(<=) -> 正例
    ("子上沿==母上沿临界", [bar(100, 100, 88, 90), bar(98, 101, 91, 100)], "down", True),
    # 子 body_r 恰好 == SMALL_BODY_R(0.34): <= 通过 -> 正例
    # A: o=200,h=200,l=120,c=140 → 长黑,body_r=0.75; B: o=160,h=185,l=135,c=177 → rng=50,body=17,body_r=17/50=0.34(精确)
    # b_lo=160≥140(a_lo) b_hi=177≤200(a_hi) → 含于母实体; 规则 b[body_r] > 0.34 = False → 通过
    ("子 body_r==0.34 临界", [bar(200, 200, 120, 140), bar(160, 185, 135, 177)], "down", True),
]


def run():
    pos_hit = sum(1 for _, b, t in POS if detect(b, trend=t))
    neg_ok = sum(1 for _, b, t in NEG if not detect(b, trend=t))
    bnd_ok = 0
    for name, b, t, exp in BOUNDARY:
        got = detect(b, trend=t)
        assert got == exp, f"BOUNDARY FAIL [{name}] expected {exp} got {got}"
        bnd_ok += 1

    for name, b, t in POS:
        assert detect(b, trend=t), f"POS FAIL [{name}]"
    for name, b, t in NEG:
        assert not detect(b, trend=t), f"NEG FAIL [{name}]"

    print(f"POS {pos_hit}/{len(POS)} NEG {neg_ok}/{len(NEG)} BOUNDARY {bnd_ok}/{len(BOUNDARY)}")
    ok = pos_hit == len(POS) and neg_ok == len(NEG) and bnd_ok == len(BOUNDARY)
    print("ALL GREEN" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
