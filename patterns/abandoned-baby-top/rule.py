# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/ABT_LONG_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别弃婴顶部形态(顶部反转, 3 根 K 线)
[POS]: abandoned-baby-top 的第二层判别式具现; 十字黄昏星的极端特例, 以"双跳空 + 十字孤岛(影线互不接触)"为决定性骨架, 远比向上跳空两只乌鸦/夜星严苛
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  弃婴顶部形态 (Abandoned Baby Top) — 顶部反转, 连续 3 根 K 线
#  谱系: 黄昏星 → (第2根换十字) 十字黄昏星 → (双跳空+影线互不接触) 弃婴顶。
#  原书直言"非常罕见", 故判别式刻意严苛, 命中极少为正常。
#
#  决定性要件 (construction.md §弃婴特有约束):
#    1. 上升趋势出现 (方向语义 → 必须吃 trend='up')
#    2. 第1根: 长白实体 (顺势延续, bull 且 body_r >= ABT_LONG_R)
#    3. 第2根: 十字线 (实体缩为一条线, body_r < DOJI_BODY_R), 颜色不重要
#    4. 双向跳空 + 影线完全互不接触 (弃婴的灵魂, "孤岛十字"):
#       —— 十字线被前后两个缺口彻底孤立, 其最低价高于第1、3根的最高价:
#            b.l > a.h  且  b.l > c.h   即  b.l > max(a.h, c.h)
#       —— 此式同时蕴含两件事: (a) 上跳空 (b 整体高于 a) (b) 下跳空 (b 整体高于 c)
#          且 (c) 十字的下影线既不触 a 上影、也不触 c 上影 = "影线互不接触"。
#       这一条把弃婴与普通十字黄昏星(允许影线交叠/实体回补)彻底分开。
#    5. 第3根: 长黑实体, 深扎回第1根实体内部 (bear 且 body_r >= ABT_LONG_R,
#       且向下跳空 —— 已由要件4的 b.l > c.h 保证 c 整体在 b 之下)。
#
#  阈值校准 (construction.md §阈值标注 [补定义], 书未给数值):
#    [ABT_LONG_R=0.50] "长实体"/"深扎入"未量化; 与三法/停顿/两乌鸦同口径取 0.50,
#      不严求 LONG_BODY_R(0.60) —— 弃婴的鉴别力全在"双跳空+十字孤岛", 实体长短为辅。
#    [DOJI_BODY_R=0.10] 沿用通用十字线定义 (开≈收, 实体 <= 全幅 10%)。
#    "影线接触"容差: 取严格 b.l > max(a.h, c.h) (>, 非 >=), 缺口必须真实存在,
#      最低价等于最高价(贴边)即视为接触 → 不成立, 守住"孤岛"语义。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                       # 方向语义: 顶部反转只在涨势成立
        return False

    long_white = a["bull"] and a["body_r"] >= ABT_LONG_R    # 第1根: 长白(顺势)
    doji       = b["body_r"] < DOJI_BODY_R                  # 第2根: 十字(开≈收)
    long_black = c["bear"] and c["body_r"] >= ABT_LONG_R    # 第3根: 长黑(证实顶部)

    # 孤岛十字: 十字最低价高于前后两根的最高价 → 双跳空 + 影线完全互不接触
    isolated = b["l"] > a["h"] and b["l"] > c["h"]

    return long_white and doji and long_black and isolated
