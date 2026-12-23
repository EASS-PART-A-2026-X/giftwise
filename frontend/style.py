"""The app's look on top of Streamlit's theme: rustic Christmas, like the landing page.

Pure CSS, no data. Warm cream paper, a plaid ribbon, string lights, barn-red buttons that press
down like real ones, and a wooden board for the next birthday. Buttons spring back when
released (like an iPhone app); the navigation is a segmented control of icons.
"""

import streamlit as st

SPRING = "cubic-bezier(.34, 1.56, .64, 1)"  # overshoots a little: the "bounce" back

FONTS = (
    "https://fonts.googleapis.com/css2?family=Archivo+Black"
    "&family=Barlow+Condensed:wght@600;700;800"
    "&family=DM+Mono:wght@500&family=Instrument+Serif:ital@1&display=swap"
)


def _svg_img(svg: str, cls: str, width: int, height: int) -> str:
    """An inline SVG as an <img>: st.html drops <svg> tags but keeps images."""
    # Encode by hand (style.py imports only streamlit, see tests/test_boundary.py).
    for char, code in [("%", "%25"), ("#", "%23"), ("<", "%3C"), (">", "%3E"), ('"', "'")]:
        svg = svg.replace(char, code)
    return (
        f'<img class="{cls}" src="data:image/svg+xml,{svg}" width="{width}" '
        f'height="{height}" alt="">'
    )


SPRIG = _svg_img(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">'
    '<path d="M10 70 C 40 50, 70 40, 112 12" fill="none" stroke="#5B3B24" stroke-width="3" '
    'stroke-linecap="round"/><g stroke="#3E6B47" stroke-width="3" stroke-linecap="round">'
    '<path d="M30 58l-8-14M30 58l14-6M48 47l-6-15M48 47l15-4M66 37l-4-15M66 37l15-2'
    'M84 27l-2-14M84 27l14 0M100 18l0-12M100 18l12 3"/></g>'
    '<circle cx="56" cy="50" r="5" fill="#C8372D"/><circle cx="64" cy="54" r="5" fill="#C8372D"/>'
    '<circle cx="60" cy="44" r="4" fill="#A82A22"/></svg>',
    "gw-sprig",
    54,
    36,
)

# The title, with a pine sprig and holly berries (the landing page's logo).
TITLE = f'<div class="gw-title">{SPRIG}<b>GIFT<span>WISE</span></b></div>'


def _lights() -> str:
    """A string of twinkling lights across the top of the card (decoration only)."""
    colors = ["#C8372D", "#D9A441", "#4E8B57", "#E9E2CF"]
    bulbs = "".join(
        f'<circle class="b" cx="{20 + k * 60}" cy="{28 if k % 2 else 21}" r="6" '
        f'fill="{colors[k % 4]}" style="animation-delay:{k % 5 * 0.35}s"/>'
        for k in range(13)
    )
    return _svg_img(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 40">'
        "<style>.b{animation:g 1.8s ease-in-out infinite}@keyframes g{50%{opacity:.4}}"
        "@media (prefers-reduced-motion:reduce){.b{animation:none}}</style>"
        '<path d="M0 8 Q 40 28 80 14 T 160 14 T 240 14 T 320 14 T 400 14 T 480 14 T 560 14 '
        'T 640 14 T 720 14 T 760 8" fill="none" stroke="#2A1D14" stroke-width="1.5"/>'
        f"{bulbs}</svg>",
        "gw-lights",
        760,
        40,
    )


LIGHTS = _lights()

# ---------- the sign-in screen: a form on the left, a picture on the right ----------

WIDE_PAGE = (  # only on the sign-in screen: room for the two halves
    '<style>[data-testid="stMain"] [data-testid="stMainBlockContainer"]'
    "{max-width:1180px!important}</style>"
)


def sign_in_html(slogan: str) -> str:
    return (
        '<div class="gw-signin">'
        f'<div class="gw-si-brand">{SPRIG}<b>GIFT<span>WISE</span></b></div>'
        '<p class="gw-si-k">Your gift list is waiting</p>'
        '<h1 class="gw-si-h">Welcome back to the people who matter.</h1>'
        f'<p class="gw-si-sub">{slogan}</p></div>'
    )


def sign_in_notes_html(landing_url: str) -> str:
    return (
        '<div class="gw-si-notes">'
        f'<p>New here? <a href="{landing_url}">See what GiftWise does</a></p>'
        "<p>Only you can see your list. You stay signed in with a secure cookie until you "
        "sign out.</p></div>"
    )


SIGN_IN_PICTURE = (
    '<div class="gw-si-pic" aria-hidden="true">'
    '<p class="gw-si-pk"><i></i>A little helper. Always on time.</p>'
    '<div class="gw-si-rings"><i></i><i></i><i></i></div>'
    '<div class="gw-si-gift"><div class="gw-si-bow"><i></i><i></i></div>'
    '<div class="gw-si-box"></div></div>'
    '<div class="gw-si-card gw-si-c1"><b>A hint, kept.</b>'
    "<span>\u201cI keep meaning to try pottery.\u201d</span></div>"
    '<div class="gw-si-card gw-si-c2"><b>\u2713 Right on time.</b>'
    "<span>A reminder a week before.</span></div>"
    '<div class="gw-si-text"><h2>Big days.<br><em>Thoughtful gifts.</em></h2>'
    "<p>Every birthday and every hint, in one place.</p>"
    '<div class="gw-si-dots"><i></i><i class="on"></i><i></i></div></div></div>'
)

_CSS = """
<style>
@import url("__FONTS__");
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

a[data-testid^="stBaseLinkButton"] {
    border-radius: 999px !important; min-height: 2.75rem; font-weight: 600 !important;
    border: 1px solid rgba(31, 42, 36, 0.10) !important; color: #1f2a24 !important;
    background: linear-gradient(180deg, #ffffff 0%, #f3eee5 100%) !important;
    box-shadow: 0 4px 12px rgba(31, 42, 36, 0.10), inset 0 1px 0 #fff;
    transition: transform 0.35s __SPRING__ !important;
}
a[data-testid^="stBaseLinkButton"]:hover { transform: translateY(-2px); }
a[data-testid^="stBaseLinkButton"]:active { transform: scale(0.94); }

/* a person row: the card and its "Open" button stay side by side, also on phones */
[class*="st-key-pcard-"] [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 10px;
}
[class*="st-key-pcard-"] [data-testid="stColumn"]:first-child {
    flex: 1 1 auto !important;
    min-width: 0 !important;
}
[class*="st-key-pcard-"] [data-testid="stColumn"]:last-child {
    flex: 0 0 auto !important;
    width: auto !important;
    min-width: 0 !important;
}

/* ---------- navigation: an iOS segmented control of icons (st.segmented_control) ---------- */
.st-key-page [role="radiogroup"],
.st-key-page [data-testid="stButtonGroup"] { overflow: visible !important; }
.st-key-page [role="radiogroup"] {
    gap: 4px;
    padding: 4px;
    border-radius: 999px;
    background: #ece6da;
    box-shadow: inset 0 1px 3px rgba(31, 42, 36, 0.12);
    width: fit-content;
    margin: 0 auto 0.5rem;
    flex-wrap: nowrap;
}
.st-key-page { position: relative; z-index: 50; }
.st-key-page [data-testid="stButtonGroup"] { width: 100%; display: flex; justify-content: center; }
.st-key-page button {
    position: relative;
    overflow: visible !important;
    width: 60px;
    height: 44px;
    border: none !important;
    border-radius: 999px !important;
    background: transparent !important;
    box-shadow: none !important;
    color: #5b6b60 !important;
    transition: transform 0.35s __SPRING__, background 0.2s ease, box-shadow 0.2s ease;
}
.st-key-page button[aria-checked="true"] {
    background: #fff !important;
    box-shadow: 0 3px 10px rgba(31, 42, 36, 0.14) !important;
    color: #c8102e !important;
}
.st-key-page button:hover:not([aria-checked="true"]) {
    background: rgba(255, 255, 255, 0.5) !important;
}
.st-key-page button:active { transform: scale(0.93); transition-duration: 0.08s; }
/* icons instead of words; the words stay for screen readers, tests, and phone labels */
.st-key-page button [data-testid="stMarkdownContainer"] {
    position: absolute !important; width: 1px; height: 1px; overflow: hidden;
    clip: rect(0 0 0 0); white-space: nowrap;
}
.st-key-page button::before { font-size: 22px; line-height: 1; }
.st-key-page button:not([aria-checked="true"])::before { filter: saturate(0.6); opacity: 0.8; }
.st-key-page button:nth-child(1)::before { content: "🏠" / ""; }
.st-key-page button:nth-child(2)::before { content: "🧑" / ""; }
.st-key-page button:nth-child(3)::before { content: "📅" / ""; }
.st-key-page button:nth-child(4)::before { content: "✨" / ""; }
.st-key-page button:nth-child(5) { width: 72px; }
.st-key-page button:nth-child(5)::before {
    content: "+🎁" / ""; font-weight: 800; color: #1f9a4f; letter-spacing: 1px;
}
/* the name, in a small dark bubble under the icon, on hover */
.st-key-page button::after {
    position: absolute; top: 52px; left: 50%;
    transform: translateX(-50%) translateY(-4px);
    padding: 5px 10px; border-radius: 8px; background: #1f2a24; color: #fff;
    font-size: 13px; font-weight: 600; white-space: nowrap;
    opacity: 0; pointer-events: none; transition: opacity 0.15s ease, transform 0.15s ease;
    z-index: 10;
}
.st-key-page button:nth-child(1)::after { content: "Home" / ""; }
.st-key-page button:nth-child(2)::after { content: "People" / ""; }
.st-key-page button:nth-child(3)::after { content: "Calendar" / ""; }
.st-key-page button:nth-child(4)::after { content: "Ideas" / ""; }
.st-key-page button:nth-child(5)::after { content: "Add a person" / ""; }
.st-key-page button:hover::after { opacity: 1; transform: translateX(-50%) translateY(0); }


/* ---------- the phone layout, on every screen: a bottom tab bar with a round + ---------- */
@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] {
        margin: 0.8rem 0.6rem 6.5rem !important;
        padding: 1.2rem 1rem 1.6rem !important;
    }
}
[data-testid="stMain"] [data-testid="stMainBlockContainer"] { margin-bottom: 6.5rem !important; }
@media all {
    .st-key-page {
        position: fixed !important; left: 50%; transform: translateX(-50%); bottom: 0;
        z-index: 999990; width: min(100vw, 736px) !important; max-width: 100vw !important;
        margin: 0 !important;
        background: #fffdf8; border-radius: 20px 20px 0 0;
        box-shadow: 0 -6px 20px rgba(0, 0, 0, 0.25);
        padding: 6px 4px calc(8px + env(safe-area-inset-bottom));
    }
    .st-key-page [role="radiogroup"] {
        width: 100%; justify-content: space-around; background: transparent;
        box-shadow: none; margin: 0; padding: 0;
    }
    .st-key-page button, .st-key-page button:nth-child(5) {
        width: 64px; height: 54px; flex-direction: column; background: transparent !important;
        box-shadow: none !important;
    }
    .st-key-page [role="radiogroup"] button[aria-checked="true"] {
        background: transparent !important; box-shadow: none !important;
    }
    .st-key-page button::after {  /* the label sits under the icon instead of on hover */
        position: static; transform: none; opacity: 1; background: none; color: inherit;
        padding: 2px 0 0; font-size: 11px; font-weight: 600;
    }
    .st-key-page button:nth-child(4)::after { content: "Ideas" / ""; }
    button[data-testid^="stBaseButton"], input, textarea, [data-baseweb="select"] > div {
        min-height: 44px;  /* Apple's minimum touch target */
    }
    .gw-tiles { grid-template-columns: repeat(3, 1fr) !important; gap: 8px; }
    .gw-tile { flex-direction: column; text-align: center; gap: 6px; padding: 10px 6px; }
    .gw-ico { width: 36px; height: 36px; font-size: 20px; border-radius: 11px; }
    .gw-n { font-size: 22px; }
    .gw-l { font-size: 11px; white-space: normal; }
    .gw-title { font-size: 38px !important; }
    .gw-title img { width: 42px; height: 28px; }
}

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

/* ---------- new cards: checklist, empty state, budget, people, calendar ---------- */
.gw-header { text-align: center; margin: 0 0 4px; }
.gw-slogan { color: #5b6b60; margin-top: 4px; }
.gw-check {
    border-radius: 18px; background: #fff; padding: 16px 20px; margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(31, 42, 36, 0.08);
}
.gw-pbar {
    height: 8px;
    border-radius: 9px;
    background: #ece6da;
    margin: 10px 0 10px;
    overflow: hidden;
}
.gw-pbar i { display: block; height: 100%; background: linear-gradient(90deg, #1f7a46, #3aa86b); }
.gw-step { display: flex; gap: 12px; align-items: center; padding: 5px 0; }
.gw-dot {
    width: 22px; height: 22px; flex: none; border-radius: 50%; border: 2px solid #d6cfc2;
    display: flex; align-items: center; justify-content: center; font-size: 12px; color: #fff;
}
.gw-done .gw-dot { background: #1f7a46; border-color: #1f7a46; }
.gw-done span:last-child { color: #8a958e; text-decoration: line-through; }
.gw-empty, .gw-soon-card { text-align: center; padding: 14px 10px 4px; }
.gw-empty-icon { font-size: 56px; line-height: 1.1; }
.gw-empty h3, .gw-soon-card h3 { margin: 8px 0 4px; font-size: 21px; }
.gw-empty p, .gw-soon-card p { color: #5b6b60; margin: 0 auto 12px; max-width: 460px; }
.gw-soon-card {
    background: linear-gradient(135deg, #fff, #f6efff); border-radius: 20px; padding: 26px 22px;
    box-shadow: 0 6px 18px rgba(31, 42, 36, 0.08);
}
.gw-badge-soon {
    display: inline-block; padding: 5px 14px; border-radius: 999px; font-weight: 700;
    font-size: 13px; color: #5b2a86; background: #ece0fb;
}
.gw-budget { position: relative; margin-top: 10px; font-size: 13px; opacity: .95; }
.gw-bbar {
    height: 6px;
    border-radius: 9px;
    background: rgba(255, 255, 255, .25);
    margin-top: 5px;
    overflow: hidden;
}
.gw-bbar i { display: block; height: 100%; background: #f5c542; }
.gw-budget-light { color: #3d4a42; }
.gw-budget-light .gw-bbar { background: #ece6da; }
.gw-budget-light .gw-bbar i { background: linear-gradient(90deg, #d4a017, #f2c94c); }
.gw-over .gw-bbar i { background: #e3324a !important; }
.gw-last { margin-top: 8px; font-size: 13px; opacity: .9; }
.gw-person { margin-bottom: 0; }
.gw-when-later {
    background: #ece6da !important;
    color: #5b6b60 !important;
    box-shadow: none !important;
}
.gw-facts {
    display: grid; gap: 8px; padding: 14px 16px; border-radius: 16px; background: #fff;
    box-shadow: 0 4px 14px rgba(31, 42, 36, 0.08); margin-bottom: 6px; font-size: 14px;
}
.gw-tag {
    display: inline-block;
    border-radius: 999px;
    padding: 2px 10px;
    margin: 2px 3px;
    font-size: 13px;
}
.gw-like { background: #dff2e6; color: #1f5f3a; }
.gw-avoid { background: #fde6ea; color: #9e0c24; }
.gw-cal { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 10px; }
@media (max-width: 640px) { .gw-cal { grid-template-columns: repeat(2, 1fr); } }
.gw-cal-month {
    background: #fff; border-radius: 14px; padding: 10px 12px; min-height: 84px;
    box-shadow: 0 3px 10px rgba(31, 42, 36, 0.07); font-size: 14px;
}
.gw-cal-name { font-weight: 700; margin-bottom: 4px; }
.gw-cal-row { padding: 2px 0; }
.gw-cal-day {
    display: inline-block;
    width: 26px;
    color: #8a958e;
    font-variant-numeric: tabular-nums;
}
.gw-soon { color: #c8102e; font-weight: 700; }
.gw-wrapped {
    margin-top: 16px; border-radius: 20px; padding: 18px 22px; color: #fff8e7;
    background: linear-gradient(120deg, #1f5f3a, #2a7a52 50%, #d4a017);
    box-shadow: 0 10px 24px rgba(31, 95, 58, 0.3);
}
.gw-wrapped-big { font: 700 26px/1.25 Georgia, serif; margin: 4px 0; }
.st-key-undo-bar {
    background: #1f2a24; color: #fff; border-radius: 14px; padding: 6px 10px 6px 16px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, .25); margin-bottom: 10px;
}
.st-key-undo-bar [data-testid="stMarkdownContainer"] p { color: #fff; margin: 0; }
.st-key-undo-bar button [data-testid="stMarkdownContainer"] p { color: #1f2a24; }

/* footer: privacy link and "Delete my data", quiet and small */
.gw-footer-line { border-top: 1px solid #e8e1d4; margin-top: 28px; }
.st-key-delete-my-data,
.st-key-delete-my-data > div { display: flex; justify-content: flex-end; width: 100%; }
.st-key-delete-my-data button p { color: #8a958e !important; font-size: 13px; }
.st-key-delete-my-data button:hover p { color: #c8102e !important; }
.st-key-undo-bar button { min-height: 2.2rem !important; }

@media (prefers-reduced-motion: reduce) {
    button, summary { transition: none !important; }
}

/* ================= rustic Christmas: the landing page's look (overrides above) ========== */
[data-testid="stMain"] [data-testid="stMainBlockContainer"] {
    background: #F7F1E3 !important;
    position: relative;
    padding-top: 2rem !important;
}
[data-testid="stMain"] [data-testid="stMainBlockContainer"]::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 14px;
    border-radius: inherit; border-bottom-left-radius: 0; border-bottom-right-radius: 0;
    background:
        linear-gradient(90deg, rgba(42, 29, 20, .55) 50%, transparent 50%) 0 0 / 28px 28px,
        linear-gradient(rgba(42, 29, 20, .55) 50%, transparent 50%) 0 0 / 28px 28px,
        #8E2B22;
}
.gw-header { position: relative; }
.gw-lights { display: block; width: 100%; height: auto; margin: -4px 0 8px; }
.gw-sprig { flex: none; }
.gw-title {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    font: 400 54px/1 "Archivo Black", "Arial Black", sans-serif; letter-spacing: -1px;
    color: #2A1D14;
}
.gw-title b { font-weight: inherit; }
.gw-title span { color: #8E2B22; }
.gw-slogan {
    font: italic 21px/1.3 "Instrument Serif", Georgia, serif; color: #6B5A45 !important;
}
[data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {
    font-family: "Archivo Black", "Arial Black", sans-serif !important;
    font-weight: 400 !important; text-transform: uppercase; letter-spacing: 0;
    color: #2A1D14;
}

/* buttons: barn red that presses down, and paper with an ink edge */
button[data-testid^="stBaseButton-primary"] {
    background: #8E2B22 !important; border-radius: 10px !important;
    box-shadow: 0 5px 0 #5B1B15 !important;
}
button[data-testid^="stBaseButton-primary"]:hover { background: #A33328 !important; }
button[data-testid^="stBaseButton-primary"]:active { transform: translateY(4px) scale(.98); }
button[data-testid^="stBaseButton-primary"]:active { box-shadow: 0 1px 0 #5B1B15 !important; }
button[data-testid^="stBaseButton-secondary"], a[data-testid^="stBaseLinkButton"] {
    background: #FBF6EA !important; color: #2A1D14 !important; border-radius: 10px !important;
    border: 1.5px solid rgba(42, 29, 20, .35) !important;
    box-shadow: 0 3px 0 rgba(42, 29, 20, .18) !important;
}
button[data-testid^="stBaseButton"]:focus-visible { outline-color: #D9A441 !important; }

/* navigation */
.st-key-page [role="radiogroup"] { background: #E6D9BF; }
.st-key-page button[aria-checked="true"] {
    background: #FBF6EA !important; color: #8E2B22 !important;
}
.st-key-page button:nth-child(5)::before { color: #3E6B47; }
@media all {
    .st-key-page { background: #FBF6EA; border-top: 3px solid #8E2B22; }
    .gw-tiles { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
    .gw-l { font-size: 9.5px; letter-spacing: .3px; white-space: normal; }
    .gw-n { font-size: 24px; }
    .gw-name { font-size: 30px; }
    .gw-count { font-size: 30px; white-space: nowrap; }
    .gw-sub { font-size: 12px; }
}

/* the three numbers */
.gw-tile { border-radius: 12px; border: 1px solid rgba(42, 29, 20, .1); box-shadow: none; }
.gw-t1 { background: #F3DED6; }
.gw-t2 { background: #F2E3BF; }
.gw-t3 { background: #DDE6D3; }
.gw-ico { border-radius: 10px; background: #FBF6EA; box-shadow: none; }
.gw-n { font: 400 36px/1 "Archivo Black", "Arial Black", sans-serif; color: #2A1D14; }
.gw-l {
    font: 500 11px/1.3 "DM Mono", monospace; letter-spacing: 1px; text-transform: uppercase;
    color: #6B5A45;
}

/* the next birthday: a wooden departures board */
.gw-hero {
    border-radius: 14px; border: 8px solid #5B3B24; color: #F5ECDA;
    background: repeating-linear-gradient(180deg, #3B2A1E 0 7px, #35251A 7px 10px,
        #402E21 10px 16px, #3A291D 16px 19px);
    box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .6);
}
.gw-flake { opacity: .12; }
.gw-k { font: 500 12px/1.4 "DM Mono", monospace; letter-spacing: 2px; color: #C9B79A; opacity: 1; }
.gw-name {
    font: 400 40px/1 "Archivo Black", "Arial Black", sans-serif; text-transform: uppercase;
    letter-spacing: 0; margin-top: 4px;
}
.gw-sub { font-family: "DM Mono", monospace; font-size: 14px; color: #E3D6BE; }
.gw-count {
    font: 400 50px/1 "Archivo Black", "Arial Black", sans-serif; color: #D9A441;
    text-shadow: none;
}
.gw-hero-ideas { border-top-color: rgba(201, 183, 154, .3); }
/* several birthdays on the same nearest day: one board, a row each */
.gw-shared .gw-name { font-size: 26px; white-space: nowrap; }
.gw-shared .gw-hero-top { gap: 12px; }
.gw-shared .gw-count { font-size: 38px; white-space: nowrap; }
@media (max-width: 640px) {
    .gw-shared .gw-name { font-size: 20px; }
    .gw-shared .gw-count { font-size: 26px; }
}
.gw-shared-row { padding: 8px 0; border-bottom: 1px dashed rgba(201, 183, 154, .25); }
.gw-shared-row:last-child { border-bottom: 0; }
.gw-shared-row b { font: 400 20px/1.3 "Archivo Black", "Arial Black", sans-serif; color: #F7F1E3; }
.gw-shared-names { display: flex; flex-wrap: wrap; gap: 6px 18px; }
.gw-shared-names .gw-shared-row { border: 0; padding: 2px 0; }
.gw-shared-names .gw-shared-row b { font-size: 16px; }
.gw-chip { border-radius: 6px; background: rgba(255, 255, 255, .1); }
.gw-bbar i { background: #D9A441; }

/* rows, people, calendar */
.gw-row, .gw-check, .gw-facts, .gw-cal-month {
    background: #FBF6EA; border: 1px solid rgba(42, 29, 20, .1); box-shadow: none;
    border-radius: 12px;
}
.gw-row .gw-chip { border-radius: 6px; background: #EDE3CF; color: #4A3B2C; }
.gw-row .gw-planned { background: #F2E3BF; }
.gw-row .gw-purchased { background: #DDE6D3; }
.gw-row .gw-given { background: #EBD9D2; }
.gw-when {
    border-radius: 6px; font: 500 13px/1.4 "DM Mono", monospace; letter-spacing: .5px;
    color: #2A1D14; background: #D9A441; box-shadow: none;
}
.gw-when-later { background: #E6D9BF !important; color: #6B5A45 !important; }
.gw-muted, .gw-cal-day { color: #6B5A45; }
.gw-pbar { background: #E6D9BF; }
.gw-pbar i { background: #3E6B47; }
.gw-done .gw-dot { background: #3E6B47; border-color: #3E6B47; }
.gw-done span:last-child { color: #6B5A45; }
.gw-like { background: #DDE6D3; color: #1F3A2B; }
.gw-avoid { background: #F1D9CF; color: #8E2B22; }
.gw-soon { color: #8E2B22; }
.gw-cal-name {
    font: 400 20px/1.2 "Archivo Black", "Arial Black", sans-serif; text-transform: uppercase;
}
.gw-soon-card {
    background: #FBF6EA; border: 2px dashed rgba(42, 29, 20, .35); box-shadow: none;
    border-radius: 14px;
}
.gw-badge-soon { border-radius: 6px; color: #2A1D14; background: #D9A441; }
.gw-ai-idea {
    background: #FBF6EA; border: 1.5px solid #D3C3A5; border-left: 6px solid #8E2B22;
    border-radius: 14px; padding: 14px 16px 6px;
}
.gw-ai-idea-top { display: flex; justify-content: space-between; gap: 10px; align-items: baseline; }
.gw-ai-idea-top b { font-size: 18px; color: #2A1D14; unicode-bidi: plaintext; }
.gw-ai-idea-price {
    flex: none; font: 500 13px "DM Mono", ui-monospace, monospace; color: #1F3A2B;
    background: #DDE6D3; border-radius: 999px; padding: 3px 10px;
}
.gw-ai-idea p { color: #5b4a36; margin: 6px 0 8px; line-height: 1.45; }
/* the two buttons under an idea stay side by side, also on a phone */
[class*="st-key-idea-"] [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important; gap: 8px;
}
[class*="st-key-idea-"] [data-testid="stColumn"] {
    min-width: 0 !important; width: auto !important; flex: 1 1 0 !important;
}
[class*="st-key-idea-"] { gap: 8px !important; margin-bottom: 10px; }
.gw-wrapped { border-radius: 14px; background: #1F3A2B; box-shadow: none; }
.gw-wrapped-big { font: 400 30px/1.15 "Archivo Black", "Arial Black", sans-serif; color: #D9A441; }
.st-key-undo-bar { background: #1F3A2B; border-radius: 12px; }
.gw-footer-line { border-top-color: #D3C3A5; }

/* "← GiftWise home": a small quiet button at the top left, back to the landing page */
.st-key-home-link { margin-bottom: -0.4rem; }
.st-key-home-link a[data-testid^="stBaseLinkButton"] {
    min-height: 2.1rem !important; padding: 0.2rem 0.9rem !important;
    border-radius: 999px !important;
    box-shadow: none !important; background: transparent !important;
    border: 1px solid rgba(42, 29, 20, .25) !important;
}
.st-key-home-link a[data-testid^="stBaseLinkButton"] p { font-size: 13px; color: #6B5A45; }
.st-key-home-link a[data-testid^="stBaseLinkButton"]:hover p { color: #8E2B22; }


/* ---------- phones: one steady, full-screen page, like a native app ---------- */
html, body { overflow-x: hidden; overscroll-behavior: none; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    overflow-x: clip !important; max-width: 100vw; overscroll-behavior: none;
}
@media (max-width: 640px) {
    /* the card fills the screen edge to edge: nothing to drag sideways, no blue at the sides */
    [data-testid="stMain"] { background: #F7F1E3 !important; }
    [data-testid="stMain"] [data-testid="stMainBlockContainer"] {
        margin: 0 !important; width: 100% !important; max-width: 100vw !important;
        min-height: 100vh; border-radius: 0 !important; box-shadow: none !important;
        padding: 1.4rem 1rem 7rem !important;
    }
    [data-testid="stMain"] [data-testid="stMainBlockContainer"]::before { border-radius: 0; }
    img, video, iframe { max-width: 100%; }
}

/* ---------- footer: a small "gift tag" with the links, clear of the tab bar ---------- */
.st-key-footer {
    margin-top: 32px; padding: 22px 14px 8px; gap: 4px !important; position: relative;
    background: #FBF6EA; border: 1.5px dashed #D3C3A5; border-radius: 18px; text-align: center;
}
.st-key-footer::before {  /* a little sprig on the tag's edge */
    content: "✦ GIFTWISE ✦"; position: absolute; top: -10px; left: 50%;
    transform: translateX(-50%); padding: 0 10px; background: #F7F1E3;
    font: 500 11px "DM Mono", ui-monospace, monospace; letter-spacing: 3px; color: #8E2B22;
}
.st-key-footer [data-testid="stMarkdownContainer"] p {
    display: flex; flex-wrap: wrap; justify-content: center; gap: 8px;
    font-size: 0 !important; margin: 0;  /* hides the " · " between the links */
}
.st-key-footer [data-testid="stMarkdownContainer"] a {
    font: 500 12px "DM Mono", ui-monospace, monospace; letter-spacing: 1px;
    text-transform: uppercase; text-decoration: none; color: #2A1D14 !important;
    padding: 8px 14px; border-radius: 999px; background: #fff;
    border: 1px solid #D3C3A5; box-shadow: 0 2px 0 #D3C3A5;
    transition: transform .15s, color .15s, border-color .15s;
}
.st-key-footer [data-testid="stMarkdownContainer"] a:hover {
    color: #8E2B22 !important; border-color: #8E2B22; transform: translateY(-1px);
}
.st-key-footer .st-key-delete-my-data,
.st-key-footer .st-key-delete-my-data > div { justify-content: center !important; }
.st-key-footer .st-key-delete-my-data { margin-top: 26px; }  /* well away from the links */
.st-key-footer .st-key-delete-my-data button p {
    font-size: 12px !important; color: #9a8a74 !important; text-decoration: underline;
}
.gw-footer-line { display: none; }
@media (max-width: 640px) {
    /* room under the last thing on the page for the tab bar, the + button and the iPhone's bar */
    [data-testid="stMain"] [data-testid="stMainBlockContainer"] {
        padding-bottom: calc(9.5rem + env(safe-area-inset-bottom)) !important;
        height: auto !important; flex: 0 0 auto !important;  /* grow with the page, padding too */
    }
    .st-key-footer [data-testid="stMarkdownContainer"] a { padding: 9px 12px; font-size: 11px; }
}

/* ---------- "+ Add a person": a round red button inside the tab bar, left of Home ---------- */
@media all {
    .st-key-page [role="radiogroup"] { align-items: center; }
    .st-key-page button:nth-child(5) {
        display: flex !important; order: -1; flex: none;
        width: 46px !important; height: 46px !important; min-height: 46px !important;
        margin-right: 14px; border-radius: 50% !important;
        background: #8E2B22 !important; box-shadow: 0 3px 0 #5B1B15 !important;
    }
    .st-key-page button:nth-child(5)[aria-checked="true"] { background: #A33328 !important; }
    .st-key-page button:nth-child(5)::before {
        content: "+" / ""; color: #fff !important; font: 400 30px/1 "Archivo Black", sans-serif;
        filter: none !important; opacity: 1 !important; letter-spacing: 0;
    }
    .st-key-page button:nth-child(5)::after { content: none; }
}
@media (max-width: 640px) {  /* a little smaller on a phone, so it sits inside the bar */
    .st-key-page button:nth-child(5) {
        width: 42px !important; height: 42px !important; min-height: 42px !important;
        margin: 0 6px 0 4px;
    }
    .st-key-page button:nth-child(5)::before { font-size: 26px; }
}

/* ---------- the sign-in screen ---------- */
.gw-signin { padding: 8px 0 18px; }
.gw-si-brand {
    display: flex; align-items: center; gap: 8px; margin-bottom: 44px;
    font: 400 26px/1 "Archivo Black", "Arial Black", sans-serif; color: #2A1D14;
}
.gw-si-brand b { font-weight: inherit; }
.gw-si-brand span { color: #8E2B22; }
.gw-si-k {
    margin: 0; font: 500 11px/1.4 "DM Mono", monospace; letter-spacing: 2px;
    text-transform: uppercase; color: #6B5A45;
}
.gw-si-h {
    margin: 12px 0 0 !important; padding: 0 !important;
    font: 400 46px/1.02 "Archivo Black", "Arial Black", sans-serif !important;
    letter-spacing: -1px; color: #2A1D14 !important;
}
.gw-si-sub {
    margin: 14px 0 0; font: italic 20px/1.3 "Instrument Serif", Georgia, serif; color: #6B5A45;
}
.gw-si-notes { margin-top: 18px; text-align: center; font-size: 14px; color: #6B5A45; }
.gw-si-notes p { margin: 0 0 10px; }
.gw-si-notes p:last-child { font-size: 12px; }
.gw-si-notes a { color: #8E2B22; font-weight: 600; text-decoration: none; }
.gw-si-pic {
    position: relative; height: 620px; border-radius: 22px; overflow: hidden;
    background: #1F3A2B; color: #FBF6EA;
}
.gw-si-pk {
    position: absolute; left: 30px; top: 26px; margin: 0; display: flex; gap: 8px;
    align-items: center; font: 500 11px/1 "DM Mono", monospace; letter-spacing: 2px;
    text-transform: uppercase; color: #C9B79A;
}
.gw-si-pk i { width: 8px; height: 8px; border-radius: 50%; background: #D9A441; }
.gw-si-rings i {
    position: absolute; left: 50%; top: 42%; border-radius: 50%;
    border: 1px solid rgba(251, 246, 234, .14); transform: translate(-50%, -50%);
}
.gw-si-rings i:nth-child(1) { width: 300px; height: 300px; }
.gw-si-rings i:nth-child(2) { width: 460px; height: 460px; border-style: dashed; }
.gw-si-rings i:nth-child(3) { width: 640px; height: 640px; }
.gw-si-gift {
    position: absolute; left: 50%; top: 42%; width: 190px; height: 190px;
    transform: translate(-50%, -50%) rotate(-6deg); animation: gw-float 6s ease-in-out infinite;
}
@keyframes gw-float {
    0%, 100% { margin-top: 0; }
    50% { margin-top: -14px; }
}
.gw-si-box {
    position: absolute; left: 0; right: 0; bottom: 0; height: 150px; border-radius: 8px;
    background: #8E2B22; box-shadow: 0 30px 40px -20px rgba(0, 0, 0, .5);
}
.gw-si-box::before, .gw-si-box::after { content: ""; position: absolute; background: #D9A441; }
.gw-si-box::before { left: 50%; top: 0; bottom: 0; width: 28px; margin-left: -14px; }
.gw-si-box::after { left: 0; right: 0; top: 44%; height: 28px; }
.gw-si-bow { position: absolute; left: 50%; top: -6px; width: 100px; margin-left: -50px; }
.gw-si-bow i {
    position: absolute; top: 0; width: 50px; height: 44px; border: 11px solid #D9A441;
    border-radius: 50% 50% 0 50%;
}
.gw-si-bow i:last-child { left: 48px; border-radius: 50% 50% 50% 0; }
.gw-si-card {
    position: absolute; padding: 12px 16px; background: #FBF6EA; color: #2A1D14;
    border-radius: 10px; box-shadow: 0 18px 30px -18px rgba(0, 0, 0, .6); max-width: 220px;
}
.gw-si-card b { display: block; font-size: 15px; }
.gw-si-card span { display: block; margin-top: 3px; font-size: 12px; color: #6B5A45; }
.gw-si-c1 { left: 26px; top: 92px; transform: rotate(-4deg); }
.gw-si-c2 { right: 22px; top: 330px; transform: rotate(3deg); }
.gw-si-text { position: absolute; left: 30px; right: 30px; bottom: 26px; }
.gw-si-text h2 {
    margin: 0 !important; padding: 0 !important; color: #FBF6EA !important;
    font: 400 42px/1.02 "Archivo Black", "Arial Black", sans-serif !important;
    letter-spacing: -1px; text-transform: none !important;
}
.gw-si-text h2 em {
    font: italic 400 46px/1 "Instrument Serif", Georgia, serif; color: #D9A441;
}
.gw-si-text p { margin: 10px 0 0; font-size: 14px; color: #E3D6BE; }
.gw-si-dots { display: flex; gap: 6px; margin-top: 14px; }
.gw-si-dots i { width: 6px; height: 6px; border-radius: 3px; background: rgba(251, 246, 234, .35); }
.gw-si-dots i.on { width: 18px; background: #D9A441; }
@media (max-width: 640px) {
    .gw-si-pic { height: 460px; }
    .gw-si-h { font-size: 34px !important; }
    .gw-si-c2 { top: 250px; }
    .gw-si-text h2 { font-size: 30px !important; }
    .gw-si-text h2 em { font-size: 34px; }
}
@media (prefers-reduced-motion: reduce) { .gw-si-gift { animation: none; } }
</style>
""".replace("__SPRING__", SPRING).replace("__FONTS__", FONTS)


def show_style() -> None:
    st.html(_CSS + _BOLD_CSS)


def show_dark() -> None:
    """The night theme, on top of the day one (after sign-in only)."""
    st.html(_DARK_CSS)


# ================= bold: labelled panels, condensed capitals, a floating message =============
#
# Panels carry a tab in their top-left corner (cards.tab_html), like the labels on a mixing
# desk; headings, buttons and small labels use condensed capitals; the person whose birthday
# is next is written large, in italics, between two gold rules.

COND = '"Barlow Condensed", "Arial Narrow", "Roboto Condensed", sans-serif'

_BOLD_CSS = """
<style>
/* ---------- condensed capitals ---------- */
button[data-testid^="stBaseButton-primary"] p,
button[data-testid^="stBaseButton-secondary"] p,
a[data-testid^="stBaseLinkButton"] p,
button[data-testid="stBaseButton-secondaryFormSubmit"] p,
button[data-testid="stBaseButton-primaryFormSubmit"] p {
    font: 700 16px/1.1 __COND__ !important; text-transform: uppercase; letter-spacing: 1.6px;
}
.st-key-page button p { font: inherit !important; text-transform: none; letter-spacing: 0; }
[data-testid="stWidgetLabel"] p {
    font: 700 13px/1.2 __COND__ !important; text-transform: uppercase; letter-spacing: 1.4px;
    color: #6B5A45 !important;
}
.gw-k, .gw-l, .gw-when, .gw-si-k {
    font-family: __COND__ !important; font-weight: 700 !important; letter-spacing: 2px !important;
    text-transform: uppercase;
}
.gw-k { font-size: 14px !important; }
.gw-l { font-size: 12.5px !important; }
.gw-when {
    font-size: 15px !important;
    padding: 4px 12px !important;
    border-radius: 3px !important;
}
.gw-n { font: 800 44px/1 __COND__ !important; letter-spacing: .5px; }
.gw-slogan { font-size: 23px !important; }

/* ---------- the panel tab: [ LABEL ]======================= ---------- */
.gw-tabrow { display: flex; align-items: center; gap: 14px; margin: 2px 0 6px; }
.gw-tab {
    flex: none; display: inline-block; padding: 5px 14px 4px; transform: skewX(-8deg);
    background: #2A1D14; color: #FBF6EA; box-shadow: 3px 3px 0 #8E2B22;
    font: 800 16px/1.1 __COND__; letter-spacing: 2.4px; text-transform: uppercase;
}
.gw-tab > span { display: inline-block; transform: skewX(8deg); }
.gw-tabline {
    flex: 1; height: 5px; border-top: 1.5px solid rgba(42, 29, 20, .35);
    border-bottom: 1.5px solid rgba(42, 29, 20, .35);
}
[class*="st-key-panel-"], .st-key-notify-card {
    position: relative; padding: 16px 18px 18px !important; margin-top: 10px;
    border: 1.5px solid rgba(42, 29, 20, .30) !important;
    border-radius: 3px 16px 16px 16px !important;
    background: rgba(251, 246, 234, .75);
    box-shadow: inset 0 0 0 4px rgba(251, 246, 234, .9), 0 10px 26px -18px rgba(42, 29, 20, .45);
}
[class*="st-key-panel-"]::after, .st-key-notify-card::after {  /* a notch, bottom right */
    content: ""; position: absolute; right: -1.5px; bottom: -1.5px; width: 22px; height: 22px;
    background: linear-gradient(135deg, transparent 49%, rgba(42, 29, 20, .30) 50%,
        rgba(42, 29, 20, .30) 58%, #F7F1E3 59%);
}
[class*="st-key-panel-"] [data-testid="stForm"] { border: none !important; padding: 0 !important; }
/* "Later this month" is a real heading (tests and screen readers): drawn as a tab */
.st-key-panel-coming [data-testid="stHeading"] h3 {
    display: inline-block; padding: 5px 14px 4px !important; margin: 2px 0 8px !important;
    transform: skewX(-8deg); background: #2A1D14; color: #FBF6EA !important;
    box-shadow: 3px 3px 0 #8E2B22; font-style: normal !important;
    font: 800 16px/1.1 __COND__ !important; letter-spacing: 2.4px !important;
}
.st-key-panel-coming [data-testid="stHeaderActionElements"] { display: none; }
.st-key-panel-coming [data-testid="stHeading"] h3 > span {
    display: inline-block;
    transform: skewX(8deg);  /* the tab leans, the words stand up */
}  /* no anchor icon */

/* ---------- the next birthday: a name written large, between gold rules ---------- */
.gw-hero .gw-name {
    font: italic 400 68px/1.05 "Instrument Serif", Georgia, serif !important;
    text-transform: none !important; letter-spacing: 0 !important; color: #FBF6EA;
    padding: 6px 0 8px; margin: 8px 0 6px;
    border-top: 5px double #D9A441; border-bottom: 5px double #D9A441;
    display: inline-block; min-width: 60%;
}
.gw-hero .gw-sub {
    font: 700 15px/1.3 __COND__ !important; letter-spacing: 2.2px; text-transform: uppercase;
    color: #E3D6BE !important;
}
.gw-hero .gw-sub::before { content: "◆ "; color: #D9A441; }
.gw-hero .gw-count {
    font: 800 64px/1 __COND__ !important; text-transform: uppercase; letter-spacing: 1px;
}
.gw-shared .gw-name { font-size: 46px !important; }
.gw-shared .gw-count { font-size: 48px !important; }
@media (max-width: 640px) {
    .gw-hero .gw-name { font-size: 46px !important; min-width: 0; }
    .gw-hero .gw-count { font-size: 40px !important; }
    .gw-shared .gw-name { font-size: 32px !important; }
}

/* the person page: their name in the same big italics */
[data-testid="stHeading"] h3:not(.st-key-panel-coming h3) {
    font: italic 400 54px/1.05 "Instrument Serif", Georgia, serif !important;
    text-transform: none !important; color: #2A1D14;
}
[data-testid="stHeading"] h3 span[data-testid="stHeaderActionElements"] { display: none; }

/* ---------- the message after a change: a card that drops in from the top ---------- */
.st-key-undo-bar {
    position: fixed !important; top: 14px; left: 50%; transform: translateX(-50%);
    width: min(660px, 94vw) !important; z-index: 999995;
    background: #FBF6EA !important; color: #2A1D14 !important;
    border: 2px solid #2A1D14; border-radius: 4px !important;
    box-shadow: 6px 6px 0 #8E2B22, 0 18px 40px rgba(0, 0, 0, .35) !important;
    padding: 8px 10px 8px 18px !important; animation: gw-drop .45s cubic-bezier(.34,1.56,.64,1);
}
@keyframes gw-drop {
    from { transform: translate(-50%, -140%); }
    to { transform: translate(-50%, 0); }
}
.st-key-undo-bar [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px; }
.st-key-undo-bar [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; }
.st-key-undo-bar [data-testid="stColumn"]:first-child { flex: 1 1 auto !important; }
.st-key-undo-bar [data-testid="stColumn"]:not(:first-child) { flex: 0 0 auto !important; }
.st-key-undo-bar [data-testid="stMarkdownContainer"] p {
    color: #2A1D14 !important; font-size: 16px; font-weight: 600;
}
.st-key-undo-bar button {
    background: transparent !important; border: 2px solid #2A1D14 !important;
    border-radius: 2px !important; box-shadow: none !important; min-height: 2.3rem !important;
    padding: 0.3rem 0.9rem !important;
}
.st-key-undo-bar button p { color: #2A1D14 !important; white-space: nowrap; }
.st-key-undo-bar button:hover { background: #2A1D14 !important; }
.st-key-undo-bar button:hover p { color: #FBF6EA !important; }
.st-key-undo-bar .st-key-undo-close button { border-color: transparent !important; }
@media (max-width: 640px) {
    .st-key-undo-bar [data-testid="stMarkdownContainer"] p { font-size: 14px; }
}

/* Streamlit's own short messages (st.toast): the same card, top centre */
[data-testid="stToastContainer"] {
    top: 14px !important; bottom: auto !important; left: 50% !important; right: auto !important;
    transform: translateX(-50%); align-items: center !important;
}
[data-testid="stToast"] {
    background: #FBF6EA !important; color: #2A1D14 !important; border: 2px solid #2A1D14;
    border-radius: 4px !important;
    box-shadow: 6px 6px 0 #3E6B47, 0 18px 40px rgba(0,0,0,.3) !important;
    font-weight: 600;
}

/* ---------- day / night switch, next to Sign out ---------- */
.st-key-theme { max-width: 150px; margin-left: auto; }
@media (max-width: 640px) {
    .gw-n { font-size: 30px !important; }
    .gw-l { font-size: 10.5px !important; letter-spacing: 1px !important; }
}
.st-key-theme [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0 !important; }
.st-key-theme [data-testid="stColumn"] {
    min-width: 0 !important;
    width: auto !important;
    flex: 1 1 0 !important;
}
.st-key-theme button {
    border-radius: 0 !important; min-height: 2.5rem !important; padding: 0 .7rem !important;
    border: 2px solid #2A1D14 !important; background: transparent !important;
    box-shadow: none !important;
}
.st-key-theme [data-testid="stColumn"]:first-child button { border-right-width: 1px !important; }
.st-key-theme [data-testid="stColumn"]:last-child button { border-left-width: 1px !important; }
.st-key-theme button p { font: 400 18px/1 sans-serif !important; letter-spacing: 0 !important; }
.st-key-theme button[kind="primary"], .st-key-theme button[data-testid="stBaseButton-primary"] {
    background: #2A1D14 !important; box-shadow: none !important;
}
.st-key-theme button[data-testid="stBaseButton-primary"] p { color: #FBF6EA !important; }
</style>
""".replace("__COND__", COND)


# ================= night: the same app after dark (cards.py and the layout stay) ============

_DARK_CSS = """
<style>
:root { --ink: #EFE7D6; --muted: #A9B4C0; --card: #172231; --raised: #1E2B3D;
        --line: rgba(239, 231, 214, .16); --gold: #D9A441; --red: #D2473A; }
[data-testid="stMain"] [data-testid="stMainBlockContainer"] {
    background: #101823 !important; color: var(--ink);
    box-shadow: 0 30px 80px rgba(0, 0, 0, .55), inset 0 0 0 1px var(--line) !important;
}
@media (max-width: 640px) { [data-testid="stMain"], .stApp { background: #101823 !important; } }
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMarkdownContainer"], [data-testid="stText"] { color: var(--ink); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
    color: var(--muted) !important;
}
[data-testid="stWidgetLabel"] p { color: #C9B79A !important; }
[data-testid="stMain"] a { color: #F0C674; }
.gw-title { color: var(--ink); }
.gw-title span { color: var(--red); }
.gw-slogan { color: #C9B79A !important; }
[data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { color: var(--ink) !important; }

/* inputs */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"],
[data-baseweb="select"] > div, [data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stDateInput"] [data-baseweb="input"] {
    background: var(--raised) !important; border-color: var(--line) !important;
}
input, textarea, [data-baseweb="select"] div {
    color: var(--ink) !important;
    -webkit-text-fill-color: var(--ink);
}
input::placeholder, textarea::placeholder {
    color: #7D8A98 !important;
    -webkit-text-fill-color: #7D8A98;
}
[data-testid="stNumberInput"] button {
    background: var(--raised) !important;
    color: var(--ink) !important;
}
[data-baseweb="select"] svg, [data-testid="stDateInput"] svg {
    fill: var(--ink) !important;
    color: var(--ink);
}
[data-baseweb="popover"] ul, [data-baseweb="popover"] [role="listbox"],
[data-baseweb="calendar"], [data-baseweb="calendar"] * {
    background-color: var(--card) !important;
    color: var(--ink) !important;
}
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] [aria-selected="true"] {
    background: var(--raised) !important;
}
[data-testid="stForm"], [data-testid="stExpander"] details { border-color: var(--line) !important; }
[data-testid="stAlert"] { background: var(--raised) !important; color: var(--ink) !important; }

/* Streamlit 1.68's own input boxes (they take secondaryBackgroundColor, cream) */
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
[data-testid="stNumberInputContainer"], [data-testid="stDateInputField"],
[data-testid="stSelectbox"] [role="group"] {
    background: var(--raised) !important;
    border-color: rgba(239, 231, 214, .22) !important;
}
[data-testid="stSelectboxVirtualDropdown"], [data-testid="stSelectboxVirtualDropdown"] * {
    background-color: var(--card) !important;
    color: var(--ink) !important;
}
[data-testid="stSelectboxVirtualDropdown"] [aria-selected="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover {
    background-color: var(--raised) !important;
}
[data-testid="stNumberInputContainer"] button { border-color: transparent !important; }
[data-testid="stDateInput"] input[type="date"] { color-scheme: dark; }
/* the message card stays paper in the dark, so it stands out */
.st-key-undo-bar button[data-testid] {
    background: transparent !important;
    box-shadow: none !important;
    border-color: #2A1D14 !important;
}
.st-key-undo-bar button[data-testid] p { color: #2A1D14 !important; }
.st-key-undo-bar button[data-testid]:hover { background: #2A1D14 !important; }
.st-key-undo-bar button[data-testid]:hover p { color: #FBF6EA !important; }
[data-testid="stDateInputField"] * { color: var(--ink) !important; }
.st-key-undo-bar [data-testid="stMarkdownContainer"] p { color: #2A1D14 !important; }

/* buttons: paper ones turn to night blue, red stays red */
button[data-testid^="stBaseButton-secondary"], a[data-testid^="stBaseLinkButton"] {
    background: var(--raised) !important; color: var(--ink) !important;
    border-color: rgba(239, 231, 214, .35) !important;
    box-shadow: 0 3px 0 rgba(0, 0, 0, .45) !important;
}
button[data-testid^="stBaseButton-secondary"] p, a[data-testid^="stBaseLinkButton"] p {
    color: var(--ink) !important;
}
button[data-testid^="stBaseButton-primary"] {
    background: #B3382D !important;
    box-shadow: 0 5px 0 #6E1F18 !important;
}
button[data-testid="stBaseButton-tertiary"] p { color: #C9B79A !important; }
.st-key-home-link a[data-testid^="stBaseLinkButton"] { border-color: var(--line) !important; }
.st-key-home-link a[data-testid^="stBaseLinkButton"] p { color: var(--muted) !important; }

/* panels and their tabs: a cream tab on night blue */
[class*="st-key-panel-"], .st-key-notify-card {
    background: rgba(23, 34, 49, .85) !important; border-color: rgba(239, 231, 214, .28) !important;
    box-shadow: inset 0 0 0 4px #101823, 0 14px 30px -18px rgba(0, 0, 0, .8) !important;
}
[class*="st-key-panel-"]::after, .st-key-notify-card::after {
    background: linear-gradient(135deg, transparent 49%, rgba(239, 231, 214, .28) 50%,
        rgba(239, 231, 214, .28) 58%, #101823 59%);
}
.gw-tab, .st-key-panel-coming [data-testid="stHeading"] h3 {
    background: #FBF6EA !important;
    color: #101823 !important;
    box-shadow: 3px 3px 0 var(--red) !important;
}
.gw-tabline { border-color: rgba(217, 164, 65, .55) !important; }
[data-testid="stHeading"] h3 { color: var(--ink) !important; }

/* cards from cards.py */
.gw-tile { border-color: var(--line) !important; }
.gw-t1 { background: #2A1F2A !important; } .gw-t2 { background: #2B2618 !important; }
.gw-t3 { background: #18291F !important; }
.gw-ico { background: rgba(255, 255, 255, .06) !important; }
.gw-n { color: var(--ink) !important; } .gw-l { color: #C9B79A !important; }
.gw-row, .gw-check, .gw-facts, .gw-cal-month, .gw-soon-card, .gw-ai-idea {
    background: var(--card) !important; border-color: var(--line) !important; color: var(--ink);
}
.gw-ai-idea { border-left-color: var(--red) !important; }
.gw-ai-idea-top b, .gw-row b, .gw-cal-name { color: var(--ink) !important; }
.gw-ai-idea p, .gw-empty p, .gw-soon-card p { color: #C9C2B3 !important; }
.gw-muted, .gw-cal-day { color: var(--muted) !important; }
.gw-row .gw-chip { background: rgba(255, 255, 255, .08) !important; color: var(--ink) !important; }
.gw-when-later { background: rgba(255, 255, 255, .1) !important; color: #C9B79A !important; }
.gw-soon { color: #F08A7E !important; }
.gw-like { background: #1E3A2A !important; color: #BFE3C8 !important; }
.gw-avoid { background: #3A1F22 !important; color: #F3B7AE !important; }
.gw-ai-idea-price { background: #1E3A2A !important; color: #BFE3C8 !important; }
.gw-pbar, .gw-budget-light .gw-bbar { background: rgba(255, 255, 255, .1) !important; }
.gw-budget-light { color: var(--ink) !important; }
.gw-hero { border-color: #2B3A4E !important;
    background: repeating-linear-gradient(180deg, #16202E 0 7px, #131C29 7px 10px,
        #182333 10px 16px, #141D2A 16px 19px) !important; }

/* the tab bar, the footer, the message card */
.st-key-page { background: #172231 !important; border-top-color: var(--red) !important; }
.st-key-page button { color: var(--muted) !important; }
.st-key-page [role="radiogroup"] { background: transparent !important; }
.st-key-page button[aria-checked="true"] { color: #F0C674 !important; }
.st-key-footer {
    background: var(--card) !important;
    border-color: rgba(239, 231, 214, .25) !important;
}
.st-key-footer::before { background: #101823 !important; color: #F0C674 !important; }
.st-key-footer [data-testid="stMarkdownContainer"] a {
    background: var(--raised) !important; color: var(--ink) !important;
    border-color: var(--line) !important; box-shadow: 0 2px 0 rgba(0, 0, 0, .5) !important;
}
.st-key-theme button { border-color: rgba(239, 231, 214, .6) !important; }
.st-key-theme button p { color: var(--ink) !important; }
.st-key-theme button[data-testid="stBaseButton-primary"] { background: #FBF6EA !important; }
.st-key-theme button[data-testid="stBaseButton-primary"] p { color: #101823 !important; }
</style>
"""
