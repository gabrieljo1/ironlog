# IronLog

A powerbuilding workout tracker that lives in a single HTML file — no server, no account, no install. Open it in any browser.

**[Try the live demo](https://gabrieljo1.github.io/ironlog/)**. It starts empty, and anything you log stays in your own browser.

## The problem

Most gym apps require an account, send data to a server, and are over-engineered for logging sets and tracking progress. This is a single 50 KB file you can save to your phone's home screen and use offline, forever.

## Features

- **5-day powerbuilding split** — Heavy Lower, Heavy Upper, Push Hyp, Pull + Deadlift, Legs Hyp
- **Shows what to load** — barbell lifts draw the bar with the plates for each side, in competition plate colours, and redraw it as you change the weight
- **Built for mid-workout** — one exercise open at a time, large controls, and a log button that stays under your thumb. A session in progress survives the browser closing
- **Progressive overload suggestions** — uses the Epley formula to estimate 1RM and suggest weight increases when you beat the target RIR
- **Calibration and deload weeks** — week 1 adds 2 RIR automatically; every 5th week backs off sets and adds 3 RIR
- **Multi-profile support** — add multiple lifters; each has independent history
- **Estimated 1RM progress chart** — SVG line chart per exercise, with the best set from each session listed below it
- **JSON export / import** — back up all your data to a file and restore it on any device

## Architecture

Everything runs in the browser. No dependencies, no build step.

```
index.html
├── CSS — custom properties for light/dark theme, responsive layout
├── PROGRAM — static JS array defining the 5-day split
├── GEAR — bar weight and plate sizes, for the plate drawing
├── Storage — localStorage read/write with try/catch fallback
├── State — plain JS object, mutated by event handlers
└── render() — re-renders the whole app from State on every interaction
```

Data is stored in `localStorage` under five keys (`pb_profiles`, `pb_sessions`, `pb_cursors`, `pb_draft`, `pb_current_profile`). The export/import buttons save everything except the unfinished session (`pb_draft`) to a single JSON file.

## Tech stack

| Layer | Detail |
|-------|--------|
| Language | Vanilla JS (ES2020+) |
| Storage | `localStorage` with `try/catch` on every read/write |
| Styling | CSS custom properties — light and dark, following the device setting |
| Font | Archivo (Google Fonts CDN) |
| Charts | Inline SVG, drawn in JS |

## Setup

Download `index.html` and open it in any browser. That's it.

**On iOS/Android:** use "Add to Home Screen" from the browser share menu for a full-screen app experience.

**To customise the programme:** edit the `PROGRAM` array at the top of the `<script>` block. Each day takes a list of exercises with `sets`, `reps`, `rir` (reps in reserve target), and `inc` (weight increment per session, in the profile's unit). Add `bar:true` to draw the plates for a barbell lift.

**To match your gym's plates:** edit `GEAR`, further down the same script. The defaults are a 20 kg bar with 25 to 1.25 kg plates, and a 45 lb bar with 45 to 2.5 lb plates.

**To run the browser test** (needs [uv](https://docs.astral.sh/uv/)): `uv run --with playwright playwright install chromium`, then `uv run --with playwright python tests/smoke.py`.

## Screenshots

Phone-sized (390 px) screenshots, taken with invented sample data: one "Demo lifter" profile and six weeks of made-up sessions. The app follows the device's light or dark setting.

| Home (next session) | Active session | Active session, dark | Progress chart |
|---------------------|----------------|----------------------|----------------|
| ![home](screenshots/home.png) | ![session](screenshots/session.png) | ![session in dark mode](screenshots/session-dark.png) | ![progress](screenshots/progress.png) |

## Known issues

- **Data is device/browser-local.** Clearing browser storage wipes your history — use the export button regularly. There is no cloud sync by design.
- **Archivo** loads from Google Fonts CDN; the app still works offline but falls back to system sans-serif.
- The programme is hardcoded. Changing exercises requires editing the HTML file directly (straightforward — the `PROGRAM` array is clearly commented).
