# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 UGTC_LONG_R/UGTC_SMALL_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别向上跳空两只乌鸦(顶部反转, 3 根 K 线)
[POS]: upside-gap-two-crows 的第二层判别式具现; 与三只乌鸦(three-black-crows)同为顶部"乌鸦"看跌族, 但本形态以"跳空+第3根吞没第2根但缺口未补"为骨架
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  向上跳空两只乌鸦 (Upside-Gap Two Crows) — 顶部反转, 连续 3 根 K 线
#  决定性因素 (construction.md §构造要件):
#    1. 上升趋势出现 (方向语义 → 必须吃 trend='up')
#    2. 第1根: 长白实体 (顺势, body_r >= UGTC_LONG_R 且 bull)
#    3. 第2根(第一只乌鸦): 小黑实体, 且整体向上跳空于第1根白实体之上
#       —— "跳空"= 第2根实体最低点 (黑线为 b.c) 仍高于第1根收市价: min(b.o,b.c) > a.c
#    4. 第3根(第二只乌鸦): 小黑实体, 开市价高于第2根开市价 (c.o > b.o),
#       收市价低于第2根收市价 (c.c < b.c) —— 第3根实体"吞没/覆盖"第2根实体位置,
#       却收得更低 (关键恶化: 第三日收市 < 第二日收市)
#    5. 缺口未补: 第3根收市价仍高于第1根收市价 (c.c > a.c) —— 多头最后的缺口防线尚存,
#       这正是本形态区别于"已彻底破位"的标志, 也是原书"理想形态"描述
#
#  阈值校准 (construction.md §阈值 [补定义], 书未给数值, 此处落地):
#    [UGTC_LONG_R=0.50] "长长的白色实体"未量化; 严求 LONG_BODY_R(0.60) 在真实日线
#      极稀, 取 0.50 (与三法/停顿同口径) 表达"顺势长白", 仍排除小实体/十字。
#    [UGTC_SMALL_R=0.50] "小黑实体"未量化; 两乌鸦之"小"是相对第1根长白而言。
#      仅对第2根(b)施加 body_r <= 0.50 约束; 第3根(c)因"吞没b"的几何要求导致
#      c 的实体跨度必定 >= b, 对 c 再加 body_r 上限构成矛盾约束, 故 c 只检查 bear。
#      关键鉴别由"跳空 + c吞没b + 缺口未补"三者承担, 实体绝对小不是决定性要件。
#
#  与三只乌鸦的区别: 三乌鸦是三根依次走低的黑线(连续阴跌阵列, 无跳空);
#    本形态第1根是白线, 第2/3根跳空在白线之上, 且第3根收市仍未补缺口(高于第1根收)。
#    谱系上更接近"夜星"族(跳空后回落), 但用两根黑线而非一星完成顶部恶化。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                       # 方向语义: 顶部反转只在涨势成立
        return False

    long_white = a["bull"] and a["body_r"] >= UGTC_LONG_R   # 第1根: 长白
    # 第2根是"小黑"(body_r限幅); 第3根只需是黑线 —— 因 c 吞没 b 的几何约束
    # 决定了 c 的实体跨度必定 >= b 的实体跨度, 对 c 再加 body_r 上限属矛盾约束。
    # "两只乌鸦"的"小"在原书是视觉描述, 第3根吞没第2根是决定性构造要件, 优先级更高。
    small_black = b["bear"] and b["body_r"] <= UGTC_SMALL_R   # 第2根: 小黑
    c_black     = c["bear"]                                    # 第3根: 黑线即可(大小由吞没几何决定)

    gap_up = min(b["o"], b["c"]) > a["c"]                   # 第2根整体跳空于第1根收市之上
    c_engulfs_b = c["o"] > b["o"] and c["c"] < b["c"]       # 第3根开更高、收更低(吞没b实体位置)
    gap_unfilled = c["c"] > a["c"]                          # 缺口未补: 第3根收市仍高于第1根收市

    return long_white and small_black and c_black and gap_up and c_engulfs_b and gap_unfilled
