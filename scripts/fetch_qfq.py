#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 baostock.query_history_k_data_plus(adjustflag=2)、query_stock_basic + pandas
[OUTPUT]: CLI 拉取 Baostock 前复权日线→缓存 CSV→打印; load_qfq()/load_stock_name() 供 import 复用
[POS]: scripts 数据底座, skill 主动取 A 股日线的唯一入口; 默认最近 20 个交易日
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta
from pathlib import Path


CACHE = Path(__file__).resolve().parents[1] / ".cache"
DEFAULT_RECENT_BARS = 20
DEFAULT_LOOKBACK_DAYS = 90
ADJUSTFLAG_QFQ = "2"  # Baostock: 1=后复权, 2=前复权, 3=不复权
FIELDS = (
    "date",
    "code",
    "open",
    "high",
    "low",
    "close",
    "preclose",
    "volume",
    "amount",
    "adjustflag",
    "turn",
    "tradestatus",
    "pctChg",
)


def load_qfq(ts_code, start=None, end=None, use_cache=True, bars=None, lookback_days=DEFAULT_LOOKBACK_DAYS):
    """Baostock 前复权日线 → DataFrame(升序)。

    兼容旧名 ts_code/load_qfq: 输入可为 600519.SH / 000001.SZ / sh.600519 / sz.000001。
    不传 start/end 时, 默认返回最近 20 个交易日; 传入明确区间时默认返回全区间。
    """
    import pandas as pd

    code = to_baostock_code(ts_code)
    start_date, end_date, tail_n = resolve_range(start, end, bars, lookback_days)
    fp = cache_path(code, start_date, end_date)

    if use_cache and fp.exists():
        df = pd.read_csv(fp, dtype={"date": str, "trade_date": str, "code": str, "adjustflag": str})
    else:
        df = fetch_baostock_df(code, start_date, end_date)
        CACHE.mkdir(parents=True, exist_ok=True)
        df.to_csv(fp, index=False)

    df = normalize_frame(df)
    if tail_n:
        df = df.tail(tail_n).reset_index(drop=True)
    return df


def load_stock_name(ts_code, use_cache=True) -> str:
    """Baostock 证券简称 → 中文展示名; 查询失败时退回标准代码。"""
    code = to_baostock_code(ts_code)
    fallback = to_market_suffix_code(code)
    fp = stock_name_cache_path(code)

    if use_cache and fp.exists():
        cached = fp.read_text(encoding="utf-8").strip()
        if cached:
            return cached

    try:
        name = fetch_stock_name(code)
    except (SystemExit, Exception):
        name = ""
    title = name or fallback

    if use_cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        fp.write_text(title, encoding="utf-8")
    return title


def fetch_baostock_df(code: str, start: str, end: str):
    import pandas as pd

    bs = import_baostock()
    lg = bs.login()
    if lg.error_code != "0":
        raise SystemExit(f"baostock login failed: {lg.error_code} {lg.error_msg}")
    try:
        rs = bs.query_history_k_data_plus(
            code,
            ",".join(FIELDS),
            start_date=start,
            end_date=end,
            frequency="d",
            adjustflag=ADJUSTFLAG_QFQ,
        )
        if rs.error_code != "0":
            raise SystemExit(f"{code}: query failed {rs.error_code} {rs.error_msg}")

        rows = []
        while rs.next():
            row = dict(zip(FIELDS, rs.get_row_data()))
            if row.get("tradestatus", "1").strip() in ("", "1"):
                rows.append(row)
    finally:
        bs.logout()

    if not rows:
        raise SystemExit(f"no qfq daily data for {code} in {start}..{end}")
    return pd.DataFrame(rows)


def fetch_stock_name(code: str) -> str:
    bs = import_baostock()
    lg = bs.login()
    if lg.error_code != "0":
        return ""
    try:
        rs = bs.query_stock_basic(code=code)
        if rs.error_code != "0":
            return ""
        fields = getattr(rs, "fields", ("code", "code_name", "ipoDate", "outDate", "type", "status"))
        while rs.next():
            row = dict(zip(fields, rs.get_row_data()))
            return row.get("code_name", "").strip()
    finally:
        bs.logout()
    return ""


def normalize_frame(df):
    df = df.copy()
    for field in ("open", "high", "low", "close", "preclose", "volume", "amount", "turn", "pctChg"):
        if field in df:
            df[field] = df[field].astype(float)
    df["date"] = df["date"].astype(str)
    df["trade_date"] = df["date"].str.replace("-", "", regex=False)
    df["ts_code"] = df["code"].map(to_market_suffix_code)
    df = df.sort_values("trade_date").reset_index(drop=True)
    validate_ohlc(df)
    return df


def validate_ohlc(df) -> None:
    bad_adjust = set(df.get("adjustflag", "").astype(str)) - {ADJUSTFLAG_QFQ, ""}
    if bad_adjust:
        raise ValueError(f"expected Baostock adjustflag=2(qfq), got {sorted(bad_adjust)}")
    for i, row in df.iterrows():
        high = float(row["high"])
        low = float(row["low"])
        if high < max(float(row["open"]), float(row["close"]), low):
            raise ValueError(f"row {i}: high below OHLC member")
        if low > min(float(row["open"]), float(row["close"]), high):
            raise ValueError(f"row {i}: low above OHLC member")


def resolve_range(start, end, bars, lookback_days):
    end_date = normalize_date(end) if end else date.today().strftime("%Y-%m-%d")
    default_recent = start is None and end is None
    tail_n = DEFAULT_RECENT_BARS if default_recent and bars is None else bars

    if start:
        start_date = normalize_date(start)
    else:
        days = max(int(lookback_days), (int(tail_n or DEFAULT_RECENT_BARS) * 3) + 30)
        start_date = (parse_date(end_date) - timedelta(days=days)).strftime("%Y-%m-%d")
    return start_date, end_date, tail_n


def normalize_date(value) -> str:
    if isinstance(value, date):
        return value.strftime("%Y-%m-%d")
    text = str(value)
    for fmt in ("%Y-%m-%d", "%Y%m%d"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    raise ValueError(f"invalid date {value!r}; expected YYYY-MM-DD or YYYYMMDD")


def parse_date(value: str) -> date:
    return datetime.strptime(normalize_date(value), "%Y-%m-%d").date()


def to_baostock_code(code) -> str:
    text = str(code).strip()
    lower = text.lower()
    if lower.startswith(("sh.", "sz.")):
        return lower
    if "." in text:
        symbol, market = text.split(".", 1)
        return f"{market.lower()}.{symbol.zfill(6)}"
    if text.startswith(("6", "9")):
        return f"sh.{text.zfill(6)}"
    return f"sz.{text.zfill(6)}"


def to_market_suffix_code(code: str) -> str:
    market, symbol = code.split(".", 1)
    return f"{symbol}.{market.upper()}"


def cache_path(code: str, start: str, end: str) -> Path:
    start_key = start.replace("-", "")
    end_key = end.replace("-", "")
    return CACHE / f"{code}_{start_key}_{end_key}_baostock_qfq.csv"


def stock_name_cache_path(code: str) -> Path:
    return CACHE / f"{code}_baostock_name.txt"


def import_baostock():
    try:
        import baostock as bs
    except ModuleNotFoundError as exc:
        raise SystemExit("baostock is not installed; run: python3 -m pip install --user baostock") from exc
    return bs


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch Baostock qfq daily bars. Default: latest 20 trading days.")
    parser.add_argument("code", nargs="?", default="600519.SH", help="600519.SH / sh.600519 / 000001.SZ / sz.000001")
    parser.add_argument("start", nargs="?", help="optional start date, YYYY-MM-DD or YYYYMMDD")
    parser.add_argument("end", nargs="?", help="optional end date, YYYY-MM-DD or YYYYMMDD")
    parser.add_argument("--bars", type=int, help="return only the latest N trading bars after fetching")
    parser.add_argument("--lookback-days", type=int, default=DEFAULT_LOOKBACK_DAYS, help="calendar lookback when start is omitted")
    parser.add_argument("--no-cache", action="store_true", help="ignore local .cache CSV")
    args = parser.parse_args()

    df = load_qfq(
        args.code,
        start=args.start,
        end=args.end,
        use_cache=not args.no_cache,
        bars=args.bars,
        lookback_days=args.lookback_days,
    )
    code = to_baostock_code(args.code)
    print(f"{len(df)} qfq daily bars [{code}] source=baostock adjustflag=2")
    print(df.tail(min(len(df), DEFAULT_RECENT_BARS)).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
