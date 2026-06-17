# 日本蜡烛图技术 Skill

> 给一个 A 股代码，自动拉取 Baostock 前复权日线，识别《日本蜡烛图技术》50 个蜡烛形态，并输出原书口径的买卖操作意见。需要时还能生成带框选标注的 HTML/PNG K 线报告。

<p align="center">
  <img src="./assets/candlestick-demo.png" alt="日本蜡烛图技术 Skill 生成的 K 线形态报告" width="920">
</p>

## 它解决什么

很多 K 线工具只告诉你“像不像某个形态”，但不会把形态构造、趋势前提、确认条件、止损失效位和原书操作意见串起来。

这个 skill 做三件事：

1. **主动取数**：输入 `600519.SH`、`000001.SZ` 这类 A 股代码，即可用 Baostock 拉前复权日线；未给日期时默认最近 20 个交易日。
2. **规则识别**：50 个形态全部落到可执行 OHLC 判别式，覆盖反转、星线、持续、十字线、长周期图形五大族。
3. **可视化复盘**：先给文字分析；如果你要出图，可生成 HTML/PNG，形态窗口会被矩形框选，下方压缩展示确认、强度、失效位和动作倾向。

## 安装

```bash
npx skills add hssqz/japanese-candlestick-skill
```

强制全局安装：

```bash
npx skills add hssqz/japanese-candlestick-skill -g
```

安装后请重启 Claude Code / Codex 会话，让 skill 被重新加载。

## 怎么问

把股票代码、K 线数据、截图或形态描述丢给模型即可：

```text
看下 600519 最近 20 个交易日有没有见顶形态。
```

```text
000001.SZ 最近有没有蜡烛图反转信号？按原书口径给我操作意见。
```

```text
这组 OHLC 是不是锤子线？确认条件和止损位分别是什么？
```

默认输出顺序：

```text
取前复权日线 -> 判先行趋势 -> 扫描 50 个形态 -> 给命中结论 -> 给确认/止损/动作建议 -> 免责声明 -> 询问是否出图
```

## 生成图表

直接生成最近 20 个交易日的 HTML + PNG：

```bash
python3 scripts/render_chart.py 000001.SZ --bars 20 --png
```

指定区间：

```bash
python3 scripts/render_chart.py 600519.SH 2026-01-01 2026-06-17 --png
```

输出目录：

```text
output/candlestick/
```

PNG 是静态图，没有 hover，所以报告会把关键信息直接铺在图上：形态框、信号矩阵、本期研判、失效位和动作倾向都会可见。

## 覆盖范围

| 族 | 数量 | 典型形态 |
| --- | ---: | --- |
| 反转形态 | 22 | 锤子线、上吊线、吞没、乌云盖顶、刺透、孕线、红三兵、三只乌鸦 |
| 星线族 | 9 | 启明星、黄昏星、十字星、流星、倒锤子、弃婴 |
| 持续形态 | 6 | 上升窗口、下降窗口、上升三法、下降三法、分手线 |
| 十字线族 | 5 | 标准十字线、长腿十字、墓碑十字、蜻蜓十字、三星 |
| 长周期图形 | 8 | 三山顶、头肩顶、三川底、头肩底、圆形顶、平底锅底 |

形态真相源在 `patterns/<slug>/`：每个形态包含构造说明、买卖意见、规则代码和验证报告。

## 数据与验证

- 数据源：Baostock 前复权日线，`adjustflag=2`。
- 默认窗口：未指定日期时，取最近 20 个交易日；长周期图形会自动使用更长窗口。
- 验证方式：每个形态都有合成正例、合成反例和真实日线抽样验证。

运行全量合成测试：

```bash
python3 tests/tools/run_synthetic.py --fail-fast
```

## 目录

```text
SKILL.md            skill 入口与总路由
patterns/           50 个形态的规则、构造、信号和验证报告
references/         按原书章节整理的形态族说明
scripts/fetch_qfq.py        Baostock 前复权数据与证券简称入口
scripts/render_chart.py     HTML K 线报告生成器
scripts/html_to_png.py      Playwright HTML 转 PNG
tests/              合成测试与真实数据扫描工具
CASE.md             端到端使用案例
```

## 依赖

基础识别需要：

```bash
python3 -m pip install baostock pandas
```

生成 PNG 需要 Playwright：

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
```

## 免责声明

本项目仅复现《日本蜡烛图技术》的教学含义，不构成投资建议，不保证盈利。单一形态不应作为交易依据，实际交易需结合趋势确认、后续 K 线、支撑阻力、仓位管理和个人风险承受能力。

如果这个 skill 对你有帮助，欢迎 star。让更多人少一点玄学画线，多一点可复现的规则和清楚的风险边界。
