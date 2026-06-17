# 红三兵 / 白三兵 (Three White Soldiers) — 第二层验证报告

> 状态: GATED (待人工复核, 不自评 verified)
> 判别式: 上升/转强趋势; 三根实体显著白线; 收盘依次升; 收盘接近最高; 后两根开市未低于前实体下沿
> 阈值来源: thresholds.py (SMALL_BODY_R / LONG_SHADOW_R); 与 three-black-crows 镜像

## 1. 判别式构成

| 要件 | construction.md 依据 | 代码表达 |
|------|---------------------|----------|
| 趋势前提 | 低位稳定后转强 / 上升语境 | `trend == "up"` |
| 三根白线 | 接连出现三根白色蜡烛线 | `k.bull and k.body_r >= SMALL_BODY_R` |
| 收盘递升 | 收市价依次上升 | `a.c < b.c < c.c` |
| 收近最高 | 每根收市价位于或接近最高点 | `k.upper_r < LONG_SHADOW_R` |
| 开在前实体内/附近 | 后两根开市价处于前一天实体内或附近, 不形成完整上升窗口 | `prev.o <= cur.o <= prev.c*(1+NEAR_EQ)` 且 `cur.l <= prev.h` |

## 2. 合成测试

真实运行:

```text
PASS three-white-soldiers         0.076s ALL GREEN
```

覆盖点:
- 正例: 经典白三兵、高价股量级、略高开但无窗口、带下影但收近高位。
- 负例: 第二根阴线、收盘未递升、第三根长上影、低开破阵、实体太小、三只乌鸦误喂、上升窗口三连阳。
- 边界: `SMALL_BODY_R` 刚不足、`LONG_SHADOW_R` 等值不通过、`step_up` 相等、开市价刚低于前根开市。
- 趋势门控: 几何成立但 `trend != "up"` 必须拒。

## 3. 真实抽样

取数: Baostock 前复权日线 `adjustflag=2`, `2020-01-01..2024-12-31`。
扫描: `tests/tools/scan_real_dataset.py` 为固定窗口形态注入 `trend_before()`。

| 标的 | 根数 | 命中 |
|------|------|------|
| sh.600000 | 1212 | 0 |
| sh.600519 | 1212 | 1 |
| sz.000001 | 1212 | 0 |
| sz.000858 | 1212 | 1 |
| sz.300750 | 1212 | 0 |
| 合计 | 6060 | 2 |

量级判断: 白三兵要求连续三根实体显著阳线、均收近高位, 且后两根不得形成影线级上升窗口。5 只股票 5 年合计 2 次, 与经典白三兵的稀有性相符。

## 4. 真实冲突修正

`unknown_overlap_summary.local.md` 暴露 `rising-window / three-white-soldiers` 3 个重叠样本:

- sh.600519 2021-02-10
- sz.000858 2024-09-30
- sz.300750 2021-01-04

三例均为后两根阳线之间出现完整影线级上升窗口 (`cur.low > prev.high`) 的强跳空三阳。原判别式只要求 `cur.o >= prev.o`, 把“跳空上涨”误当成“开在前实体内或附近”。已修正为:

- 当前开盘可略高于前收盘, 但不超过 `NEAR_EQ` 容差。
- 当前最低价不得高于前一根最高价, 即不得形成上升窗口。
- 合成负例新增“上升窗口三连阳”。

全量回归:

- `run_synthetic.py`: 50/50 全绿。
- Baostock 真实 raw hits: 2210 -> 2203。
- three-white-soldiers hits: 9 -> 2。
- `unknown_overlap`: 106 -> 89 pair events。

## 5. 判定

- 合成层: PASS
- 趋势门控: PASS
- 真实扫描: 可复现, 命中量级更贴近经典定义

GATED: 满足第二层自动验证条件, 留待人工抽样复核真实命中。
