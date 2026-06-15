# raw/
> L2 | 父级: ../CLAUDE.md

ingest 流水线的全部产物。元数据与正文分离: 清单描述结构, extracts 承载内容。

成员清单
manifest.json: chunk 元数据主清单, 嵌套对象 {chunk_id: {title, canonical_chapter, source_path, hash, char_count, ordinal, page_start, page_end, section_path}}, 人读首选; canonical_chapter (= section_path[0]) 是唯一可信章节归属, title 含书签噪声勿信
chunks.jsonl: 同 manifest 同源的行式镜像, 每行一 chunk, 机读/流式处理首选, 与 manifest 须保持同步
extracts/: 20 个章节正文 .txt, 见子目录 CLAUDE.md

法则: 成员完整·一行一文件·父级链接·技术词前置

[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
