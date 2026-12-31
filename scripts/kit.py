"""Design system for Kishan Patel's GitHub profile SVGs.

Matches kishanbuild.com 1:1: monochrome Vercel CAD blueprint frames,
crosshair registration ticks, embedded subsetted Geist + Geist Mono,
and a single restrained emerald signal accent (#22C55E dark / #16A34A light).
"""
import base64
import html
import io
import os
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = Path(__file__).resolve().parent / "fonts"
AVATAR_PNG = Path(__file__).resolve().parent / "avatar-256.png"

try:
    import brotli  # noqa: F401
    HAS_BROTLI = True
except ImportError:
    HAS_BROTLI = False

THEMES = {
    # bg matches GitHub's native canvas for clean knockouts; SVGs stay transparent outside frames
    "light": dict(
        bg="#FFFFFF",
        surface="#FAFAFA",
        ink="#09090B",
        muted="#52525B",
        dim="#71717A",
        line="#E4E4E7",
        faint="#F4F4F5",
        accent="#16A34A",
        on_accent="#FFFFFF",
    ),
    "dark": dict(
        bg="#0D1117",
        surface="#09090B",
        ink="#FAFAFA",
        muted="#A1A1AA",
        dim="#71717A",
        line="#27272A",
        faint="#18181B",
        accent="#22C55E",
        on_accent="#09090B",
    ),
}

FACES = [
    ("G", 400, "geist-400"),
    ("G", 500, "geist-500"),
    ("G", 600, "geist-600"),
    ("GM", 400, "geist-mono-400"),
    ("GM", 500, "geist-mono-500"),
]

# STILL=1 builds frozen snapshots for deterministic PNG previews/audits.
STILL = (
    "*{animation:none!important}.draw{stroke-dashoffset:0}.still{opacity:1!important}.w{fill-opacity:1!important}"
    if os.environ.get("STILL") == "1"
    else ""
)

_AVATAR_CACHE = None


def avatar_data_uri():
    global _AVATAR_CACHE
    if _AVATAR_CACHE is None:
        raw = AVATAR_PNG.read_bytes()
        _AVATAR_CACHE = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
    return _AVATAR_CACHE


def esc(s):
    return html.escape(str(s), quote=True)


def _font_css(chars):
    css = []
    # Include basic printable ASCII fallback so dynamic glyphs never vanish
    text = "".join(sorted(set(chars + "0123456789.-+/·↗→←↓↑:;,()[]#%&"))) or " "
    for family, weight, name in FACES:
        font = TTFont(FONTS / f"{name}.ttf")
        opts = subset.Options()
        opts.layout_features = ["kern", "liga", "calt", "tnum"]
        if HAS_BROTLI:
            opts.flavor = "woff2"
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(font)
        buf = io.BytesIO()
        if HAS_BROTLI:
            font.flavor = "woff2"
            fmt = "woff2"
            mime = "font/woff2"
        else:
            font.flavor = None
            fmt = "truetype"
            mime = "font/ttf"
        font.save(buf)
        data = base64.b64encode(buf.getvalue()).decode("ascii")
        css.append(
            f"@font-face{{font-family:{family};font-weight:{weight};"
            f"src:url(data:{mime};base64,{data}) format('{fmt}')}}"
        )
    return "".join(css)


def doc(w, h, t, body, css="", title=""):
    chars = "".join(html.unescape(m) for m in re.findall(r">([^<>]+)<", body))
    chars += chars.upper() + chars.lower()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" fill="none">\n'
        f"<title>{esc(title)}</title>\n"
        f"<style>\n"
        f"{_font_css(chars)}\n"
        f".s{{font-family:G,'Helvetica Neue',Arial,sans-serif;letter-spacing:-.01em}}\n"
        f".d{{font-family:G,'Helvetica Neue',Arial,sans-serif;font-weight:600;letter-spacing:-.035em}}\n"
        f".m{{font-family:GM,ui-monospace,Menlo,Consolas,monospace;font-weight:400;letter-spacing:.02em}}\n"
        f".up{{text-transform:uppercase;letter-spacing:.08em}}\n"
        f".in{{animation:in .75s cubic-bezier(.2,.7,.2,1) both}}\n"
        f"@keyframes in{{from{{opacity:0;transform:translateY(6px)}}}}\n"
        f".blink{{animation:blink 1.4s steps(1) infinite}}\n"
        f"@keyframes blink{{50%{{opacity:.25}}}}\n"
        f".draw{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.2s cubic-bezier(.6,0,.2,1) .15s forwards}}\n"
        f"@keyframes draw{{to{{stroke-dashoffset:0}}}}\n"
        f"{css}\n"
        f"{STILL}\n"
        f"</style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def text(x, y, s, t, size=12, cls="m", color="muted", anchor="start", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}"{w} '
        f'fill="{t[color]}" text-anchor="{anchor}"{extra}>{esc(s)}</text>'
    )


def hline(x1, x2, y, t, color="line", draw=False):
    cls = ' class="draw" pathLength="1"' if draw else ""
    return f'<line{cls} x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{t[color]}" stroke-width="1"/>'


def vline(x, y1, y2, t, color="line"):
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{t[color]}" stroke-width="1"/>'


def cross(x, y, t, s=6, color="dim"):
    return f'<path d="M{x - s} {y}H{x + s}M{x} {y - s}V{y + s}" stroke="{t[color]}" stroke-width="1"/>'


def frame(x, y, w, h, t, ticks=False):
    """Hairline CAD frame with crosshair registration ticks and optional side ruler ticks."""
    o = [
        f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{w - 1}" height="{h - 1}" '
        f'fill="{t["surface"]}" fill-opacity="0.35" stroke="{t["line"]}"/>'
    ]
    for cx in (x, x + w):
        for cy in (y, y + h):
            o.append(cross(cx + 0.5, cy + 0.5, t, s=6, color="muted"))
    if ticks:
        for side in (x - 14, x + w + 6):
            for k, ty in enumerate(range(int(y) + 10, int(y + h) - 6, 10)):
                ln = 8 if k % 5 == 0 else 4
                x1 = side + (8 - ln if side < x else 0)
                x2 = side + (8 if side < x else ln)
                o.append(f'<line x1="{x1}" y1="{ty + 0.5}" x2="{x2}" y2="{ty + 0.5}" stroke="{t["line"]}"/>')
    return "".join(o)


def button(x, y, label, t, dashed=False, solid=False, arrow_ne=False):
    extra_w = 16 if arrow_ne else 0
    w = len(label) * 7.8 + 30 + extra_w
    dash = ' stroke-dasharray="3 3"' if dashed else ""
    fill = t["ink"] if solid else "none"
    stroke = t["ink"] if solid else t["line"]
    col = "bg" if solid else "ink"
    tx = x + (w - extra_w) / 2 if arrow_ne else x + w / 2
    out = (
        f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{w:.0f}" height="32" rx="4" '
        f'fill="{fill}" stroke="{stroke}"{dash}/>'
        + text(tx, y + 20.5, label, t, 12.5, cls="m", color=col, anchor="middle")
    )
    if arrow_ne:
        out += icon_arrow_ne(x + w - 21, y + 11.5, 8.5, t[col], sw=1.4)
    return out, w


def icon_arrow_right(x, y, size=9, color="#22C55E", sw=1.35):
    return (
        f'<path d="M{x:.1f} {y + size / 2:.1f}H{x + size:.1f}'
        f'M{x + size * 0.58:.1f} {y + size * 0.14:.1f}L{x + size:.1f} {y + size / 2:.1f}'
        f'L{x + size * 0.58:.1f} {y + size * 0.86:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    )


def icon_arrow_ne(x, y, size=8.5, color="#FAFAFA", sw=1.4):
    return (
        f'<path d="M{x:.1f} {y + size:.1f}L{x + size:.1f} {y:.1f}'
        f'M{x + size * 0.30:.1f} {y:.1f}H{x + size:.1f}V{y + size * 0.70:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    )


def icon_star(x, y, size=9.5, color="#71717A"):
    cx, cy = x + size / 2, y + size / 2
    r_out, r_in = size / 2, size * 0.21
    pts = []
    import math
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


def icon_check(x, y, size=9.5, color="#22C55E", sw=1.4):
    return (
        f'<path d="M{x:.1f} {y + size * 0.54:.1f}L{x + size * 0.36:.1f} {y + size * 0.86:.1f}'
        f'L{x + size:.1f} {y + size * 0.16:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    )


def action_link(x, y, label, t, size=11):
    return icon_arrow_right(x, y - 8.5, size=9, color=t["accent"], sw=1.35) + text(
        x + 14, y, label, t, size, cls="m up", color="accent"
    )


def stagger(svg, delay):
    return f'<g class="in" style="animation-delay:{delay:.2f}s">{svg}</g>'


def write(name, theme, svg):
    path = ASSETS / f"{name}-{theme}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8", newline="\n")
    return path
