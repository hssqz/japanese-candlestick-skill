# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造序列级 OHLC 价格序列
[OUTPUT]: 序列级合成正/负/边界例的 assert 套件; __main__ 打印 "POS x/x NEG y/y" 与 "ALL GREEN"
[POS]: three-mountains 第二层验证的合成层; 图形相 → 正例构造含三山的整段价格序列, 真实抽样在 verify-report.md 另附
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


def seg(prices):
    """把一串收盘价折成 OHLC 序列: high/low 紧贴收盘价曲线 (各加极薄影线),
       使 swing_highs(k=3) 的 high 列与收盘曲线的峰谷同构、峰点唯一。
       关键: high=close+eps、low=close-eps —— 不引用相邻开盘价, 避免峰侧出现并列等高
       (swing_highs 要求窗口内严格唯一最大, 等高会令真峰漏检)。"""
    bars = []
    for i, c in enumerate(prices):
        o = prices[i - 1] if i > 0 else c
        hi = c + 0.1
        lo = c - 0.1
        bars.append(bar(o, hi, lo, c))
    return bars


def ramp(a, b, steps):
    """线性从 a 到 b, steps 段 (返回 steps+1 个点的首项之外, 仅含 1..steps)。"""
    return [a + (b - a) * (i + 1) / steps for i in range(steps)]


def mountain(base, peak, up_steps, down_steps):
    """一座山: 自 base 升到 peak 再回到 base。返回价格点(不含起点 base)。"""
    return ramp(base, peak, up_steps) + ramp(peak, base, down_steps)


# ============================================================================
#  正例 (序列级): 含三座大致等高山峰 + 前置上涨 + 末峰回落
#  构造法: 起点低位 -> 长上涨抬到山脚 -> 三座山(峰间有真山谷) -> 末端回落确认
# ============================================================================
def three_mtn(p1, p2, p3, base=100.0, start=88.0, valley=97.0, tail_fall=True):
    pts = [start]
    pts += ramp(start, base, 5)                       # 前置长期上升 -> 山脚
    pts += mountain_to(base, p1, valley)              # 第一座山, 回落到 valley
    pts += mountain_to(valley, p2, valley)            # 第二座山
    pts += mountain_to(valley, p3, valley)            # 第三座山
    if tail_fall:
        pts += ramp(valley, valley - 6, 4)            # 末端继续回落 (确认)
    return seg(pts)


def mountain_to(start, peak, end):
    """从 start 升到 peak 再降到 end (各 4 步), 返回点序列 (不含 start)。"""
    return ramp(start, peak, 4) + ramp(peak, end, 4)


POS = [
    # 1) 教科书三山: 三峰精确等高 (120/120/120)
    three_mtn(120, 120, 120),
    # 2) 三峰略有高低 (图6.40: B/C 略高于 A) — 仍在 6% 容差内 (118/121/120)
    three_mtn(118, 121, 120),
    # 3) 高价股量级 (茅台式), 三峰约 1800 同一水平
    three_mtn(1820, 1810, 1830, base=1500, start=1320, valley=1700),
    # 4) 末峰回落幅度刚好充分 (峰 120, 末端跌到 91 左右, 远超 2%)
    three_mtn(120, 119, 121),
]

# ============================================================================
#  负例 (序列级): 缺某一要件 → 必须 False
# ============================================================================
def monotonic_up(start=90, end=140, steps=40):
    return seg(ramp(start - 0.001, end, steps))


def random_walk():
    import random
    random.seed(7)
    pts = [100.0]
    for _ in range(50):
        pts.append(pts[-1] + random.uniform(-3, 3))
    return seg(pts)


NEG = [
    # 1) 单调上升趋势 (无峰回落) — 顶部反转最该排除的假阳
    monotonic_up(),
    # 2) 单调下降趋势
    seg(ramp(140.001, 90, 40)),
    # 3) 随机游走 (峰数不定, 多为非3)
    random_walk(),
    # 4) 只有两座山 (峰数=2, 不是3)
    (lambda: seg([88] + ramp(88, 100, 5)
                 + mountain_to(100, 120, 97)
                 + mountain_to(97, 120, 97)
                 + ramp(97, 91, 4)))(),
    # 5) 四座山 (峰数=4)
    (lambda: seg([88] + ramp(88, 100, 5)
                 + mountain_to(100, 120, 97) + mountain_to(97, 120, 97)
                 + mountain_to(97, 120, 97) + mountain_to(97, 120, 97)
                 + ramp(97, 91, 4)))(),
    # 6) 三峰但明显不等高 (升阶梯: 110/125/142, 差 > 6%)
    three_mtn(110, 125, 142),
    # 7) 大顶之后的低位反抽 lower-high 序列: 三峰虽近似, 但不在窗口高价区
    (lambda: seg([140, 136, 130, 100] + ramp(100, 110, 5)
                 + mountain_to(110, 120, 106) + mountain_to(106, 121, 106)
                 + mountain_to(106, 120, 106) + ramp(106, 98, 4)))(),
    # 8) 三峰等高但无前置上涨 (窗口起点已在峰附近, 前置近乎平台, 非顶部反转)
    #    山脚=峰=119, 谷只到 115; 起点 119 -> 峰 120, 涨幅 <1% << TM_PRETREND_R
    (lambda: seg([119]
                 + mountain_to(119, 120, 115) + mountain_to(115, 120, 115)
                 + mountain_to(115, 120, 115) + ramp(115, 110, 4)))(),
    # 9) 三峰等高但末端未回落 (末峰无确认, 收在峰顶附近)
    (lambda: seg([88] + ramp(88, 100, 5)
                 + mountain_to(100, 120, 97) + mountain_to(97, 120, 97)
                 + ramp(97, 120, 4)))(),   # 收在 120 顶, 无回落
]

# ============================================================================
#  边界例: 刚好不满足阈值 → 必须 False
# ============================================================================
BOUNDARY = [
    # 1) 三峰间无真山谷 (平台三尖刺, 谷只回撤 1% < TM_VALLEY_DROP 3%)
    (lambda: seg([88] + ramp(88, 100, 5)
                 + mountain_to(100, 120, 119) + mountain_to(119, 120, 119)
                 + mountain_to(119, 120, 119) + ramp(119, 116, 4)))(),
    # 2) 前置上涨不足 (起点 119.5 -> 峰 120, 涨幅 < 5%)
    three_mtn(120, 120, 120, base=119.6, start=119.5, valley=110.0),
]


def run():
    pos_hit = sum(1 for b in POS if detect(b))
    neg_hit = sum(1 for b in NEG if detect(b))
    bnd_hit = sum(1 for b in BOUNDARY if detect(b))

    for i, b in enumerate(POS):
        assert detect(b), f"POS[{i}] 漏报 (应命中三山)"
    for i, b in enumerate(NEG):
        assert not detect(b), f"NEG[{i}] 误报 (不应命中)"
    for i, b in enumerate(BOUNDARY):
        assert not detect(b), f"BOUNDARY[{i}] 误报 (阈值边界应拒)"

    neg_total = len(NEG) + len(BOUNDARY)
    neg_pass = neg_total - neg_hit - bnd_hit
    print(f"POS {pos_hit}/{len(POS)} NEG {neg_pass}/{neg_total}")
    all_green = pos_hit == len(POS) and (neg_hit + bnd_hit) == 0
    print("ALL GREEN" if all_green else "RED")
    return all_green


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
