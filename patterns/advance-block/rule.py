# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 SMALL_BODY_R/AB_SHRINK_R/AB_UPPER_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别前方受阻形态(白三兵衰退变体, 3 根 K 线)
[POS]: advance-block 的第二层判别式具现; 白三兵(three-white-soldiers)的"上涨乏力"降格变体, 与停顿形态(stalling-pattern)同宗
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  前方受阻形态 (Advance Block) — 上升趋势中的乏力预警, 连续 3 根 K 线
#  谱系 (construction.md): 白三兵 + "上涨势头减弱"。骨架继承白三兵, 衰退由
#  第二、三根(或仅第三根)体现, 二选一(或兼有):
#    (A) 实体递缩: 白色实体一个比一个小 (body 逐根缩水, 显著到位)
#    (B) 上影渐长: 后两根带相对较长的上影线 (看跌上影 = 多头乏力)
#
#  决定性因素:
#    1. 上升趋势出现 (方向语义 → 必须吃 trend='up')
#    2. 白三兵基本骨架:
#       - 三根全为白色(阳线), 实体显著 (body_r >= SMALL_BODY_R)
#       - 收市价依次上升 (a.c < b.c < c.c)
#       - 后两根开市价落在前一根实体之内或附近 (prev.o <= o_k <= prev.c)
#    3. 衰退证据 (A 或 B 至少其一):
#       (A) 实体递缩: b.body < a.body 且 c.body < b.body, 且第三根相对第一根
#           缩水显著 (c.body <= a.body * AB_SHRINK_R) —— 排除"几乎等大"的健康白三兵
#       (B) 上影渐长: 后两根上影显著 (upper_r >= AB_UPPER_R), 且渐次变长
#           (c.upper_r >= b.upper_r) —— "后两根带较长上影"
#
#  阈值校准 (construction.md §阈值标注 [补定义], 书未给数值, 此处落地):
#    [AB_SHRINK_R] "白色实体一个比一个小"未量化递缩比例; 仅"严格 b<a 且 c<b"
#      会把健康白三兵的微小波动误判为乏力。补"末根 <= 首根 * 0.66"作显著性闸,
#      语义="第三根实体至少缩水到第一根的三分之二以下", 区别于停顿形态(末根
#      为骑肩小星, 缩水更剧)。
#    [AB_UPPER_R] "相对较长的上影线"未量化; 复用语义层级介于 TINY_SHADOW_R(0.10)
#      与 LONG_SHADOW_R(0.30) 之间, 取 0.25 作"看跌上影"下界, 表达"收盘明显
#      回落离开当日高点 = 上攻受阻", 但不强求到墓碑级长腿。
#
#  与白三兵的区别: 白三兵要求每根收在/接近最高(上影极小、实体饱满递增/平齐);
#  前方受阻恰是后两根偏离健康形态(实体缩 或 上影长)。同骨架, 衰退证据是分水岭。
# ============================================================================
def _open_in_prev_body(cur, prev):
    """当前阳线开市价落在前一根阳线实体内或附近: prev.o <= o <= prev.c。

    阳线实体区间 = [open, close] (open 下界, close 上界)。继承白三兵
    "开市价处于前一天白色实体之内或在其附近"的骨架要件, 杜绝跳空乱阵。
    """
    return prev["o"] <= cur["o"] <= prev["c"]


def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                       # 方向语义: 乏力预警只在涨势成立
        return False

    # ── 白三兵基本骨架 ──
    all_white = all(k["bull"] and k["body_r"] >= SMALL_BODY_R
                    for k in (a, b, c))                      # 三根全为实体显著的白蜡烛
    step_up   = a["c"] < b["c"] < c["c"]                   # 收市价依次上升
    open_in_body = _open_in_prev_body(b, a) and _open_in_prev_body(c, b)  # 开在前实体内/附近

    if not (all_white and step_up and open_in_body):
        return False

    # ── 衰退证据 A: 实体递缩 (末根相对首根显著缩水) ──
    shrink = (b["body"] < a["body"] and c["body"] < b["body"]
              and c["body"] <= a["body"] * AB_SHRINK_R)

    # ── 衰退证据 B: 后两根上影渐长且显著 ──
    long_upper = (b["upper_r"] >= AB_UPPER_R and c["upper_r"] >= AB_UPPER_R
                  and c["upper_r"] >= b["upper_r"])

    return shrink or long_upper
