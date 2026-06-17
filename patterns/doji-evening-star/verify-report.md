# 十字黄昏星 (Doji Evening Star) — 第二层验证报告

> 状态: GATED (合成全绿, 真实抽样合理), 不自评 verified, 待人审闸门
> 判别式: rule.py `detect(bars, trend=None) -> bool`, bars=3 根 OHLC dict

## 判别式要件 (与 construction.md 对齐)
1. `trend == 'up'` — 方向语义铁律, 顶部反转只在涨势成立
2. a: 长阳 `a.bull and a.body_r >= LONG_BODY_R(0.60)`
3. b: 十字星线 `b.body_r <= DOJI_BODY_R(0.10)` (颜色无关) 且向上跳空 `min(b.o,b.c) > a.c`
4. c: 阴线深扎 `c.bear and c.c < a.mid`

与 evening-star 的唯一差别: 星线判据由 small-body(`< SMALL_BODY_R 0.34`) 收紧为 doji(`<= DOJI_BODY_R 0.10`)。
未新增 thresholds 常量 — 复用既有 LONG_BODY_R / DOJI_BODY_R, 无魔数硬编码。

## 合成结果 (tests/test_synthetic.py)
真实运行输出:
```
POS 4/4 NEG 8/8
BOUNDARY 5/5
trend-gate OK
ALL GREEN
```
- 正例 4/4 命中 (经典 / 近弃婴双跳空 / 微阴十字 / 高价股量级)
- 负例 8/8 全拒 (c阳 / a阴 / 无跳空 / 小实体非十字即常规黄昏星 / 大实体 / 深度不足 / 随机三阳 / 镜像启明星)
- 边界 5/5 符合预期真值 [True,False,False,False,False]:
  - DOJI_BODY_R 恰等于 0.10 用 `<=` 命中; 略超 0.11 出局
  - LONG_BODY_R 0.59 出局; gap_up 相等出局; 深度 c.c==a.mid 出局
- 趋势门控: trend in {down, flat, None} 全拒, 即便几何完美

## 真实抽样 (Tushare 前复权日线, 滑窗 3 根, trend=trend_before(closes, 窗口起点))
| 标的 | 样本根数 | 命中数 | 样例日期 |
|------|---------|-------|---------|
| 600519.SH | 1942 | 0 | — |
| 000001.SZ | 1942 | 2 | 20180118~20180122, 20240521~20240523 |
| 000002.SZ | 1942 | 1 | 20181025~20181029 |
| 合计 | 5826 窗口 | 3 | — |

人工核验 000001.SZ 20240521~20240523:
- 0521 长阳 body_r=0.741 (a 长阳 ✓)
- 0522 十字 body_r=0.000, 开 10.03 > 前收 10.02 (向上跳空 ✓), 颜色无关
- 0523 阴线 收 9.89 < a.mid≈9.92 (深扎过半 ✓)
教科书级十字黄昏星, 命中正确。

## 合理性判断
十字黄昏星是「上升趋势 + 长阳 + 严格十字(body_r<=0.10) + 向上跳空 + 阴线深扎过半」五要件叠加,
A股日线中天然极稀有 (5826 窗口仅 3 命中 ≈ 0.05%)。罕见形态低命中是预期内, 非漏报缺陷。

## 失败归因
无失败项。合成 100% 正例命中、0 误报; 真实抽样命中样本逐一核验皆为真形态。

## GATED 结论
- 合成正例命中率: 100% (4/4)
- 合成负例误报率: 0% (0/8)
- l2_pass 闸门条件满足 (合成正例 100% 且负例 0 误报)
- 不自评 verified, 提交人审。
