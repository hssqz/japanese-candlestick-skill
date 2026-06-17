# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自带合成 OHLC 正/负/边界例
[OUTPUT]: __main__ 跑全部断言, 打印 "POS x/x NEG y/y" + "ALL GREEN"/"FAILED", 全绿 exit 0
[POS]: abandoned-baby-top 的合成验证; GATED 闸门: 正例须 100% 命中, 负例须 0 误报
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 上升趋势 + 长白 + 跳空孤岛十字 + 跳空长黑
#  价格层级安排: 长白顶 a.h=110, 十字孤岛全悬于上 (b.l=112 > 110, 双侧缺口),
#  长黑落回 a 实体内部且整体在十字之下 (c.h=109 < b.l=112)。
# ============================================================================
POS = [
    # 典型: a长白[100->109,影线到110], b十字悬空[114开≈收, l=112>max(110,109)], c长黑跳空回扎
    ("textbook",
     [bar(100, 110, 99, 109),     # a: body_r=9/11=0.82 长白
      bar(114, 116, 112, 114.2),  # b: body=0.2 全幅4 body_r=0.05 十字; l=112 > 110 且 > 109
      bar(109, 109, 100, 101)]),  # c: body=8/9=0.89 长黑; h=109 < b.l=112 下跳空
    # 十字带细影但仍孤立: b 上下影各 1, body 0
    ("doji_with_tiny_shadows",
     [bar(50, 56, 49, 55.5),      # a: body=5.5/7=0.79 长白, h=56
      bar(60, 61, 59, 60),        # b: body=0 十字; l=59 > 56 且 > 57
      bar(57, 57, 50, 51)]),      # c: body=6/7=0.86 长黑; h=57 < 59
    # 第三根更深扎入: c 收在 a 开市附近
    ("deep_black",
     [bar(20, 25, 19.5, 24.8),    # a: body=4.8/5.5=0.87 长白 h=25
      bar(28, 29, 27, 27.9),      # b: body=0.1/2=0.05 十字 l=27 > 25 且 > 24
      bar(24, 24, 20, 20.3)]),    # c: body=3.7/4=0.93 长黑 h=24 < 27
]


# ============================================================================
#  负例 (相似但违反单一要件)
# ============================================================================
NEG = [
    # 1. 无趋势 (flat): 形态完整但不在涨势 → 顶部反转不成立 (趋势门控)
    ("no_uptrend",
     [bar(100, 110, 99, 109), bar(114, 116, 112, 114.2), bar(109, 109, 100, 101)],
     "flat"),
    # 2. 第2根非十字 (大实体, body_r 大) → 普通黄昏星/弃婴底, 非弃婴顶
    ("b_not_doji",
     [bar(100, 110, 99, 109),
      bar(112, 117, 111.5, 116.5),  # body=4.5/5.5=0.82 长实体, 非十字
      bar(109, 109, 100, 101)]),
    # 3. 第1根缺口被填 (b.l 触及 a.h): b.l=110 == a.h=110 → 非"严格跳空", 影线相接触
    ("no_gap_up_touch",
     [bar(100, 110, 99, 109),
      bar(112, 114, 110, 112.2),    # l=110 == a.h=110 贴边 → 不算孤岛
      bar(108, 108, 100, 101)]),
    # 4. 第3根缺口被填 (c.h 触及 b.l): c.h=112 == b.l=112 → 下侧影线相接触
    ("no_gap_down_touch",
     [bar(100, 110, 99, 109),
      bar(114, 116, 112, 114.2),
      bar(112, 112, 103, 104)]),    # h=112 == b.l=112 贴边 → 下跳空不成立
    # 5. 第3根是白线 (bull) → 未证实顶部, 不是看跌完成
    ("c_is_white",
     [bar(100, 110, 99, 109),
      bar(114, 116, 112, 114),
      bar(101, 109.5, 100, 109)]),  # c: close>open 白线, 即便孤岛也非弃婴顶
    # 6. 第1根是黑线 → 上升趋势中的延续应为白线, 黑线不符
    ("a_is_black",
     [bar(110, 111, 99, 100),       # a: close<open 黑线
      bar(114, 116, 112, 114.2),
      bar(109, 109, 100, 101)]),
    # 7. 第3根实体太小 (非长黑) → 顶部"证实"力度不足
    ("c_too_short",
     [bar(100, 110, 99, 109),
      bar(114, 116, 112, 114.2),
      bar(106, 108, 104, 105.4)]),  # body=0.6/4=0.15 短黑
]


# ============================================================================
#  边界例 (阈值临界)
# ============================================================================
BOUND_POS = [
    # b 十字恰在 DOJI_BODY_R 临界内侧: body=0.39 rng=4 body_r=0.0975 < 0.10
    ("doji_just_inside",
     [bar(100, 110, 99, 109),
      bar(114, 116, 112, 114.39),   # rng=4 body=0.39 body_r=0.0975 < DOJI_BODY_R=0.10
      bar(109, 109, 100, 101)]),
    # 缺口仅 1 分钱 (b.l=110.01 > a.h=110.00) 严格成立
    ("gap_hairline",
     [bar(100, 110, 99, 109),
      bar(113, 115, 110.01, 113.1),  # l=110.01 > a.h=110 且 > c.h=109
      bar(109, 109, 100, 101)]),
]

BOUND_NEG = [
    # b 十字恰在 DOJI_BODY_R 临界外侧: body_r=0.10 == 阈值 (严格 < 不含等于)
    ("doji_at_threshold",
     [bar(100, 110, 99, 109),
      bar(114, 116, 112, 114.4),     # rng=4 body=0.4 body_r=0.10 == DOJI_BODY_R → 排除
      bar(109, 109, 100, 101)]),
    # 缺口恰好为 0 (b.l == a.h) 严格 > 不含等于 → 影线相接触
    ("gap_zero",
     [bar(100, 110, 99, 109),
      bar(113, 115, 110, 113.1),     # l=110 == a.h=110 → isolated 不成立
      bar(109, 109, 100, 101)]),
]


def run():
    pos_cases = [(n, b, "up") for (n, b) in POS] + [(n, b, "up") for (n, b) in BOUND_POS]
    neg_cases = ([(n, b, t) for (n, b, t) in NEG_full()] +
                 [(n, b, "up") for (n, b) in BOUND_NEG])

    pos_hit = 0
    for name, bars, trend in pos_cases:
        got = detect(bars, trend=trend)
        assert got is True, f"[POS] {name} expected True got {got}"
        pos_hit += 1

    neg_ok = 0
    for name, bars, trend in neg_cases:
        got = detect(bars, trend=trend)
        assert got is False, f"[NEG] {name} expected False got {got}"
        neg_ok += 1

    print(f"POS {pos_hit}/{len(pos_cases)} NEG {neg_ok}/{len(neg_cases)}")
    return pos_hit == len(pos_cases) and neg_ok == len(neg_cases)


def NEG_full():
    # NEG 列表统一补 trend: 除显式给 trend 的 no_uptrend 外, 其余默认 up (隔离单一违反要件)
    out = []
    for item in NEG:
        if len(item) == 3:
            out.append(item)
        else:
            out.append((item[0], item[1], "up"))
    return out


if __name__ == "__main__":
    ok = run()
    print("ALL GREEN" if ok else "FAILED")
    sys.exit(0 if ok else 1)
