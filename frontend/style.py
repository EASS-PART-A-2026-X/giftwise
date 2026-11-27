"""The app's look on top of Streamlit's theme: bubbly iPhone-style buttons and tabs.

Pure CSS, no data. Buttons are pills with a soft gradient and shadow; pressing one squeezes
it slightly and it springs back when released (like an iPhone app). Tabs look like an iOS
segmented control.
"""

import streamlit as st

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
    overflow: visible !important;  /* let the hover label show below the icons */
    position: relative;
    z-index: 50;  /* ...and above the tiles */
}
[data-testid^="stTabsScroll"] { display: none !important; }  /* three icons never need scrolling */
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
[data-testid="stTab"] { width: 64px; height: 44px; position: relative; }
[data-testid="stTab"]::before {
    display: block !important;
    font-size: 22px;
    line-height: 1;
    font-weight: 800;
    color: #1f9a4f;
    letter-spacing: 1px;
}
[data-testid="stTab"]:not([aria-selected="true"])::before { filter: saturate(0.6); opacity: 0.8; }
[data-testid="stTab"][data-key="0"]::before { content: "🏠"; }
[data-testid="stTab"][data-key="1"]::before { content: "🧑"; }
[data-testid="stTab"][data-key="2"] { width: 76px; }
[data-testid="stTab"][data-key="2"]::before { content: "+🎁"; }
[data-testid="stTab"] [data-testid="stMarkdownContainer"] {
    position: absolute !important;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0 0 0 0);
    white-space: nowrap;
}
/* the name, in a small dark bubble under the icon, on hover */
[data-testid="stTab"]::after {
    display: block !important;
    position: absolute;
    top: 52px;
    left: 50%;
    transform: translateX(-50%) translateY(-4px);
    padding: 5px 10px;
    border-radius: 8px;
    background: #1f2a24;
    color: #fff;
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.15s ease, transform 0.15s ease;
    z-index: 10;
}
[data-testid="stTab"][data-key="0"]::after { content: "Home"; }
[data-testid="stTab"][data-key="1"]::after { content: "People"; }
[data-testid="stTab"][data-key="2"]::after { content: "Add a person"; }
[data-testid="stTab"]:hover::after { opacity: 1; transform: translateX(-50%) translateY(0); }
[data-testid="stTab"]:active { transform: scale(0.93); transition-duration: 0.08s; }

/* ---------- expanders (People list): a press feel on the header too ---------- */
[data-testid="stExpander"] details { border-radius: 16px !important; }
[data-testid="stExpander"] summary { transition: transform 0.35s __SPRING__; }
[data-testid="stExpander"] summary:active { transform: scale(0.98); }

/* ---------- Home cards (cards.py) ---------- */
.gw-tiles { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.gw-tile {
    display: flex; align-items: center; gap: 12px;
    padding: 14px; border-radius: 18px;
    box-shadow: 0 6px 18px rgba(31, 42, 36, 0.08), inset 0 1px 0 #fff;
}
.gw-t1 { background: linear-gradient(135deg, #ffffff, #fde6ea); }
.gw-t2 { background: linear-gradient(135deg, #ffffff, #fdf1d2); }
.gw-t3 { background: linear-gradient(135deg, #ffffff, #dff2e6); }
.gw-ico {
    width: 46px; height: 46px; flex: none; border-radius: 14px; background: #fff;
    display: flex; align-items: center; justify-content: center; font-size: 25px;
    box-shadow: 0 3px 8px rgba(31, 42, 36, 0.10);
}
.gw-n { font: 700 32px/1 Georgia, serif; color: #1f2a24; }
.gw-l { margin-top: 4px; font-size: 13px; color: #5b6b60; white-space: nowrap; }

.gw-hero {
    position: relative; overflow: hidden; margin-top: 4px;
    padding: 20px 26px; border-radius: 20px; color: #fff8e7;
    background:
        radial-gradient(circle at 13% 22%, rgba(255, 216, 74, .55) 0 1.5px, transparent 2.5px)
            0 0 / 170px 110px,
        radial-gradient(circle at 61% 71%, rgba(255, 255, 255, .45) 0 1px, transparent 2px)
            0 0 / 130px 90px,
        radial-gradient(circle at 37% 48%, rgba(255, 216, 74, .4) 0 1px, transparent 2px)
            0 0 / 97px 73px,
        linear-gradient(120deg, #9e0c24 0%, #c8102e 45%, #1f5f3a 100%);
    box-shadow: 0 12px 28px rgba(158, 12, 36, 0.35);
}
.gw-flake { position: absolute; color: #fff; opacity: .22; pointer-events: none; }
.gw-hero-top {
    position: relative; display: flex; justify-content: space-between; align-items: center;
}
.gw-k { font-size: 12px; letter-spacing: 2px; opacity: .85; }
.gw-name { font: 700 32px/1.2 Georgia, serif; }
.gw-sub { opacity: .92; }
.gw-right { text-align: right; }
.gw-count {
    font: 700 42px/1.1 Georgia, serif; color: #f5c542;
    text-shadow: 0 2px 10px rgba(0, 0, 0, .25);
}
.gw-hero-ideas {
    position: relative; margin-top: 14px; padding-top: 12px;
    border-top: 1px solid rgba(255, 255, 255, .25);
}
.gw-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 4px; }
.gw-chip {
    border-radius: 999px; padding: 4px 12px; font-size: 14px;
    background: rgba(255, 255, 255, .16); color: inherit;
}
.gw-row .gw-chip { background: #f3efe6; color: #3d4a42; font-size: 13px; padding: 2px 10px; }
.gw-row .gw-planned { background: #fdecd6; }
.gw-row .gw-purchased { background: #dff2e6; }
.gw-row .gw-given { background: #ece3f6; }

.gw-row {
    display: flex; align-items: center; gap: 14px; margin-bottom: 10px;
    padding: 12px 16px; border-radius: 16px; background: #fff;
    box-shadow: 0 4px 14px rgba(31, 42, 36, 0.08);
}
.gw-av {
    width: 42px; height: 42px; flex: none; border-radius: 50%; color: #fff;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 18px;
    box-shadow: inset 0 -3px 0 rgba(0, 0, 0, .15), 0 3px 8px rgba(31, 42, 36, .2);
}
.gw-row-main { flex: 1; }
.gw-muted { font-size: 13px; color: #8a958e; margin-top: 2px; }
.gw-when {
    flex: none; padding: 5px 14px; border-radius: 999px; font-weight: 700; font-size: 14px;
    color: #6b4a00; background: linear-gradient(180deg, #fbe39a, #f2c94c);
    box-shadow: 0 3px 8px rgba(242, 201, 76, .45), inset 0 1px 0 rgba(255, 255, 255, .6);
}

@media (prefers-reduced-motion: reduce) {
    button, summary { transition: none !important; }
}
</style>
""".replace("__SPRING__", SPRING)


def show_style() -> None:
    st.html(_CSS)
