#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 playwright.sync_api 渲染本地 HTML 文件
[OUTPUT]: 对外提供 render_png(html_path, output_path) 与 CLI: HTML -> PNG
[POS]: scripts 的渲染原子层, 被 render_chart.py 调用; 只管截图, 不理解行情数据
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ENV_MARK = Path.home() / ".cache" / "japanese-candlestick" / "playwright_ready"


def ensure_runtime() -> None:
    """首次运行准备 Playwright/Chromium, 之后用标记跳过。"""
    if ENV_MARK.exists():
        return
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("[env] installing playwright ...", file=sys.stderr)
        subprocess.run([sys.executable, "-m", "pip", "install", "playwright", "--quiet"], check=True)

    from playwright.sync_api import sync_playwright

    try:
        with sync_playwright() as pw:
            pw.chromium.launch().close()
    except Exception:
        print("[env] installing chromium for playwright ...", file=sys.stderr)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)

    ENV_MARK.parent.mkdir(parents=True, exist_ok=True)
    ENV_MARK.touch()


def render_png(html_path: str | Path, output_path: str | Path, *, width=1400, height=1000, scale=2) -> Path:
    """将本地 HTML 的 body 区域截图为 PNG。"""
    ensure_runtime()
    from playwright.sync_api import sync_playwright

    src = Path(html_path).expanduser().resolve()
    out = Path(output_path).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(src)
    if src.suffix.lower() != ".html":
        raise ValueError(f"input must be .html: {src}")

    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": int(width), "height": int(height)},
            device_scale_factor=float(scale),
        )
        page.goto(src.as_uri(), wait_until="networkidle")
        page.evaluate("async () => { if (document.fonts) await document.fonts.ready; }")
        page.locator("body").screenshot(path=str(out))
        browser.close()

    if not out.exists():
        raise RuntimeError(f"PNG not generated: {out}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Render local HTML body to PNG.")
    parser.add_argument("html", help="input .html file")
    parser.add_argument("png", help="output .png file")
    parser.add_argument("--width", type=int, default=1400)
    parser.add_argument("--height", type=int, default=1000)
    parser.add_argument("--scale", type=float, default=2)
    args = parser.parse_args()

    out = render_png(args.html, args.png, width=args.width, height=args.height, scale=args.scale)
    print(f"OK {out} ({out.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
