"""Capture a real browser-rendered PNG of Source + Output (editor-like layout)."""

from __future__ import annotations

import html
import io
import logging
import textwrap
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name

logger = logging.getLogger(__name__)

_FONT_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Menlo.ttc",
    "/System/Library/Fonts/Monaco.dfont",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
)


def _lexer_for_language(language: str):
    lang = (language or "python").lower()
    name = {
        "python": "python",
        "javascript": "javascript",
        "typescript": "typescript",
        "sql": "sql",
        "json": "json",
    }.get(lang, "python")
    try:
        return get_lexer_by_name(name)
    except Exception:
        return TextLexer()


def _build_workspace_html(source_code: str, console_text: str, language: str) -> str:
    """Two-pane layout: left = highlighted source (Ace/Monaco-like), right = console (Streamlit-like)."""
    max_src = 400_000
    max_out = 400_000
    if len(source_code) > max_src:
        source_code = source_code[:max_src] + "\n\n# … [truncated for screenshot]"
    if len(console_text) > max_out:
        console_text = console_text[:max_out] + "\n\n… [truncated for screenshot]"

    code = source_code if source_code.strip() else "# (empty)"
    lexer = _lexer_for_language(language)
    formatter = HtmlFormatter(style="monokai", noclasses=True, nowrap=False)
    highlighted = highlight(code, lexer, formatter)
    out = console_text if console_text.strip() else "(no output)"
    out_esc = html.escape(out)

    # Match dark IDE + terminal vibe (similar to streamlit-ace monokai + dark console)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
      background: #0b1120;
      color: #e2e8f0;
      padding: 0;
    }}
    .topbar {{
      background: linear-gradient(180deg, #111827 0%, #0f172a 100%);
      border-bottom: 1px solid rgba(255,255,255,0.08);
      padding: 12px 18px;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.02em;
      color: #94a3b8;
    }}
    .split {{
      display: flex;
      flex-direction: row;
      width: 100%;
      min-height: 520px;
      align-items: stretch;
    }}
    .pane {{
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      border-right: 1px solid rgba(255,255,255,0.06);
    }}
    .pane:last-child {{ border-right: none; }}
    .pane-title {{
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: #64748b;
      padding: 10px 14px 6px;
      background: rgba(15, 23, 42, 0.95);
      border-bottom: 1px solid rgba(255,255,255,0.05);
    }}
    .code-wrap {{
      flex: 1;
      background: #272822;
      overflow: auto;
      padding: 14px 16px 20px;
    }}
    .code-wrap pre {{
      margin: 0;
      font-family: "JetBrains Mono", "SF Mono", Menlo, Monaco, Consolas, monospace;
      font-size: 13px;
      line-height: 1.5;
      white-space: pre;
      overflow-x: auto;
    }}
    .out-wrap {{
      flex: 1;
      background: #0d1117;
      overflow: auto;
      padding: 14px 16px 20px;
    }}
    .out-wrap pre {{
      margin: 0;
      font-family: "JetBrains Mono", "SF Mono", Menlo, Monaco, Consolas, monospace;
      font-size: 12px;
      line-height: 1.55;
      color: #e6edf3;
      white-space: pre-wrap;
      word-break: break-word;
    }}
  </style>
</head>
<body>
  <div class="topbar">Workspace snapshot · Source + Output</div>
  <div class="split">
    <div class="pane">
      <div class="pane-title">Source · {html.escape(language or "python")}</div>
      <div class="code-wrap">{highlighted}</div>
    </div>
    <div class="pane">
      <div class="pane-title">Output</div>
      <div class="out-wrap"><pre>{out_esc}</pre></div>
    </div>
  </div>
</body>
</html>
"""


def _capture_with_playwright(html: str, *, viewport_width: int = 1280) -> bytes:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(
                viewport={"width": viewport_width, "height": 800},
                device_scale_factor=2,
            )
            page.set_content(html, wait_until="load", timeout=60_000)
            return page.screenshot(full_page=True, type="png")
        finally:
            browser.close()


def _resize_png_max_width(png_bytes: bytes, max_width: int = 1400) -> bytes:
    img = Image.open(io.BytesIO(png_bytes))
    if img.width <= max_width:
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return buf.getvalue()
    ratio = max_width / float(img.width)
    new_h = max(1, int(img.height * ratio))
    img = img.resize((max_width, new_h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _load_font(size: int) -> ImageFont.ImageFont:
    for path in _FONT_CANDIDATES:
        if Path(path).is_file():
            try:
                if path.endswith(".ttc"):
                    return ImageFont.truetype(path, size=size, index=0)
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _wrap_lines(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for raw in text.splitlines():
        if not raw.strip():
            lines.append("")
            continue
        lines.extend(textwrap.wrap(raw, width=width, replace_whitespace=False) or [""])
    return lines


def _fallback_pil_png(
    source_code: str,
    output_text: str,
    *,
    wrap_width: int = 72,
    minified_max_width: int = 480,
) -> bytes:
    """If Playwright/Chromium is unavailable, draw a simple two-column image."""
    code_lines = _wrap_lines(source_code.strip() or "(empty)", wrap_width)[:40]
    out_lines = _wrap_lines(output_text.strip() or "(no output)", wrap_width)[:50]

    pad = 10
    line_h = 15
    w = 900
    h = pad * 2 + 36 + max(len(code_lines), len(out_lines) + 2) * line_h + 40

    img = Image.new("RGB", (w, h), color=(11, 17, 32))
    draw = ImageDraw.Draw(img)
    font = _load_font(12)

    mid = w // 2
    draw.rectangle([0, 0, w, 32], fill=(17, 24, 39))
    draw.text((pad, 8), "Source", fill=(100, 116, 139), font=font)
    draw.text((mid + pad, 8), "Output", fill=(100, 116, 139), font=font)
    draw.line([(mid, 32), (mid, h)], fill=(51, 65, 85), width=1)

    y = 40
    for line in code_lines:
        draw.text((pad, y), line[:200], fill=(203, 213, 225), font=font)
        y += line_h
    y = 40
    for line in out_lines:
        draw.text((mid + pad, y), line[:200], fill=(167, 243, 208), font=font)
        y += line_h

    ratio = minified_max_width / float(w)
    img = img.resize((minified_max_width, max(1, int(h * ratio))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def render_workspace_screenshot(
    source_code: str,
    console_text: str,
    *,
    language: str = "python",
    max_width_px: int = 1400,
) -> bytes:
    """
    Full-page PNG of a browser-rendered two-pane view (code + output).
    Falls back to PIL if Playwright/Chromium is not installed.
    """
    html_doc = _build_workspace_html(source_code, console_text, language)
    try:
        raw = _capture_with_playwright(html_doc)
        return _resize_png_max_width(raw, max_width=max_width_px)
    except Exception as e:
        logger.warning("Playwright screenshot failed (%s); using PIL fallback.", e)
        return _fallback_pil_png(source_code, console_text)


def render_minified_png(
    source_code: str,
    output_text: str,
    *,
    language: str = "python",
    **kwargs: object,
) -> bytes:
    """Backward-compatible name — now uses real HTML screenshot when possible."""
    return render_workspace_screenshot(source_code, output_text, language=language)


def optional_file_url(
    workspace_dir: Path,
    request_id: str,
    png_bytes: bytes,
) -> Optional[str]:
    try:
        out_dir = workspace_dir / "screenshots"
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"{request_id}.png"
        path.write_bytes(png_bytes)
        return f"screenshots/{request_id}.png"
    except OSError:
        return None
