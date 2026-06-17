# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/SMALL_BODY_R/THRUSTING_MIN_PEN
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别插入线形态 (Thrusting Line)
[POS]: thrusting 的第二层判别式; 刺透家族第三档 (on-neck < in-neck < thrusting < piercing), 区别仅在白线收市刺入 a 黑实体的深度
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  插入线 (Thrusting Line) — 失败的底部反转 / 看跌延续, 2 根 K 线
#  铁律(construction.md): 刺透家族第三档, 白线刺入 a 黑实体"更深"但"未达中点"。
#    深度阶梯: on-neck(收≈a.l) < in-neck(稍入实体) < thrusting(更深) < piercing(过中点)
#    [前提] 下降趋势之后 (带方向语义, 必须吃 trend)
#    [a] 长阴: a.bear 且 a.body_r > LONG_BODY_R (顺延并加强下降趋势, 与全家族一致)
#    [b] 较长白阳: b.bull 且 b.body_r > SMALL_BODY_R
#        与 on-neck/in-neck 的"小白"分家, 防止十字/纺锤误报为插入线
#    [b] 收市落在窗口 (a.c, a.mid):
#        下界 a.c            → 收顶进 a 黑实体内部 (排除 on-neck 贴颈)
#        上界 a.mid (非达到)  → 守住"未过中点"红线 (排除 piercing)
#    [b] 刺入须"更深": b.c >= a.c + THRUSTING_MIN_PEN * a.body
#        把"稍入实体"的 in-neck 与"更深"的 thrusting 分开
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 下降趋势
    if trend != "down":
        return False

    # [a] 第一根: 长阴
    if not (a["bear"] and a["body_r"] > LONG_BODY_R):
        return False

    # [b] 第二根: 较长白阳, 不能退化成十字/小实体
    if not (b["bull"] and b["body_r"] > SMALL_BODY_R):
        return False

    # [b] 收市须未达 a 实体中点 (上界): >= 中点即升级为刺透形态
    if not (b["c"] < a["mid"]):
        return False

    # [b] 收市须刺入 a 黑实体且"更深": 下界 = a 实体下沿(a.c) 上推 THRUSTING_MIN_PEN
    #     a 为阴线, 实体下沿是收市价 a.c, 上沿是开市价 a.o, mid 居中
    floor = a["c"] + THRUSTING_MIN_PEN * a["body"]
    return b["c"] >= floor
