# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 NEAR_EQ/LONG_BODY_R/TINY_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别分手线形态 (Separating Lines)
[POS]: separating-lines 的第二层判别式; 反击线(counterattack)的镜像——同开市价(持续) vs 同收市价(反转); 看涨(升市)/看跌(跌市)由 trend 折叠
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  分手线形态 (Separating Lines) — 持续形态, 2 根 K 线
#  铁律(construction.md):
#    [核心] 两根颜色相反 + 两根开市价"几乎相等" abs(a.o-b.o)/a.o < NEAR_EQ
#           (反击线靠"相同收市价"识别, 分手线靠"相同开市价"识别 —— 唯一分水岭)
#    [前提] 方向由 trend 决定, 且形态顺原趋势:
#      看涨(trend=up):   a 黑(逆势小回调) → b 白; b 是看涨捉腰带(开市即最低/收市即最高)
#      看跌(trend=down): a 白(逆势小反弹) → b 黑; b 是看跌捉腰带(开市即最高/收市即最低)
#    [b 附加] 第二根须为顺势捉腰带线: 开市贴本时段极值、收市贴反向极值, 证明对手失控。
#
#  品味自省: 看涨/看跌唯一差异是 (b 阳还是阴, 捉腰带朝哪头)。
#  二者关于 trend 完全镜像 → 用一张表把两个方向折成同一条判别链, 消除 if/else 双写。
#  注: a 的实体不强求"长", 原书只说"尤其是相对较长"(非充要); 真正定义性约束是
#      同开市价 + 颜色相反 + b 顺势捉腰带。强加长实体会漏掉大量合法变形, 故不设。
# ============================================================================

# trend → (第二根应为阳线?)  第一根恒为反色, 故只需一个布尔即可推全
#   up   → 看涨: b 白(need_b_bull=True),  a 黑;  b 为看涨捉腰带(下无影/上无影)
#   down → 看跌: b 黑(need_b_bull=False), a 白;  b 为看跌捉腰带(上无影/下无影)
_DIR = {"up": True, "down": False}


def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    need_b_bull = _DIR.get(trend)
    if need_b_bull is None:                 # flat / None: 持续形态无语境, 不成立
        return False

    # 退化保护: 无振幅的一字线不构成捉腰带
    if a["rng"] <= 0 or b["rng"] <= 0 or a["o"] <= 0:
        return False

    # [b] 第二根颜色顺应原趋势 (升市要白, 跌市要黑)
    if b["bull"] != need_b_bull:
        return False

    # [a] 第一根颜色必须与第二根相反 (分手 = 颜色对调, 定义硬条件)
    if a["bull"] == b["bull"]:
        return False

    # [核心] 两根开市价几乎相等 (第二根开回第一根开市水平 —— 分手线分水岭)
    if abs(a["o"] - b["o"]) / a["o"] >= NEAR_EQ:
        return False

    # [b 附加] 第二根为顺势捉腰带线: 开市贴一端极值, 收市贴另一端极值。
    #   看涨白线: 开市即最低(下影近无) + 收市贴最高(上影近无)
    #   看跌黑线: 开市即最高(上影近无) + 收市贴最低(下影近无)
    #   等价表述: 两端影线都极短 (开收两价分别贴住 high/low)。
    return b["upper_r"] < TINY_SHADOW_R and b["lower_r"] < TINY_SHADOW_R
