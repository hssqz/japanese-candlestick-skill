# 前方受阻形态 (Advance Block) — 第二层验证报告

> 状态: GATED (待人工复核, 不自评 verified)
> 判别式: 上升趋势; 三根实体显著白线; 收盘依次升; 后两根开在前实体内; 实体递缩或后两根长上影
> 阈值来源: thresholds.py (SMALL_BODY_R / AB_SHRINK_R / AB_UPPER_R); 无散落魔数

## 1. 判别式构成

| 要件 | construction.md 依据 | 代码表达 |
|------|---------------------|----------|
| 趋势前提 | 上升趋势 / 上冲行情中的上涨乏力 | `trend == "up"` |
| 白三兵骨架 | 三根白线, 收市价依次上升 | `bull and body_r >= SMALL_BODY_R`; `a.c < b.c < c.c` |
| 开市位置 | 后两根开市价在前一根实体内或附近 | `_open_in_prev_body(b,a) and _open_in_prev_body(c,b)` |
| 衰退证据 A | 白色实体一个比一个小 | `b.body < a.body and c.body < b.body and c.body <= a.body * AB_SHRINK_R` |
| 衰退证据 B | 后两根带相对较长上影线 | `b.upper_r >= AB_UPPER_R and c.upper_r >= AB_UPPER_R and c.upper_r >= b.upper_r` |

## 2. 合成测试

真实运行:

```text
PASS advance-block                0.073s ALL GREEN
```

覆盖点:
- 正例: 实体递缩、后两根长上影、两类衰退兼有、高价股量级。
- 负例: 健康白三兵、非全白、收盘未递升、跳空破阵、实体太小、三只乌鸦误喂。
- 边界: `AB_SHRINK_R` 刚越界、`AB_UPPER_R` 不足、`step_up` 相等。
- 趋势门控: 几何成立但 `trend != "up"` 必须拒。

## 3. 真实抽样

取数: Baostock 前复权日线 `adjustflag=2`, `2020-01-01..2024-12-31`。
扫描: `tests/tools/scan_real_dataset.py` 为固定窗口形态注入 `trend_before()`。

| 标的 | 根数 | 命中 |
|------|------|------|
| sh.600000 | 1212 | 0 |
| sh.600519 | 1212 | 1 |
| sz.000001 | 1212 | 0 |
| sz.000858 | 1212 | 0 |
| sz.300750 | 1212 | 0 |
| 合计 | 6060 | 1 |

量级判断: 前方受阻是白三兵退化形态, 同时要求三根阳线、递升、趋势向上、衰退证据, 命中稀少是合理结果。它不应像十字线一样高频。

## 4. 判定

- 合成层: PASS
- 趋势门控: PASS
- 真实扫描: 可复现, 未退化为高频误报

GATED: 满足第二层自动验证条件, 留待人工抽样复核真实命中。
