# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 SMALL_BODY_R/SHADOW_MULT/TINY_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别上吊线 (Hanging Man, 顶部看跌反转, 1 根 K 线)
[POS]: hanging-man 的第二层判别式; 与 hammer 几何全等, 唯一区别是趋势前提 (锤子 down 看涨, 上吊 up 看跌)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  上吊线 (Hanging Man) — 顶部看跌反转, 单根伞形线
#  铁律(construction.md §2 三条识别标准 + §3 趋势前提):
#    [前提] 上涨行情之后 (方向语义 → 必须吃 trend='up'; 此为上吊 vs 锤子的唯一分野)
#    [1] 小实体, 且实体居于全天价格区间上端
#    [2] 长下影线 >= 实体高度的 2 倍 (SHADOW_MULT)
#    [3] 几乎无上影线 (upper_r <= TINY_SHADOW_R)
#  退化保护: rng==0 (一字板) 时 body_r 等比值全为 0, 长下影线条件 lower>=2*body
#            在 body==0 时恒真, 故用 upper_r/lower_r 占比把一字线挡在门外。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # [前提] 上涨趋势 (带方向语义的形态必须吃 trend; 锤子需 down, 上吊需 up)
    if trend != "up":
        return False

    # [1] 小实体 (颜色无所谓, 或黑或白均可)
    small_body = k["body_r"] < SMALL_BODY_R

    # [3] 几乎无上影线
    no_upper = k["upper_r"] <= TINY_SHADOW_R

    # [2] 长下影线 >= 实体 2 倍, 且下影线本身占全幅显著 (排除一字/小幅波动退化)
    long_lower = (k["lower"] >= SHADOW_MULT * k["body"]) and (k["lower_r"] >= LONG_SHADOW_R)

    # [1] 实体居于价格区间上端: 实体下沿(min(o,c))高于全天中点
    #     等价于下影线长于上影线, 实体被顶到顶部 → lower_r > upper_r 已隐含
    body_on_top = k["lower_r"] > k["upper_r"]

    return small_body and no_upper and long_lower and body_on_top
