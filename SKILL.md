---
name: viral-video-studio
description: Makes fast, music-led viral product videos and reels end to end with a free stack (Playwright capture, FFmpeg, Remotion, HyperFrames, faster-whisper, earshot sound design, Chatterbox voice-over). Covers recording a web demo with a click log, measuring reference films into a style guide, the 3-second hook, camera zooms and cursor, callouts, a peak montage on the beat, dot-to-wordmark logo motion, SFX placed from one timeline, loudness mastering to -14 LUFS, and 16:9 plus 9:16 exports with a draft-then-final review loop. Use when asked for a viral video, reel, short, product launch film, demo video, SaaS or app walkthrough, motion-graphics promo, or to edit, re-time or sound-design one.
---

# Viral Video Studio

A complete way of making a fast, professional product film or reel: the stack, the phases, the house editing style, the sound rules, the prompts and a working sample. Everything here was learned by building a real launch film and its vertical cut and then reviewing it round after round.

## Start here

1. Read `references/workflow.md` (phases and the draft-then-final loop). Work through the phases in order and stop to report after each one.
2. Check the tools (`references/stack.md`). Verify each with one small test before building.
3. Record or build the footage (`references/recording.md`, `scripts/director.py`). Weak scenes are rebuilt in Remotion.
4. Write the project's `STYLE.md` from measured references, starting from `references/editing-style.md`.
5. Build the picture from one timeline (`templates/remotion`, optional 3-second hook in `templates/hyperframes-hook`).
6. Build the sound from the same timeline (`scripts/sfx_designer.py`, `scripts/make_bed.py`, voice in `references/voice-over.md`).
7. **Render a half-resolution 30 fps draft first**, take comments by time, only then render the final and master the audio (`scripts/master.py`).
8. Export 1920x1080 and 1080x1920 and write the edit notes with timestamps.

Prompts that reproduce the author's way of working are in `references/prompts.md`. A finished example (picture, sound map, GIFs) is in `samples/`.

## The style in one screen (details in `references/editing-style.md`)

- **Music-led.** Most launch films have no voice. Words on screen, UI and music carry the story.
- **Pace.** Horizontal: 75-100 s, median shot 2.0 s. Vertical: 30-45 s, median shot 1.4 s. Nothing still for more than 1.5 s (1.0 s vertical). Waits are speed-ramped 4-12x with an ease, never jump-cut.
- **Structure.** Hook (0-3 s), problem in words, 4-6 product beats (one idea each), **peak montage cutting every 0.5-1.0 s on the beat**, end card (2-3 s hold).
- **Hook.** A blinking cursor (the brand dot), the request types in fast, it becomes a chip, three finished cards fan out, a riser lands on a soft hit at 3.0 s.
- **Transitions are motivated by motion:** match-move, type-on to cut, colour-wipe, push/slide. Hard cuts only in the peak montage and on the end card. Fast-out, slow-in easing, at most 4-6 % overshoot.
- **Cursor and zoom.** The cursor is a character (enlarged 1.5-2x on zooms). Click ring 0.6x-1.6x in 300 ms. **Zoom in before the click**, 300-500 ms ahead, 1.6-2.4x, hold through the result, ease out. Typing steps zoom on the writing bar. **Never click the same control twice, never toggle back and forth.**
- **Text.** Kinetic headlines (96-140 px, semibold, -2 % tracking, one accent word), callouts of 2-6 words in a pill that pops in 250 ms and never covers the action, word-by-word reveals. Burned-in captions with the key word accented if there is a voice.
- **Look.** Light airy field, drifting glows, floating UI cards with soft shadows, indigo to violet with a coral dot. One dark field, once, at the peak.
- **Logo motion.** The cluster gathers, a gradient dot grows as a mask with the UI inside, shrinks to the wordmark's dot, slides to its place, letters are revealed right to left, the mark draws in **on the right of the wordmark, aligned to the baseline**, then the promise and the call to action.
- **Show the result** before the peak. A film that ends on the button is unfinished.

## The sound in one screen (details in `references/sound-design.md`)

- Fast, tactile, in milliseconds, **no gaps, nothing scattered**. 12-20 accents per 10 s (typing excluded). Typing has real key and spacebar sounds.
- Every sound belongs to a picture event and is placed from the **same timeline**: clicks and taps start 10 ms before the press, pops land 20-30 ms after something appears, whooshes peak on the camera's arrival, risers end on the hit, dings ring on the reveal. Slow drifts get no sound.
- Rendered from code with earshot (no licences). Real-sounding UI, not synth bleeps. Pan with the motion. Never three at once; two sounds within 90 ms become one.
- Music 105-120 BPM, builds (sparse intro, lift on the hook's hit, breakdown, biggest section for the peak and end card), picture cut to its beat grid. Original bed or properly licensed track, logged.
- With a voice: voice on top, music ducked 8-12 dB, SFX down 5 dB while a word plays. Deliver **-14 LUFS, true peak at or below -1 dBTP**.

## Rules that never bend

- **Inspiration, never copies.** Reference films are for measuring. No footage, music, sounds, logos, layouts, typefaces, colours or copy from them, and they are never published.
- **Raw footage is never modified or deleted.** Every take is kept, failed ones included, with a note.
- **Draft first.** The final render at full resolution only after the draft is accepted.
- **Free tools only** unless the user says otherwise. Log every downloaded sound or track (source and licence) in `sfx/CREDITS.md`.
- **Do not publish a client's assets, names or data.** Use public information or invented sample content (the sample here is a fictional product).
- Change the **timeline**, never nudge rendered files: a change in `timeline.json` moves the picture and the sound together.
- Estimate the time up front and keep to it. The user's complaint to avoid: "you take too much time."

## Files

| Path | What |
|---|---|
| `references/workflow.md` | Phases, review loop, typical comments and fixes, edit-notes format |
| `references/editing-style.md` | The full house style with numbers |
| `references/sound-design.md` | SFX palette, placement rules, music, loudness |
| `references/voice-over.md` | Voice choice, mood dials, script rules, captions |
| `references/recording.md` | Folder layout, scripted recording, takes log, pitfalls |
| `references/stack.md` | Tools, versions, install, what each script does |
| `references/prompts.md` | The master prompt and the review-comment prompts |
| `scripts/` | `director.py`, `cursor.js`, `analyze_refs.py`, `sfx_designer.py`, `make_bed.py`, `vo_tts.py`, `master.py` |
| `templates/remotion/` | The film as code (one `timeline.json` drives it) |
| `templates/hyperframes-hook/` | The 3-second hook as HyperFrames pages |
| `samples/` | A rendered sample film (16:9 and 9:16), GIFs, sound map, storyboard |
