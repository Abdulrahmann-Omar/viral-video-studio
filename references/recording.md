# Recording the raw footage

Raw footage is **never modified or deleted**. Every take is kept, including failed and partial ones, with a note saying why.

## Folder layout

```
raw-footage/    every unedited recording + its click log (never modified or deleted)
references/     reference films and links, for analysis only (never published)
exports/        final rendered videos
sfx/            sound kit, sound map, music, CREDITS.md
edit/           the Remotion + HyperFrames project (copy of templates/remotion)
```

Name every file with a date and a short description: `raw-footage/2026-11-12_full-demo_take1.mkv`.

## What to record

- The **entire** demo from start to finish: every click, hover, keystroke, scroll, page transition and loading state.
- Cursor visible. Click positions logged to `raw-footage/<name>_clicks.json` (timestamp + x/y in video pixels) so click highlights, zooms and click sounds can be placed later from the log.
- Native screen resolution, 30 fps minimum (**60 preferred**), lossless or high-quality codec (lossless H.264 4:4:4 in `.mkv`).
- If someone narrates: microphone on a separate track. If the demo has sound: system audio as well.
- If the demo is a web app, script it with Playwright (`scripts/director.py` + a `flow.json`) so it can be re-recorded identically.

## Write the flow like a director

- One idea per section. Name sections (`"do": "section"`), they land in the click log and become chapters in the edit.
- **Each control is clicked once.** No toggling back and forth, no repeated clicks on the same button. Those moments read as mistakes in the edit and cost seconds. Plan the sequence so every click is one the viewer needs.
- Long waits are fine in the raw take (the edit speed-ramps them), but wait on a condition (`until`), not a fixed sleep.
- A partial take is still saved with its reason (`status: "partial: ..."`).
- Keep the **same jitter every take** (the director seeds its randomness) so takes are comparable.

## Verify after recording

List every file with duration, resolution, fps and audio tracks (`ffprobe`), and confirm that the full demo was captured without missing sections. Write a `TAKES.md`:

| Take | Length | Size | Frames | Status | Use |
|---|---|---|---|---|---|
| 1 | 2:48 | 1536x960 | PNG | Complete | Failed: wrong resolution (emulated scaling) |
| 2 | 2:49 | 1920x1200 | PNG | Complete | Good; about 27 fresh frames/s in motion |
| 3 | 2:52 | 1920x1200 | JPEG q100 | Complete | Good; about 32 fresh frames/s |
| 4 | 3:58 | 1920x1200 | JPEG q100 | Partial | Failed: pausing then resuming a simulated clock stalled the demo |
| 5 | 4:11 | 1920x1200 | JPEG q100 | Complete | Good, except one edit landed mid-sentence |
| 6 | 4:10 | 1920x1200 | JPEG q100 | Complete | **Best take. Edit this one.** |

(An example from a real project: six takes to one good one.)

## Pitfalls seen

- Emulated device scale gives a smaller video than the screen: use a real `--force-device-scale-factor`.
- A DevTools screencast ends when the page reloads: restart it after any reload.
- A simulated clock that is paused and resumed can stall: avoid "pause, then resume" steps in the flow.
- Fonts must be loaded before recording starts (`document.fonts.ready`).
