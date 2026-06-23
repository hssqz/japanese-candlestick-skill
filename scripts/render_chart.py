#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 fetch_qfq.load_qfq/load_stock_name 的 Baostock 前复权日线与证券简称、patterns/*/rule.py、patterns/candle.trend_before
[OUTPUT]: CLI 生成蜡烛形态 HTML 报告; 框选命中窗口、就近避让形态名称、压缩信号矩阵与可视化研判; 可选调用 html_to_png.py 生成 PNG
[POS]: scripts 的可视化编排层, 串联取数、规则扫描、HTML 落盘、信号矩阵/研判摘要与 PNG 渲染
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PATTERNS = ROOT / "patterns"
OUTPUT = ROOT / "output" / "candlestick"
DEFAULT_LONG_WINDOW = 60

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PATTERNS))

from fetch_qfq import load_qfq, load_stock_name, to_baostock_code, to_market_suffix_code  # noqa: E402
from html_to_png import render_png  # noqa: E402
from candle import trend_before  # noqa: E402


@dataclass(frozen=True)
class Rule:
    slug: str
    cn: str
    en: str
    detect: object
    window: int
    trend_context: bool


@dataclass(frozen=True)
class Hit:
    slug: str
    cn: str
    en: str
    end: int
    window: int
    trend: str | None
    direction: str


def load_index() -> dict:
    return json.loads((PATTERNS / "patterns.index.json").read_text(encoding="utf-8"))


def load_rules(slugs: set[str] | None = None) -> list[Rule]:
    index = load_index()
    rules = []
    for fp in sorted(PATTERNS.glob("*/rule.py")):
        slug = fp.parent.name
        if slugs and slug not in slugs:
            continue
        spec = importlib.util.spec_from_file_location("jc_rule_" + slug.replace("-", "_"), fp)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)
        meta = index.get(slug, {})
        window = window_len(fp)
        rules.append(Rule(
            slug=slug,
            cn=meta.get("cn", slug),
            en=meta.get("en", slug),
            detect=mod.detect,
            window=window,
            trend_context=window != DEFAULT_LONG_WINDOW,
        ))
    return rules


def window_len(rule_path: Path) -> int:
    source = rule_path.read_text(encoding="utf-8")
    exact = re.findall(r"len\(bars\)\s*!=\s*(\d+)", source)
    if exact:
        return int(exact[0])
    minimum = re.findall(r"len\(bars\)\s*<\s*(\d+)", source)
    if minimum:
        return max(int(x) for x in minimum)
    return DEFAULT_LONG_WINDOW


def dataframe_to_bars(df) -> list[dict]:
    bars = []
    previous = None
    for row in df.to_dict("records"):
        close = float(row["close"])
        pct = ((close - previous) / previous * 100.0) if previous else 0.0
        bars.append({
            "date": str(row["trade_date"]),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": close,
            "pct": pct,
        })
        previous = close
    return bars


def scan_hits(bars: list[dict], rules: list[Rule]) -> list[Hit]:
    closes = [bar["close"] for bar in bars]
    hits = []
    for rule in rules:
        if len(bars) < rule.window:
            continue
        for end in range(rule.window - 1, len(bars)):
            start = end - rule.window + 1
            window = bars[start:end + 1]
            trend = trend_before(closes, start) if rule.trend_context else None
            if rule.detect(window, trend=trend):
                hits.append(Hit(
                    slug=rule.slug,
                    cn=rule.cn,
                    en=rule.en,
                    end=end,
                    window=rule.window,
                    trend=trend,
                    direction=direction_for(rule.slug, trend),
                ))
    return normalize_hits(hits)


def normalize_hits(hits: list[Hit]) -> list[Hit]:
    """标准十字线被更具体十字形态覆盖时不重复显示。"""
    specific = {"long-legged-doji", "gravestone-doji", "dragonfly-doji"}
    specific_at = {hit.end for hit in hits if hit.window == 1 and hit.slug in specific}
    return [hit for hit in hits if not (hit.slug == "doji" and hit.end in specific_at)]


def direction_for(slug: str, trend: str | None) -> str:
    fixed = {
        "hammer": "bull", "engulfing-bullish": "bull", "piercing": "bull",
        "tweezers-bottom": "bull", "belt-hold-bullish": "bull",
        "harami-bullish": "bull", "three-white-soldiers": "bull",
        "morning-star": "bull", "inverted-hammer": "bull",
        "abandoned-baby-bottom": "bull", "doji-morning-star": "bull",
        "rising-window": "bull", "rising-three-methods": "bull",
        "three-rivers-bottom": "bull", "inverse-three-buddha": "bull",
        "pan-bottom": "bull", "tower-bottom": "bull", "dragonfly-doji": "bull",
        "hanging-man": "bear", "engulfing-bearish": "bear",
        "dark-cloud-cover": "bear", "tweezers-top": "bear",
        "belt-hold-bearish": "bear", "three-black-crows": "bear",
        "harami-bearish": "bear", "advance-block": "bear",
        "stalling-pattern": "bear", "upside-gap-two-crows": "bear",
        "evening-star": "bear", "shooting-star": "bear",
        "abandoned-baby-top": "bear", "doji-evening-star": "bear",
        "falling-window": "bear", "falling-three-methods": "bear",
        "three-mountains": "bear", "three-buddha-top": "bear",
        "rounding-top": "bear", "tower-top": "bear", "gravestone-doji": "bear",
        "doji": "neutral", "long-legged-doji": "neutral", "doji-star": "neutral",
        "on-neck": "neutral", "in-neck": "neutral", "thrusting": "neutral",
    }
    if slug in fixed:
        return fixed[slug]
    if trend == "up":
        return "bear" if slug in {"counterattack", "harami-cross", "tri-star"} else "bull"
    if trend == "down":
        return "bull" if slug in {"counterattack", "harami-cross", "tri-star"} else "bear"
    return "neutral"


def render_svg(bars: list[dict], hits: list[Hit]) -> str:
    width, height = 1240, 520
    left, right, top, bottom = 48, 64, 30, 42
    plot_w, plot_h = width - left - right, height - top - bottom
    hi = max(bar["high"] for bar in bars)
    lo = min(bar["low"] for bar in bars)
    pad = (hi - lo) * 0.07 or 1.0
    top_price, bottom_price = hi + pad, lo - pad
    count = len(bars)

    def x_at(i: int) -> float:
        return left + plot_w * (i + 0.5) / count

    def y_at(price: float) -> float:
        return top + plot_h * (top_price - price) / (top_price - bottom_price)

    cw = max(4, min(22, plot_w / count * 0.58))
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="蜡烛图">']
    for k in range(6):
        price = bottom_price + (top_price - bottom_price) * k / 5
        y = y_at(price)
        parts.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}"/>')
        parts.append(f'<text class="axis" x="{width-right+8}" y="{y+4:.1f}">{price:.2f}</text>')

    step = max(1, round(count / 8))
    for i, bar in enumerate(bars):
        if i % step == 0 or i == count - 1:
            parts.append(f'<text class="axis" text-anchor="middle" x="{x_at(i):.1f}" y="{height-16}">{md(bar["date"])}</text>')

    candle_boxes = []
    for i, bar in enumerate(bars):
        up = bar["close"] >= bar["open"]
        klass = "up" if up else "down"
        x = x_at(i)
        y_high = y_at(bar["high"])
        y_low = y_at(bar["low"])
        y_open = y_at(bar["open"])
        y_close = y_at(bar["close"])
        body_top = min(y_open, y_close)
        body_h = max(1.0, abs(y_close - y_open))
        fill = "var(--up)" if up else "var(--bg)"
        candle_boxes.append((x - cw / 2 - 3, y_high - 2, x + cw / 2 + 3, y_low + 2))
        parts.append(f'<line class="wick {klass}" x1="{x:.1f}" y1="{y_high:.1f}" x2="{x:.1f}" y2="{y_low:.1f}"/>')
        parts.append(
            f'<rect class="body {klass}" x="{x-cw/2:.1f}" y="{body_top:.1f}" '
            f'width="{cw:.1f}" height="{body_h:.1f}" fill="{fill}"/>'
        )

    for marker in layout_hit_markers(bars, hits, x_at, y_at, cw, left, right, width, height, bottom, candle_boxes):
        hit = marker["hit"]
        color = marker_color(hit.direction)
        parts.append(
            f'<g class="box"><title>{hit.cn} {fmt(bars[hit.end]["date"])} · {hit.window}根</title>'
            f'<rect x="{marker["x1"]:.1f}" y="{marker["y1"]:.1f}" '
            f'width="{marker["x2"]-marker["x1"]:.1f}" height="{marker["y2"]-marker["y1"]:.1f}" '
            f'stroke="{color}" fill="none"/>'
            f'<line class="leader" x1="{marker["cx"]:.1f}" y1="{marker["y1"]:.1f}" '
            f'x2="{marker["label_x"]+marker["label_w"]/2:.1f}" y2="{marker["label_y"]+5:.1f}" stroke="{color}"/>'
            f'<rect class="label-bg" x="{marker["label_x"]:.1f}" y="{marker["label_y"]-13:.1f}" '
            f'width="{marker["label_w"]:.1f}" height="17" rx="3" stroke="{color}"/>'
            f'<text x="{marker["label_x"]+6:.1f}" y="{marker["label_y"]:.1f}" '
            f'fill="{color}">{escape(hit.cn)}</text></g>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def layout_hit_markers(bars, hits, x_at, y_at, cw, left, right, width, height, bottom, candle_boxes) -> list[dict]:
    placed: list[tuple[float, float, float, float]] = []
    markers = []
    for hit in sorted(hits, key=lambda h: (h.end, -h.window, h.slug)):
        start = hit.end - hit.window + 1
        win = bars[start:hit.end + 1]
        x1 = x_at(start) - cw / 2 - 5
        x2 = x_at(hit.end) + cw / 2 + 5
        y1 = y_at(max(bar["high"] for bar in win)) - 7
        y2 = y_at(min(bar["low"] for bar in win)) + 7
        label_w = label_width(hit.cn)
        label_x, label_y = place_label(
            x1 + 4,
            label_w,
            max(14, y1 - 5),
            y2 + 18,
            left,
            width - right,
            height - bottom - 4,
            placed,
            candle_boxes,
        )
        placed.append((label_x, label_y - 14, label_x + label_w, label_y + 5))
        markers.append({
            "hit": hit,
            "x1": x1,
            "x2": x2,
            "y1": y1,
            "y2": y2,
            "cx": (x1 + x2) / 2,
            "label_x": label_x,
            "label_y": label_y,
            "label_w": label_w,
        })
    return markers


def place_label(
    preferred_x: float,
    width: float,
    above_y: float,
    below_y: float,
    left: float,
    right: float,
    floor: float,
    placed: list[tuple[float, float, float, float]],
    candle_boxes: list[tuple[float, float, float, float]],
) -> tuple[float, float]:
    y_lanes = []
    for lane in range(6):
        y_lanes.append(above_y - lane * 19)
        y_lanes.append(below_y + lane * 19)
    shifts = [0, -0.5, 0.5, -1, 1, -1.5, 1.5, -2, 2]
    fallback = None
    for y in y_lanes:
        if y < 14 or y > floor:
            continue
        for shift in shifts:
            x = clamp(preferred_x + width * shift, left, right - width)
            bbox = (x, y - 14, x + width, y + 5)
            if any(overlaps(bbox, other, pad=3) for other in placed):
                continue
            cost = sum(overlap_area(bbox, box) for box in candle_boxes)
            if cost == 0:
                return x, y
            if fallback is None or cost < fallback[0]:
                fallback = (cost, x, y)
    if fallback:
        return fallback[1], fallback[2]
    return clamp(preferred_x, left, right - width), clamp(below_y, 14, floor)


def label_width(text: str) -> float:
    return min(150, max(46, sum(12 if ord(ch) > 127 else 7 for ch in text) + 14))


def overlaps(a: tuple[float, float, float, float], b: tuple[float, float, float, float], *, pad: float = 0) -> bool:
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def overlap_area(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    x = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    y = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return x * y


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(value, high))


def html_doc(code: str, name: str, bars: list[dict], hits: list[Hit]) -> str:
    first, last = bars[0], bars[-1]
    change = last["close"] - bars[-2]["close"] if len(bars) > 1 else 0
    pct = change / bars[-2]["close"] * 100 if len(bars) > 1 else 0
    bull = sum(1 for hit in hits if hit.direction == "bull")
    bear = sum(1 for hit in hits if hit.direction == "bear")
    neutral = len(hits) - bull - bear
    recent_hits = [hit for hit in hits if hit.end >= len(bars) - 10]
    title = f"{code} {name} 蜡烛形态报告"
    advice = investment_rows(hits, bars)
    verdict = verdict_panel(bars, hits, bull, bear, neutral, recent_hits)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="generator" content="japanese-candlestick">
<title>{escape(title)}</title>
<style>
:root {{ --bg:#06090e; --panel:#0b1118; --head:#0c131c; --bd:#1a2531; --grid:rgba(120,160,200,.11);
  --tx:#c6d3df; --dim:#748395; --faint:#465362; --up:#ff453a; --down:#22c993; --amber:#ffb224; --accent:#2f8fff; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--tx); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif; }}
.wrap {{ width:1280px; margin:0 auto; padding:0 18px 28px; }}
.status {{ height:32px; display:flex; align-items:center; gap:14px; border-bottom:1px solid var(--bd);
  color:var(--dim); font-family:Menlo,Consolas,monospace; font-size:12px; letter-spacing:.04em; }}
.status b {{ color:var(--accent); }}
.head {{ display:flex; align-items:flex-end; gap:22px; padding:20px 4px 16px; }}
.code {{ font-family:Menlo,Consolas,monospace; color:var(--accent); font-size:13px; letter-spacing:.12em; }}
h1 {{ margin:0; font-size:30px; line-height:1; }}
.last {{ margin-left:auto; font-family:Menlo,Consolas,monospace; font-size:42px; font-weight:700; color:{'var(--up)' if change >= 0 else 'var(--down)'}; }}
.chg {{ font-family:Menlo,Consolas,monospace; color:{'var(--up)' if change >= 0 else 'var(--down)'}; }}
.stats {{ display:grid; grid-template-columns:repeat(6,1fr); gap:1px; background:var(--bd); border:1px solid var(--bd); }}
.stat {{ background:var(--panel); padding:10px 12px; }}
.stat .k {{ color:var(--dim); font-size:11px; letter-spacing:.12em; }}
.stat .v {{ margin-top:4px; font-family:Menlo,Consolas,monospace; font-size:18px; }}
.panel {{ margin-top:14px; border:1px solid var(--bd); background:var(--panel); }}
.ph {{ height:32px; display:flex; align-items:center; padding:0 12px; background:var(--head); border-bottom:1px solid var(--bd);
  color:var(--dim); font-family:Menlo,Consolas,monospace; font-size:12px; letter-spacing:.08em; }}
.ph span:first-child {{ color:var(--tx); }}
.ph i {{ margin-left:auto; font-style:normal; color:var(--faint); }}
.chart {{ padding:10px 12px 6px; }}
svg {{ width:100%; height:auto; display:block; }}
.grid {{ stroke:var(--grid); stroke-width:1; }}
.axis {{ fill:var(--faint); font-family:Menlo,Consolas,monospace; font-size:11px; }}
.wick.up,.body.up {{ stroke:var(--up); }} .wick.down,.body.down {{ stroke:var(--down); }}
.wick {{ stroke-width:1.25; }} .body {{ stroke-width:1.25; }}
.box rect {{ stroke-width:1.5; rx:3; }} .box text {{ font-size:12px; font-weight:700; }}
.box .label-bg {{ fill:var(--panel); stroke-width:1; opacity:.94; }} .box .leader {{ stroke-width:1; stroke-dasharray:3 3; opacity:.72; }}
.empty {{ color:var(--faint); text-align:center; padding:24px; }}
.verdict {{ padding:12px; color:var(--tx); }}
.dist {{ display:flex; height:34px; border:1px solid var(--bd); background:rgba(0,0,0,.15); overflow:hidden; font-family:Menlo,Consolas,monospace; font-size:12px; }}
.dist .seg {{ display:flex; align-items:center; justify-content:center; gap:6px; min-width:0; white-space:nowrap; }}
.dist .bull {{ background:rgba(255,69,58,.15); color:var(--up); }}
.dist .neutral {{ background:rgba(255,178,36,.13); color:var(--amber); }}
.dist .bear {{ background:rgba(34,201,147,.15); color:var(--down); }}
.verdict-grid {{ display:grid; grid-template-columns:1.25fr repeat(3,1fr); gap:8px; margin-top:8px; }}
.thesis,.snap {{ border:1px solid var(--bd); background:rgba(255,255,255,.018); padding:10px; min-height:86px; }}
.thesis {{ border-left:3px solid var(--tone); }}
.thesis.bull {{ --tone:var(--up); }} .thesis.bear {{ --tone:var(--down); }} .thesis.neutral {{ --tone:var(--amber); }}
.label {{ color:var(--faint); font-family:Menlo,Consolas,monospace; font-size:10px; letter-spacing:.1em; }}
.thesis h3 {{ margin:5px 0 4px; color:var(--tone); font-size:22px; line-height:1; }}
.thesis p {{ margin:0; color:var(--tx); font-size:13px; line-height:1.45; }}
.snap b {{ display:block; margin-top:5px; font-family:Menlo,Consolas,monospace; font-size:24px; line-height:1; color:var(--amber); }}
.snap span {{ display:block; margin-top:6px; color:var(--dim); font-size:12px; line-height:1.35; }}
.recent-strip {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:8px; }}
.pill {{ border:1px solid rgba(255,255,255,.08); background:rgba(0,0,0,.16); padding:4px 7px; font-family:Menlo,Consolas,monospace; font-size:11px; }}
.pill.bull {{ color:var(--up); border-color:rgba(255,69,58,.34); }}
.pill.bear {{ color:var(--down); border-color:rgba(34,201,147,.34); }}
.pill.neutral {{ color:var(--amber); border-color:rgba(255,178,36,.34); }}
.verdict-note {{ margin-top:8px; color:var(--faint); font-size:12px; line-height:1.45; }}
.advice {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px; padding:10px; }}
.ticket {{ position:relative; min-height:174px; padding:10px; border:1px solid var(--bd); background:linear-gradient(180deg,rgba(255,255,255,.026),rgba(255,255,255,.01)); overflow:hidden; }}
.ticket::before {{ content:""; position:absolute; inset:0 auto 0 0; width:3px; background:var(--tone); opacity:.92; }}
.ticket.bull {{ --tone:var(--up); }} .ticket.bear {{ --tone:var(--down); }} .ticket.neutral {{ --tone:var(--amber); }}
.ticket-top {{ display:grid; grid-template-columns:1fr auto; gap:6px; align-items:start; }}
.ticket h3 {{ margin:0; font-size:15px; line-height:1.18; }}
.ticket .meta {{ color:var(--dim); font-family:Menlo,Consolas,monospace; font-size:10px; margin-top:4px; }}
.stamp {{ color:var(--tone); font-family:Menlo,Consolas,monospace; font-size:20px; font-weight:800; line-height:1; }}
.signal-grid {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px; margin-top:10px; }}
.sig {{ min-height:42px; border:1px solid rgba(255,255,255,.06); background:rgba(0,0,0,.16); padding:6px; }}
.sig b {{ display:block; color:var(--faint); font-family:Menlo,Consolas,monospace; font-size:10px; font-weight:500; }}
.sig strong {{ display:block; margin-top:3px; color:var(--tone); font-size:14px; }}
.meter {{ display:flex; gap:3px; margin-top:7px; }}
.meter i {{ width:14px; height:6px; border:1px solid var(--tone); opacity:.22; }}
.meter i.on {{ background:var(--tone); opacity:.9; }}
.chip2 {{ display:inline-block; margin-top:4px; padding:2px 6px; border:1px solid rgba(255,255,255,.1); color:var(--tx); font-size:12px; }}
.chip2.ready {{ color:var(--up); border-color:rgba(255,69,58,.32); background:rgba(255,69,58,.07); }}
.chip2.wait {{ color:var(--amber); border-color:rgba(255,178,36,.32); background:rgba(255,178,36,.07); }}
.chip2.watch {{ color:var(--tx); }}
.basis {{ margin-top:7px; padding:6px; border:1px solid rgba(255,255,255,.06); background:rgba(0,0,0,.16); color:var(--tx); font-size:12px; line-height:1.3; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.basis b {{ color:var(--faint); font-family:Menlo,Consolas,monospace; font-size:10px; font-weight:500; margin-right:6px; }}
.riskline {{ display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-top:7px; font-family:Menlo,Consolas,monospace; font-size:11px; }}
.riskline span {{ padding:5px 6px; border:1px solid rgba(255,255,255,.06); color:var(--tx); background:rgba(255,255,255,.018); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.action {{ margin-top:7px; padding-top:7px; border-top:1px solid rgba(255,255,255,.06); color:var(--tx); font-size:12px; line-height:1.35; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.action b {{ color:var(--amber); font-family:Menlo,Consolas,monospace; font-size:10px; font-weight:500; margin-right:6px; }}
footer {{ margin-top:18px; padding-top:12px; border-top:1px solid var(--bd); color:var(--faint); font-size:12px; line-height:1.7; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="status"><b>蜡烛形态扫描</b><span>Baostock 前复权 · 标记 2</span><span>{fmt(first["date"])} 至 {fmt(last["date"])}</span></div>
  <div class="head"><div><div class="code">{escape(code)}</div><h1>{escape(name)}</h1></div><div class="last">{last["close"]:.2f}</div><div class="chg">{change:+.2f}<br>{pct:+.2f}%</div></div>
  <div class="stats">
    {stat("开", last["open"])}
    {stat("高", last["high"])}
    {stat("低", last["low"])}
    {stat("收", last["close"])}
    {stat("样本", len(bars), raw=True)}
    {stat("命中", len(hits), raw=True)}
  </div>
  <div class="panel"><div class="ph"><span>日线 · 形态标注</span><i>{len(bars)} 根 / {len(hits)} 处命中</i></div><div class="chart">{render_svg(bars, hits)}</div></div>
  <div class="panel"><div class="ph"><span>信号矩阵 · 原书意见压缩</span><i>方向 / 强度 / 失效位</i></div><div class="advice">{advice}</div></div>
  <div class="panel"><div class="ph"><span>本期研判</span><i>形态分析</i></div><div class="verdict">{verdict}</div></div>
  <footer>免责声明：本页仅为《日本蜡烛图技术》教学含义复现，非投资建议，不保证盈利，据此交易风险自负。生成链路：Baostock 前复权日线 → 五十形态规则 → 页面/图片。</footer>
</div>
</body>
</html>
"""


def investment_rows(hits: list[Hit], bars: list[dict]) -> str:
    if not hits:
        return '<div class="empty" style="grid-column:1/-1">无命中形态, 无可展开的信号矩阵。</div>'
    latest = sorted(hits, key=lambda h: h.end, reverse=True)[:8]
    return "\n".join(investment_card(hit, bars) for hit in latest)


def investment_card(hit: Hit, bars: list[dict]) -> str:
    sig = signal_summary(hit.slug)
    bar = bars[hit.end]
    strength_label, strength_score = strength_profile(sig.get("strength", ""))
    confirm_label, confirm_class = confirm_profile(sig.get("confirm", ""))
    confirm_note = compact_text(sig.get("confirm", ""), 34)
    stop_label = stop_profile(hit, bars, sig.get("stop", ""))
    action = action_profile(hit.direction, sig.get("advice", ""))
    type_text = compact_text(sig.get("type", ""), 18)
    full = full_signal_title(sig)
    return f"""<div class="ticket {hit.direction}" title="{escape(full)}">
  <div class="ticket-top"><div><h3>{escape(hit.cn)}</h3><div class="meta">{fmt(bar["date"])} · 收 {bar["close"]:.2f}</div></div><div class="stamp">{direction_label(hit.direction)}</div></div>
  <div class="signal-grid">
    <div class="sig"><b>类型</b><strong>{escape(type_text)}</strong></div>
    <div class="sig"><b>强度</b><strong>{escape(strength_label)}</strong><div class="meter">{meter_dots(strength_score)}</div></div>
    <div class="sig"><b>确认</b><span class="chip2 {confirm_class}">{escape(confirm_label)}</span></div>
  </div>
  <div class="basis"><b>依据</b>{escape(confirm_note)}</div>
  <div class="riskline"><span>窗口 {hit.window} 根</span><span>{escape(stop_label)}</span></div>
  <div class="action"><b>操作</b>{escape(action)}</div>
</div>"""


def signal_summary(slug: str) -> dict[str, str]:
    path = PATTERNS / slug / "signal.md"
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    sections = parse_signal_tables(text)
    sections.update(parse_signal_lists(text))
    sections.update(parse_signal_sections(text))

    def pick(*keys: str) -> str:
        for key in keys:
            value = sections.get(key)
            if value:
                return value
        return ""

    return {
        "type": pick("信号类型", "类型"),
        "strength": pick("信号强度", "强度"),
        "confirm": pick("确认条件", "确认"),
        "stop": pick(
            "止损 / 失效位",
            "止损/失效位",
            "失效位 / 止损",
            "失效位/止损",
            "失效位 / 止损位",
            "失效位/止损位",
        ),
        "advice": pick("建议操作", "操作建议", "建议"),
    }


def parse_signal_sections(text: str) -> dict[str, str]:
    out = {}
    pattern = re.compile(r"^###\s+\d+\.\s+(.+?)\s*$([\s\S]*?)(?=^###\s+\d+\.|^##\s+|\Z)", re.M)
    for title, body in pattern.findall(text):
        key = normalize_signal_title(title)
        out[key] = markdown_to_text(body)
    return out


def parse_signal_tables(text: str) -> dict[str, str]:
    out = {}
    for line in text.splitlines():
        raw = line.strip()
        if not raw.startswith("|") or "---" in raw:
            continue
        cells = [markdown_to_text(cell) for cell in raw.strip("|").split("|")]
        if len(cells) < 2 or cells[0] in {"要素", ""}:
            continue
        key = normalize_signal_title(cells[0])
        value = cells[1]
        if value and key:
            out[key] = value
    return out


def parse_signal_lists(text: str) -> dict[str, str]:
    out = {}
    pattern = re.compile(r"^\s*\d+\.\s+\*\*(.+?)\*\*\s*[:：]\s*([\s\S]*?)(?=^\s*\d+\.\s+\*\*|^##\s+|\Z)", re.M)
    for title, body in pattern.findall(text):
        key = normalize_signal_title(title)
        out[key] = markdown_to_text(body)
    return out


def normalize_signal_title(title: str) -> str:
    title = re.sub(r"\*\*([^*]+)\*\*", r"\1", title)
    title = re.sub(r"\(.+?\)", "", title)
    title = title.replace("（", "(").split("(")[0]
    title = re.sub(r"^\d+\.\s*", "", title)
    title = re.split(r"[:：]", title, maxsplit=1)[0]
    return re.sub(r"\s+", " ", title).strip()


def markdown_to_text(value: str) -> str:
    value = re.sub(r">.*", "", value)
    value = re.sub(r"原文[:：].*", "", value)
    value = re.sub(r"`([^`]+)`", r"\1", value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"\1", value)
    value = re.sub(r"^\s*[-*]\s*", "", value, flags=re.M)
    value = re.sub(r"\[[^\]]+\]\([^)]+\)", "", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip(" 。\n\t")


def shorten(value: str, limit: int = 86) -> str:
    if not value:
        return "-"
    return value if len(value) <= limit else value[:limit].rstrip() + "..."


def compact_text(value: str, limit: int = 28) -> str:
    if not value:
        return "-"
    text = re.split(r"[。；;]", value, maxsplit=1)[0]
    text = re.sub(r"\s+", "", text)
    return text if len(text) <= limit else text[:limit].rstrip() + "..."


def strength_profile(text: str) -> tuple[str, int]:
    if "弱到中等" in text:
        return "中", 2
    if re.search(r"较弱|偏弱|弱|次级|预警|不足|有限", text):
        return "弱", 1
    if re.search(r"极强|主要|强信号|强反转|强于|重要", text):
        return "强", 3
    if re.search(r"中等|增强|有效|持续", text):
        return "中", 2
    return "中", 2


def confirm_profile(text: str) -> tuple[str, str]:
    if re.search(r"无需|不需|本身即|即给出|即成立|无需后续", text):
        return "即成形", "ready"
    if re.search(r"必须|须|等待|验证|确认|后续|收市", text):
        return "待确认", "wait"
    return "看位置", "watch"


def stop_profile(hit: Hit, bars: list[dict], text: str) -> str:
    start = hit.end - hit.window + 1
    win = bars[start:hit.end + 1]
    hi = max(bar["high"] for bar in win)
    lo = min(bar["low"] for bar in win)
    if "窗口" in text and re.search(r"顶边|之上|上方", text):
        return f">{hi:.2f} 窗口失效"
    if re.search(r"最高点|高点|顶部|之上|上方", text):
        return f">{hi:.2f} 失效"
    if re.search(r"最低点|低点|支撑|之下|下方|跌破", text):
        return f"<{lo:.2f} 失效"
    if hit.direction == "bear":
        return f">{hi:.2f} 防守"
    if hit.direction == "bull":
        return f"<{lo:.2f} 防守"
    return f"{lo:.2f}-{hi:.2f}"


def action_profile(direction: str, text: str) -> str:
    if "逢高卖出" in text:
        return "反弹逢高卖出"
    if re.search(r"减仓|上调止损|轧平", text):
        return "减仓 / 提止损"
    if re.search(r"等待|不可|不宜|确认", text):
        return "等确认再行动"
    if re.search(r"买|做多|建仓", text):
        return "回踩确认试多"
    if re.search(r"卖出|做空", text):
        return "偏空处理"
    return {"bull": "偏多观察", "bear": "偏空警戒", "neutral": "等待方向"}.get(direction, "观察")


def meter_dots(score: int) -> str:
    return "".join(f'<i class="{"on" if i <= score else ""}"></i>' for i in range(1, 4))


def full_signal_title(sig: dict[str, str]) -> str:
    return "\n".join([
        f"类型: {sig.get('type', '-')}",
        f"强度: {sig.get('strength', '-')}",
        f"确认: {sig.get('confirm', '-')}",
        f"止损: {sig.get('stop', '-')}",
        f"建议: {sig.get('advice', '-')}",
    ])


def verdict_panel(
    bars: list[dict],
    hits: list[Hit],
    bull: int,
    bear: int,
    neutral: int,
    recent_hits: list[Hit],
) -> str:
    bias, klass, note = verdict_bias(bull, bear, neutral, len(hits))
    recent = recent_strip(recent_hits, bars)
    return f"""
    {distribution_bar(bull, neutral, bear)}
    <div class="verdict-grid">
      <div class="thesis {klass}">
        <div class="label">研判</div>
        <h3>{escape(bias)}</h3>
        <p>{escape(note)}</p>
      </div>
      <div class="snap"><div class="label">样本</div><b>{len(bars)}</b><span>前复权日线</span></div>
      <div class="snap"><div class="label">命中</div><b>{len(hits)}</b><span>全窗口命中</span></div>
      <div class="snap"><div class="label">近期</div><b>{len(recent_hits)}</b><span>近 10 交易日</span></div>
    </div>
    <div class="recent-strip">{recent}</div>
    <div class="verdict-note">蜡烛形态只提示趋势变化可能，不给价格目标；最终仍需结合后续确认、支撑阻挡与交易纪律。</div>
    """


def distribution_bar(bull: int, neutral: int, bear: int) -> str:
    total = bull + neutral + bear
    if total == 0:
        return '<div class="dist"><div class="seg neutral" style="flex:1"><b>无信号</b><span>0</span></div></div>'
    parts = []
    for klass, label, count in (("bull", "看涨", bull), ("neutral", "中性", neutral), ("bear", "看跌", bear)):
        if count:
            parts.append(f'<div class="seg {klass}" style="flex:{count}"><b>{label}</b><span>{count}</span></div>')
    return '<div class="dist">' + "".join(parts) + "</div>"


def verdict_bias(bull: int, bear: int, neutral: int, total: int) -> tuple[str, str, str]:
    if total == 0:
        return "无信号", "neutral", "本窗口没有触发已验证形态，宁可空白，不造假阳性。"
    if bear > bull and bear >= neutral:
        return "偏空警戒", "bear", "看跌形态占优，优先观察失效位是否被收复。"
    if bull > bear and bull >= neutral:
        return "偏多观察", "bull", "看涨形态占优，但仍需后续 K 线确认。"
    if neutral >= max(bull, bear):
        return "中性拉锯", "neutral", "中性形态占比高，说明多空僵持，方向未决。"
    return "多空抵消", "neutral", "看涨与看跌形态接近，信号互相抵消。"


def recent_strip(recent_hits: list[Hit], bars: list[dict]) -> str:
    if not recent_hits:
        return '<span class="pill neutral">近10日无形态命中</span>'
    latest = sorted(recent_hits, key=lambda h: h.end, reverse=True)[:8]
    return "".join(
        f'<span class="pill {hit.direction}">{md(bars[hit.end]["date"])} {escape(hit.cn)}</span>'
        for hit in latest
    )


def stat(label: str, value, *, raw=False) -> str:
    text = str(value) if raw else f"{float(value):.2f}"
    return f'<div class="stat"><div class="k">{escape(label)}</div><div class="v">{escape(text)}</div></div>'


def marker_color(direction: str) -> str:
    return {"bull": "var(--up)", "bear": "var(--down)", "neutral": "var(--amber)"}.get(direction, "var(--amber)")


def direction_label(direction: str) -> str:
    return {"bull": "看涨", "bear": "看跌", "neutral": "中性"}.get(direction, direction)


def fmt(date_text: str) -> str:
    text = str(date_text).replace("-", "")
    return f"{text[:4]}.{text[4:6]}.{text[6:8]}"


def md(date_text: str) -> str:
    text = str(date_text).replace("-", "")
    return f"{text[4:6]}/{text[6:8]}"


def escape(value) -> str:
    return html.escape(str(value), quote=True)


def safe_name(value: str) -> str:
    return re.sub(r"[^0-9A-Za-z_.\-\u4e00-\u9fff]+", "_", value).strip("_")


def write_report(args) -> tuple[Path, Path | None, int]:
    df = load_qfq(
        args.code,
        start=args.start,
        end=args.end,
        use_cache=not args.no_cache,
        bars=args.bars,
        lookback_days=args.lookback_days,
    )
    bars = dataframe_to_bars(df)
    code = to_market_suffix_code(to_baostock_code(args.code))
    name = args.name or load_stock_name(code, use_cache=not args.no_cache)
    hits = scan_hits(bars, load_rules(set(args.slug) if args.slug else None))

    OUTPUT.mkdir(parents=True, exist_ok=True)
    key = f"{safe_name(code)}_{bars[0]['date']}_{bars[-1]['date']}_candlestick"
    html_path = Path(args.html).expanduser().resolve() if args.html else OUTPUT / f"{key}.html"
    png_path = Path(args.png_out).expanduser().resolve() if args.png_out else OUTPUT / f"{key}.png"

    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html_doc(code, name, bars, hits), encoding="utf-8")

    rendered_png = None
    if args.png:
        rendered_png = render_png(html_path, png_path, width=args.viewport_width, height=args.viewport_height, scale=args.scale)
    return html_path, rendered_png, len(hits)


def main() -> int:
    parser = argparse.ArgumentParser(description="生成蜡烛形态页面报告，可选同步渲染图片。")
    parser.add_argument("code", help="A 股代码：600519.SH / sh.600519 / 000001.SZ / sz.000001")
    parser.add_argument("start", nargs="?", help="可选开始日期")
    parser.add_argument("end", nargs="?", help="可选结束日期")
    parser.add_argument("--bars", type=int, default=20, help="未给起止日期时取最近 N 个交易日")
    parser.add_argument("--lookback-days", type=int, default=180, help="未给开始日期时向前回看自然日数量")
    parser.add_argument("--name", help="展示名称")
    parser.add_argument("--slug", action="append", help="只扫描指定形态，可重复传入")
    parser.add_argument("--html", help="页面输出路径")
    parser.add_argument("--png", action="store_true", help="同时渲染图片")
    parser.add_argument("--png-out", help="图片输出路径")
    parser.add_argument("--viewport-width", type=int, default=1400, help="渲染视口宽度")
    parser.add_argument("--viewport-height", type=int, default=1000, help="渲染视口高度")
    parser.add_argument("--scale", type=float, default=2, help="图片缩放倍数")
    parser.add_argument("--no-cache", action="store_true", help="忽略本地缓存数据")
    args = parser.parse_args()

    html_path, png_path, hit_count = write_report(args)
    print(f"页面 {html_path} 命中={hit_count}")
    if png_path:
        print(f"图片 {png_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
