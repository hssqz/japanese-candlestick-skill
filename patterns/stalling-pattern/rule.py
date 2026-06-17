# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 SP_LONG_BODY_R/SP_SMALL_RATIO/SP_SHOULDER_FRAC/SMALL_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别停顿形态(深思形态, 白三兵衰退变体, 3 根 K 线)
[POS]: stalling-pattern 的第二层判别式具现; 白三兵(three-white-soldiers)的"能量收束"降格变体, 与前方受阻(advance-block)同宗
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  停顿形态 (Stalling Pattern / 深思形态) — 上升趋势中的能量收束, 连续 3 根 K 线
#  谱系 (construction.md): 白三兵 + "前一根长白创新高, 后一根只是小白线"。
#  衰退集中收束在第三根 (区别于前方受阻的"第二、三根递减/长上影")。
#
#  决定性因素:
#    1. 上升趋势出现 (方向语义 → 必须吃 trend='up')
#    2. 三根全为白色(阳线)
#    3. 前两根 a/b 为长长的白色实体, 且收市价依次创新高 (a.c < b.c, b.body 长)
#    4. 第三根 c 为"小白线": 实体骤缩 (c.body <= b.body * SP_SMALL_RATIO)
#    5. 第三根骑肩/跳空 (二选一, 皆原书合法形态):
#       (A) 骑肩: c 开在第二根实体上半 (c.o >= b 实体上半边界), 即"位于长白实体上端"
#       (B) 跳空成星: c.l > b.h (向上跳空, 该小阳变成星线)
#
#  阈值校准 (construction.md §阈值缺口 [补定义], 书全程文学化, 此处落地):
#    [SP_LONG_BODY_R] "长长的白色实体"未量化; 取 0.50 (与三法长实体同级, 较通用
#       LONG_BODY_R=0.60 略宽), 表达"实体占全幅过半 = 推进有力"。
#    [SP_SMALL_RATIO] "小的白色蜡烛线"未量化"小"; 用相对前根长白的比例 0.50
#       (实体缩至一半以下), 比前方受阻的 AB_SHRINK_R=0.66 更剧 —— 停顿是"骤缩收束"。
#    [SP_SHOULDER_FRAC] "骑在肩上(位于长白实体上端)"未量化; 落为 c.o 落在第二根
#       实体上半区 (>= 第二根 mid = open/close 中点), 即开市价进入长白实体上端。
#
#  与前方受阻的分水岭 (construction.md §区别): 前方受阻衰退摊在后两根 (递减或长
#  上影); 停顿衰退骤缩集中在第三根小阳, 且第三根必须骑肩或跳空(站在长白肩上)。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                   # 方向语义: 能量收束只在涨势成立
        return False

    # ── 三根全为白色(阳线) ──
    if not (a["bull"] and b["bull"] and c["bull"]):
        return False

    # ── 前两根为长长的白色实体 ──
    long_lead = a["body_r"] >= SP_LONG_BODY_R and b["body_r"] >= SP_LONG_BODY_R
    # ── 前两根收市价依次创新高 (推进) ──
    advance   = a["c"] < b["c"] and b["h"] > a["h"]
    if not (long_lead and advance):
        return False

    # ── 第三根为"小白线": 实体骤缩, 且本身确属小实体 ──
    small_third = (c["body"] <= b["body"] * SP_SMALL_RATIO
                   and c["body_r"] <= SMALL_BODY_R)
    if not small_third:
        return False

    # ── 第三根骑肩 或 跳空成星 (二选一) ──
    shoulder = c["o"] >= b["mid"]      # 开在第二根实体上半 = "位于长白实体上端"
    gap_star = c["l"] > b["h"]         # 向上跳空, 小阳变星线
    return shoulder or gap_star
