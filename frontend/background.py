"""The page background: a small animated pixel-art winter night.

A cozy house with lit windows and chimney smoke, a campfire, falling snow and twinkling
stars, drawn as one SVG built here from rectangles (an original drawing, no image files).
The page itself sits on a cream card on top, so the text stays easy to read.
"""

import base64
import random

import streamlit as st

W, H = 320, 180  # the scene in "pixels"; the browser scales it to cover the screen
GROUND = 150

# Flame frames: r = red, o = orange, y = yellow, . = empty. Shown one after another.
FLAME_A = [
    "....r....",
    "....rr...",
    "...ror...",
    "..roor...",
    "..royor..",
    ".royyor..",
    ".royyyor.",
    "rooyyyor.",
    "royyyyyor",
    "royyyyyor",
    ".ryyyyyr.",
    "..rrrrr..",
]
FLAME_B = [row[::-1] for row in FLAME_A]
FLAME_C = [
    ".........",
    "...r.r...",
    "...rorr..",
    "..roor...",
    "..royor..",
    ".royyor..",
    ".royyyor.",
    ".royyyor.",
    "royyyyyor",
    "royyyyyor",
    ".ryyyyyr.",
    "..rrrrr..",
]
FLAME_COLORS = {"r": "#d9432b", "o": "#f39222", "y": "#ffd84a"}


def rect(x: float, y: float, w: float, h: float, color: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"{c}/>'


def sprite(rows: list[str], x: int, y: int) -> str:
    return "".join(
        rect(x + i, y + j, 1, 1, FLAME_COLORS[ch])
        for j, row in enumerate(rows)
        for i, ch in enumerate(row)
        if ch != "."
    )


def pine(x: int, base: int, size: int) -> str:
    """A snowy pine tree, centred on x, standing on base."""
    out = [rect(x - 1, base - 3, 3, 3, "#4a2c1a")]
    top = base - 3 - size * 3
    for i in range(size * 3):
        half = 1 + i % 3 + i // 3  # each layer of 3 rows starts a bit wider
        y = top + i
        out.append(rect(x - half, y, half * 2 + 1, 1, "#1d5236" if i % 3 else "#256b45"))
        if i % 3 == 2:  # snow on the branch tips of each layer
            out.append(rect(x - half, y, 2, 1, "#eef3fa"))
            out.append(rect(x + half - 1, y, 2, 1, "#eef3fa"))
    out.append(rect(x, top, 1, 1, "#eef3fa"))
    return "".join(out)


def house(x: int) -> str:
    """The cozy house; x is its left wall."""
    out = []
    # glow of the windows on the snow
    out.append(rect(x + 2, GROUND, 14, 3, "#f7c948", "glow"))
    out.append(rect(x + 32, GROUND, 14, 3, "#f7c948", "glow"))
    # walls with planks
    out.append(rect(x, GROUND - 28, 52, 28, "#7a3b2e"))
    out.extend(rect(x, GROUND - 28 + k, 52, 1, "#69301f") for k in range(3, 28, 4))
    # chimney (behind the roof edge)
    out.append(rect(x + 38, GROUND - 48, 7, 16, "#8e4a3a"))
    out.extend(rect(x + 38, GROUND - 48 + k, 7, 1, "#743a2c") for k in range(3, 16, 4))
    out.append(rect(x + 37, GROUND - 49, 9, 2, "#f2f6fc"))
    # stepped roof with snow
    for i in range(12):
        half = 3 + i * 2.6
        y = GROUND - 40 + i
        cx = x + 26
        color = "#f2f6fc" if i < 3 else "#5b2626"
        out.append(rect(round(cx - half), y, round(half * 2), 1, color))
        if i >= 3:
            out.append(rect(round(cx - half), y, 3, 1, "#f2f6fc"))
            out.append(rect(round(cx + half) - 3, y, 3, 1, "#f2f6fc"))
    out.append(rect(x - 5, GROUND - 29, 62, 2, "#f2f6fc"))  # snow along the eaves
    # windows: warm light, frame and cross
    for wx in (x + 5, x + 37):
        out.append(rect(wx - 1, GROUND - 22, 12, 10, "#3a1f18"))
        out.append(rect(wx, GROUND - 21, 10, 8, "#f7c948", "window"))
        out.append(rect(wx + 4, GROUND - 21, 2, 8, "#3a1f18"))
        out.append(rect(wx, GROUND - 18, 10, 1, "#3a1f18"))
        out.append(rect(wx - 1, GROUND - 12, 12, 1, "#f2f6fc"))
    # door with a wreath
    out.append(rect(x + 21, GROUND - 17, 10, 17, "#4a2618"))
    out.append(rect(x + 29, GROUND - 9, 1, 1, "#f5c542"))
    out.append(rect(x + 24, GROUND - 15, 4, 4, "#256b45"))
    out.append(rect(x + 25, GROUND - 14, 2, 2, "#4a2618"))
    out.append(rect(x + 25, GROUND - 12, 1, 1, "#d9432b"))
    # smoke puffs rising from the chimney
    for k in range(3):
        out.append(
            f'<rect x="{x + 39}" y="{GROUND - 54}" width="4" height="4" fill="#c9d2e3" '
            f'class="smoke" style="animation-delay:-{k * 1.4}s"/>'
        )
    return "".join(out)


def campfire(cx: int) -> str:
    out = [
        f'<circle cx="{cx}" cy="{GROUND - 4}" r="26" fill="url(#fireglow)" class="glowpulse"/>',
        # stones
        rect(cx - 9, GROUND - 2, 3, 2, "#6f7787"),
        rect(cx + 7, GROUND - 2, 3, 2, "#6f7787"),
        rect(cx - 5, GROUND - 1, 3, 2, "#8a93a3"),
        rect(cx + 3, GROUND - 1, 3, 2, "#8a93a3"),
        # crossed logs
        rect(cx - 8, GROUND - 4, 17, 2, "#6b3e1e"),
        rect(cx - 6, GROUND - 3, 13, 2, "#4f2c14"),
    ]
    for k, frame in enumerate((FLAME_A, FLAME_B, FLAME_C)):
        out.append(f'<g class="flame" style="animation-delay:-{k * 0.2:.1f}s">')
        out.append(sprite(frame, cx - 4, GROUND - 16))
        out.append("</g>")
    for k in range(4):  # sparks
        out.append(
            f'<rect x="{cx - 3 + k * 2}" y="{GROUND - 18}" width="1" height="1" fill="#ffd84a" '
            f'class="spark" style="animation-delay:-{k * 0.55:.2f}s"/>'
        )
    return "".join(out)


def scene_svg() -> str:
    rnd = random.Random(7)  # same scene every time
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        'preserveAspectRatio="xMidYMax slice" shape-rendering="crispEdges">',
        "<defs>",
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#0a1230"/><stop offset="1" stop-color="#2a3a6e"/>'
        "</linearGradient>",
        '<radialGradient id="fireglow"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>',
        "<style>"
        ".star{animation:tw 3s ease-in-out infinite}"
        "@keyframes tw{50%{opacity:.2}}"
        ".flake{animation:fall linear infinite}"
        "@keyframes fall{from{transform:translateY(0)}to{transform:translateY(200px)}}"
        ".flame{opacity:0;animation:fl .6s steps(1) infinite}"
        "@keyframes fl{0%{opacity:1}33.3%{opacity:0}}"
        ".spark{animation:sp 2.2s linear infinite}"
        "@keyframes sp{from{transform:translate(0,0);opacity:1}"
        "to{transform:translate(3px,-22px);opacity:0}}"
        ".smoke{animation:sm 4.2s linear infinite}"
        "@keyframes sm{from{transform:translate(0,0);opacity:.7}"
        "to{transform:translate(8px,-30px);opacity:0}}"
        ".window{animation:wi 2.6s ease-in-out infinite}"
        "@keyframes wi{50%{fill:#ffdb6e}}"
        ".glow{opacity:.35}"
        ".glowpulse{animation:gp 1.3s ease-in-out infinite}"
        "@keyframes gp{50%{opacity:.7}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}"
        ".flame:first-of-type{opacity:1}}"
        "</style>",
        "</defs>",
        rect(0, 0, W, H, "url(#sky)"),
    ]
    # stars
    for _ in range(45):
        x, y = rnd.randrange(W), rnd.randrange(95)
        delay = rnd.uniform(0, 3)
        parts.append(
            f'<rect x="{x}" y="{y}" width="1" height="1" fill="#fdf6d8" class="star" '
            f'style="animation-delay:-{delay:.2f}s"/>'
        )
    # moon
    for dy in range(-6, 7):
        half = int((36 - dy * dy) ** 0.5) if dy * dy <= 36 else 0
        parts.append(rect(290 - half, 26 + dy, half * 2 + 1, 1, "#f4efd6"))
    parts += [rect(287, 23, 2, 2, "#ddd5b8"), rect(292, 28, 3, 2, "#ddd5b8")]
    # far hills, trees, house, fire
    parts.append(
        f'<path d="M0 {GROUND - 10} Q60 {GROUND - 26} 130 {GROUND - 12} '
        f'T320 {GROUND - 14} V{H} H0Z" fill="#1c2a55"/>'
    )
    parts += [pine(76, GROUND, 5), pine(86, GROUND + 1, 3)]
    parts += [pine(300, GROUND, 6), pine(314, GROUND + 1, 4), pine(226, GROUND, 4)]
    parts.append(house(14))
    # snowy ground
    parts.append(rect(0, GROUND, W, H - GROUND, "#dfe7f2"))
    for x in range(0, W, 4):
        parts.append(rect(x, GROUND - (1 if (x // 4) % 3 == 0 else 0), 4, 1, "#f2f6fc"))
    for _ in range(25):
        parts.append(rect(rnd.randrange(W), rnd.randrange(GROUND + 3, H), 3, 1, "#c4d1e3"))
    parts.append(campfire(262))
    # falling snow, in front of everything
    for _ in range(130):
        x, y = rnd.randrange(W), rnd.randrange(-200, 0)
        dur = rnd.uniform(9, 18)
        parts.append(
            f'<rect x="{x}" y="{y}" width="1" height="1" fill="#ffffff" class="flake" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/>'
        )
    parts.append("</svg>")
    return "".join(parts)


_SCENE = base64.b64encode(scene_svg().encode()).decode()

_CSS = """
<style>
.stApp {
    background: #0a1230 url("data:image/svg+xml;base64,__SCENE__") center bottom / cover
        no-repeat fixed;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] {
    background: #fffdf8;  /* solid: no snow line shows through */
    border-radius: 18px;
    box-shadow: 0 12px 40px rgba(5, 10, 40, 0.45);
    margin: 3rem auto 4rem;
    padding: 2.2rem 2.6rem 2.6rem !important;
}
</style>
""".replace("__SCENE__", _SCENE)


def show_background() -> None:
    st.html(_CSS)
