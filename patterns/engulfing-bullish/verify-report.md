# 看涨吞没形态 (Bullish Engulfing) - 第二层验证报告

> 状态: GATED (待人工复核, 不自评 verified) | 涉及 2 根 K 线

## 判别式 (rule.py)

带方向语义, 必须吃 `trend`:
- **[前提]** `trend == "down"` (下降趋势, 底部反转的必要前提)
- **[a]** 第一根阴 `a.bear` **或** 十字线 `a.body_r <= DOJI_BODY_R` (原书第3条例外)
- **[b]** 第二根阳 `b.bull` (颜色相反)
- **[吞没]** `b.o <= a.c` 且 `b.c >= a.o` 且 `b.body > a.body`
  - 只论实体, 不要求吞没上下影线 (construction.md 明确)
  - `<=` 容纳 a 为十字线时 o≈c 退化; `b.body > a.body` 排除"完全等大平齐"(非真吞没)

设计取舍: 母线条件统一为"阴 OR 十字", 把原书例外融进常规分支而非另起特判 (good taste);
`b.body > a.body` 一条同时锁死十字例外的"巨大白实体"要求与等大平齐的伪吞没, 一石二鸟。

## 合成测试 (test_synthetic.py) — 真实输出

```
== POSITIVE ==
  [OK ] classic: True
  [OK ] small_a_big_b: True
  [OK ] edge_min: True
  [OK ] doji_exception: True
  [OK ] long_shadows_b: True
== NEGATIVE ==
  [OK ] no_trend (trend=flat): False
  [OK ] wrong_trend_up (trend=up): False
  [OK ] a_is_bull (trend=down): False
  [OK ] b_is_bear (trend=down): False
  [OK ] not_engulf_in (trend=down): False
  [OK ] piercing_only (trend=down): False
  [OK ] random_noise (trend=down): False
== BOUNDARY (expect all False) ==
  [OK ] b_open_too_high: False
  [OK ] b_close_too_low: False
  [OK ] doji_b_not_big: False
  [OK ] exact_equal_tie: False

POS 5/5 NEG 11/11
ALL GREEN
EXIT=0
```

- 正例命中率 100% (5/5), 负例误报率 0% (0/11)。
- 覆盖正例: 经典、小a大b纺锤、最小吞没边界、十字线例外、b长影线。
- 覆盖负例: 无趋势/反向趋势、a阳、b阴、内含非吞没、刺透半穿(非吞没)、随机噪声;
  边界: b.o高0.01、b.c低0.01、十字下b不够大、完全等大平齐。

### 调试归因 (一次修正)
初版 `edge_equal` 造例为"b 与 a 完全等大平齐"(b.o=a.c, b.c=a.o, body 相等), 被 `b.body > a.body` 拒,
判为 MISS。诊断: 完全等大不是吞没(b 未真正包住 a), 测试例本身有歧义。
修正: 该例改为真负例 `exact_equal_tie`(锁死"等大非吞没"语义), 另立 `edge_min`(b 每端仅多 0.01)
作为最小真吞没正例。判别式逻辑未动 — bug 在测试构造而非规则。

## 真实抽样 (Tushare 前复权日线, load_qfq, 实现方案 §1.1 铁律)

| 股票 | 日线根数 | 命中数 | 命中率 |
|------|---------|--------|--------|
| 600519.SH (茅台) | 1942 | 22 | 1.13% |
| 000001.SZ (平安) | 1942 | 36 | 1.85% |
| **合计** | **3884** | **58** | **1.49%** |

样例命中日:
- 600519.SH: 20180809, 20180918, 20181019, 20190528, 20190725, 20210511, 20210715, 20210802
- 000001.SZ: 20180809, 20181019, 20181115, 20181119, 20181204, 20190514, 20190902, 20191203

合理性检查: 双 K 线 + 下降趋势前提的组合反转形态, 年均数次, 命中率约 1.5% — 比单根十字线少、
远比三星(三 K 线极严)多, 符合稀有度直觉; 命中日多落在 2018 大跌、2021 回调等下行段尾部, 位置正确。

### 人工核验单例 (000001.SZ 20181019)
| 日期 | open | high | low | close | 性质 |
|------|------|------|-----|-------|------|
| 20181018 (a) | 8.26 | 8.26 | 8.08 | 8.10 | 阴线 |
| 20181019 (b) | 7.99 | 8.65 | 7.96 | 8.64 | 阳线 |

b.o=7.99 < a.c=8.10 且 b.c=8.64 > a.o=8.26 → 实体完全吞没, 教科书级看涨吞没, 出现于 2018 下跌段。几何核验通过。

## 失败样本 / 漏报误报
- 合成: 0 漏报 0 误报。
- 真实: 命中分布与几何均通过人工抽检, 未见明显误报; 因无标注真值集, 不做漏报率定量。

## signal.md 保真核对
- 方向(多/底部反转)、信号类型(反转)、确认(须收市)、止损(形态最低点)与判别式语义一致;
  判别式只负责几何识别, 不越界做仓位/止损计算, 与 signal 职责边界清晰。

## 判定
- 合成正例 100% 命中 ✓
- 合成负例 0 误报 ✓
- 真实抽样命中数合理 ✓
- **GATED: 不自评 verified, 提交人工复核。**

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
