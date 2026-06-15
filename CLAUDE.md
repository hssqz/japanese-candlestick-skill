# japanese-candlestick-techniques - 《日本蜡烛图技术》书籍 ingest 语料库

PDF + ingest pipeline 抽取产物（纯数据资产，无代码）
原书: 史蒂夫·尼森 著 / 丁圣元 译 / 湖南文艺出版社 2020 / ISBN 9787540493738

<directory>
raw/         - ingest 流水线产物 (1子目录: extracts; 2清单: manifest.json, chunks.jsonl)
.meta/       - ingest 增量缓存 (git 忽略, 机器本地状态)
</directory>

<config>
.gitignore   - 忽略 .DS_Store 与 .meta/ 本地缓存
</config>

<data_model>
单一真相源: PDF → 切成 20 chunk → 每 chunk 抽取为 raw/extracts/*.txt
元数据双相: manifest.json (人读, 嵌套) 与 chunks.jsonl (机读, 行式) 同源, 须同步
chunk 命名: chunk-{ordinal:05d}-{title 派生 slug}, ordinal 为切分顺序唯一键
</data_model>

<known_issues>
SECTION-DRIFT: [已缓解] title 与 section_path[-1] 含书签噪声不可信; 已加 canonical_chapter 字段 (= section_path[0], 唯一可信归属), 下游一律以它为准
DUP-HASH: [已解决] 原 05/06/07/16 为 umbrella 重复版, 已删, 保留 11/12/13/18 (章节归位版); ordinal 留洞为有意为之
</known_issues>

法则: 极简·稳定·导航·版本精确
