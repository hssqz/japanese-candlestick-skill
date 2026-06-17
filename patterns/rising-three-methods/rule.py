# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的全部阈值常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 上升三法 5 根 K 线判别式
[POS]: rising-three-methods 的第二层产物, 持续形态; 与 falling-three-methods 严格镜像
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  上升三法 (Rising Three Methods) — 持续形态, 5 根 K 线
#  构造 (construction.md §构造要件):
#    1) 趋势前提: 上升趋势 (持续形态, 需有可"恢复"的上涨)
#    2) 第 1 根: 长白实体 a, 定义价格范围
#    3) 中间 3 根: 小实体, 颜色任意(理想为黑); 实体维持在 a 全幅内(±容差)
#    4) 第 5 根: 坚挺白实体, 收 > a.c (向上确认上涨恢复, 创收盘新高)
#  放宽 (loop 第2轮, 阈值集中于 thresholds.py):
#    - 母线/末根长度用 THREE_METHODS_LONG_R (0.50) 而非通用 0.60
#    - 中间 3 根"实体含纳 + THREE_METHODS_TOL 容差", 与 falling 严格对称
#    - 去掉过严的 e.o>d.c 开盘跳空硬约束, 保留 e.c>a.c 收盘延续本质
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 5:
        return False

    a, b, c_, d, e = (candle(x) for x in bars)

    # ── 趋势前提: 上升趋势 (持续形态铁律) ──
    if trend != "up":
        return False

    # ── 第 1 根: 长白实体 ──
    if not (a["bull"] and a["body_r"] >= THREE_METHODS_LONG_R):
        return False

    # ── 中间 3 根: 小实体, 实体含于 a 全幅 [a.l, a.h] (±容差) ──
    tol = THREE_METHODS_TOL * a["rng"]
    for m in (b, c_, d):
        if m["body_r"] > SMALL_BODY_R:                    # 长实体不构成本形态
            return False
        if max(m["o"], m["c"]) > a["h"] + tol:            # 实体上沿不得显著高出母线
            return False
        if min(m["o"], m["c"]) < a["l"] - tol:            # 实体下沿不得显著低于母线
            return False

    # ── 第 5 根: 坚挺白实体, 收创新高 (确认上涨恢复) ──
    if not (e["bull"] and e["body_r"] >= THREE_METHODS_LONG_R):
        return False
    if not (e["c"] > a["c"]):
        return False

    return True
