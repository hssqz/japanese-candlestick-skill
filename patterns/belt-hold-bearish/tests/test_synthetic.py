# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 正/负/边界例
[OUTPUT]: 可执行测试, __main__ 打印 "POS x/x NEG y/y" 与是否全绿
[POS]: belt-hold-bearish 第二层合成验证; 正例=教科书开盘光头长阴线, 负例=相似但破要件
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例: 上涨趋势中, 开盘即最高的长阴线 (开盘光头阴线)
#    要件: trend='up' + bear + body_r>0.60 + upper_r<0.10
# ============================================================================
POS = [
    # 教科书典型: 开=高=100, 一路跌到 90, 无上影线
    #   rng=10, body=10, body_r=1.0, upper_r=0.0
    ("textbook 开盘光头长阴", [bar(100, 100, 90, 90)], "up"),
    # 开盘有极短上影 (距最高几个报价单位), 仍满足
    #   h=100.5 o=100 c=90 l=89.5 → rng=11, body=10, body_r=0.909, upper_r=0.045
    ("极短上影 长阴", [bar(100, 100.5, 89.5, 90)], "up"),
    # 实体占比刚好越过 0.60: rng=10, body=6.5 → body_r=0.65, upper_r=0.0(开=高)
    ("body_r=0.65 开=高", [bar(100, 100, 90, 93.5)], "up"),
    # 大幅长阴
    ("大长阴 50→40", [bar(50, 50, 40, 40)], "up"),
]

# ============================================================================
#  负例: 破任一要件 → 不应命中
# ============================================================================
NEG = [
    # 趋势不对 (down): 几何满足但方向语义不符 → 看涨捉腰带语境, 非本形态
    ("趋势down 同几何", [bar(100, 100, 90, 90)], "down"),
    ("趋势flat 同几何", [bar(100, 100, 90, 90)], "flat"),
    # 阳线 (看涨捉腰带, 镜像) — 颜色错
    ("阳线 开盘光脚", [bar(90, 100, 90, 100)], "up"),
    # 有显著上影线 (开盘非最高) — 破"开盘光头"
    #   o=95 h=100 l=85 c=85 → rng=15 upper=5 upper_r=0.333
    ("长上影 长阴", [bar(95, 100, 85, 85)], "up"),
    # 小实体 (十字/纺锤) — 破"长实体"
    #   o=100 h=100 l=90 c=97 → body_r=0.3
    ("小实体阴 开=高", [bar(100, 100, 90, 97)], "up"),
    # 随机噪声: 中庸阴线带上下影
    ("随机阴线", [bar(98, 101, 91, 94)], "up"),
    # 一字板退化 (rng=0): body_r=0, 应被长实体条件挡掉
    ("一字板", [bar(100, 100, 100, 100)], "up"),
    # 长度 != 1 (多根输入)
    ("两根输入", [bar(100, 100, 90, 90), bar(90, 91, 80, 81)], "up"),
    # trend=None 默认 (未提供方向)
    ("trend=None", [bar(100, 100, 90, 90)], None),
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须为 False (防阈值松动)
# ============================================================================
BND = [
    # body_r 恰为 0.60 (非严格 >, 不命中): rng=10 body=6 → 0.60
    ("body_r=0.60 临界", [bar(100, 100, 90, 94)], "up"),
    # upper_r 恰为 0.10 (非严格 <, 不命中): rng=10 upper=1 → 0.10, body=9 满足长
    #   h=100 o=99 l=90 c=90 → upper=1 rng=10 body=9 body_r=0.9 upper_r=0.10
    ("upper_r=0.10 临界", [bar(99, 100, 90, 90)], "up"),
]


def run(cases, want):
    hit = 0
    for name, bars, trend in cases:
        got = detect(bars, trend=trend)
        ok = (got == want)
        if ok:
            hit += 1
        else:
            print(f"  [FAIL] {name}: got={got} want={want}")
    return hit


if __name__ == "__main__":
    pos_hit = run(POS, True)
    neg_hit = run(NEG, False)
    bnd_hit = run(BND, False)
    npos, nneg, nbnd = len(POS), len(NEG), len(BND)
    # 边界例并入负例口径统计 (都应为 False)
    neg_all = neg_hit + bnd_hit
    nneg_all = nneg + nbnd
    print(f"POS {pos_hit}/{npos} NEG {neg_all}/{nneg_all}")
    all_green = (pos_hit == npos) and (neg_all == nneg_all)
    print("ALL GREEN" if all_green else "HAS FAILURES")
    sys.exit(0 if all_green else 1)
