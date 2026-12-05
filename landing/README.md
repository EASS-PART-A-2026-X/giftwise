# GiftWise landing page

Live at <https://giftwise-uy37.onrender.com>.

One static page that introduces GiftWise and sends people to the app
(<https://giftwise.streamlit.app>). The app links back to it: "← GiftWise home" at the top,
"About GiftWise" and "Gift guide" at the bottom of every page, "New here?" on the sign-in
screen, and "Meanwhile: read the perfect-gift guide" on the Ideas page. Plain HTML, CSS and a little JavaScript: no build step,
no dependencies.

| File | What |
| --- | --- |
| `index.html` | the page: intro video, the celebrations board, the app on a laptop and a phone, "How it works", hints, gift tags |
| `perfect-gift.html` | the guide: what research says people appreciate (with sources), a 30-day plan, a gift compass and a card writer |
| `hero.mp4` | the intro video, muted and without sound track (about 3 MB). It starts downloading only after the page has loaded, and not at all with "save data", a 2G/3G connection or reduced motion; the poster shows until then |
| `notify.html` | turns on phone notifications: asks the phone for permission and sends its push address with the code from the app to the backend |
| `sw.js` | the service worker that shows the notifications and opens the app when one is tapped |
| `manifest.webmanifest`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` | let iPhone add GiftWise to the Home Screen (iPhone shows web notifications only from there) |
| `hero-poster.jpg` | the video's first look, shown while it loads and to people who turned off motion |

Every link to the app (here, in the guide and in phone notifications) carries
`?embed=true`, which opens the app without Streamlit Cloud's own badges (the red "Hosted with
Streamlit" crown and the creator's profile picture). After Google sign-in the address loses it
and the badges come back until the next visit through a link.

The links also carry `intro=seen`, so people who watched the video here do not see it again
in the app. "Try it in 10 seconds" adds `&sample=1`, which opens the app with the
three sample people.

The app links here with `?from=app` (signed in): the page remembers it in the browser
(`localStorage`), and "Check in" and "Open GiftWise" become "Back to my list", on this page and
the guide. The app's sign-in screen links with `?from=signin`, which clears it.

The board and the gift tags are examples (Noa, Avi, Maya), with dates counted from today.
The page says so on the board and under the tags.

## Run it locally

```bash
cd landing
python3 -m http.server 8080
```

Then open <http://localhost:8080>.

## Deploy (Render, free)

Render → New → **Static Site** → the `deni-ing/giftwise` repository, branch `main`:

| Setting | Value |
| --- | --- |
| Root Directory | `landing` |
| Build Command | `echo static` |
| Publish Directory | `.` |

Every push to `main` that changes `landing/` redeploys it. A static site does not sleep.

## Accessibility

- People who turn off motion in their system get no animation and a still picture in place of
  the video; the "How it works" story waits for them to press Play.
- The video has a Pause button, every control is a real button or link with a visible focus
  ring, and the board rows say what they open.
