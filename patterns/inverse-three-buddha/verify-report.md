# 头肩底 (Head-and-Shoulders Bottom) — 第二层验证报告

> 形态类别: 长周期"图形"(非固定根蜡烛), 底部反转, 三川底变体 = 倒头肩形 / 头肩底
> 判别底座: 峰谷检测 (formations.swing_lows/swing_highs/near), 非 candle.py 固定窗口
> 判别式: rule.py detect(bars, trend=None); 阈值集中 thresholds.py ITB_*

---

## 一、判别逻辑 (图形相)

输入一段**较长窗口** (建议 30~60 根 OHLC)。五要件:

1. **三谷成形**: swing_lows(k=ITB_SWING_K=3) 至少取到 3 个显著波谷; 在相邻三连里挑"中谷最低"的一组作 (左肩, 头, 右肩)。
2. **头显著最低**: 头(中谷) <= min(两肩) * (1 - ITB_HEAD_MARGIN=1%) —— 区分头肩底(头显著低)与普通三川底(三谷齐平)。
3. **两肩近似等高**: near(左肩, 右肩, tol=ITB_SHOULDER_TOL=6%) —— 头肩底两肩允许参差但须视觉对称。
4. **右肩不可显著抬升**: 右肩 <= 左肩 * (1 + ITB_RIGHT_SHOULDER_RISE_MAX=4%) —— 排除单边上行中的回调集合。
5. **头是整窗底部锚点**: 头 <= 整窗最低价 * (1 + ITB_HEAD_GLOBAL_TOL=0.5%) —— 排除左侧已有更低点的假底。
6. **前置下降**: 左肩之前的局部高点到左肩跌幅 >= ITB_PRETREND_R=5%, 代理原书"下降行情 / 底部区域"前提。
7. **颈线突破**: 窗口末端收市 >= 颈线, 颈线 = 两肩区间内反弹高点 (取区间最高 high)。代理书中"必须向上突破底部形态最高水平才证实筑底完成"。

这是 three-buddha-top 的上下镜像: 峰→谷、最高头→最低头、回落确认→颈线突破确认。

---

## 二、合成验证 (序列级)

`tests/test_synthetic.py` 真实运行输出:

```
  POS [standard]: HIT
  POS [symmetric-tight]: HIT
  POS [scaled-up]: HIT
  POS [boundary-just-break]: HIT
  NEG [monotonic-up]: clean
  NEG [monotonic-down]: clean
  NEG [random-walk]: clean
  NEG [double-bottom]: clean
  NEG [head-not-lowest]: clean
  NEG [no-neck-break]: clean
  NEG [lopsided-shoulders]: clean
  NEG [no-pretrend]: clean
  NEG [lower-low-before-left]: clean
  NEG [rising-right-shoulder]: clean
POS 4/4 NEG 10/10
ALL GREEN
```

exit 0。

- **正例 (4/4 全中)**: 标准对称头肩底 / 紧对称 / 不同价位量级(跨股相对阈值) / 边界(头仅略低+末端刚站上颈线)。
- **负例 (10/10 全净)**:
  - `monotonic-up` / `monotonic-down`: 单调趋势, 无谷 → 0 误报 (满足 GATED 关键负例)。
  - `random-walk`: 固定种子随机游走 → 0 误报。
  - `double-bottom`: 只有两谷, 谷数不对。
  - `head-not-lowest`: 三谷但左肩最低, 头肩位置错。
  - `no-neck-break`: 三谷头最低但末端未站上颈线 (筑底未确认)。
  - `lopsided-shoulders`: 两肩严重不等高 (超 6% 容差), 升阶形态非头肩底。
  - `no-pretrend`: 三谷与颈线突破齐备, 但左肩前没有可辨下跌, 非底部反转。
  - `lower-low-before-left`: 形似三谷, 但整窗更早已有更低点, 候选头不是底部锚点。
  - `rising-right-shoulder`: 右肩明显高于左肩, 更像单边上行中的回调集合。

---

## 三、真实抽样 (Tushare 前复权日线, 滑动长窗口)

`scripts/fetch_qfq.load_qfq`, 窗口 60 根 / step 5, 区间 2018-01-01 ~ 2026-01-01:

| 标的 | 总根数 | 窗口数 | 命中数 | 粗命中率 | 样例命中(窗口末端日期) |
|------|--------|--------|--------|----------|------------------------|
| 600519.SH | 1942 | 377 | 36 | 9.5% | 20180925, 20181009, 20191108/15/22, 20200310, 20200415/22 |
| 000001.SZ | 1942 | 377 | 14 | 3.7% | 20190920/27, 20191011, 20200916/23, 20210115/22, 20221125 |
| 000002.SZ | 1942 | 377 | 26 | 6.9% | 20180615, 20180925, 20190131, 20190228, 20200701/08/15, 20200812 |

观察: 命中存在**连续簇**(如 600519 的 20191108/15/22), 这是同一个底部形态被滑动窗口在多个 step 上反复捕获, 真实独立形态数远少于命中窗口数 (约 1/3)。

---

## 四、失败归因与启发式局限 (诚实标注)

1. **图形识别是启发式, 非蜡烛级精确**。"三谷/头/肩"是人眼主观摆动点, 用 swing_lows(k=3) 离散化, k 的取值直接决定捕获的谷的粗细; k 偏小会把次级抖动当谷。
2. **颈线定义偏宽松**。本实现取两肩区间内**最高反弹高点**作颈线门槛 (保守取最高峰)。教科书颈线是"两肩间两个反弹高点的连线", 是斜线; 这里简化为水平门槛, 在反弹峰参差时会偏严或偏松。
3. **命中率偏高 (3.7%~9.5%) 高于"长形态罕见"的直觉**。主因: (a) 滑动窗口重复捕获同一形态; (b) 6% 两肩容差 + 1% 头部余量在波动较大的日线上较易凑齐三谷。若要更"纯", 可收紧 ITB_SHOULDER_TOL 或对命中簇做去重(合并相邻命中)。本报告不做去重, 如实呈现窗口级原始命中。
4. **趋势前提已补硬门槛**。detect 现在要求左肩前局部高点到左肩跌幅 >= 5%, 或显式 `trend="down"`。这是对原书"下降行情/底部区域"前提的最小形式化, 用于避免在顶部 V 形反转/横盘噪声中误抓三谷。
5. **已补两个真实误报护栏**。头必须贴近整窗最低点, 右肩不得比左肩明显抬升; 这两条来自真实标注队列中的假阳归因。
6. **谷间反弹深度未单列阈值**。three-rivers-bottom 用 TRB_REBOUND_R 要求谷间真反弹; 本形态靠颈线突破间接约束, 未独立量化反弹深度。极端贴底的三连谷理论上仍可能通过。

---

## 五、GATED 结论 (不自评 verified)

- 序列级正例: **4/4 全中**。
- 明确负例 (单调趋势 monotonic-up/down, 随机 random-walk, no-pretrend, lower-low-before-left, rising-right-shoulder): **0 误报**。
- 已标真实队列回放: inverse-three-buddha 20 条样本中当前规则 kept 16 / rejected 4, 已标假阳/错族 4 条均被拒, 已标正确 0 误杀, 当前 kept 规则精度为 1.0。
- 据此 l2_pass 条件满足; 是否置 verified 交由人工审核闸门。

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
