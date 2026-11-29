# Workflow: phases, review loop, edit notes

Work through the phases in order and **stop to report after each phase** before moving on. Ask for approval only where the work needs a human decision (the reference shortlist, the draft, the final render).

## Phase 1: setup and verify tools

Check whether each tool is installed before installing (see `stack.md`). Run one small test each: a 3-second Remotion clip, `ffmpeg -version`, a short Whisper transcription, `yt-dlp --version`, a 5-second screen capture into `raw-footage/`. Report what was installed, versions, and anything that needs the user (screen-recording or microphone permissions).

## Phase 2: record the raw demo

`references/recording.md`. Output: takes, click logs, `TAKES.md`.

## Phase 3: build the style guide from references

1. Search for well-made references that match the kind of film (product demos, app walkthroughs, SaaS launches, motion-graphics reels). Suggest a **shortlist with links and wait for approval**. If the user gives links, take those; if they stress one, make it the primary reference.
2. Download the approved ones with yt-dlp into `references/` (analysis only).
3. Analyse each with `scripts/analyze_refs.py`: cuts, average and median shot length, cuts per minute, speech and words per minute, loudness, frame sheets.
4. Write `STYLE.md` for the project: average shot length and pacing, cut types and transitions, caption style (font feel, size, position, highlight colour), motion-graphics and text-animation patterns, how the cursor, clicks and UI zooms are emphasised, music energy and how it sits under the voice, colour and mood, hook structure in the first 3 seconds. This repo's `references/editing-style.md` is the starting point: copy it, then replace the numbers with the project's measurements.
5. **Inspiration, never copies.** Nothing from the references goes into the film.

Free subtitles and SFX: transcribe locally with Whisper, save `.srt`/`.vtt` next to the export, burn captions in with Remotion or FFmpeg. Build the SFX kit (`sound-design.md`), place click sounds exactly on the click log, sync whooshes to zooms and transitions, mix under the voice and music, normalise to about -14 LUFS.

## Phase 4: edit

Edit the newest good take, following `STYLE.md`, with Remotion and HyperFrames for composition and FFmpeg for cutting and encoding:
1. **Cut dead time:** long loading screens, idle cursor, mistakes, silences, repeated or false starts, keeping natural breathing room. Speed up unavoidable waits (4-12x with a ramp) instead of cutting abruptly.
2. **Click highlights and smooth zoom-ins** from the click log, only where they help.
3. **Narration:** Whisper transcript, burned-in captions in the same language and dialect, key words highlighted. **No narration:** short on-screen callouts for each step.
4. A strong **3-second hook** and a clear ending (product name, call to action).
5. Music that matches the mood, ducked under the voice, final loudness about -14 LUFS.
6. Export horizontal 1920x1080 (main) and vertical 1080x1920 (reframed with smart crops and zooms so the UI stays readable).

## The review loop (the rule that keeps the final render cheap)

1. **Render a draft first**: half resolution, 30 fps, CRF 28 (`npm run draft`). Its job is to show what is done, not to be pretty.
2. The user comments, **by time** ("slow down the zoom at 0:31"). Change the **timeline**, re-render the draft. Repeat until it is the most professional, fast reel.
3. Only after approval: the **final render** at full resolution and 60 fps, then master the audio.
4. Never render the full resolution to find out whether something works. Use `remotion still` for single frames.

Typical comments and what they mean (from real rounds):

| Comment | Cause | Fix |
|---|---|---|
| "The sounds are scattered, lots of silence" | Sparse cues, no typing run | More roles on every visible event, typing keys, fill with ticks; target 12-20 accents per 10 s |
| "At second 10 you click twice on the same thing" | Back-and-forth in the flow | Remove the repeat from `flow.json` or from the cut |
| "The writing step should show the writing bar, like Google Vids, not the whole screen" | Camera stayed wide | Zoom to 1.6-2.4x on the bar, hold through typing |
| "Camera should move smoothly left to right and zoom in with the cursor, then click Continue" | Static framing | Camera keyframes + Gaussian smoothing; cursor path with arrival before the click |
| "These scenes are not smooth, fake them in Remotion" | Recorded footage janky | Rebuild the scene as a Remotion mock (`editing-style.md` section 11) |
| "Show the results at the end" | Film ended on the button | Add the result beat before the peak montage |
| "The logo should be on the right of the wordmark and the mark is too high" | Lockup order and alignment | Mark on the right, aligned to baseline/x-height |
| "You take too much time" | Slow iteration | Give an estimate, cut scope per round, render drafts in parallel |
| "Fix the SFX, listen with earshot and suggest" | Sounds not listened to | Audition, table the cues, choose tactile sounds, add tech types |

## The edit-notes file

After every export write `exports/<date>_<name>_EDIT-NOTES.md`: a table of film time, what, and the source range and speed, so the user can ask for changes by time.

```
| Time | What | Notes |
|---|---|---|
| 0:00.00-0:03.00 | **Hook** | cursor dot blinks, request types, becomes a chip, three cards fan out; riser into a hit at 0:03.00 |
| 0:05.80-0:16.15 | **Beat 1** · callout 'Say it in your own words' | raw 0.0-0.0 s at 1x |
| 0:16.15-0:19.45 | **Beat 2** · callout 'A brief and 3 concepts' | raw 46.0-52.6 s at 2.0x; zoom 1.05x at 0:19.45 |
| 0:55.11-1:01.11 | **Peak montage** | 7 cuts of about 0.9 s on the beat |
| 1:01.11-1:05.71 | **End card** | cluster gathers into the dot, it lands, wordmark revealed right to left, mark on the right, tagline, call to action |
```

Finish each phase with a summary of everything changed, with timestamps.
