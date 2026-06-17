#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 tushare(pro_bar) + ~/.tushare_token
[OUTPUT]: CLI 拉取前复权日线→缓存 CSV→打印; load_qfq() 供 import 复用
[POS]: scripts 数据底座, 第二层验证真实抽样的唯一取数口 (实现方案 §1.1 强制 qfq)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

CACHE = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".cache"))


def load_qfq(ts_code, start="20180101", end="20260101", use_cache=True):
    """前复权日线 → DataFrame(升序), 本地 CSV 缓存避免重复拉取。"""
    import pandas as pd
    os.makedirs(CACHE, exist_ok=True)
    fp = os.path.join(CACHE, f"{ts_code}_{start}_{end}_qfq.csv")
    if use_cache and os.path.exists(fp):
        return (pd.read_csv(fp, dtype={"trade_date": str})
                  .sort_values("trade_date").reset_index(drop=True))
    import tushare as ts
    ts.set_token(open(os.path.expanduser("~/.tushare_token")).read().strip())
    df = ts.pro_bar(ts_code=ts_code, adj="qfq", start_date=start, end_date=end)
    if df is None or len(df) == 0:
        raise SystemExit(f"no data for {ts_code}")
    df = df.sort_values("trade_date").reset_index(drop=True)
    df.to_csv(fp, index=False)
    return df


if __name__ == "__main__":
    code  = sys.argv[1] if len(sys.argv) > 1 else "600519.SH"
    start = sys.argv[2] if len(sys.argv) > 2 else "20180101"
    end   = sys.argv[3] if len(sys.argv) > 3 else "20260101"
    df = load_qfq(code, start, end)
    print(f"{len(df)} bars [{code}] -> {CACHE}/{code}_{start}_{end}_qfq.csv")
    print(df.tail(3).to_string(index=False))
