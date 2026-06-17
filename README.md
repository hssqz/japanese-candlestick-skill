# 日本蜡烛图技术 · Claude Code Skill

把史蒂夫·尼森《日本蜡烛图技术》（丁圣元 译 / 湖南文艺出版社 2020 / ISBN 9787540493738）
蒸馏成一个 Claude Code skill：**既能识别蜡烛形态，又能给出该形态对应的买卖操作意见**。

共 **50 个形态**（42 固定窗口蜡烛 + 8 长周期图形），每个形态都经 OHLC 判别式 + Baostock 前复权日线**双层验证**才入库。

---

## 安装

> 安装后请**重启 Claude Code / 开新会话**，skill 才会被加载。装好直接问形态题即可触发，用例见 [`CASE.md`](./CASE.md)。

### 方式一：一键安装（推荐）

```bash
npx skills add hssqz/japanese-candlestick-skill
```

会把整个仓库拉下来，装成名为 `japanese-candlestick` 的 skill（`SKILL.md` 在根目录即被识别）。
scope 自动判断：在某个项目目录里则装到该项目，否则装到全局。想强制全局装给 Claude Code，加 `-g`：

```bash
npx skills add hssqz/japanese-candlestick-skill -g
```

### 方式二：手动安装（git clone）

```bash
git clone https://github.com/hssqz/japanese-candlestick-skill.git ~/.claude/skills/japanese-candlestick
```

卸载：`npx skills remove japanese-candlestick`（或手动 `rm -rf ~/.claude/skills/japanese-candlestick`）

---

## 用法

装好后，把 A 股代码、K 线 / OHLC 数据（或形态描述、行情截图）丢给 Claude 并提问，例如：

- "看下 600519 最近 20 个交易日有没有见顶形态。"
- "这组 K 线是不是锤子线？该怎么操作？"
- "上升趋势顶部出现了一根十字星，意味着什么？"
- "帮我看看最近这段日线有没有看跌孕线 / 黄昏星 / 头肩顶。"

Claude 会：**必要时先用 Baostock 拉前复权日线（未给日期默认最近 20 个交易日）→ 判趋势 → 定位形态族 → 核验构造（可调 `patterns/<slug>/rule.py`）→ 复现原书买卖意见 → 附免责声明**。
默认先输出文字分析；若你需要，它还能继续生成一张带形态标注的 K 线 HTML/PNG 图：形态窗口会被框选，下方用信号矩阵给出原书口径的确认、止损与动作倾向。
端到端实战演示（含批量扫描真实日线）见 [`CASE.md`](./CASE.md)。

---

## 覆盖的 50 个形态（按原书章节分五族）

| 族 | 章节 | 数 | 详解 | 何时触发 |
|----|------|:--:|------|------|
| **反转形态** | 第四 + 六章 | 22 | [`references/reversal.md`](./references/reversal.md) | 反转、见顶见底、孕线/红三兵/吞没/捉腰带/三只乌鸦… |
| **星线族** | 第五章 | 9 | [`references/star.md`](./references/star.md) | 启明/黄昏星、十字星、流星、倒锤子、弃婴 |
| **持续形态** | 第七章 | 6 | [`references/continuation.md`](./references/continuation.md) | 窗口/跳空、上升下降三法、分手线、跳空并列 |
| **十字线族** | 第八章 | 5 | [`references/doji.md`](./references/doji.md) | 十字线、墓碑/蜻蜓/长腿十字、三星 |
| **长周期图形** | 第六章 | 8 | [`references/formation.md`](./references/formation.md) | 大级别见顶见底：三山/头肩顶底、圆形顶底、顶部/底部 V 形反转 |

> 前四族是**固定窗口蜡烛形态**（1~5 根，`patterns/candle.py` 几何）；长周期图形是**数十根的图形相**（`patterns/formations.py` 峰谷检测），识别为启发式。
> 已知边界：`high-wave`（高浪线）因抽取语料无「高浪」原文标 wontfix（不计入 50）；`rounding-top` / `pan-bottom` 因原书要求的跳空确认在 A 股前复权日线极罕见，真实近 0 命中（如实标注于 `verify-report.md`）。

---

## 双层验证（本项目的硬通货）

每个形态穿过两道关才入库（`status=verified`）：

1. **第一层 抽取保真度**：构造描述 + 买卖意见对回原书原文，无杜撰（产物 `patterns/<slug>/construction.md` + `signal.md`，含原文引用）。
2. **第二层 可执行识别**：构造写成 OHLC 判别式（`patterns/<slug>/rule.py`），用合成正/反例 + Baostock 前复权真实日线测命中（漏报/误报，报告见 `verify-report.md`）。

买卖意见（signal）只验证「忠实于原书」，**不做盈利回测**（详见 `prd.md` §5.3）。

---

## 目录

```
SKILL.md          总路由：skill 唯一入口（识别 + 买卖意见 + 输出格式）
references/        五章详解：reversal / star / continuation / doji / formation.md
patterns/         形态规则库（真相源）：
                    candle.py 固定窗口几何 · formations.py 峰谷检测 · thresholds.py 阈值
                    patterns.index.json 50 形态索引+验证状态
                    <slug>/{construction,signal,rule,tests,verify-report}
scripts/          fetch_qfq.py — Baostock 前复权数据与证券简称底座（默认最近20个交易日）
                  render_chart.py — 生成终端风格 K 线形态 HTML, 框选形态窗口并压缩成信号矩阵, 可选 --png
                  html_to_png.py — Playwright/Chromium HTML→PNG 渲染原子
raw/              原书 ingest 语料（chunk extracts + 双相元数据）
CASE.md           实战：真实日线端到端命中演示
RETRO.md          复盘：从书 → PRD → loop → skill → 实践的全程
```

规划/工程/循环文档见 [`prd.md`](./prd.md) / [`实现方案.md`](./实现方案.md) / [`loop设计方案.md`](./loop设计方案.md)。

---

## ⚠️ 免责声明

本 skill 输出的买卖操作意见**仅为《日本蜡烛图技术》教学含义的复现，非投资建议，不保证盈利，据此交易风险自负。**
单一形态不构成交易依据，尼森原书反复强调需趋势确认 + 后续 K 线确认。完整声明见 [`DISCLAIMER.md`](./DISCLAIMER.md)。
