# 墓碑十字线 (Gravestone Doji) — 第二层验证报告

> 状态: review-pending (GATED, 不自评 verified)
> 判别式: `body_r < DOJI_BODY_R` 且 `lower_r <= DOJI_VARIANT_TINY_R` 且 `upper_r > LONG_SHADOW_R`
>          + 趋势前提 `trend == 'down' → 拒` (`up`/`flat`/None 允许几何归类)
> 阈值: DOJI_BODY_R=0.10 / DOJI_VARIANT_TINY_R=0.20 / LONG_SHADOW_R=0.30

## 1. 合成测试输出 (真实运行)

```
POS 6/6 NEG 13/13 (rand+similar 9/9, border 4/4)
ALL GREEN
EXIT=0
```

- 正例 6/6 全命中: perfect / tiny-body / bull-grave / upper-70 / high-price(量级无关性) / flat-soft-lower
- 负例 9/9 零误报: dragonfly(镜像) / std-doji / shooting-star(非doji) / long-legged /
  big-bull / grave-but-down(趋势不符) / flat-line(零振幅) / random×2
- 边界 4/4 零误报: body-eq-doji / lower-over-soft / upper-eq-long / upper-short
- 补充: trend=None 时几何正例放行 (趋势上下文交调用方)
- 设计修正: 真实日线常带少量非主导下影, `lower_r <= 0.20` 仍归墓碑; 标准十字线让位给该具体子型。

## 2. 真实抽样 (前复权日线, load_qfq 强制 qfq)

| 股票 | bars | 命中数 | 命中率 | 样例日期 |
|------|------|--------|--------|----------|
| 600519.SH | 1942 | 1 | 0.051% | 20190426 |
| 000001.SZ | 1942 | 4 | 0.206% | 20190415, 20191218, 20210126, 20240223 |

命中几何核验 (全部 trend=up):

| 股票 日期 | OHLC | body_r | lower_r | upper_r |
|-----------|------|--------|---------|---------|
| 600519 20190426 | 808.0/819.6/806.89/806.89 | 0.087 | 0.000 | 0.913 |
| 000001 20190415 | 11.01/11.31/10.97/10.99 | 0.059 | 0.059 | 0.882 |
| 000001 20240223 | 9.44/9.75/9.40/9.41 | 0.086 | 0.029 | 0.886 |

合理性: 墓碑十字三重严苛叠加(上涨后 + 开≈收≈最低 + 超长上影), 远比标准十字
稀有, 命中率 0.05%~0.21% 落在十字家族偏稀端、远高于三星(≈0), 符合参照系预期。
600519 20190426 为教科书级: 808 开、冲 819.6、收 806.89 贴最低, 上冲被空方全数打回。

## 3. 失败样本 / 归因

合成集首跑边界例 `upper-eq-long` 误判, 归因如下 (已修正测试, 非 rule 缺陷):

- 现象: 初版构造 bar(10,13,10,10) 预期 upper_r=0.30, 实为 1.0 → 实际是完美墓碑被正确命中, 不该作负例。
- 本质: 归一三比值恒有 `body_r + upper_r + lower_r == 1`。墓碑约束 (body_r<.10 且
  lower_r<=.20, 至多占 .30) 强制 `upper_r > .70`, 故"上影恰好 0.30"在墓碑语境下
  数学上不可能成立 —— 上影下限 (LONG_SHADOW_R) 是天然满足的**冗余护栏**。
- 修正: 边界例改用非墓碑K线(下影占满全幅)逼近上影下限, 验证"上影不够长即拒";
  rule 中保留 `upper_r > LONG_SHADOW_R` 作防御非墓碑输入的护栏 (好品味, 不删)。

真实抽样无误报、无失败样本。

## 4. signal 保真核对

signal.md 定性: 看跌顶部反转, 上涨后最强。rule 拒绝明确下跌背景 `trend == 'down'`,
允许 flat/up/None 做几何归类, 由 signal 层解释强弱。方向语义与 hanging_man / shooting_star 一脉。

## 5. 判定 (GATED)

- 合成正例 100% 命中 (6/6) ✓
- 合成负例 0 误报 (13/13) ✓
- 真实抽样命中数合理且几何核验无误报 ✓

l2_pass = true。最终 verified 状态由 gate 裁定, 本报告不自评 verified。

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
