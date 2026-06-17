# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 SMALL_BODY_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别三只乌鸦(顶部反转, 3 根 K 线)
[POS]: three-black-crows 的第二层判别式具现; 白三兵(三个白色士兵)的镜像兄弟 (乌鸦看跌, 白兵看涨)
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  三只乌鸦 (Three Black Crows) — 顶部反转, 连续 3 根 K 线
#  决定性因素 (construction.md §构造要件):
#    1. 上升趋势/高价位出现 (方向语义 → 必须吃 trend='up')
#    2. 三根全部为黑色(阴线), 且都是实体显著的黑蜡烛 (body_r >= SMALL_BODY_R)
#    3. 收市价依次下降 (c.c < b.c < a.c) —— "依次下降的黑色蜡烛线"
#    4. 收市价接近各自最低点 (lower_r < LONG_SHADOW_R, 下影非长 → 收在低位)
#    5. 后两根开市价落在前一根实体范围内 (常规形态)
#       —— 阴线实体区间 [close, open]; 容差: 允许更疲软变体(开市低于前收),
#          故下界放宽到"不高于前一根开市价"即 o_k <= prev.o, 上界为 prev.o。
#
#  阈值校准 (construction.md §四 "文学化阈值"):
#    [body_r] 书未量化"长黑实体" — 强求每根 >= LONG_BODY_R(0.60) 在真实日线近乎
#      不可能(连续三根 record-long 阴线是独角兽), 实证全序列零命中即退化判别式。
#      改以 SMALL_BODY_R 作下界, 语义="排除十字/小实体的真实黑蜡烛", 忠于原书。
#    [lower_r] 原文"接近其最低点"主观无量化; TINY_SHADOW_R(0.10,"几乎无影线")
#      是更严的另一概念。用 LONG_SHADOW_R(0.30) 表达"下影不算长 → 收在低位附近",
#      复用既有常量语义, 不引入魔数。
#
#  与"白三兵"严格镜像: bear<->bull, 收盘依次降<->升, 下影<->上影, 开在前实体内同理。
# ============================================================================
def _open_in_prev_body(cur, prev):
    """当前阴线开市价落在前一根阴线实体范围内或更低(更疲软变体): o <= prev.o。

    阴线实体上界 = prev.o (开市价), 收盘价为下界但允许跌穿(更看跌),
    故只需开市价不高于前一根开市价, 即未跳空高开破坏下降阵列。
    """
    return cur["o"] <= prev["o"]


def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                       # 方向语义: 顶部反转只在涨势/高位成立
        return False

    all_black = all(k["bear"] and k["body_r"] >= SMALL_BODY_R
                    for k in (a, b, c))                      # 三根全为实体显著的黑蜡烛
    step_down = c["c"] < b["c"] < a["c"]                   # 收市价依次下降
    near_low  = all(k["lower_r"] < LONG_SHADOW_R
                    for k in (a, b, c))                      # 收盘接近最低(下影非长)
    open_in_body = _open_in_prev_body(b, a) and _open_in_prev_body(c, b)  # 开在前实体内

    return all_black and step_down and near_low and open_in_body
