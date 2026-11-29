# Editing style: the house rules

Fast, tactile, music-led product films. Bright and calm to look at, quick and precise to hear. Built from measuring ten public SaaS launch films and reels (cuts, loudness, speech, frames) and from many review rounds of real edits. Numbers first, taste second.

**Rule: inspiration, never copies.** Take pacing, how attention is steered and how sound sits under the picture. Never take footage, music, sounds, logos, layouts, typefaces, colours or copy. Reference files stay in `references/` for analysis only and are never published.

## 1. What the references measure

| Reference (public film) | Format | Length | Shots | Median shot | Cuts/min | Voice | Loudness |
|---|---|---|---|---|---|---|---|
| **Primary: a big-company video-tool launch film** | 16:9 | 1:27 | 42 | **1.44 s** | 28 | none, music only | -17.9 LUFS |
| A notes-app AI launch film | 16:9 | 0:57 | 16 | 2.34 s | 16 | none | -22.3 |
| SaaS launch film A | 16:9 | 1:35 | 20 | 3.30 s | 12 | none | -9.9 |
| SaaS launch film B | 16:9 | 1:07 | 16 | 3.55 s | 13 | none | -10.6 |
| Logo / micro-ad | 16:9 | 0:20 | 9 | 1.67 s | 24 | none | -15.9 |
| Productivity-suite short | 1:1 | 0:15 | 5 | 3.00 s | 16 | 3 words | -12.1 |
| Motion ad | 9:16 | 0:15 | 4 | 2.60 s | 12 | VO, 219 wpm | -11.4 |
| Motion-designer reel | 9:16 | 1:22 | 48 | 1.35 s | 34 | dialogue | -9.5 |
| Studio reel A | 9:16 | 1:06 | 21 | 1.93 s | 18 | VO, 210 wpm | -14.5 |
| Studio reel B | 9:16 | 1:27 | 20 | 2.96 s | 13 | VO, 236 wpm | -12.6 |

What it says:
- **Launch films are music-led.** 6 of 10 have no voice. The story is carried by on-screen words, the UI and the music.
- **Short shots, accelerating.** The primary film holds one long opening shot (all motion inside), cuts every 1 to 4 s, and in its peak cuts **exactly every 1.0 s on the beat**.
- **Vertical reels with a voice talk fast** (210 to 236 words a minute) and keep an average shot under 2 s.

Measure your own references the same way: `scripts/analyze_refs.py` (cuts with `hyperframes measure cuts`, loudness with ffmpeg EBU R128, speech with faster-whisper, overview frames with `hyperframes measure frames`).

## 2. Pacing and shot length (targets)

| | Horizontal 1920x1080 | Vertical 1080x1920 |
|---|---|---|
| Length | 75 to 100 s (a short teaser: 15 to 20 s) | 30 to 45 s (a short teaser: 15 s) |
| Median shot | 2.0 s (UI moments may hold 3 to 5 s while something visibly moves) | 1.4 s |
| Longest still moment | 1.5 s with nothing moving; then it must move, zoom or cut | 1.0 s |
| Structure | hook (0-3 s), problem in words (3-8), 4 to 6 product beats, peak montage on the beat, end card | hook, 3 beats, end card |
| Peak | a 6 to 10 s montage cutting every 0.5 to 1.0 s on the beat, just before the end card | a 3 to 5 s montage |

Real waits (a model "thinking", a progress bar, a fast-forward) are **sped up 4 to 12x with a speed ramp** (ease in and out), never jump-cut mid-motion. Show the factor in a small chip ("4x"). Each product beat is one idea: say it in words, show it in the UI, move on.

**Speed is the brief.** If a draft feels slow, cut seconds, not frames: remove repeated actions, shorten holds, raise the speed ramps. When asked for an estimate, give it up front and keep to it.

## 3. Cuts and transitions

Transitions are **motivated by motion**. Almost no dissolves, almost no hard cuts between unrelated frames.
1. **Match-move:** the element we are looking at (a chip, a button, a card) scales up or travels and *becomes* the next shot.
2. **Type-on to cut:** a text cursor blinks, words type in, the cut lands on the last letter.
3. **Colour-wipe:** a soft gradient shape sweeps across and reveals the next shot.
4. **Push / slide:** the frame slides out on one axis while the next slides in, with motion blur on the fastest frames.
5. **Hard cut on the beat:** only in the peak montage and on the end card.

Easing: fast out, slow in (cubic or expo out, 350-600 ms for moves, 200-300 ms for pops). Things settle; nothing bounces more than a 4-6 % overshoot.

## 4. Text and captions

If there is no narration the film speaks through **on-screen text**.
- **Kinetic headline (hook, section titles):** large, centred, sentence case, on a clean light field. 96-140 px at 1080p horizontal, 110-150 px vertical. Semibold, tight tracking (-2 %). One or two words in the **accent colour**.
- **Inline UI in the sentence:** a real UI chip from the product sits inside the headline like a word.
- **Callouts during UI moments:** 2 to 6 words in a rounded pill with a soft shadow, placed in empty space near the action, **never over it**. 40-48 px horizontal, 52-60 px vertical. Pop in with scale 0.92 to 1 and a 6 px rise in 250 ms; leave with a 150 ms fade.
- **Word-by-word reveal** for statements: each word fades and rises 8 px, 60-90 ms apart; the key word last and in the accent colour.
- **With narration:** burned-in captions, 2 lines max, 48 px horizontal / 64 px vertical, white on a soft dark pill (horizontal) or bold dark text on light (vertical), lower third (horizontal) / just below centre (vertical), the spoken key word in the accent colour. Transcribe locally with Whisper (large-v3 for Arabic dialects) and save .srt/.vtt next to the export.
- **Arabic and right-to-left:** use a real Arabic face (IBM Plex Sans Arabic), right-aligned, Western numerals unless told otherwise. Never reverse letters by hand.

## 5. Motion-graphics patterns

- **Light, airy field:** white to pale lavender with large blurred colour glows drifting slowly. Indigo and violet with a touch of coral.
- **Floating UI:** product panels lifted off the page as cards with large soft shadows, sometimes tilted 8-15 degrees in 3D, drifting 1-2 % while held.
- **Extreme macro on one control:** a single button or chip filling half the frame. Use it for the key buttons (Create, Produce, Approve, Play).
- **Typing as a beat:** a big text cursor, then words type in. Use it for the prompt.
- **Cards fanning out:** many outputs arrive as a grid or stack that fans out.
- **Counters:** numbers count up (credits, reach, hours saved).
- **End card:** wordmark on a clean field, a one-line promise and a call to action, holding 2 to 3 s.

## 6. Cursor, clicks and UI zooms

- **The cursor is a character.** Keep the recorded cursor, enlarged 1.5-2x during zoom-ins so it stays readable.
- **Click highlight:** a ring that expands from the click point (0.6x to 1.6x, 300 ms, fading) in the accent colour, plus a 3 % scale "press" on the clicked control. Sound: a soft tap that leads the frame.
- **Zoom in before the click, not after.** Arrive at 1.6-2.4x on the target 300-500 ms before the click, hold through the result, then ease out to the wide view. Max zoom 2.4x on a 1920x1200 master.
- **Never click the same control twice in a row, never toggle back and forth** (on, off, on). Every click in the footage must be one the viewer needs. A back-and-forth click in a draft is a defect.
- **Never zoom on every click.** Zoom where the viewer would lose the action (small chips, a dock, node buttons); keep the wide view where the whole screen building up is the point.
- **Typing steps zoom on the writing bar itself**, not the whole screen: the camera moves smoothly left to right, zooms in with the cursor, then the cursor clicks Continue.
- **Question steps:** the camera follows each question, shows the choice being made, then goes to the final button.
- **Camera moves are eased and slower than cuts:** 600-900 ms, cubic in-out, a slight 2 % overshoot only on the arrival of a big reveal. Smooth the keyframes (a short Gaussian average over time) so the camera never snaps.
- **Always show the result.** A walkthrough that ends at the button is unfinished: show the output (counter, cards, results) before the peak.

## 7. Colour and mood

Bright, calm, confident. Light backgrounds, one accent family (indigo to violet), a coral dot as the signature. The client's own colours only inside their creatives. A darker frame is allowed **once**, at the peak, for contrast. No grain, no heavy grades; a very light vignette on floating UI only.

## 8. The hook (first 3 seconds)

Four ways the references hook: a word typing on a blank field, a bold statement over a colour field, the finished result shown first, or a question.

**House hook:** 0.0-0.6 s a blinking cursor (the brand dot) on a light field; 0.6-1.8 s the request types in fast; 1.8-3.0 s the canvas explodes out of the text, cards fan into view on a riser that lands on a soft hit at 3.0 s. The viewer sees the promise (one sentence in, a whole result out) before any explanation.

## 9. Logo motion (opening and end card)

The opening and the end card use the same dot: the blinking cursor of the hook is the brand dot, so the film opens and closes on the mark.
1. The last product shot gathers into a tight cluster (300 ms).
2. A large gradient **dot** grows over the cluster as a circular mask with the UI visible inside it (350 ms), then shrinks to the wordmark's dot size and fills solid (400 ms).
3. The dot slides to its place and the letters are revealed **right to left** from behind it, as if the dot drew them, with light motion blur on the first frames (450 ms).
4. The mark (the symbol) draws in on the **right** of the wordmark, optically aligned to the baseline and x-height, **not** to the cap-top (a mark that floats high next to the letters looks tiny and wrong).
5. A one-line promise fades up, then the call to action, 300 ms apart. Hold 2.0-2.5 s on a soft light field with one slow glow.

Sound for it: a short rising swell into step 2, a soft low hit as the dot lands, the logo sting as the letters complete.

## 10. Vertical (9:16) rules

- **Reframe, don't letterbox:** crop to the active area at 1.2-1.6x (the click log says where), keeping the cursor and the control inside the centre 80 %.
- Wide canvas moments that cannot be cropped: put the 16:9 shot in the middle band and fill above and below with a blurred, enlarged copy of the same shot; titles sit in the top band.
- Text is larger, shots shorter, and the safe zone keeps the top 12 % and bottom 20 % clear of key content (platform UI).

## 11. When a scene is weak, rebuild it

If recorded footage cannot be made smooth (jerky frames, a clumsy sequence, too much on screen), **re-create the scene in Remotion**: a simple, flowy, glassy mock of the same UI with a professional cursor path and clicks, driven by the same timeline as the sound. This is faster and cleaner than fighting the recording, and the sample film in `samples/` is built exactly this way.
