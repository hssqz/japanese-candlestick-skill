<div align="center">

# 📊 日本蜡烛图技术 · Candlestick Skill

**把史蒂夫·尼森《日本蜡烛图技术》整本书，蒸馏成一个会识别形态、会复现原书买卖意见、还不跟你吹牛的 Claude Code / Codex 技能。**

<p>
  <img src="https://img.shields.io/badge/形态库-50%20个全部%20verified-2ec16e?style=flat-square">
  <img src="https://img.shields.io/badge/形态族-5%20大族-2f8fff?style=flat-square">
  <img src="https://img.shields.io/badge/数据源-Baostock%20前复权-ffb224?style=flat-square">
  <img src="https://img.shields.io/badge/运行于-Claude%20Code%20·%20Codex-ff453a?style=flat-square">
  <img src="https://img.shields.io/badge/license-MIT-6f7e8e?style=flat-square">
</p>

<img src="./assets/banner.png" alt="蜡烛形态扫描终端：上证指数近一年，红涨绿跌，K 线上标注形态并框选" width="100%">

<br>

```bash
npx skills add hssqz/japanese-candlestick-skill
```

**给一个 A 股代码 → 自动取数 → 识别 50 个蜡烛形态 → 复现原书口径的买卖意见 → 老实标注信号强弱与失效位 → 需要时出图。**

</div>

---

## 为什么做这个

K 线工具满天飞，但它们大多只回答一个问题：**「像不像某个形态」**。

它们几乎从不回答**「像了又怎样」**——形态怎么构造的、要先有什么趋势前提、要等什么后续确认、止损失效位画在哪、尼森原书到底是怎么说的。这些被工具集体省略的细节，恰恰是交易者真正要的东西。

这个 skill 把它们一次性补齐，并且坚持一条原则：**只复现原书，绝不替原书吹牛。**

```
  ┌─────────────────────────────────────────────────────────────┐
  │  普通形态库 ：这是「锤子线」。                                  │
  │                                                               │
  │  本  skill  ：这是「锤子线」（下降末端 ✅ / 小实体 / 长下影）。  │
  │              原书口径——看涨底部反转，锤子线无需后续确认；       │
  │              止损设最低 14.98，跌破则看涨预期失效。             │
  │              ⚠️ 单一形态不构成交易依据，附免责。                │
  └─────────────────────────────────────────────────────────────┘
```

---

## 30 秒看懂它怎么干活

```mermaid
flowchart LR
    A["输入 A 股代码<br/>600519.SH"] --> B["Baostock<br/>前复权日线"]
    B --> C{"判先行趋势<br/>up / down"}
    C --> D["扫描 50 个形态<br/>OHLC 判别式"]
    D --> E["命中结论<br/>逐条核验构造"]
    E --> F["原书买卖意见<br/>方向 · 确认 · 止损"]
    F --> G["免责声明"]
    G --> H["可选：出图<br/>HTML / PNG 框选标注"]
    style A fill:#0f1620,stroke:#2f8fff,color:#c6d3df
    style F fill:#0f1620,stroke:#ff453a,color:#c6d3df
    style H fill:#0f1620,stroke:#22c993,color:#c6d3df
```

整套默认是「先文字、后出图」：取前复权日线 → 判趋势 → 扫 50 形态 → 给命中结论 → 给确认/止损/动作 → 免责 → 询问是否需要图。

---

## 它长什么样

一张报告，把**识别结论、形态标注、原书买卖意见、本期研判**全铺在同一块终端上：

<p align="center">
  <img src="./assets/candlestick-demo.png" alt="平安银行 K 线形态报告：日线 + 形态框选标注 + 信号矩阵意见卡 + 本期研判" width="900">
</p>

> 上半部是**自绘 K 线**（红涨绿跌、形态窗口被矩形框选、形态名直接标在 K 线上）；下半部是**信号矩阵**——每个命中形态一张意见卡，写清「方向 / 强度 / 确认条件 / 失效位 / 建议操作」，全部源自原书；最底是**本期研判**，把多空信号汇总成一句话倾向。PNG 是静态图没有 hover，所以关键信息全部直接铺在图上。

---

## 护城河：双层验证（以及「不吹牛」）

市面上的形态识别，大多停在「几何匹配」。这个 skill 多走了两步——这也是它的护城河：**每个形态都要穿过两道关，`status=verified` 才入库。**

```mermaid
flowchart TB
    Book["《日本蜡烛图技术》原文语料"] --> L1
    subgraph L1["第一层 · 抽取保真"]
        C1["construction.md<br/>构造 + 原文引用"]
        S1["signal.md<br/>买卖意见 + 页码出处"]
    end
    L1 --> L2
    subgraph L2["第二层 · 可执行识别"]
        R["rule.py<br/>OHLC 判别式 detect(bars, trend)"]
        T["合成正例 / 反例<br/>+ 真实前复权日线抽样"]
    end
    L2 --> V{"两层皆过？"}
    V -->|是| OK["status: verified ✅<br/>入库"]
    V -->|否| FIX["打回 · 修规则或标注边界"]
    FIX --> L2
    style OK fill:#0f1620,stroke:#22c993,color:#c6d3df
    style Book fill:#0f1620,stroke:#ffb224,color:#c6d3df
```

- **第一层 · 抽取保真**：每个形态的构造与买卖意见，都对回原书原文、标注出处，**不杜撰、不脑补**。
- **第二层 · 可执行识别**：构造写成 OHLC 判别式，用合成正/反例 + 真实前复权日线测命中，**漏报误报如实记录**在 `verify-report.md`。

而最关键的一条原则是——**signal 只验证「忠实于原书」，绝不做盈利回测、绝不承诺收益。**

> 孕线在原书里就是弱信号，skill 就如实说「较弱、需验证、别单凭它开空」；连原书没给的止损位，都老实标成 `[补定义]` 而不是随手编一个。
>
> **在一个遍地「稳赚」「必涨」的领域，「不吹牛」本身就是一种稀缺。**

| | 普通形态库 | 本 skill |
| --- | --- | --- |
| 识别 | 几何匹配 | 几何 **+ 趋势前提 + 双层验证** |
| 买卖意见 | 没有 / 自己编 | **复现原书原文，标页码** |
| 信号强弱 | 一律「信号」 | **如实分级**（主要 / 较弱 / 预警） |
| 止损失效位 | 多半没有 | **每个形态都给**，原书没给就标 `[补定义]` |
| 是否承诺收益 | 常暗示「稳赚」 | **明确不回测、不承诺** |
| 复权处理 | 常忽略 | **强制前复权**，避免除权假跳空污染窗口形态 |

---

## 一个形态，从 K 线到操作意见

以**锤子线**为例（真实数据：平安银行 `000001.SZ`，2020-12-15，下跌末端）：

```
   15.55 ┤    ╷           上影 0.04（几乎没有）
   15.51 ┤   ┌┴┐  开
   15.46 ┤   └┬┘  收      小实体  body_r = 0.09
         ┤    │
         ┤    │           长下影 0.48 ≈ 实体的 9 倍
         ┤    │
   14.98 ┤    ╵           最低 → 跌破即看涨失效
         └──────────────────────────────────────────
            锤子线 Hammer · 下降末端见底 · 趋势前提=down
```

skill 实际输出（结构固定，三段式）：

```text
【识别结论】
命中形态：锤子线 Hammer  ［slug: hammer］
趋势前提：下降末端 ✅（同样几何若在上涨末端，则是看跌的「上吊线」）
构造核验：小实体(0.09) ✅ · 长下影(0.84) ✅ · 几无上影(0.07) ✅
信号强度：底部反转 —— 锤子线无需后续确认

【买卖操作意见】（源自《日本蜡烛图技术》第四章 → patterns/hammer/signal.md）
方向：看涨
确认：锤子线无需后续验证（与上吊线相反）
止损失效位：跌破锤子线最低 14.98，看涨预期失效
建议操作：(a) 收市确认后买入，风险 = 入场价 − 14.98；
          (b) 等回调进下影区间再买，缩小风险敞口

【免责声明】
仅为《日本蜡烛图技术》教学含义复现，非投资建议，不保证盈利，据此交易风险自负。
```

> 关键点全在那句**「趋势前提=down」**：锤子线和上吊线**几何完全一样**，全靠先行趋势区分。这正是「几何匹配」做不到、而本 skill 必做的一步。完整端到端演示（含启明星、看跌孕线）见 [`CASE.md`](./CASE.md)。

---

## 覆盖全书 50 个形态

```mermaid
pie showData
    title 50 个形态 · 五族分布
    "反转形态" : 22
    "星线族" : 9
    "长周期图形" : 8
    "持续形态" : 6
    "十字线族" : 5
```

| 族 | 数量 | 典型形态 | 详解 |
| --- | ---: | --- | --- |
| **反转形态** | 22 | 锤子线、上吊线、吞没、乌云盖顶、刺透、孕线、红三兵、三只乌鸦、捉腰带、反击线… | [`references/reversal.md`](./references/reversal.md) |
| **星线族** | 9 | 启明星、黄昏星、十字星、流星、倒锤子、弃婴、十字启明/黄昏星 | [`references/star.md`](./references/star.md) |
| **持续形态** | 6 | 上升/下降窗口、上升/下降三法、分手线、跳空并列阳线 | [`references/continuation.md`](./references/continuation.md) |
| **十字线族** | 5 | 标准十字线、长腿十字、墓碑十字、蜻蜓十字、三星 | [`references/doji.md`](./references/doji.md) |
| **长周期图形** | 8 | 三山顶、头肩顶、三川底、头肩底、圆形顶、平底锅底、塔形顶/底 | [`references/formation.md`](./references/formation.md) |

> 每个形态的**真相源**在 `patterns/<slug>/`：构造说明 `construction.md` · 买卖意见 `signal.md` · 规则代码 `rule.py` · 验证报告 `verify-report.md`。前四族是固定窗口蜡烛（1～5 根），长周期图形是数十根的图形相（峰谷检测，识别为启发式、信号偏晚）。

---

## 装上它

```bash
# 一键安装（在项目目录里则装到项目，否则装到全局）
npx skills add hssqz/japanese-candlestick-skill

# 强制全局安装给 Claude Code / Codex
npx skills add hssqz/japanese-candlestick-skill -g
```

**安装后请重启 Claude Code / Codex 会话**，skill 才会被重新加载。卸载：`npx skills remove japanese-candlestick`。

## 怎么问它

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

## 出图

```bash
# 最近 20 个交易日，同时出 HTML + PNG
python3 scripts/render_chart.py 000001.SZ --bars 20 --png

# 指定区间
python3 scripts/render_chart.py 600519.SH 2026-01-01 2026-06-17 --png
```

输出落在 `output/candlestick/`。形态框、信号矩阵、本期研判、失效位与动作倾向都会直接铺在图上。

---

## 数据 · 验证 · 边界

- **数据源**：Baostock 前复权日线（`adjustflag=2`）。**窗口/跳空类形态必须用前复权**——裸用未复权数据，除权跳空会把「窗口」形态全污染成误报。
- **默认窗口**：未指定日期时取最近 20 个交易日；长周期图形自动用更长窗口（需 ≥ 40 根）。
- **验证方式**：每个形态都有合成正例、合成反例、真实日线抽样三重验证。

```bash
# 跑全量合成测试
python3 tests/tools/run_synthetic.py --fail-fast
```

<details>
<summary><b>诚实地说说它的边界（点开）</b></summary>

<br>

- **单一形态 ≠ 交易依据**：尼森原书反复强调形态须**趋势确认 + 后续 K 线确认**。skill 的 signal 都写了确认条件与失效位，照做。
- **长周期图形是启发式**：三山/头肩/圆形/塔形是大级别主观图形，识别精度不及固定窗口蜡烛；`rounding-top` / `pan-bottom` 因原书要求的跳空确认在 A 股前复权日线**真实近 0 命中**，已在各自 `verify-report.md` 如实标注。
- **已知缺口**：`high-wave`（高浪线）因抽取语料无「高浪」原文，列为 wontfix，**不计入 50 形态**。
- **signal 只复现原书含义、对回页码，不做回测、不承诺有效。**

</details>

<details>
<summary><b>目录结构与依赖（点开）</b></summary>

<br>

```text
SKILL.md            skill 入口与总路由（识别 + 买卖意见 + 输出格式）
patterns/           50 个形态的规则、构造、信号、验证报告（真相源）
references/         按原书章节整理的五族详解
scripts/
  fetch_qfq.py        Baostock 前复权数据与证券简称入口
  render_chart.py     HTML K 线报告生成器
  html_to_png.py      Playwright HTML 转 PNG
tests/              合成测试与真实数据扫描工具
CASE.md             端到端使用案例（真实日线命中演示）
```

```bash
# 基础识别
python3 -m pip install baostock pandas

# 生成 PNG（可选）
python3 -m pip install playwright
python3 -m playwright install chromium
```

</details>

---

## ⚠️ 免责声明

> 本项目仅复现《日本蜡烛图技术》（史蒂夫·尼森 著 / 丁圣元 译 / 湖南文艺出版社 2020 / ISBN 9787540493738）的**教学含义**，**不构成投资建议，不保证盈利**。单一形态不应作为交易依据，实际交易需结合趋势确认、后续 K 线、支撑阻力、仓位管理与个人风险承受能力。完整声明见 [`DISCLAIMER.md`](./DISCLAIMER.md)。

---

<div align="center">

如果这个 skill 对你有帮助，欢迎 **⭐ star**。

让更多人**少一点玄学画线，多一点可复现的规则和清楚的风险边界。**

</div>
