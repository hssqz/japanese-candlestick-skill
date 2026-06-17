# scripts/
> L2 | 父级: ../CLAUDE.md

形态验证的可执行工具。当前只有数据底座, 扫描/验证逻辑由各形态 tests/ 自带。

成员清单
fetch_qfq.py: Tushare 前复权日线拉取 + .cache CSV 缓存; load_qfq(ts_code,start,end) 供 import; 第二层真实抽样唯一取数口 (实现方案 §1.1 强制 adj='qfq')

法则: 前复权铁律·缓存优先·一行一文件

[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
