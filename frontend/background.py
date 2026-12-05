"""The page background: a winter night that moves.

static/winter-night.jpg is a still picture (a cabin, pine trees, a campfire, the moon).
On top of it lies an SVG drawn here, the same size as the picture, that animates it:
falling snow at three depths, twinkling stars, smoke from the chimney, windows that glow,
and a flickering campfire with rising sparks. Both layers use the same scaling, so every
effect stays exactly over its spot in the picture on any screen size. Phones (up to 640 px
wide) get neither: the app's card fills their screen, so there is nothing to see.
"""

import base64
import random

import streamlit as st

W, H = 1376, 768  # the picture's size; the SVG uses the same coordinates

# Where things are in the picture (in its pixels)
CHIMNEY = (210, 424)
WINDOWS = [(43, 563, 52, 45), (186, 563, 52, 45)]  # x, y, width, height
ROUND_WINDOW = (139, 515, 17)  # x, y, radius
FIRE = (1166, 640)  # centre of the flames
MOON = (1272, 120)

_STYLE = """
.flake { animation: fall linear infinite; }
@keyframes fall {
  0% { transform: translate(0, 0); }
  50% { transform: translate(14px, 460px); }
  100% { transform: translate(0, 920px); }
}
.star {
  animation: twinkle ease-in-out infinite;
  transform-box: fill-box;
  transform-origin: center;
}
@keyframes twinkle {
  0%, 100% { opacity: 0; transform: scale(.4); }
  50% { opacity: 1; transform: scale(1); }
}
.smoke { animation: smoke 7s ease-out infinite; transform-box: fill-box; transform-origin: center; }
@keyframes smoke {
  0% { transform: translate(0, 0) scale(.6); opacity: 0; }
  15% { opacity: .45; }
  100% { transform: translate(40px, -190px) scale(3); opacity: 0; }
}
.window { animation: breathe 3.2s ease-in-out infinite; mix-blend-mode: screen; }
@keyframes breathe { 0%, 100% { opacity: .18; } 50% { opacity: .42; } }
.ground-glow { animation: flicker 1.9s steps(12) infinite; mix-blend-mode: screen; }
.halo { animation: flicker .9s steps(8) infinite; mix-blend-mode: screen; }
.core { animation: flicker .5s steps(5) infinite; mix-blend-mode: screen; }
@keyframes flicker {
  0% { opacity: .55; } 17% { opacity: .9; } 31% { opacity: .62; } 46% { opacity: 1; }
  63% { opacity: .7; } 78% { opacity: .95; } 100% { opacity: .55; }
}
.spark { animation: spark linear infinite; }
@keyframes spark {
  0% { transform: translate(0, 0); opacity: 0; }
  10% { opacity: 1; }
  100% { transform: translate(var(--dx), -150px); opacity: 0; }
}
.moon-halo { animation: breathe-moon 6s ease-in-out infinite; }
@keyframes breathe-moon { 0%, 100% { opacity: .55; } 50% { opacity: 1; } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""


def _overlay_svg() -> str:
    rnd = random.Random(11)  # the same scene on every load
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        'preserveAspectRatio="xMidYMax slice">',
        "<defs>",
        '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%">'
        '<feGaussianBlur stdDeviation="7"/></filter>',
        '<radialGradient id="fireglow"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/>'
        '<stop offset=".6" stop-color="#ff8a1f" stop-opacity=".18"/>'
        '<stop offset="1" stop-color="#ff8a1f" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="core"><stop offset="0" stop-color="#fff6c8" stop-opacity=".9"/>'
        '<stop offset="1" stop-color="#ffcf4a" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="moonhalo"><stop offset=".35" stop-color="#fffbe6" stop-opacity=".22"/>'
        '<stop offset="1" stop-color="#fffbe6" stop-opacity="0"/></radialGradient>',
        f"<style>{_STYLE}</style>",
        "</defs>",
    ]
    mx, my = MOON
    out.append(f'<circle class="moon-halo" cx="{mx}" cy="{my}" r="110" fill="url(#moonhalo)"/>')

    # twinkling stars: little four-pointed sparkles in the sky
    for _ in range(34):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(10, 420)
        if abs(x - mx) < 90 and abs(y - my) < 90:
            continue
        r = rnd.uniform(3, 6)
        dur, delay = rnd.uniform(2.5, 5.5), rnd.uniform(0, 5)
        out.append(
            f'<path class="star" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:-{delay:.1f}s" '
            f'd="M{x:.0f} {y - r:.1f} L{x + r / 4:.1f} {y:.0f} L{x:.0f} {y + r:.1f} '
            f"L{x - r / 4:.1f} {y:.0f}Z M{x - r:.1f} {y:.0f} L{x:.0f} {y - r / 4:.1f} "
            f'L{x + r:.1f} {y:.0f} L{x:.0f} {y + r / 4:.1f}Z" fill="#fffdf0"/>'
        )

    # chimney smoke
    cx, cy = CHIMNEY
    for k in range(4):
        out.append(
            f'<circle class="smoke" style="animation-delay:-{k * 1.75:.2f}s" cx="{cx}" cy="{cy}" '
            'r="11" fill="#c9d1e0" filter="url(#soft)"/>'
        )

    # windows breathing warm light
    for x, y, w, h in WINDOWS:
        out.append(
            f'<rect class="window" x="{x - 10}" y="{y - 10}" width="{w + 20}" height="{h + 20}" '
            'rx="14" fill="#ffc24d" filter="url(#soft)"/>'
        )
    rx, ry, rr = ROUND_WINDOW
    out.append(
        f'<circle class="window" style="animation-delay:-1.1s" cx="{rx}" cy="{ry}" r="{rr + 8}" '
        'fill="#ffc24d" filter="url(#soft)"/>'
    )

    # campfire: light on the snow, a halo round the flames, a bright flickering core
    fx, fy = FIRE
    out.append(
        f'<ellipse class="ground-glow" cx="{fx}" cy="{fy + 35}" rx="230" ry="70" '
        'fill="url(#fireglow)"/>'
    )
    out.append(
        f'<ellipse class="halo" cx="{fx}" cy="{fy - 5}" rx="80" ry="95" fill="url(#fireglow)"/>'
    )
    out.append(
        f'<ellipse class="core" cx="{fx}" cy="{fy + 5}" rx="20" ry="34" fill="url(#core)" '
        'filter="url(#soft)"/>'
    )
    for _ in range(10):
        dur, delay = rnd.uniform(1.6, 3.2), rnd.uniform(0, 3)
        x = fx + rnd.uniform(-18, 18)
        out.append(
            f'<circle class="spark" cx="{x:.0f}" cy="{fy - 30}" r="{rnd.uniform(1.4, 2.4):.1f}" '
            f'fill="#ffcf4a" style="--dx:{rnd.uniform(-30, 30):.0f}px;'
            f'animation-duration:{dur:.1f}s;animation-delay:-{delay:.1f}s"/>'
        )

    # falling snow: far (small, slow, faint), middle, near (big, fast, bright)
    for count, size, speed, alpha in [
        (70, (1.0, 1.8), (22, 32), 0.55),
        (45, (1.8, 2.8), (14, 22), 0.75),
        (18, (3.0, 4.5), (9, 13), 0.85),
    ]:
        for _ in range(count):
            dur = rnd.uniform(*speed)
            x, y, r = rnd.uniform(0, W), rnd.uniform(-160, -20), rnd.uniform(*size)
            delay = rnd.uniform(0, dur)
            out.append(
                f'<circle class="flake" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" '
                f'fill-opacity="{alpha}" '
                f'style="animation-duration:{dur:.1f}s;animation-delay:-{delay:.1f}s"/>'
            )
    out.append("</svg>")
    return "".join(out)


_OVERLAY = base64.b64encode(_overlay_svg().encode()).decode()

# The picture is served by Streamlit's static file server (enableStaticServing in config.toml).
_CSS = """
<style>
.stApp {
    background:
        url("data:image/svg+xml;base64,__OVERLAY__") center bottom / cover no-repeat fixed,
        url("app/static/winter-night.jpg") center bottom / cover no-repeat fixed,
        #0d1a3d;
}
[data-testid="stHeader"] { background: transparent; }
/* On a phone the card covers the whole screen, so the moving scene would only cost
   battery and smoothness (an animated SVG background is redrawn on every frame):
   a plain colour instead. */
@media (max-width: 640px) {
    .stApp { background: #F7F1E3 !important; }
}
[data-testid="stMainBlockContainer"] {
    background: #fffdf8;  /* solid: nothing behind shows through */
    border-radius: 22px;
    box-shadow: 0 14px 44px rgba(5, 10, 40, 0.5);
    margin: 3rem auto 4rem;
    padding: 2.2rem 2.6rem 2.6rem !important;
}
</style>
""".replace("__OVERLAY__", _OVERLAY)


def show_background() -> None:
    st.html(_CSS)
