# scripts/
> L2 | 父级: ../AGENTS.md

形态验证与出图工具。数据底座、HTML 报告、PNG 渲染分层, 规则逻辑只从 patterns/ 导入。

成员清单
fetch_qfq.py: Baostock 前复权日线拉取 (adjustflag=2) + 证券简称查询 + .cache 缓存; load_qfq()/load_stock_name() 供 import; 未给日期默认最近20个交易日
html_to_png.py: Playwright/Chromium HTML→PNG 渲染原子; 截 body 元素, 2x 高清, 不理解行情数据
render_chart.py: Baostock 日线→50形态扫描→终端风格 K 线 HTML 报告; 框选命中窗口并把 signal.md 压缩成信号矩阵; 可选 --png 调用 html_to_png.py 输出 PNG

法则: 前复权铁律·缓存优先·规则不复制·出图可复现

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
