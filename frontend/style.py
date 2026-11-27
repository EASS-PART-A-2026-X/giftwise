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
.st-key-page button:nth-child(4)::after { content: "Ideas · soon" / ""; }
.st-key-page button:nth-child(5)::after { content: "Add a person" / ""; }
.st-key-page button:hover::after { opacity: 1; transform: translateX(-50%) translateY(0); }

/* the round + button: phones only */
.st-key-fab { display: none; }

/* ---------- phones: a bottom tab bar, a round + button, bigger touch targets ---------- */
@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] {
        margin: 0.8rem 0.6rem 6.5rem !important;
        padding: 1.2rem 1rem 1.6rem !important;
    }
    .st-key-page {
        position: fixed !important; left: 0; right: 0; bottom: 0; z-index: 999990;
        width: 100vw !important; max-width: 100vw !important; margin: 0 !important;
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
    .st-key-page button:nth-child(5) { display: none; }  /* the + button does this */
    .st-key-fab {
        display: block; position: fixed; right: 16px;
        bottom: calc(84px + env(safe-area-inset-bottom)); z-index: 999991;
    }
    .st-key-fab button {
        width: 58px !important; height: 58px; min-height: 58px; padding: 0 !important;
        font-size: 30px !important; line-height: 1;
        box-shadow: 0 8px 20px rgba(200, 16, 46, 0.45) !important;
        color: #fff !important; border: none !important;
        background: linear-gradient(180deg, #e3324a 0%, #c8102e 55%, #a90c26 100%) !important;
    }
    .st-key-fab button p { font-size: 30px !important; color: #fff !important; line-height: 1; }
    button[data-testid^="stBaseButton"], input, textarea, [data-baseweb="select"] > div {
        min-height: 44px;  /* Apple's minimum touch target */
    }
    .gw-tiles { grid-template-columns: repeat(3, 1fr) !important; gap: 8px; }
    .gw-tile { flex-direction: column; text-align: center; gap: 6px; padding: 10px 6px; }
    .gw-ico { width: 36px; height: 36px; font-size: 20px; border-radius: 11px; }
    .gw-n { font-size: 22px; }
    .gw-l { font-size: 11px; white-space: normal; }
    .gw-header div:first-child { font-size: 36px !important; }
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
</style>
""".replace("__SPRING__", SPRING)


def show_style() -> None:
    st.html(_CSS)
