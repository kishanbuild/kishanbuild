"""Builds every dual-theme SVG graphic in README.md (light & dark).

Run locally:   python3 scripts/build.py
Frozen audit:  STILL=1 python3 scripts/build.py
"""
import math
import re

from data import load
from kit import (
    ROOT, THEMES, action_link, avatar_data_uri, button, doc, esc, frame, hline,
    icon_arrow_right, icon_check, icon_star, stagger, text, vline, write,
)


def short(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def repo_label(repo):
    owner, name = repo.split("/")
    if owner.lower() == "rocketchat":
        return "ROCKET.CHAT"
    if owner.lower() == "google-gemini":
        return "GEMINI-CLI"
    if owner.lower() == "openlit":
        return "OPENLIT"
    return name.replace("-", "").upper()[:14]


def meta_row(t, W, left, mid="", right="", live=True):
    out = [text(24, 29, left, t, 11, cls="m up", color="ink"), hline(0, W, 44, t)]
    if mid:
        out.append(text(W * 0.44, 29, mid, t, 11, cls="m up", color="dim"))
    if right:
        if live:
            rx = W - 24 - len(right) * 7.5 - 14
            out.append(f'<rect class="blink" x="{rx:.0f}" y="22" width="6.5" height="6.5" rx="3.25" fill="{t["accent"]}"/>')
        out.append(text(W - 24, 29, right, t, 11, cls="m up", color="ink", anchor="end"))
    return "".join(out)


def spec_rows(x, y, w, rows, t, label_w=84, size=13.5, h=32):
    out = []
    for i, (k, v) in enumerate(rows):
        ry = y + i * h
        out.append(hline(x, x + w, ry, t))
        out.append(text(x, ry + h * 0.65, k, t, 10.5, cls="m up", color="dim"))
        out.append(text(x + label_w, ry + h * 0.65, v, t, size, cls="s", color="ink"))
    out.append(hline(x, x + w, y + len(rows) * h, t))
    return "".join(out)


# --------------------------------------------------------------------------- 00 HERO

def hero(t, d):
    W, H = 1000, 560
    # Circular avatar inside precision rotating CAD reticle on right side
    acx, acy, AR = 770, 224, 88
    css = f"""
.spin{{transform-origin:{acx}px {acy}px;animation:spin 28s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.rspin{{transform-origin:{acx}px {acy}px;animation:rspin 42s linear infinite}}
@keyframes rspin{{to{{transform:rotate(-360deg)}}}}
.pulse{{animation:pulse 2.6s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
"""
    av_uri = avatar_data_uri()
    b = [
        frame(22, 22, W - 44, H - 44, t, ticks=True),
        text(44, 46, "[FIG. 01]  KB / PROFILE", t, 11, cls="m up", color="dim"),
        text(W / 2, 46, "KISHAN PATEL", t, 11, cls="m up", color="ink", anchor="middle"),
        text(W - 44, 46, "SURAT, IN — 21.17°N 72.83°E", t, 11, cls="m up", color="dim", anchor="end"),
        hline(22, W - 22, 60, t),
        # Vertical interior rule separating hero copy & avatar reticle panel
        vline(598, 60, 468, t),
        hline(22, W - 22, 468, t),
    ]

    # Subtle dot matrix behind right panel
    dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="1"/>'
        for x in range(618, W - 36, 22)
        for y in range(78, 456, 22)
        if math.hypot(x - acx, y - acy) > AR + 22
    )
    b.append(f'<g fill="{t["line"]}">{dots}</g>')

    # Rotating CAD reticle rings around Kishan's actual 1.00x avatar
    b.append(f'<circle cx="{acx}" cy="{acy}" r="{AR + 44}" stroke="{t["line"]}" stroke-dasharray="2 6"/>')
    b.append(
        f'<g class="rspin"><circle cx="{acx}" cy="{acy}" r="{AR + 24}" stroke="{t["line"]}"/>'
        f'<path d="M{acx - AR - 30} {acy}H{acx - AR - 18}M{acx + AR + 18} {acy}H{acx + AR + 30}'
        f'M{acx} {acy - AR - 30}V{acy - AR - 18}M{acx} {acy + AR + 18}V{acy + AR + 30}" '
        f'stroke="{t["muted"]}" stroke-width="1.2"/></g>'
    )
    # Orbiting emerald signal dot
    b.append(
        f'<g class="spin">'
        f'<circle cx="{acx + AR + 44}" cy="{acy}" r="4" fill="{t["accent"]}"/>'
        f'<circle cx="{acx - AR - 44}" cy="{acy}" r="2.5" fill="{t["ink"]}"/>'
        f'</g>'
    )
    # Circular clipped avatar
    b.append(
        f'<defs><clipPath id="avc"><circle cx="{acx}" cy="{acy}" r="{AR}"/></clipPath></defs>'
        f'<circle cx="{acx}" cy="{acy}" r="{AR + 4}" stroke="{t["line"]}" fill="{t["bg"]}"/>'
        f'<image href="{av_uri}" x="{acx - AR}" y="{acy - AR}" width="{AR * 2}" height="{AR * 2}" clip-path="url(#avc)"/>'
    )

    # Small disciplined technical labels below avatar
    b.append(text(acx, 386, "@kishanbuild  ·  UTC+5:30", t, 12, cls="m", color="ink", anchor="middle"))
    b.append(text(acx, 408, "fix production  ·  shipping in public", t, 11.5, cls="m", color="dim", anchor="middle"))
    b.append(
        f'<rect x="{acx - 74}" y="424" width="148" height="24" rx="12" fill="{t["faint"]}" stroke="{t["line"]}"/>'
        f'<circle class="pulse" cx="{acx - 58}" cy="436" r="3.5" fill="{t["accent"]}"/>'
        + text(acx + 6, 440, "OPEN TO REMOTE", t, 10, cls="m up", color="ink", anchor="middle")
    )

    # Corner callout tags in right panel (pure CAD clarity, 100% verified stack)
    b.append(text(622, 92, "[A] AGENTS", t, 10, cls="m up", color="ink"))
    b.append(text(622, 107, "MCP · Tree-sitter · RAG", t, 10.5, cls="s", color="dim"))
    b.append(text(W - 44, 92, "[B] INFRA", t, 10, cls="m up", color="ink", anchor="end"))
    b.append(text(W - 44, 107, "AWS EKS · Queues", t, 10.5, cls="s", color="dim", anchor="end"))

    # Left hero copy column
    b.append(
        stagger(
            f'<circle class="pulse" cx="62" cy="116" r="4" fill="{t["accent"]}"/>'
            + text(75, 120, "AI ENGINEER  /  BACKEND  /  FULL STACK", t, 11, cls="m up", color="accent"),
            0.05,
        )
    )
    b.append(
        stagger(
            f'<text x="58" y="186" class="d" font-size="52" fill="{t["ink"]}">Building agentic</text>'
            f'<text x="58" y="240" class="d" font-size="52" fill="{t["ink"]}">systems, APIs &amp;</text>'
            f'<text x="58" y="294" class="d" font-size="52" fill="{t["ink"]}">production <tspan fill="{t["accent"]}">apps.</tspan></text>',
            0.12,
        )
    )
    intro = [
        "I'm Kishan Patel — I engineer LLM coding agents,",
        "high-throughput pipelines, and cloud infrastructure.",
        "Founder @ Hot Loot Deals, ex-MorphSync & Rocket.new,",
        "and Top 5 OSS contributor at Rocket.Chat.",
    ]
    for i, line in enumerate(intro):
        b.append(stagger(text(60, 332 + i * 19, line, t, 13.5, cls="s", color="muted"), 0.24 + i * 0.04))

    b1, w1 = button(60, 418, "kishanbuild.com", t, solid=True, arrow_ne=True)
    b2, w2 = button(60 + w1 + 10, 418, "Résumé", t, dashed=True)
    b.append(stagger(b1 + b2, 0.42))

    # Bottom verified upstream & experience strip
    strip = [
        "ROCKET.CHAT (TOP 5)",
        "GEMINI-CLI",
        "OPENLIT",
        "HOT LOOT DEALS",
        "MORPHSYNC",
        "ROCKET.NEW",
    ]
    b.append(text(W / 2, 492, f"Verified experience & {len(d['merged'])} upstream PRs merged across", t, 10.5, cls="m up", color="dim", anchor="middle"))
    for i, label in enumerate(strip):
        sx = 104 + i * (792 / (len(strip) - 1))
        b.append(stagger(text(round(sx, 1), 516, label, t, 11.5, cls="m", color="ink", anchor="middle", weight=500), 0.48 + i * 0.05))

    return doc(
        W, H, t, "".join(b), css,
        "Kishan Patel — AI, Backend & Full Stack Engineer. Building agentic systems, scalable APIs & production web apps.",
    )


# --------------------------------------------------------------------------- SECTION HEADER

def header(t, idx, title, meta):
    W, H = 1000, 86
    b = [
        hline(0, W, 22, t, draw=True),
        f'<rect x="0" y="20" width="44" height="3" fill="{t["accent"]}"/>',
        text(0, 64, f"[{idx}]", t, 13, cls="m", color="accent"),
        stagger(f'<text x="54" y="68" class="d" font-size="34" fill="{t["ink"]}">{esc(title)}</text>', 0),
        text(W, 64, meta, t, 11, cls="m up", color="dim", anchor="end"),
    ]
    return doc(W, H, t, "".join(b), "", f"{idx} — {title}")


# --------------------------------------------------------------------------- 01 FLAGSHIP CARD: MCP SERVER GENERATOR

def flagship_mcp(t):
    W, H = 1000, 410
    css = """
.pkt{animation:pkt 3.6s linear infinite}
@keyframes pkt{0%{transform:translateX(0);opacity:0}12%,88%{opacity:1}100%{transform:translateX(350px);opacity:0}}
.glow{animation:glow 2.8s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:1}50%{opacity:.4}}
"""
    b = [
        frame(0, 0, W, H, t),
        meta_row(t, W, "[P.01] MCP Server Generator", "Zero-LLM tool compiler", "Demo — youtu.be/kqjsCxgBl5A"),
        vline(550, 44, H, t),
        stagger(f'<text x="28" y="108" class="d" font-size="48" fill="{t["ink"]}">MCP Server</text>'
                f'<text x="28" y="156" class="d" font-size="48" fill="{t["ink"]}">Generator</text>', 0),
    ]
    desc = [
        "Deterministic, zero-LLM MCP server generator built for",
        "Rocket.Chat's 590 REST OpenAPI endpoints. Uses offline",
        "TF-IDF discovery & Zod validation to cut prompt bloat.",
    ]
    for i, line in enumerate(desc):
        b.append(stagger(text(30, 192 + i * 21, line, t, 14.5, cls="s", color="muted"), 0.08 + i * 0.04))

    b.append(spec_rows(30, 266, 490, [
        ("Impact", "~99.5% token reduction (590 APIs to <1K tokens)"),
        ("Workflows", "13 composite actions · offline TF-IDF index"),
        ("Stack", "TypeScript / Node.js / MCP / Zod / OpenAPI"),
    ], t))
    b.append(
        action_link(30, 386, "Demo video", t)
        + action_link(166, 386, "Source", t)
        + action_link(266, 386, "Case study", t)
    )

    # Right panel: Animated compression pipeline schematic
    px, py = 576, 70
    b.append(text(px, py, "[FIG. 02] Zero-LLM context compression", t, 10.5, cls="m up", color="dim"))
    # Dot grid
    b.append(f'<g fill="{t["faint"]}">' + "".join(
        f'<rect x="{x}" y="{y}" width="2" height="2"/>'
        for x in range(572, 984, 18) for y in range(90, 360, 18)
    ) + "</g>")

    # Pipeline nodes vertical-stacked visual with animated horizontal bar reduction
    # Top row: 590 endpoints bar (wide)
    b.append(text(px + 12, 122, "RAW OPENAPI SURFACE", t, 10, cls="m up", color="dim"))
    b.append(text(W - 36, 122, "590 endpoints · ~180K tok", t, 10.5, cls="m", color="ink", anchor="end"))
    b.append(f'<rect x="{px + 12}" y="132" width="376" height="22" rx="3" fill="{t["faint"]}" stroke="{t["line"]}"/>')
    # Tiny tick segments representing endpoints
    segs = "".join(
        f'<rect x="{px + 16 + i * 7}" y="137" width="4" height="12" fill="{t["muted"]}" opacity="0.65"/>'
        for i in range(53)
    )
    b.append(segs)

    # Downward pipe -> TF-IDF + Zod Stage
    b.append(f'<path d="M{px + 200} 154V186" stroke="{t["line"]}" stroke-width="1.2"/>')
    b.append(f'<rect x="{px + 54}" y="186" width="292" height="58" rx="5" fill="{t["bg"]}" stroke="{t["line"]}"/>')
    b.append(f'<rect x="{px + 64}" y="196" width="6" height="6" rx="3" fill="{t["accent"]}" class="glow"/>')
    b.append(text(px + 78, 203, "DETERMINISTIC COMPILER", t, 10, cls="m up", color="ink"))
    b.append(text(px + 68, 227, "Offline TF-IDF  ·  AST  ·  Zod Schema", t, 12, cls="m", color="muted"))

    # Downward pipe -> <1K tokens output
    b.append(f'<path d="M{px + 200} 244V276" stroke="{t["line"]}" stroke-width="1.2"/>')
    b.append(text(px + 12, 294, "SCOPED MCP TOOL OUTPUT", t, 10, cls="m up", color="dim"))
    b.append(text(W - 36, 294, "<1K tokens · ~99.5% cut", t, 10.5, cls="m", color="accent", anchor="end"))
    b.append(f'<rect x="{px + 12}" y="304" width="376" height="22" rx="3" fill="{t["faint"]}" stroke="{t["line"]}"/>')
    b.append(f'<rect x="{px + 14}" y="306" width="18" height="18" rx="2" fill="{t["accent"]}"/>')
    # Animated sweep signal along pipe track
    b.append(f'<line x1="{px + 12}" y1="352" x2="{px + 388}" y2="352" stroke="{t["line"]}"/>')
    b.append(f'<rect class="pkt" x="{px + 12}" y="349" width="24" height="6" rx="3" fill="{t["accent"]}"/>')
    b.append(text(px + 200, 386, "OPENAPI  ·  TF-IDF  ·  13 WORKFLOWS  ·  MCP", t, 10.5, cls="m up", color="dim", anchor="middle"))

    return doc(W, H, t, "".join(b), css, "MCP Server Generator — Zero-LLM deterministic MCP generator for Rocket.Chat")


# --------------------------------------------------------------------------- 01 HALF-WIDTH PROJECT CARDS (bespoke SVGs)

def art_postly(t, x0, y0):
    css = ".pf{opacity:0;animation:pf 6s steps(1) infinite}@keyframes pf{0%,28%{opacity:1}29%,100%{opacity:.22}}"
    providers = ["X", "LinkedIn", "YouTube", "Instagram", "Discord", "Threads"]
    o = [
        text(x0, y0 - 8, "10-provider core · 12h Cloudflare Queues", t, 9.5, cls="m up", color="dim"),
        # Left box: Composer + Vault
        f'<rect x="{x0}" y="{y0 + 18}" width="118" height="72" rx="4" fill="{t["bg"]}" stroke="{t["line"]}"/>',
        text(x0 + 12, y0 + 40, "COMPOSER", t, 9.5, cls="m up", color="ink"),
        text(x0 + 12, y0 + 58, "OAuth Vault", t, 11, cls="s", color="muted"),
        text(x0 + 12, y0 + 74, "D1 · R2 · Bun", t, 10, cls="m", color="dim"),
        # Middle queue pill
        f'<line x1="{x0 + 118}" y1="{y0 + 54}" x2="{x0 + 160}" y2="{y0 + 54}" stroke="{t["line"]}"/>',
        f'<rect x="{x0 + 160}" y="{y0 + 34}" width="84" height="40" rx="4" fill="{t["faint"]}" stroke="{t["accent"]}"/>',
        text(x0 + 202, y0 + 51, "CF QUEUE", t, 9, cls="m up", color="ink", anchor="middle"),
        text(x0 + 202, y0 + 65, "12h chain", t, 9.5, cls="m", color="accent", anchor="middle"),
    ]
    # Right stacked fan-out provider tags
    for i, name in enumerate(providers):
        ry = y0 + 2 + i * 19
        o.append(f'<path d="M{x0 + 244} {y0 + 54}H{x0 + 266}V{ry + 7}H{x0 + 292}" stroke="{t["line"]}"/>')
        cls = "pf still" if i in (0, 1) else "pf"
        o.append(
            f'<g class="{cls}" style="animation-delay:{i * 0.8:.1f}s">'
            f'<rect x="{x0 + 292}" y="{ry}" width="112" height="15" rx="3" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<rect x="{x0 + 298}" y="{ry + 5}" width="5" height="5" rx="2.5" fill="{t["accent"]}"/>'
            + text(x0 + 309, ry + 11, name, t, 9.5, cls="m", color="ink")
            + "</g>"
        )
    return "".join(o), css


def art_blinkdrop(t, x0, y0):
    css = ".bd{animation:bd 3.2s linear infinite}@keyframes bd{0%{transform:translateX(0);opacity:0}15%,85%{opacity:1}100%{transform:translateX(158px);opacity:0}}"
    o = [
        text(x0, y0 - 8, "Direct WebRTC P2P · BLKD v1 AES-256-GCM", t, 9.5, cls="m up", color="dim"),
        # Sender box
        f'<rect x="{x0}" y="{y0 + 20}" width="112" height="72" rx="4" fill="{t["bg"]}" stroke="{t["line"]}"/>',
        text(x0 + 56, y0 + 48, "SENDER", t, 9.5, cls="m up", color="ink", anchor="middle"),
        text(x0 + 56, y0 + 66, "Encrypts locally", t, 10, cls="s", color="dim", anchor="middle"),
        text(x0 + 56, y0 + 81, "jsQR pair", t, 9.5, cls="m", color="accent", anchor="middle"),
        # Direct encrypted pipe
        f'<line x1="{x0 + 112}" y1="{y0 + 56}" x2="{x0 + 306}" y2="{y0 + 56}" stroke="{t["line"]}" stroke-dasharray="3 3"/>',
        f'<rect class="bd" x="{x0 + 120}" y="{y0 + 50}" width="26" height="12" rx="2" fill="{t["accent"]}"/>',
        # Cipher badge above pipe
        f'<rect x="{x0 + 152}" y="{y0 + 20}" width="114" height="22" rx="11" fill="{t["faint"]}" stroke="{t["line"]}"/>',
        text(x0 + 209, y0 + 35, "AES-256-GCM", t, 9.5, cls="m", color="ink", anchor="middle"),
        text(x0 + 209, y0 + 79, "zero-signup · P2P tunnel", t, 9.5, cls="m", color="dim", anchor="middle"),
        # Receiver box
        f'<rect x="{x0 + 306}" y="{y0 + 20}" width="112" height="72" rx="4" fill="{t["bg"]}" stroke="{t["line"]}"/>',
        text(x0 + 362, y0 + 48, "RECEIVER", t, 9.5, cls="m up", color="ink", anchor="middle"),
        text(x0 + 362, y0 + 66, "Decrypts in RAM", t, 10, cls="s", color="dim", anchor="middle"),
        text(x0 + 362, y0 + 81, "MD / Code", t, 9.5, cls="m", color="muted", anchor="middle"),
    ]
    return "".join(o), css


def art_insightai(t, x0, y0):
    css = ".hl{opacity:0;animation:hl 6s steps(1) infinite}@keyframes hl{0%,32%{opacity:1}33%,100%{opacity:0}}"
    o = [
        f'<rect x="{x0 + 0.5}" y="{y0 + 0.5}" width="116" height="114" rx="3" stroke="{t["line"]}" fill="{t["bg"]}"/>',
        text(x0 + 8, y0 + 16, "REPORT.PDF", t, 9, cls="m", color="muted"),
        text(x0 + 108, y0 + 16, "P.14", t, 9, cls="m", color="dim", anchor="end"),
    ]
    widths = [92, 84, 96, 68, 90, 82, 94, 62]
    for i, w in enumerate(widths):
        o.append(f'<rect x="{x0 + 10}" y="{y0 + 28 + i * 10}" width="{w}" height="4" fill="{t["line"]}"/>')
    notes = [
        ("Isolated Pinecone namespace", "[p.14 · L2]"),
        ("SSRF-hardened URL ingest", "[p.14 · L5]"),
        ("GPT-4o-mini stream cited", "[p.14 · L8]"),
    ]
    for k, (line_idx, (msg, cite)) in enumerate(zip((1, 4, 7), notes)):
        y = y0 + 28 + line_idx * 10
        cls = "hl still" if k == 0 else "hl"
        o.append(
            f'<g class="{cls}" style="animation-delay:{k * 2}s">'
            f'<rect x="{x0 + 8}" y="{y - 2}" width="{widths[line_idx] + 4}" height="8" rx="1" fill="{t["accent"]}"/>'
            f'<path d="M{x0 + widths[line_idx] + 14} {y + 2}H{x0 + 158}" stroke="{t["ink"]}"/>'
            + text(x0 + 166, y + 5, msg, t, 11.5, cls="s", color="ink")
            + text(x0 + 166, y + 20, cite, t, 9.5, cls="m", color="accent")
            + "</g>"
        )
    return "".join(o), css


def art_syntheseek(t, x0, y0):
    css = ".sh{transform-box:fill-box;transform-origin:left;animation:sh 5s cubic-bezier(.6,0,.2,1) infinite}@keyframes sh{0%{transform:scaleX(.05)}30%,85%{transform:scaleX(1)}100%{transform:scaleX(.05)}}"
    o = [
        text(x0, y0 - 8, "Exa auto + Llama 4 Scout + SHA-256 cache", t, 9.5, cls="m up", color="dim"),
        # Query input bar
        f'<rect x="{x0}" y="{y0 + 6}" width="420" height="24" rx="4" fill="{t["bg"]}" stroke="{t["line"]}"/>',
        text(x0 + 12, y0 + 22, ">  compare MCP vs REST tool discovery", t, 10.5, cls="m", color="ink"),
        # Streaming result bars
        text(x0, y0 + 48, "EXA RETRIEVAL", t, 9, cls="m up", color="dim"),
        f'<rect x="{x0 + 112}" y="{y0 + 41}" width="220" height="7" rx="2" fill="{t["faint"]}"/>',
        f'<rect class="sh" x="{x0 + 112}" y="{y0 + 41}" width="186" height="7" rx="2" fill="{t["muted"]}"/>',
        text(x0 + 420, y0 + 48, "auto", t, 9.5, cls="m", color="muted", anchor="end"),

        text(x0, y0 + 72, "LLAMA 4 SCOUT", t, 9, cls="m up", color="dim"),
        f'<rect x="{x0 + 112}" y="{y0 + 65}" width="220" height="7" rx="2" fill="{t["faint"]}"/>',
        f'<rect class="sh" style="animation-delay:.25s" x="{x0 + 112}" y="{y0 + 65}" width="220" height="7" rx="2" fill="{t["accent"]}"/>',
        text(x0 + 420, y0 + 72, "stream", t, 9.5, cls="m", color="accent", anchor="end"),

        text(x0, y0 + 96, "FOLLOW-UP 8B", t, 9, cls="m up", color="dim"),
        f'<rect x="{x0 + 112}" y="{y0 + 89}" width="220" height="7" rx="2" fill="{t["faint"]}"/>',
        f'<rect class="sh" style="animation-delay:.5s" x="{x0 + 112}" y="{y0 + 89}" width="142" height="7" rx="2" fill="{t["ink"]}"/>',
        text(x0 + 420, y0 + 96, "SHA-256 HIT", t, 9.5, cls="m", color="ink", anchor="end"),
    ]
    return "".join(o), css


def art_poof(t, x0, y0):
    cx, cy = x0 + 210, y0 + 54
    css = ".nd{animation:nd 2.4s ease-in-out infinite}@keyframes nd{0%,100%{opacity:1}50%{opacity:.35}}"
    peers = [(cx - 134, cy - 28, "peer-a"), (cx - 134, cy + 30, "peer-b"),
             (cx + 134, cy - 28, "peer-c"), (cx + 134, cy + 30, "peer-d")]
    o = [text(x0, y0 - 8, "32-char CSPRNG room · PeerJS star relay", t, 9.5, cls="m up", color="dim")]
    for px, py, name in peers:
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{px}" y2="{py}" stroke="{t["line"]}" stroke-dasharray="3 3"/>')
        o.append(
            f'<rect x="{px - 38}" y="{py - 12}" width="76" height="24" rx="4" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            + text(px, py + 4, name, t, 10, cls="m", color="ink", anchor="middle")
        )
    o.append(
        f'<circle cx="{cx}" cy="{cy}" r="34" fill="{t["faint"]}" stroke="{t["accent"]}"/>'
        f'<circle class="nd" cx="{cx}" cy="{cy - 12}" r="3" fill="{t["accent"]}"/>'
        + text(cx, cy + 3, "ROOM", t, 9.5, cls="m up", color="ink", anchor="middle")
        + text(cx, cy + 16, "WIPE", t, 9, cls="m", color="accent", anchor="middle")
    )
    o.append(text(cx, y0 + 112, "BroadcastChannel fast-path  ·  0 database rows", t, 9.5, cls="m", color="dim", anchor="middle"))
    return "".join(o), css


def art_stealthmind(t, x0, y0):
    css = ".eq{transform-box:fill-box;transform-origin:bottom;animation:eq 1.6s ease-in-out infinite alternate}@keyframes eq{from{transform:scaleY(.28)}to{transform:scaleY(1)}}"
    heights = [16, 28, 38, 22, 42, 30, 18, 34, 40, 26, 14, 32]
    o = [
        text(x0, y0 - 8, "Translucent overlay · 16kHz audio + OCR", t, 9.5, cls="m up", color="dim"),
        # Floating window wireframe
        f'<rect x="{x0}" y="{y0 + 10}" width="420" height="96" rx="6" fill="{t["bg"]}" stroke="{t["line"]}"/>',
        f'<circle cx="{x0 + 14}" cy="{y0 + 24}" r="3" fill="{t["accent"]}"/>'
        + text(x0 + 25, y0 + 28, "BOT-FREE LIVE COPILOT", t, 9.5, cls="m up", color="ink"),
        text(x0 + 406, y0 + 28, "16kHz", t, 9.5, cls="m", color="dim", anchor="end"),
        hline(x0, x0 + 420, y0 + 38, t),
    ]
    # Audio equalizer bars on left
    for i, h in enumerate(heights):
        bx = x0 + 18 + i * 10
        o.append(
            f'<rect class="eq" style="animation-delay:{i * 0.12:.2f}s" x="{bx}" '
            f'y="{y0 + 90 - h}" width="5" height="{h}" rx="2" fill="{t["accent"]}"/>'
        )
    # Action items on right (crisp SVG check & arrow icons)
    o.append(vline(x0 + 158, y0 + 38, y0 + 106, t))
    items = [
        ("check", "Capture meeting audio"),
        ("check", "Screen OCR context"),
        ("arrow", "Markdown action items"),
    ]
    for i, (kind, line) in enumerate(items):
        iy = y0 + 58 + i * 19
        col = "accent" if kind == "arrow" else "ink"
        ic = icon_check(x0 + 174, iy - 8, 9, t["accent"]) if kind == "check" else icon_arrow_right(x0 + 174, iy - 8, 9, t["accent"])
        o.append(ic + text(x0 + 190, iy, line, t, 10.5, cls="m", color=col))
    return "".join(o), css


def card(t, num, fig, name, status, desc, stack, links, art, art_y=78):
    W, H = 490, 412
    art_svg, art_css = art(t, 34, art_y)
    sx = W - 20 - len(status) * 7.2 - 13
    b = [
        frame(0, 0, W, H, t),
        text(20, 29, f"[P.{num}] {name}", t, 10.5, cls="m up", color="ink"),
        f'<rect class="blink" x="{sx:.0f}" y="22.5" width="6" height="6" rx="3" fill="{t["accent"]}"/>',
        text(W - 20, 29, status, t, 10.5, cls="m up", color="ink", anchor="end"),
        hline(0, W, 44, t),
        f'<g fill="{t["faint"]}">' + "".join(
            f'<rect x="{x}" y="{y}" width="2" height="2"/>'
            for x in range(16, W - 8, 18) for y in range(56, 198, 18)
        ) + "</g>",
        art_svg,
        text(W - 20, 194, f"[FIG. {fig}]", t, 9.5, cls="m", color="dim", anchor="end"),
        hline(0, W, 204, t),
        stagger(f'<text x="22" y="254" class="d" font-size="36" fill="{t["ink"]}">{esc(name)}</text>', 0),
    ]
    for i, line in enumerate(desc):
        b.append(stagger(text(22, 284 + i * 19, line, t, 13.5, cls="s", color="muted"), 0.08 + i * 0.04))
    b.append(spec_rows(22, 336, W - 44, [("Stack", stack)], t, label_w=62, size=12.5, h=30))
    b.append("".join(action_link(22 + i * 116, 392, l, t, size=11) for i, l in enumerate(links)))
    return doc(W, H, t, "".join(b), art_css, f"{name} — {' '.join(desc)}")


CARDS = [
    ("postly", "02", "03", "Postly", "Building",
     ["Multi-platform social publishing workspace with a",
      "zero-dep 10-provider core, encrypted OAuth vault & R2."],
     "TypeScript / React / Bun / CF Queues / D1", ["Source", "Case study"], art_postly, 76),
    ("blinkdrop", "03", "04", "BlinkDrop", "Live",
     ["Direct WebRTC P2P file sharing & zero-signup encrypted",
      "drops with BLKD v1 AES-256-GCM and QR camera pairing."],
     "Next.js / TypeScript / WebRTC / Supabase", ["Live", "Source"], art_blinkdrop, 76),
    ("insightai", "04", "05", "Insight AI", "Live",
     ["Citation-grounded PDF intelligence with SSRF-hardened",
      "ingest, isolated Pinecone namespaces & Stripe billing."],
     "Next.js / Prisma / PostgreSQL / Pinecone", ["Live", "Source"], art_insightai, 68),
    ("syntheseek", "05", "06", "Syntheseek", "Live",
     ["AI web search engine pairing Exa retrieval, Cerebras",
      "Llama 4 Scout streaming & SHA-256 cached follow-ups."],
     "Next.js / TypeScript / Exa / Cerebras", ["Live", "Source"], art_syntheseek, 76),
    ("poof", "06", "07", "Poof!", "Live",
     ["Zero-signup ephemeral P2P group chat with 32-char",
      "CSPRNG rooms, PeerJS star relay & confirmed wipe."],
     "React / TypeScript / Vite / WebRTC", ["Live", "Source"], art_poof, 74),
    ("stealthmind", "07", "08", "StealthMind", "Desktop",
     ["Bot-free AI meeting notetaker & live call copilot with",
      "translucent overlay, 16kHz audio & screen OCR."],
     "Electron / Node.js / Gemini AI / OCR", ["Source", "Walkthrough"], art_stealthmind, 74),
]


# --------------------------------------------------------------------------- 02 OPEN SOURCE

def opensource(t, d):
    prs = d["merged"]
    n = len(prs)
    by_repo = {}
    for p in prs:
        r = by_repo.setdefault(p["repo"], {"stars": p["stars"], "count": 0})
        r["count"] += 1
    W = 1000
    top = 246
    H = top + max(len(prs), 1) * 34 + 34
    b = [
        frame(0, 0, W, H, t),
        meta_row(t, W, "[FIG. 09] Upstream contributions", "Top 5 global @ Rocket.Chat", "Refreshed daily"),
        vline(520, 44, top, t),
        # Big hero stat on left
        stagger(f'<text x="28" y="176" class="d" font-size="112" fill="{t["accent"]}">Top 5</text>', 0),
        stagger(text(32, 206, "Global contributor rank · Rocket.Chat", t, 14, cls="s", color="ink"), 0.08),
        stagger(text(32, 226, f"{n} PRs merged upstream · {d.get('open_external', 0)} open · {d['opened']} total opened", t, 10.5, cls="m up", color="dim"), 0.14),
    ]
    # Right side: verified repositories
    b.append(text(548, 74, "Merged repositories", t, 10.5, cls="m up", color="dim"))
    rows = sorted(by_repo.items(), key=lambda kv: -kv[1]["stars"])
    for i, (repo, info) in enumerate(rows):
        y = 104 + i * 38
        star_icon = icon_star(860, y - 9.5, 9.5, t["dim"]) if info["stars"] >= 10 else ""
        stars = short(info["stars"]) if info["stars"] >= 10 else ""
        sq = "".join(f'<rect x="{962 - k * 11}" y="{y - 8}" width="8" height="8" rx="1" fill="{t["accent"]}"/>' for k in range(info["count"]))
        b.append(stagger(
            (hline(548, 972, y - 22, t, color="faint") if i else "")
            + text(548, y, repo, t, 13.5, cls="s", color="ink")
            + star_icon
            + text(918, y, stars, t, 11, cls="m", color="dim", anchor="end")
            + sq,
            0.16 + i * 0.05,
        ))
    # Table of verified merged PRs
    b.append(hline(0, W, top, t))
    for i, p in enumerate(prs):
        y = top + i * 34
        title = p["title"] if len(p["title"]) <= 74 else p["title"][:71].rstrip() + "..."
        row = (
            text(26, y + 22, repo_label(p["repo"]), t, 10.5, cls="m up", color="ink")
            + text(164, y + 22, f"#{p.get('number', '')}  {title}", t, 13, cls="s", color="muted")
            + f'<rect x="{W - 88}" y="{y + 14}" width="6.5" height="6.5" rx="3.25" fill="{t["accent"]}"/>'
            + text(W - 24, y + 22, "Merged", t, 10, cls="m up", color="accent", anchor="end")
        )
        if i:
            row = hline(26, W - 24, y, t, color="faint") + row
        b.append(stagger(row, 0.28 + i * 0.06))
    return doc(W, H, t, "".join(b), "", f"Top 5 Rocket.Chat contributor and {n} upstream pull requests merged")


# --------------------------------------------------------------------------- 03 EXPERIENCE

EXPERIENCE = [
    ("Hot Loot Deals", "Founder & Full Stack", "Dec 2024 – Present", "27.3K+ SKUs · 98.2% uptime", True),
    ("MorphSync", "DevOps Intern / Full-Time", "Sep 2025 – Jun 2026", "88% deploy cut (25m to 3m)", False),
    ("Rocket.new", "AI Engineer Intern", "Jan 2025 – Jul 2025", "63% faster RAG · +35% build lift", False),
    ("Rocket.Chat", "Open Source Contributor", "Jan 2025 – Apr 2025", "Top 5 global · 99%+ token cut", False),
    ("Patel Apparel", "Full Stack Developer", "May 2024 – Dec 2024", "98+ B2B leads/mo · AI Voice", False),
]


def experience(t):
    W = 1000
    top, rh = 56, 48
    H = top + len(EXPERIENCE) * rh + 16
    b = [
        frame(0, 0, W, H, t),
        meta_row(t, W, "[FIG. 10] Experience", "Surat, IN · Remote-friendly", "2+ years shipping", live=False),
    ]
    for i, (co, role, period, impact, active) in enumerate(EXPERIENCE):
        y = top + i * rh
        dot = (
            f'<circle cx="30" cy="{y + 24}" r="4" fill="{t["accent"]}"/>'
            if active else f'<circle cx="30" cy="{y + 24}" r="3.5" stroke="{t["dim"]}" fill="{t["bg"]}"/>'
        )
        line = f'<line x1="30" y1="{y + 28}" x2="30" y2="{y + rh + 20}" stroke="{t["line"]}"/>' if i < len(EXPERIENCE) - 1 else ""
        row = (
            (hline(50, W - 26, y, t, color="faint") if i else "")
            + line + dot
            + text(52, y + 29, co, t, 14.5, cls="s", color="ink", weight=600)
            + text(214, y + 29, role, t, 13, cls="s", color="muted")
            + text(456, y + 29, impact, t, 12.5, cls="m", color="accent" if active else "ink")
            + text(W - 26, y + 29, period, t, 11, cls="m", color="dim", anchor="end")
        )
        b.append(stagger(row, 0.06 + i * 0.06))
    return doc(W, H, t, "".join(b), "", "Work experience: Hot Loot Deals, MorphSync, Rocket.new, Rocket.Chat, Patel Apparel")


# --------------------------------------------------------------------------- 04 WRITING

def _tokens(title):
    out = []
    for w in title.replace(":", " :").replace(",", " ,").split():
        while len(w) > 7:
            out.append(w[:6])
            w = w[6:]
        out.append(w)
    return out


def writing(t, d):
    posts = d.get("articles", [])
    W, top, rh = 1000, 108, 38
    H = top + len(posts) * rh + 12
    toks = [tok for p in posts[:4] for tok in _tokens(p["title"]) + ["//"]]
    tape, x = [], 0
    for i, tok in enumerate(toks):
        w = len(tok) * 6.8 + 12
        hot = i % 6 == 2
        tape.append(
            f'<rect x="{x + 0.5:.1f}" y="60.5" width="{w - 1:.1f}" height="24" rx="2" '
            + (f'fill="{t["accent"]}"/>' if hot else f'stroke="{t["line"]}"/>')
            + text(round(x + w / 2, 1), 76.5, tok, t, 10.5, cls="m", color="on_accent" if hot else "ink", anchor="middle")
        )
        x += w + 5
    span = max(x, 1)
    css = (
        f".tape{{animation:tape {max(18, int(span / 36))}s linear infinite}}"
        f"@keyframes tape{{to{{transform:translateX(-{span:.1f}px)}}}}"
        ".rd{opacity:0;animation:rd 9s steps(1) infinite}"
        "@keyframes rd{0%{opacity:0}4%,84%{opacity:1}90%,100%{opacity:0}}"
    )
    b = [
        frame(0, 0, W, H, t),
        meta_row(t, W, "[FIG. 11] Writing", "kishanbuild.com/blog", f"{len(posts)} essays", live=False),
        f'<clipPath id="tw"><rect x="148" y="54" width="{W - 154}" height="40"/></clipPath>',
        f'<g clip-path="url(#tw)"><g class="tape">'
        f'<g transform="translate(148 0)">{"".join(tape)}<g transform="translate({span:.1f} 0)">{"".join(tape)}</g></g></g></g>',
        text(24, 77, "Tokenizer", t, 10.5, cls="m up", color="dim"),
        f'<rect x="118" y="69" width="6.5" height="6.5" rx="3.25" fill="{t["accent"]}" class="blink"/>',
        hline(0, W, top - 4, t),
    ]
    for i, p in enumerate(posts):
        y = top + i * rh
        title = p["title"] if len(p["title"]) <= 82 else p["title"][:79].rstrip() + "..."
        mins = min(p.get("minutes", 4), 8)
        row = (
            text(24, y + 24, f"{i + 1:02d}", t, 11, cls="m", color="accent")
            + text(62, y + 24, title, t, 14, cls="s", color="ink")
            + text(W - 24, y + 24, f"{p.get('minutes', 4)} min", t, 10.5, cls="m up", color="dim", anchor="end")
        )
        for k in range(mins):
            sx = W - 94 - (mins - k) * 10
            row += (
                f'<rect x="{sx}" y="{y + 16}" width="6.5" height="6.5" rx="1" fill="{t["faint"]}"/>'
                f'<rect class="rd{" still" if k == 0 else ""}" style="animation-delay:{i * 0.4 + k * 0.25:.1f}s" '
                f'x="{sx}" y="{y + 16}" width="6.5" height="6.5" rx="1" fill="{t["accent"]}"/>'
            )
        if i:
            row = hline(24, W - 24, y, t, color="faint") + row
        b.append(stagger(row, 0.06 + i * 0.04))
    return doc(W, H, t, "".join(b), css, f"{len(posts)} engineering essays on kishanbuild.com/blog")


# --------------------------------------------------------------------------- 05 TOOLCHAIN

STACK = [
    ("AI & Agents", "MCP / RAG / Tree-sitter AST / FastAPI / OpenAI · Anthropic · Gemini / Pinecone / Evals"),
    ("Backend & Cloud", "Node.js / Bun / Next.js / PostgreSQL / Redis / MongoDB / Prisma / Cloudflare / AWS EKS"),
    ("Frontend & Tools", "React / Tailwind CSS / shadcn/ui / Playwright / Docker / GitHub Actions / GitLab CI"),
    ("Languages", "Python / TypeScript / JavaScript (ES6+) / SQL / Bash"),
]


def toolchain(t):
    W, rh, top = 1000, 48, 44
    H = top + len(STACK) * rh + 18
    css = f".sel{{animation:sel {len(STACK) * 2.2}s steps({len(STACK)}) infinite}}@keyframes sel{{to{{transform:translateY({len(STACK) * rh}px)}}}}"
    b = [
        frame(0, 0, W, H, t),
        meta_row(t, W, "[FIG. 12] Toolchain", "", f"{len(STACK)} groups", live=False),
        f'<g class="sel"><rect x="1" y="{top + 9}" width="{W - 2}" height="{rh}" fill="{t["faint"]}"/>'
        f'<rect x="1" y="{top + 9}" width="3" height="{rh}" fill="{t["accent"]}"/></g>',
    ]
    for i, (k, v) in enumerate(STACK):
        y = top + 9 + i * rh
        b.append(stagger(
            (hline(26, W - 26, y, t) if i else "")
            + text(26, y + 30, f"{i + 1:02d}", t, 11, cls="m", color="accent")
            + text(64, y + 30, k, t, 10.5, cls="m up", color="dim")
            + text(248, y + 30, v, t, 14.5, cls="s", color="ink"),
            i * 0.06,
        ))
    return doc(W, H, t, "".join(b), css, "Toolchain: " + "; ".join(f"{k}: {v}" for k, v in STACK))


# --------------------------------------------------------------------------- 06 TELEMETRY

def telemetry(t, d):
    W, H = 1000, 368
    css = (
        ".colscan{animation:colscan 9s linear infinite}@keyframes colscan{from{transform:translateX(0)}to{transform:translateX(676px)}}"
        ".lang{transform-box:fill-box;transform-origin:left;animation:grow 1.2s cubic-bezier(.6,0,.2,1) both}@keyframes grow{from{transform:scaleX(0)}}"
    )
    tiles = [
        (str(len(d["merged"])), "Merged upstream"),
        (str(d["opened"]), "PRs opened"),
        (f"{d['contributions']:,}", "Contributions (12 mo)"),
        (str(d.get("stars", 0)), "Stars (own repos)"),
        (f"{d['longest_streak']}d", "Longest streak"),
    ]
    b = [
        f'<defs>'
        f'<pattern id="ph" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="5" stroke="{t["ink"]}" stroke-width="1.2"/></pattern>'
        f'<pattern id="pd" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9" fill="{t["ink"]}"/></pattern>'
        f'</defs>',
        frame(0, 0, W, H, t),
        meta_row(t, W, "[FIG. 13] Telemetry", f"Snapshot {d.get('updated_at', '')}", "Refreshed daily"),
    ]
    tw = W / len(tiles)
    for i, (v, label) in enumerate(tiles):
        x = i * tw
        if i:
            b.append(vline(x, 44, 152, t))
        col = "accent" if i == 0 else "ink"
        b.append(stagger(
            f'<text x="{x + 24}" y="108" class="d" font-size="42" fill="{t[col]}">{esc(v)}</text>'
            + text(x + 26, 134, label, t, 10, cls="m up", color="dim"),
            i * 0.06,
        ))
    b.append(hline(0, W, 152, t))

    # Dot-density contribution heatmap
    days = d["days"]
    mx = max(days) or 1
    gx, gy, cell = 30, 204, 13
    b.append(text(gx, 184, "Contribution density · 52 weeks", t, 10.5, cls="m up", color="dim"))
    dots = []
    for k, c in enumerate(days):
        col, row = divmod(k, 7)
        cx, cy = gx + col * cell + 6, gy + row * cell + 6
        if c:
            dots.append(f'<circle cx="{cx}" cy="{cy}" r="{1.7 + 3.5 * math.sqrt(c / mx):.2f}"/>')
        else:
            dots.append(f'<circle cx="{cx}" cy="{cy}" r="1.05" fill="{t["line"]}"/>')
    b.append(f'<g fill="{t["accent"]}">{"".join(dots)}</g>')
    b.append(f'<rect class="colscan" x="{gx}" y="{gy - 6}" width="1" height="{7 * cell + 12}" fill="{t["ink"]}"/>')
    b.append(text(gx, gy + 7 * cell + 28, "Each dot is a day; larger dots indicate higher commit & PR activity.", t, 11.5, cls="s", color="dim"))

    # Languages breakdown bar
    lx, lw = 758, 212
    b.append(text(lx, 184, "Languages · own repos", t, 10.5, cls="m up", color="dim"))
    fills = [t["accent"], t["ink"], "url(#ph)", t["muted"], "url(#pd)"]
    x = lx
    langs = d["langs"][:5]
    for i, (name, pct) in enumerate(langs):
        w = lw * pct / 100
        b.append(
            f'<rect class="lang" style="animation-delay:{0.25 + i * 0.08:.2f}s" '
            f'x="{x:.1f}" y="196" width="{max(w - 2, 2):.1f}" height="12" rx="1" fill="{fills[i]}"/>'
        )
        x += w
    for i, (name, pct) in enumerate(langs):
        y = 236 + i * 21
        b.append(
            f'<rect x="{lx}" y="{y - 9}" width="10" height="10" rx="1" fill="{fills[i]}" stroke="{t["line"]}"/>'
            + text(lx + 18, y, name, t, 12.5, cls="s", color="ink")
            + text(lx + lw, y, f"{pct:.1f}%", t, 10.5, cls="m", color="dim", anchor="end")
        )
    return doc(W, H, t, "".join(b), css, f"GitHub telemetry: {d['contributions']} contributions in 12 months")


# --------------------------------------------------------------------------- 07 RIGHT NOW

def stream_css(dur):
    return f".w{{fill-opacity:0;animation:w {dur}s linear infinite}}@keyframes w{{0%{{fill-opacity:0}}2%,90%{{fill-opacity:1}}95%,100%{{fill-opacity:0}}}}"


def streamed(x, y, s, t, size, cls, color, start, step=0.07):
    words = s.split(" ")
    spans = "".join(
        f'<tspan class="w" style="animation-delay:{start + i * step:.2f}s">{esc(w)}{" " if i < len(words) - 1 else ""}</tspan>'
        for i, w in enumerate(words)
    )
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{t[color]}" xml:space="preserve">{spans}</text>',
        start + len(words) * step,
    )


def now_card(t):
    W = 1000
    rows = [
        ("building", "Postly — multi-platform social publishing workspace on Cloudflare Queues"),
        ("shipping", "Hot Loot Deals — tracking 27.3K+ SKU price histories at 98.2% uptime"),
        ("contributing", "Rocket.Chat · google-gemini/gemini-cli · openlit/openlit"),
        ("writing", "Agent harness engineering, MCP, and practical loop engineering"),
        ("open_to", "Remote AI / Backend / Full Stack roles (US startups · India · Big Tech)"),
        ("location", "Surat, Gujarat, India (IST · UTC+5:30)"),
    ]
    top, rh = 112, 36
    H = top + len(rows) * rh + 54
    b = [
        frame(0, 0, W, H, t),
        meta_row(t, W, "[FIG. 14] ~/now.yaml", "", "Session open", live=True),
        text(24, 84, "$", t, 14, cls="m", color="accent"),
    ]
    s, at = streamed(44, 84, "cat ~/now.yaml", t, 14, "m", "ink", 0, 0.2)
    b.append(s)
    at += 0.25
    for i, (k, v) in enumerate(rows):
        y = top + i * rh + 22
        b.append(hline(24, W - 24, y - 24, t, color="faint"))
        b.append(text(24, y, f"{i + 1:02d}", t, 11, cls="m", color="dim"))
        ks, _ = streamed(64, y, f"{k}:", t, 12.5, "m", "accent", at, 0)
        vs, at = streamed(224, y, v, t, 14.5, "s", "ink", at + 0.12, 0.05)
        b += [ks, vs]
        at += 0.2
    y = top + len(rows) * rh + 30
    b.append(hline(24, W - 24, y - 24, t, color="faint"))
    b.append(
        text(24, y, "$", t, 14, cls="m", color="accent")
        + f'<rect class="blink" x="44" y="{y - 12}" width="8" height="15" fill="{t["ink"]}"/>'
    )
    return doc(W, H, t, "".join(b), stream_css(16), "Right now: building Postly, shipping Hot Loot Deals, open to remote roles")


# --------------------------------------------------------------------------- 08 FOOTER

def footer(t):
    W, H = 1000, 444
    b = [
        f'<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="7" stroke="{t["line"]}" stroke-width="1.4"/>'
        f'<animateTransform attributeName="patternTransform" type="translate" from="0 0" to="7 0" dur="3.5s" repeatCount="indefinite" additive="sum"/></pattern></defs>',
        f'<rect x="0" y="34" width="32" height="32" rx="6" fill="{t["ink"]}"/>',
        text(16, 55, "kb", t, 14, cls="d", color="bg", anchor="middle"),
        f'<text x="44" y="57" class="d" font-size="24" fill="{t["ink"]}">Kishan Patel</text>',
        text(0, 96, "AI, Backend & Full Stack Engineer. Building", t, 14, cls="s", color="muted"),
        text(0, 116, "agentic systems, APIs & production web apps.", t, 14, cls="s", color="muted"),
    ]
    cols = [
        (462, "[Contact]", ["hi@kishanbuild.com", "cal.com/kishanbuild/15min", "linkedin/in/kishanbuild"]),
        (706, "[Elsewhere]", ["kishanbuild.com", "x.com/kishanbuild", "youtube/@kishanbuild", "instagram/kishan.build"]),
        (886, "[Status]", ["Open to remote", "Surat, IN", "UTC+5:30"]),
    ]
    for x, head, items in cols:
        b.append(text(x, 48, head, t, 11.5, cls="m", color="accent"))
        for i, it in enumerate(items):
            b.append(text(x, 76 + i * 22, it, t, 13.5, cls="s", color="ink"))
    b += [
        hline(0, W, 162, t),
        text(0, 186, "© Kishan Patel", t, 12, cls="s", color="dim"),
        text(W / 2, 186, "Drawn in SVG · refreshed daily by GitHub Actions", t, 12, cls="s", color="dim", anchor="middle"),
        text(W, 186, "EOF", t, 11, cls="m up", color="dim", anchor="end"),
        f'<text x="{W / 2}" y="{H - 52}" text-anchor="middle" class="s" font-weight="600" '
        f'font-size="262" letter-spacing="-10" fill="url(#hatch)" stroke="{t["line"]}" stroke-width="1.5">kishan</text>',
    ]
    return doc(W, H, t, "".join(b), "", "Contact Kishan Patel: hi@kishanbuild.com · kishanbuild.com")


HEADERS = [
    ("featured", "01", "Featured builds", "07 entries"),
    ("opensource", "02", "Open source", None),
    ("experience", "03", "Experience", "2+ years shipping"),
    ("writing", "04", "Writing", "kishanbuild.com/blog"),
    ("toolchain", "05", "Toolchain", "04 groups"),
    ("telemetry", "06", "Telemetry", "Live from GitHub"),
    ("now", "07", "Right now", "~/now.yaml"),
    ("contact", "08", "Contact", "Say hello"),
]


def readme_posts(posts):
    path = ROOT / "README.md"
    if not path.exists():
        return
    md = path.read_text(encoding="utf-8")
    lines = "\n".join(
        f"{i + 1:02d} &nbsp; [{p['title']}]({p['url']}) &nbsp;<sub>{p.get('minutes', 4)} min</sub><br/>"
        for i, p in enumerate(posts)
    )
    new = re.sub(
        r"(<!-- posts:start -->\n).*?(\n?<!-- posts:end -->)",
        lambda m: m.group(1) + lines + "\n<!-- posts:end -->",
        md,
        flags=re.S,
    )
    if new != md:
        path.write_text(new, encoding="utf-8", newline="\n")


def main():
    d = load()
    for name, t in THEMES.items():
        write("hero", name, hero(t, d))
        for slug, idx, title, meta in HEADERS:
            write(f"h-{slug}", name, header(t, idx, title, meta or f"Top 5 Rocket.Chat · {len(d['merged'])} merged"))
        write("card-mcp", name, flagship_mcp(t))
        for slug, num, fig, title, status, desc, stack, links, art, art_y in CARDS:
            write(f"card-{slug}", name, card(t, num, fig, title, status, desc, stack, links, art, art_y))
        write("opensource", name, opensource(t, d))
        write("experience", name, experience(t))
        write("writing", name, writing(t, d))
        write("toolchain", name, toolchain(t))
        write("telemetry", name, telemetry(t, d))
        write("now", name, now_card(t))
        write("footer", name, footer(t))
    readme_posts(d.get("articles", []))
    print(f"built dual-theme SVGs: {len(d['merged'])} merged PRs, {len(d.get('articles', []))} posts")


if __name__ == "__main__":
    main()
