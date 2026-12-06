# Ridgeline (offline training app)

Kody's nightly workout app, installed on his phone from GitHub Pages. Flame-over-ridgeline icon (picked Dec 2026). The name stays Ridgeline as the program changes.

## Programs
- Everything Kody sees comes from the `PROGRAM` block at the top of the script in `index.html`: `name`, `note`, `optional` (the section shown as optional), `weeks` (from/to dates, label, nights target) and `moves`.
- Each move: `sec` (section heading), `name` (string, or one per week), `t` (target text per week), optional `lines` (shown as a list, used by the warm-up), `cue`, and for timed moves `s` (seconds per week) plus `k`: `hold`, `walk`, `sides` (right, 5 s switch, left), `legs` (same for knees) or `sets` (3 holds with 10 s rests).
- The current week comes from today's date. Before the first week the app previews Week 1; after the last it keeps showing the last week. Kody can tap another week.
- Current program: Winter break rebuild, Dec 12 2026 to Jan 10 2027. It matches the Claude Docs plan https://claude.ai/artifact/MBhaEp5a3UnJzvZtp5XZcy.
- Coming next, when Kody asks: a semester program (from Jan 11 2027, short weeknight sessions) and summer elk-season prep. Replace `PROGRAM`; keep the app name, icon and saved-state keys.
- Keep the pain rule box, and keep dead bugs, bird dogs and the hip flexor hold in every program unless Kody says otherwise. This repo is public: keep health details out of it.

## Saved state
- localStorage keys start with `rl-`: `rl-day` (today's checks, current move, session start), `rl-nights` (dates he tapped Finish tonight), `rl-week` (manual week pick), `rl-max` (max heart rate). Backup / Restore covers every `rl-` key, so keep any new state under `rl-`.

## Watch
- Live heart rate from his Fenix 6X through Web Bluetooth (standard heart_rate service). On the watch: heart rate widget, hold MENU, Heart Rate Options, Broadcast Heart Rate. Zones are % of max HR (default 188). The app can't write to Garmin Connect.

## How to update
- After any change, bump `CACHE` in `sw.js` (ridgeline-v2, v3...). The app opens from its saved copy first and fetches updates in the background, so a change shows on the second open with service.
- Fonts are bundled in `fonts/` (no Google Fonts) so it works offline.
- `icon-source.svg` is the master icon; render `icon-192.png` and `icon-512.png` with `rsvg-convert -w N -h N`. Artwork is scaled to 0.88 to stay inside the maskable safe zone.
- Run `node --check` on the extracted script before pushing.
