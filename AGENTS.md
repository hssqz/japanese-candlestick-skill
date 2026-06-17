# japanese-candlestick - 《日本蜡烛图技术》蜡烛形态识别 Claude Code Skill

单一 skill：给 A 股代码或 K 线 → 取 Baostock 前复权日线 / 识别蜡烛形态 → 复现原书买卖操作意见。50 形态 (42 固定窗口蜡烛 + 8 长周期图形)，每个经 OHLC 判别式 + Baostock 前复权日线双层验证。
仓库 = skill 本体：`npx skills add hssqz/japanese-candlestick-skill`（全局加 `-g`）整仓拉到 `~/.claude/skills/japanese-candlestick/`，根目录 `SKILL.md` 即入口。
原书: 史蒂夫·尼森 著 / 丁圣元 译 / 湖南文艺出版社 2020 / ISBN 9787540493738

<directory>
patterns/    - 形态规则库 (双层验证产物 + 真相源): candle.py 固定窗口几何 + formations.py 峰谷检测 + thresholds.py 阈值 + patterns.index.json 50形态索引 + <slug>/ 各形态
references/  - 五章详解 (SKILL.md 的展开): reversal/star/continuation/doji/formation.md, 各列一族形态的几何判别要点 + 买卖意见表
scripts/     - 工具链: fetch_qfq.py Baostock 前复权数据/证券简称底座 + render_chart.py 蜡烛形态 HTML/PNG 出图(框选窗口+投资意见) + html_to_png.py 渲染原子
raw/         - 原书 ingest 语料 (1子目录: extracts; 2清单: manifest.json, chunks.jsonl)
tests/       - 跨形态测试集与验收工具: fixtures/ 分层数据 + tools/ Baostock CSV 契约检查与真实数据扫描
.meta/       - ingest 增量缓存 (git 忽略, 机器本地状态)
.cache/      - Baostock 前复权日线 CSV 缓存 (git 忽略)
</directory>

<config>
SKILL.md     - skill 唯一入口/总路由 (name: japanese-candlestick): 50 形态识别 + 买卖意见 + 输出格式, 路由到 references/ 详解与 patterns/ 真相源
README.md    - 项目门面: npx skillmage 安装 + 50 形态五族清单 + 双层验证说明 + 免责
DISCLAIMER.md - 完整免责声明 (中英): 教学复现 / 非投资建议 / 风险自负
LICENSE      - MIT (c) 2026 hssqz
CASE.md      - 实战文档: 真实日线命中演示 端到端用法 (锤子/启明星/看跌孕线三例 + 批量扫描)
RETRO.md     - 复盘文档: 从书→PRD→loop→skill→实践→miniapp 全程, 以"人的 input 在协作中的角色"为主轴 + 可复用 playbook
上证形态.html - miniapp 雏形: Wind 终端风格自绘K线 + 形态标注 + hover买卖意见卡 + 缩放/平移/多日红框 (上证近一年)
.gitignore   - 忽略 .DS_Store / .meta/ / .cache/ / __pycache__/ / output/ / tests/fixtures/real/baostock/*.csv / real_counts.local.json
prd.md       - 规划文档: 把本语料蒸馏成「双层验证」的蜡烛形态 skill = 识别(construction+rule) + 买卖意见(signal) (对齐 slavingia/skills)
实现方案.md  - 工程方案: 按章节把形态形式化为 OHLC 判别式, 拿前复权日线做第二层验证 (历史版本曾用 Tushare, 当前数据底座为 Baostock)
loop设计方案.md - 循环方案: 逐形态七步闭环的自驱 loop, 状态压进 patterns.index.json, 无状态 loop + 人审闸门
</config>

<data_model>
真相源链: 原书 PDF → raw/ 切 chunk 抽取 → patterns/<slug>/ 形式化为 construction.md/signal.md/rule.py (双层验证) → references/<章>.md 分族详解 → SKILL.md 总路由
patterns.index.json: 50 形态的索引 + 验证状态 (status/signal_status/metrics), 是形态库的唯一状态源
raw 元数据双相: manifest.json (人读, 嵌套) 与 chunks.jsonl (机读, 行式) 同源, 须同步
chunk 命名: chunk-{ordinal:05d}-{title 派生 slug}, ordinal 为切分顺序唯一键
tests 数据分层: synthetic/book/real/expected 分离; Baostock CSV 先过 contract 再进 scan_real_dataset, 真实数据只作回归不作真值
</data_model>

<known_issues>
SECTION-DRIFT: [已缓解] title 与 section_path[-1] 含书签噪声不可信; 已加 canonical_chapter 字段 (= section_path[0], 唯一可信归属), 下游一律以它为准
DUP-HASH: [已解决] 原 05/06/07/16 为 umbrella 重复版, 已删, 保留 11/12/13/18 (章节归位版); ordinal 留洞为有意为之
HIGH-WAVE: [wontfix] 高浪线因抽取语料无「高浪」原文未入库, 50 形态不含它 (留待 v2 补 spinning-top)
</known_issues>

法则: 极简·稳定·导航·版本精确
