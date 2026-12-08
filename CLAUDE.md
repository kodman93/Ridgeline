# Ridgeline (offline training app)

Kody's nightly workout app, installed on his phone from GitHub Pages. Flame-over-ridgeline icon (picked Dec 2026). The name stays Ridgeline as the program changes.

## Programs
- Everything Kody sees comes from the `PROGRAM` block at the top of the script in `index.html`: `name`, `note`, `optional` (the section shown as optional), `weeks` (from/to dates, label, nights target) and `moves`.
- Each move: `sec` (section heading), `name` (string, or one per week), `t` (target text per week), `r` (rest in seconds after the move; 0 = straight to the next), optional `lines` (shown as a list, used by the warm-up), `cue`, and for timed moves `s` (seconds per week) plus `k`: `hold`, `walk`, `sides` (right, 5 s switch, left), `legs` (same for knees), `feet` (same, standing on one foot), `hands` (same, one dumbbell per hand), `sets` (3 holds with 10 s rests) or `int` (intervals: `n` rounds per week of `s` seconds work with `e` seconds easy marching between).
- `k:'seq'` (the warm-up and the cool-down) is a guided list: `seq` = [label, seconds, figure clip index, 1 if it's a switch/transition, optional rep count the voice calls out evenly], then `pf` pairs of 3 s squeeze / 3 s relax with soft ticks instead of 3-2-1 beeps (`qt`). The picture follows the segment's clip while the timer runs.
- `rp` on a rep move drives the voice coach's count: `n` reps (per side for `sd:'each'`/`'alt'`; number or one per week), `tp` seconds per rep, `sd` (`each` = all reps one side, then switch; `alt` = alternating, counted in pairs; may be per week), `sw` switch seconds, `lb` side names. Give every new rep move an `rp`.
- `alt` on a move (the farmer walk) is a second version (its own name, t, s, k, cue, why, how, tips, ease) used every other workout night, counted from the nights already in `rl-log`.
- Every move also has `why` (what it does), `how` (steps) and `tips`, shown in the "Explain this move" dropdown under the Done button. It starts closed on each move so the timer stays in view. Write them in plain words, tied to climbing, carrying, lifting and the look Kody wants; give every new move all three.
- Every move also has `ease`: the easier version to switch to when something hurts, shown with the pain rule in the "Something hurts?" dropdown (also closed on each new move). Give every new move one.
- `PAIN` (just above the moves code) is the pain rule: green / yellow / red / get help now, plus `PAIN_AM`, the next-morning check. One source feeds both the dropdown and the rules box. Kody asked for a better pain rule in Dec 2026; keep it this clear.
- Sections: Warm-up (plus wall hip hinge and single-leg balance), Part 1: Floor, Part 2: Standing (no deadlifts: Kody isn't comfortable with them, Dec 2026; the wall hip hinge teaches the pattern instead), Part 3: Cardio (step-up intervals, added Dec 2026 at Kody's request), the optional Arm finisher (a Skip button jumps to the cool-down), then the Cool-down (added Dec 2026 at Kody's request: hip flexor stretch, seated figure-4, child's pose, pelvic floor squeezes).
- Dec 2026 review added: wall hip hinge, single-leg balance, bridge march (weeks 3–4 single-leg glute bridge), face-down Y raise, seated dumbbell shoulder press, suitcase carry on alternate nights, and the cool-down.
- Kody's workout room ceiling is too low for arms overhead while standing: keep overhead pressing seated on the box (or on the floor against the wall), and no standing overhead presses or overhead carries.
- Don't suggest stairs or a lower step in tips (Kody asked what that meant, Dec 2026); write tips around the 18-inch box, a wall, a chair and the floor.

## Pictures (Kody asked for them, Dec 2026)
- Every move shows an animated figure in the card, under the cue: tap to pause. Kody once did a move wrong from words alone, and he uses the figures to check each move on the fly, so pictures matter; every new move needs one, and it must be checked by eye before pushing (render each keyframe and the in-between poses).
- `figures.js` is built by `sh tools/build.sh` from `tools/author.py` (poses) and `tools/engine.js` (drawing and animation). Don't hand-edit figures.js.
- In author.py each pose is built with `frame()` from joint targets (hip, torso angle, hands, ankles) and 2-link IK; knees bend forward with kb=+1 (the default), elbows back with eb=-1. `pin` is the joint held still during the blend into that keyframe (a planted foot, hand or elbow). Moves with two contact points (push-up, side plank, wall sit) use `path()` to add in-between poses so nothing slides. `v:'f'` is a front view (shoulders and hips get width); `box`, `wall`, `db` (dumbbells; `db:'n'` = near hand only) and `ar` (arrows) are props. `frame()` also takes per-leg `Th1/Th2/S1/S2` and torso length `Tl` for foreshortened front views (the seated figure-4). Figures are looked up by the move's name for that week, then its first name.
- Real photos aren't used: they'd come from other people's sites. The Explain dropdown links to a YouTube search ("Watch real people do it", needs service); `q` on a move overrides the search words.

## Timers (Kody asked for all three, Dec 2026)
- Workout total: starts on the first Start or Done, Pause total / Resume total button in the card, shown in the header too; Finish tonight pauses it.
- Every move has a timer: timed moves count down their segments; rep moves count up ("Time on this move") and start on their own when you arrive from the previous move. The time is saved per move (`day.times`) and shown in the list.
- Rest: after Done (or when a countdown finishes) the card moves to the next move and its rest counts down from the previous move's `r`, with +15 s and Skip rest. When rest ends it beeps; rep moves start counting, timed moves wait for Start.
- Beeps at 3-2-1 and at each segment end; vibrates; keeps the screen awake while a timer runs.
- The current week comes from today's date. Before the first week the app previews Week 1; after the last it keeps showing the last week. Kody can tap another week.
- Current program: Winter break rebuild, Dec 12 2026 to Jan 10 2027. It matches the Claude Docs plan https://claude.ai/artifact/MBhaEp5a3UnJzvZtp5XZcy.
- Coming next, when Kody asks: a semester program (from Jan 11 2027, short weeknight sessions) and summer elk-season prep. Replace `PROGRAM`; keep the app name, icon and saved-state keys.
- Keep the pain rule box, the cool-down, and dead bugs, bird dogs and the hip flexor hold in every program unless Kody says otherwise. This repo is public: keep health details out of it.

## Saved state
- localStorage keys start with `rl-`: `rl-day` (today's checks, current move, move times, workout total, `hr` stats, `feel`/`pain`/`note`), `rl-nights` (dates he tapped Finish tonight), `rl-week` (manual week pick), `rl-max` (max heart rate), `rl-log` (nightly log, by date), `rl-hrauto` and `rl-watch` (watch connecting), `rl-voice` (voice coach settings). Backup / Restore covers every `rl-` key, so keep any new state under `rl-`.

## Nightly log (Kody asked for it, Dec 2026, so Claude can review progress and adjust)
- Every `save()` also writes today's entry into `rl-log[date]`: week, program name, max HR setting, total seconds, finished flag, feel (easy/right/hard), pain (none/green/yellow/red), note, and per move `[name, target, done, seconds, HR avg, HR max, optional]` (names and targets are copied in so old nights still read right after the program changes).
- Heart rate is recorded only while the workout total runs: zone seconds, overall avg/max, per-move avg/max (rest beats excluded), and a sample every 10 s of workout time (`s`, 0 = no reading) with markers `k` = [sample index, move index, or -1-next move for rest].
- The Finish box has the check-in chips (Tonight felt, Pain tonight) and a Note for Claude. More → Nightly log lists nights with a heart-rate chart (tap to read, rest shaded) and a move table; "Copy log for Claude" copies a plain-text summary of every night for Kody to paste into chat (Share… appears where the phone supports it). When he pastes it, review it against the plan and the pain rule.
- If the date changes while the app sat open, it reloads on return (unless a workout total is running and it was hidden under 2 hours).

## Voice coach (Kody asked for it, Dec 2026, to work out to YouTube Music without watching the screen)
- Web Speech (`speechSynthesis`, the phone's own offline voice). Settings in `rl-voice` {on, count, auto, pace}: talk me through it, count reps, go to the next move by itself, rep pace (Slower 1.25, Normal 1, Faster 0.8). Voice on/off button in the card's total row; Test the voice in the Voice coach box.
- It says what's next at the start of each rest ("Rest 45 seconds. Next: ..."), "Ten seconds" in rests of 25 s or more, then "Go". Rep moves count from `rp` on the move's own clock (Pause stops the count), say "Done" and move on. Timed moves start by themselves after the rest when the voice is on, and it calls each part, "Halfway" (parts of 40 s or more) and "Ten seconds" (25 s or more). With the voice on, a move with no rest gets a 6 s get-ready rest so the announcement fits.
- `sayable()` turns targets into speech (lb, ×, s, min, ·, ½). Kody plays music in YouTube Music first and keeps Ridgeline on screen; Chrome pauses background pages. `navigator.audioSession.type='ambient'` is set where supported so beeps mix with music. Untested on his phone as of Dec 8 2026: ask how it sounds over music.

## Watch
- Live heart rate from his Fenix 6X through Web Bluetooth (standard heart_rate service). On the watch: heart rate widget, hold MENU, Heart Rate Options, Broadcast Heart Rate (or Settings > Sensors > Wrist Heart Rate > Broadcast Heart Rate); it sends over ANT+ and Bluetooth at once since Fenix 6 software 10.10. Broadcast During Activity may not send over Bluetooth, so the app tells him to use Broadcast Heart Rate. Kody once thought broadcast meant the speaker (Dec 2026); it doesn't. Zones are % of max HR (default 188). The app can't write to Garmin Connect.
- Connecting (Dec 2026, Kody asked for it to be automatic): Chrome needs a tap to show the device list, so with the `#hrAuto` box on (default, saved in `rl-hrauto`) the first Start or Done after opening the app opens the list. Drops reconnect by themselves (every 4 s, up to 2 minutes). If Chrome exposes `navigator.bluetooth.getDevices` (only with its experimental Bluetooth permission flags), the app finds the remembered watch (`rl-watch`, its name) on open without asking. The setup steps suggest a Hot Keys shortcut for Broadcast Heart Rate.

## How to update
- After any change, bump `CACHE` in `sw.js` (ridgeline-v2, v3...). The app opens from its saved copy first and fetches updates in the background, so a change shows on the second open with service.
- Fonts are bundled in `fonts/` (no Google Fonts) so it works offline.
- `icon-source.svg` is the master icon; render `icon-192.png` and `icon-512.png` with `rsvg-convert -w N -h N`. Artwork is scaled to 0.88 to stay inside the maskable safe zone.
- Run `node --check` on the extracted script before pushing.
