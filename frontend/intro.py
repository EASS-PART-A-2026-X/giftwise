"""The GiftWise intro: a full-screen video of Santa's sleigh, shown once per visit.

Streamlit's own video player (st.video, which autoplays muted clips) is stretched
over the whole window with CSS, like a full-screen video player. Near the end the
title appears and the slogan one second later; then the intro fades out and
reveals the dashboard. "Skip" hides it at once. No JavaScript: the timing is CSS,
and "Skip" is a checkbox styled as a button.
Viewers who ask their system to reduce motion see the title on the last frame.

Video credit: "Santa sleigh" by doktorkleinmusic on Pixabay (Pixabay Content
License), https://pixabay.com/videos/id-319696/ - 1080p, trimmed and sped up
(the opening 2.4x, the village 1.6x), no sound.
"""

import base64
from pathlib import Path

import streamlit as st

SLOGAN = "The right gift, for the right person, right on time."
STATIC = Path(__file__).parent / "static"
VIDEO = STATIC / "intro.mp4"
POSTER = STATIC / "intro-end.jpg"
VIDEO_SECONDS = 7.3
TITLE_AT = VIDEO_SECONDS - 3.8  # seconds after the start
SLOGAN_AT = TITLE_AT + 2.0

# The st.video element and the overlay below are both fixed to the window.
_CSS = """
<style>
  #gw-skip { position: fixed; opacity: 0; pointer-events: none; }
  /* Streamlit's video element, stretched over the whole window */
  .stElementContainer:has([data-testid="stVideo"]) { position: fixed !important; inset: 0;
      z-index: 999998; margin: 0 !important; background: #000; width: 100vw !important;
      animation: gw-out 0.4s __END__s ease-in forwards; }
  [data-testid="stVideo"] { width: 100vw !important; height: 100vh !important;
      object-fit: cover; background: #000; }
  [data-testid="stVideo"]::-webkit-media-controls { display: none !important; }
  .gw-overlay { position: fixed; inset: 0; z-index: 999999; pointer-events: none;
      animation: gw-out 0.4s __END__s ease-in forwards; }
  .gw-poster { display: none; position: absolute; inset: 0;
      width: 100%; height: 100%; object-fit: cover; }
  .gw-titles { position: absolute; left: 0; right: 0; top: 9vh; text-align: center;
      color: #fff8e7; text-shadow: 0 3px 18px rgba(5, 10, 40, .9);
      font-family: Helvetica, Arial, sans-serif; }
  .gw-title  { font: 700 clamp(48px, 9vw, 128px)/1 Georgia, "Times New Roman", serif;
      animation: gw-rise 1s __TITLE__s ease-out both; }
  .gw-title span { color: #f5c542; }
  .gw-slogan { margin-top: 1.2vh; font-size: clamp(18px, 2.4vw, 34px);
      animation: gw-rise 1s __SLOGAN_AT__s ease-out both; }
  .gw-skip { position: absolute; right: 28px; bottom: 28px; padding: 10px 22px;
      border-radius: 999px; border: 1px solid rgba(255,255,255,.6); background: rgba(0,0,0,.45);
      color: #fff; font: 600 16px Helvetica, Arial, sans-serif; cursor: pointer;
      pointer-events: auto; user-select: none; }
  .gw-skip:hover { background: rgba(0,0,0,.7); }
  body:has(#gw-skip:checked) .gw-overlay,
  body:has(#gw-skip:checked) .stElementContainer:has([data-testid="stVideo"]) { display: none; }
  @keyframes gw-rise { from { opacity: 0; transform: translateY(16px); }
                       to { opacity: 1; transform: none; } }
  @keyframes gw-out  { to { opacity: 0; visibility: hidden; } }
  @media (prefers-reduced-motion: reduce) {
    .stElementContainer:has([data-testid="stVideo"]) { display: none; }
    .gw-overlay { background: #000; animation-delay: 4s; }
    .gw-poster { display: block; }
    .gw-title, .gw-slogan { animation: none; }
  }
</style>
<input type="checkbox" id="gw-skip">
<div class="gw-overlay" role="dialog" aria-label="GiftWise intro">
  <img class="gw-poster" alt="" src="data:image/jpeg;base64,__POSTER__">
  <div class="gw-titles">
    <div class="gw-title">Gift<span>Wise</span></div>
    <div class="gw-slogan">__SLOGAN__</div>
  </div>
  <label class="gw-skip" for="gw-skip">Skip &#8250;</label>
</div>
"""


def overlay_html() -> str:
    """The CSS and the title layer (for st.html; no scripts)."""
    return (
        _CSS.replace("__POSTER__", base64.b64encode(POSTER.read_bytes()).decode())
        .replace("__TITLE__", f"{TITLE_AT:.1f}")
        .replace("__SLOGAN_AT__", f"{SLOGAN_AT:.1f}")
        .replace("__END__", f"{VIDEO_SECONDS - 0.4:.1f}")  # gone as the clip ends
        .replace("__SLOGAN__", SLOGAN)
    )


def show_intro(video: Path = VIDEO, video_format: str = "video/mp4") -> None:
    """Draw the full-screen intro. Call it once per session, at the top of the page."""
    st.html(overlay_html())
    st.video(str(video), format=video_format, autoplay=True, muted=True)
