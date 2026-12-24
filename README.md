# IronLog

A powerbuilding workout tracker that lives in a single HTML file — no server, no account, no install. Open it in any browser.

## The problem

Most gym apps require an account, send data to a server, and are over-engineered for logging sets and tracking progress. This is a single 40 KB file you can save to your phone's home screen and use offline, forever.

## Features

- **5-day powerbuilding split** — Heavy Lower, Heavy Upper, Push Hyp, Pull + Deadlift, Legs Hyp
- **Progressive overload suggestions** — uses the Epley formula to estimate 1RM and suggest weight increases when you beat the target RIR
- **Calibration and deload weeks** — week 1 adds 2 RIR automatically; every 5th week backs off sets and adds 3 RIR
- **Multi-profile support** — add multiple lifters; each has independent history
- **Estimated 1RM progress chart** — SVG line chart per exercise, from session history
- **JSON export / import** — back up all your data to a file and restore it on any device

## Architecture

Everything runs in the browser. No dependencies, no build step.

```
index.html
├── CSS — custom properties for light/dark theme, responsive layout
├── PROGRAM — static JS array defining the 5-day split
├── Storage — localStorage read/write with try/catch fallback
├── State — plain JS object, mutated by event handlers
└── render() — re-renders the whole app from State on every interaction
```

Data is stored in `localStorage` under five keys (`pb_profiles`, `pb_sessions`, `pb_cursors`, `pb_draft`, `pb_current_profile`). The export/import buttons serialise all five keys to a single JSON file.

## Tech stack

| Layer | Detail |
|-------|--------|
| Language | Vanilla JS (ES2020+) |
| Storage | `localStorage` with `try/catch` on every read/write |
| Styling | CSS custom properties — dark mode via `prefers-color-scheme` + manual toggle |
| Font | Barlow Condensed (Google Fonts CDN) |
| Charts | Inline SVG, drawn in JS |

## Setup

Download `index.html` and open it in any browser. That's it.

**On iOS/Android:** use "Add to Home Screen" from the browser share menu for a full-screen app experience.

**To customise the programme:** edit the `PROGRAM` array at the top of the `<script>` block. Each day takes a list of exercises with `sets`, `reps`, `rir` (reps in reserve target), and `inc` (weight increment per session in kg).

## Screenshots

Phone-sized (390 px) screenshots, taken with invented sample data: one "Demo lifter" profile and six weeks of made-up sessions.

| Home (next session) | Active session | Progress chart |
|---------------------|---------------|----------------|
| ![home](screenshots/home.png) | ![session](screenshots/session.png) | ![progress](screenshots/progress.png) |

## Known issues

- **Data is device/browser-local.** Clearing browser storage wipes your history — use the export button regularly. There is no cloud sync by design.
- **Barlow Condensed** loads from Google Fonts CDN; the app still works offline but falls back to system sans-serif.
- The programme is hardcoded. Changing exercises requires editing the HTML file directly (straightforward — the `PROGRAM` array is clearly commented).
