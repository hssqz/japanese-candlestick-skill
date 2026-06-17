# 三尊顶 (Three Buddha Top) — 第二层验证报告

> 性质: 长周期【图形相】(非固定 N 根蜡烛), 用峰谷底座 (formations.py) 而非 candle.py 固定窗口
> 判别式: rule.py `detect(bars, trend=None) -> bool`; 窗口建议 60 根
> 模式: GATED (本报告不自评 verified, 闸门交人审)

---

## 一、判别逻辑 (与 construction.md §二 对齐)

三尊顶 = 三山顶 + 「中峰最高」。六条硬要件:

| # | 要件 | 实现 | 阈值 (thresholds.py) |
|---|------|------|----------------------|
| 1 | 恰 3 个显著波峰 (左肩/头/右肩) | `len(swing_highs(bars,k))==3` | TBT_SWING_K=3 |
| 2 | 中峰(头)显著高于两肩 | `head >= max(肩)*(1+m)` | TBT_HEAD_MARGIN=0.01 |
| 3 | 两肩彼此近似 (头肩对称) | `near(左肩,右肩,tol)` | TBT_SHOULDER_TOL=0.06 |
| 4 | 峰间有真回撤 (颈线波谷) | 相邻峰间谷 <= 峰均*(1-d) | TM_VALLEY_DROP=0.03 |
| 5 | 前置上升趋势 (顶部反转) | 起点→左肩涨幅 >= r (或显式 trend=='up') | TM_PRETREND_R=0.05 |
| 6 | 末峰后已回落 (看跌确认代理) | 头→末端收市回落 >= c | TM_CONFIRM_R=0.02 |

要件 2 是区分三尊顶 vs 三山顶 (三峰等高) 的【唯一硬指标】。
要件 4/5/6 复用三山顶 (TM_*) 同口径, 三尊顶仅额外引入 TBT_HEAD_MARGIN / TBT_SHOULDER_TOL。

---

## 二、合成验证 (序列级)

`tests/test_synthetic.py` 真实运行输出:

```
  POS[textbook] -> True
  POS[symmetric_shoulders] -> True
  POS[shoulders_slightly_off] -> True
  NEG[monotonic_up] -> False
  NEG[monotonic_down] -> False
  NEG[flat_noise] -> False
  NEG[two_peaks] -> False
  NEG[four_peaks] -> False
  NEG[three_equal_peaks] -> False
  NEG[head_not_highest] -> False
  NEG[shoulders_too_unequal] -> False
  NEG[no_valley] -> False
  NEG[no_pretrend] -> False
  NEG[no_pullback_end] -> False
POS 3/3 NEG 11/11
ALL GREEN
```

exit 0。正例 3/3 全中; 负例 11/11 全部正确拒绝, 0 误报。

负例覆盖关键混淆项:
- 单调上涨 / 单调下跌 / 平盘随机 → 无三峰结构
- 峰数 2 / 4 → 数量不对
- 三峰等高 (= 三山顶, 中峰不最高) → 要件2 拦下 (本形态与三山顶的分水岭)
- 中峰最低 (反三尊 / W 形) → 要件2 拦下
- 两肩高差 18% → 要件3 拦下 (非对称头肩)
- 三尖刺无谷 (平台) → 要件4 拦下
- 无前置上升 → 要件5 拦下
- 末端未回落 → 要件6 拦下 (形态未完成)

### 调试归因
首轮 `no_valley` 误判 True: 原 fixture 谷深 3.6% 恰过 3% 阈值, 本质是 fixture 没造出真"平台"。
改 fixture 为谷深 <1% (真平台) 后正确拒绝。判别逻辑未改, 是测试数据缺陷, 已修。

---

## 三、真实抽样 (Tushare 前复权日线)

滑动长窗口扫描: WIN=60, STEP=5, `load_qfq` 取前复权日线。

```
600519.SH: 1942 bars, 2 hits
    window 20221128 -> 20230227
    window 20240527 -> 20240819
000001.SZ: 1942 bars, 5 hits
    window 20200519 -> 20200812
    window 20201016 -> 20210108
    window 20211027 -> 20220119
    window 20240417 -> 20240715
    window 20240424 -> 20240722
000002.SZ: 1942 bars, 3 hits
    window 20200519 -> 20200812
    window 20200526 -> 20200819
    window 20201225 -> 20210326
TOTAL hits across 3 codes: 10
```

命中稀少 (3 只票 8 年共 10 个窗口命中) — 符合长周期图形罕见的预期。
相邻 step 的窗口命中 (如 000001.SZ 20240417/20240424, 000002.SZ 20200519/20200526)
是同一图形被相邻滑窗重复捕捉, 属正常, 非独立形态。

---

## 四、诚实标注: 启发式局限

1. **图形识别本质是启发式**, 不追求蜡烛级精确。波峰由 `swing_highs(k=3)` 定义,
   k 的取值直接决定"看到几座山"——k 偏小则毛刺成峰 (要件1 难满足), k 偏大则真峰被吞。
   k=3 是 60 根窗口下的折中, 非普适最优。

2. **窗口长度敏感**。`detect` 要求窗口内"恰 3 峰", 故 60 根窗口外的更长/更短三尊顶会漏。
   STEP=5 的滑窗也可能错开形态恰好成形的对齐位置 (漏报), 这是滑窗扫描的固有代价。

3. **要件6 (末峰回落) 是看跌蜡烛确认的代理**。原书要求末峰顶部出现具体看跌蜡烛
   (十字线/乌云盖顶), 此处简化为"末端收市自头回落 >= 2%"。未校验具体蜡烛形态,
   故可能纳入"回落但无经典看跌信号"的伪确认。

4. **颈线突破未独立校验**。原书第二条确认路径是"头肩顶颈线被向下突破", 本判别式
   以要件4(有谷)+要件6(末端回落)间接覆盖, 未显式计算颈线斜率与突破点。

5. **真实命中未经人工 K 线复核**。上述 10 个窗口仅为判别式触发, 是否在视觉上确为
   教科书三尊顶, 须人审闸门确认 (GATED)。

---

## 五、GATED 判据

- 序列级正例: 3/3 全中 ✓
- 明确负例 (单调趋势 monotonic_up/down + 随机 flat_noise): 0 误报 ✓

本报告据实陈述, 不自评 verified, 交人审闸门裁决。
