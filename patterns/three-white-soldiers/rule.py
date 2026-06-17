# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 SMALL_BODY_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别红三兵/白三兵(底部反转, 3 根 K 线)
[POS]: three-white-soldiers 的第二层判别式具现; 三只乌鸦的镜像兄弟 (白兵看涨, 乌鸦看跌)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  红三兵 / 白三兵 (Three White Soldiers) — 底部反转/转强, 连续 3 根 K 线
#  决定性因素 (construction.md §构造要件):
#    1. 低位企稳/盘整后出现 (方向语义 → 必须吃 trend, 用 'up' 表达"已转上行/低位转强")
#    2. 三根全部为白色(阳线), 且都是实体显著的白蜡烛 (body_r >= SMALL_BODY_R)
#    3. 收市价依次上升 (a.c < b.c < c.c) —— "收市价依次上升"
#    4. 收市价接近各自最高点 (upper_r < LONG_SHADOW_R, 上影非长 → 收在高位)
#    5. 后两根开市价落在前一根白色实体范围内或附近 (常规形态)
#       —— 阳线实体区间 [open, close]; 可略高于前收盘, 但不得形成完整上升窗口。
#
#  阈值校准 (与三只乌鸦镜像同源, construction.md §"补定义"):
#    [body_r] 书未量化"白长蜡烛" — 强求每根 >= LONG_BODY_R(0.60) 在真实日线近乎
#      不可能(连续三根 record-long 阳线是独角兽), 实证全序列零命中即退化判别式。
#      改以 SMALL_BODY_R 作下界, 语义="排除十字/小实体的真实白蜡烛", 忠于原书。
#    [upper_r] 原文"收市价位于或接近当日最高"主观无量化; 草案建议 TINY_SHADOW_R(0.10),
#      但镜像兄弟(三只乌鸦)已论证 0.10 过严会在真实日线退化判别式, 且与"约束影线非长"
#      是更弱的另一概念。统一用 LONG_SHADOW_R(0.30) 表达"上影不算长 → 收在最高附近",
#      复用既有常量语义, 不引入魔数, 且与三只乌鸦严格对称。
#
#  与"三只乌鸦"严格镜像: bull<->bear, 收盘依次升<->降, 上影<->下影, 开在前实体内同理。
# ============================================================================
def _open_in_prev_body(cur, prev):
    """当前阳线开市价落在前一根阳线实体范围内或附近。

    原书说"开市价处于前一天白色实体之内, 或处在其附近"。附近可以略高于前收盘,
    但若当前最低价都高过前一根最高价, 就已经是上升窗口, 不再是白三兵的稳健渐进。
    """
    near_prev_close = cur["o"] <= prev["c"] * (1 + NEAR_EQ)
    no_rising_window = cur["l"] <= prev["h"]
    return cur["o"] >= prev["o"] and near_prev_close and no_rising_window


def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                       # 方向语义: 底部转强只在低位转上行成立
        return False

    all_white = all(k["bull"] and k["body_r"] >= SMALL_BODY_R
                    for k in (a, b, c))                      # 三根全为实体显著的白蜡烛
    step_up  = a["c"] < b["c"] < c["c"]                    # 收市价依次上升
    near_high = all(k["upper_r"] < LONG_SHADOW_R
                    for k in (a, b, c))                      # 收盘接近最高(上影非长)
    open_in_body = _open_in_prev_body(b, a) and _open_in_prev_body(c, b)  # 开在前实体内

    return all_white and step_up and near_high and open_in_body
