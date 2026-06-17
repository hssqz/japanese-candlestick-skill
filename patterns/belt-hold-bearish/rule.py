# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 LONG_BODY_R/TINY_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别看跌捉腰带 (Bearish Belt-hold, 顶部看跌反转, 1 根 K 线)
[POS]: belt-hold-bearish 的第二层判别式; 与 belt-hold-bullish 镜像 (看涨=阳线开盘即最低, 看跌=阴线开盘即最高)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  看跌捉腰带 (Bearish Belt-hold) — 顶部看跌反转, 单根"开盘光头阴线"
#  铁律(construction.md §一句话定义 + 构造要件):
#    [前提] 高价区 / 上涨行情之后 (方向语义 → 必须吃 trend='up')
#    [1] 阴线 (bear): "一根长长的黑色蜡烛线"
#    [2] 长实体: body_r > LONG_BODY_R, "长长的"; 长度越长技术意义越大
#    [3] 开市价即最高 / 几乎无上影线: upper_r < TINY_SHADOW_R (开盘光头)
#  退化保护: rng==0 (一字板) → body_r==0, [2] 长实体条件直接挡掉, 无需特判。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # [前提] 上涨趋势 / 高价区 (带方向语义的形态必须吃 trend)
    if trend != "up":
        return False

    # [1] 阴线 (黑色实体)
    is_bear = k["bear"]

    # [2] 长实体 ("长长的黑色蜡烛线")
    long_body = k["body_r"] > LONG_BODY_R

    # [3] 开市价即最高: 几乎无上影线 (开盘光头阴线)
    no_upper = k["upper_r"] < TINY_SHADOW_R

    return is_bear and long_body and no_upper
