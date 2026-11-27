"""The app's look on top of Streamlit's theme: bubbly iPhone-style buttons and tabs.

Pure CSS, no data. Buttons are pills with a soft gradient and shadow; pressing one squeezes
it slightly and it springs back when released (like an iPhone app). Tabs look like an iOS
segmented control.
"""

import base64

import streamlit as st

# Pixel-art tab icons: one letter per pixel, "." is empty.
HOUSE = [
    ".........CC.....",
    "......RR.CC.....",
    ".....RRRRCC.....",
    "....RRRRRRRR....",
    "...RRRRRRRRRR...",
    "..RRRRRRRRRRRR..",
    ".RRRRRRRRRRRRRR.",
    "..WWWWWWWWWWWW..",
    "..WYYWWWWWWDDW..",
    "..WYYWWWWWWDDW..",
    "..WWWWWWWWWDDW..",
    "..WWWWWWWWWDKW..",
    "..WWWWWWWWWDDW..",
    "..WWWWWWWWWDDW..",
]
PERSON = [
    ".....HHHHHH.....",
    "....HHHHHHHH....",
    "....HSSSSSSH....",
    "....SSESSESS....",
    "....SSSSSSSS....",
    ".....SSMMSS.....",
    "......SSSS......",
    "...GGGGGGGGGG...",
    "..GGGGGGGGGGGG..",
    "..SSGGGGGGGGSS..",
    "..SS.GGGGGG.SS..",
    ".....BBBBBB.....",
    ".....BB..BB.....",
    "....KKK..KKK....",
]
ADD_GIFT = [  # a green plus on the left of a gift
    ".........YY.....YY...",
    "..........YY...YY....",
    "...........YYYYY.....",
    "...PP....LLLLLYLLLLLL",
    "...PP....LLLLLYLLLLLL",
    ".PPPPPP...RRRRYRRRRR.",
    ".PPPPPP...RRRRYRRRRR.",
    "...PP.....RRRRYRRRRR.",
    "...PP.....RRRRYRRRRR.",
    "..........RRRRYRRRRR.",
    "..........DDDDYDDDDD.",
]
PIXEL_COLORS = {
    "R": "#c8102e",
    "C": "#7a3b2e",
    "W": "#b5652f",
    "Y": "#f5c542",
    "D": "#5a2414",
    "K": "#f5c542",
    "H": "#5b3a1e",
    "S": "#f1c27d",
    "E": "#1f2a24",
    "M": "#c8102e",
    "G": "#1f7a46",
    "B": "#2a3a6e",
    "L": "#a90c26",
    "P": "#22a052",
}


def pixel_icon(rows: list[str]) -> str:
    """Turn a pixel map into an SVG data URL for CSS."""
    w, h = len(rows[0]), len(rows)
    pixels = "".join(
        f'<rect x="{x}" y="{y}" width="1" height="1" fill="{PIXEL_COLORS[c]}"/>'
        for y, row in enumerate(rows)
        for x, c in enumerate(row)
        if c != "."
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges">{pixels}</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


SPRING = "cubic-bezier(.34, 1.56, .64, 1)"  # overshoots a little: the "bounce" back

_CSS = """
<style>
/* ---------- buttons: every Streamlit button and form button ---------- */
button[data-testid^="stBaseButton"] {
    border-radius: 999px !important;
    min-height: 2.75rem;
    padding: 0.55rem 1.4rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.2px;
    transition: transform 0.35s __SPRING__, box-shadow 0.25s ease, filter 0.2s ease !important;
    -webkit-tap-highlight-color: transparent;
}
button[data-testid^="stBaseButton-primary"] {
    border: none !important;
    color: #fff !important;
    background: linear-gradient(180deg, #e3324a 0%, #c8102e 55%, #a90c26 100%) !important;
    box-shadow: 0 6px 16px rgba(200, 16, 46, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.35);
}
button[data-testid^="stBaseButton-secondary"] {
    border: 1px solid rgba(31, 42, 36, 0.10) !important;
    color: #1f2a24 !important;
    background: linear-gradient(180deg, #ffffff 0%, #f3eee5 100%) !important;
    box-shadow: 0 4px 12px rgba(31, 42, 36, 0.10), inset 0 1px 0 #fff;
}
button[data-testid^="stBaseButton"]:hover {
    transform: translateY(-2px);
    filter: brightness(1.04);
}
button[data-testid^="stBaseButton-primary"]:hover {
    box-shadow: 0 10px 22px rgba(200, 16, 46, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.35);
}
button[data-testid^="stBaseButton"]:active {
    transform: scale(0.94);
    filter: brightness(0.96);
    transition-duration: 0.08s !important;  /* squeeze fast, spring back slowly */
}
button[data-testid^="stBaseButton"]:focus-visible {
    outline: 3px solid rgba(245, 197, 66, 0.9) !important;
    outline-offset: 2px;
}

/* ---------- tabs: an iOS segmented control ---------- */
[data-testid="stTabs"] [role="tablist"] {
    gap: 4px;
    padding: 4px;
    border: none !important;
    border-radius: 999px;
    background: #ece6da;
    box-shadow: inset 0 1px 3px rgba(31, 42, 36, 0.12);
    width: fit-content;
    margin: 0 auto 0.5rem;
}
[data-testid="stTabs"] [role="tablist"]::before,
[data-testid="stTabs"] [role="tablist"]::after { display: none !important; }
[data-testid="stTab"] {
    border: none !important;
    border-radius: 999px !important;
    padding: 0.45rem 1.3rem !important;
    margin: 0 !important;
    cursor: pointer;
    color: #5b6b60 !important;
    transition: transform 0.35s __SPRING__, background 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="stTab"]::before, [data-testid="stTab"]::after,
[data-testid="stTabs"] .react-aria-SelectionIndicator { display: none !important; }
[data-testid="stTab"] p { font-weight: 600; color: inherit !important; }
[data-testid="stTab"][aria-selected="true"] {
    background-color: #fff !important;
    color: #c8102e !important;
    box-shadow: 0 3px 10px rgba(31, 42, 36, 0.14);
}
[data-testid="stTab"]:hover:not([aria-selected="true"]) {
    background-color: rgba(255, 255, 255, 0.5) !important;
}
/* icons instead of words; the words stay in the page for screen readers and tests */
[data-testid="stTab"] {
    width: 68px;
    height: 44px;
    background-repeat: no-repeat !important;
    background-position: center !important;
    background-size: auto 26px !important;
    image-rendering: pixelated;
}
[data-testid="stTab"]:not([aria-selected="true"]) { filter: saturate(0.55) opacity(0.75); }
[data-testid="stTab"][data-key="0"] { background-image: url("__HOUSE__") !important; }
[data-testid="stTab"][data-key="1"] { background-image: url("__PERSON__") !important; }
[data-testid="stTab"][data-key="2"] {
    width: 78px;
    background-image: url("__ADD_GIFT__") !important;
}
[data-testid="stTab"] [data-testid="stMarkdownContainer"] {
    position: absolute !important;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0 0 0 0);
    white-space: nowrap;
}
[data-testid="stTab"]:active { transform: scale(0.93); transition-duration: 0.08s; }

/* ---------- expanders (People list): a press feel on the header too ---------- */
[data-testid="stExpander"] details { border-radius: 16px !important; }
[data-testid="stExpander"] summary { transition: transform 0.35s __SPRING__; }
[data-testid="stExpander"] summary:active { transform: scale(0.98); }

@media (prefers-reduced-motion: reduce) {
    button, summary { transition: none !important; }
}
</style>
""".replace("__SPRING__", SPRING)
_CSS = (
    _CSS.replace("__HOUSE__", pixel_icon(HOUSE))
    .replace("__PERSON__", pixel_icon(PERSON))
    .replace("__ADD_GIFT__", pixel_icon(ADD_GIFT))
)


def show_style() -> None:
    st.html(_CSS)
