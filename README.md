# Viral Video Studio

A Claude skill that makes **fast, music-led viral product videos and reels** end to end, with a free stack and a house editing style: scripted recording with a click log, measured references, a 3-second hook, camera zooms and cursor, a peak montage on the beat, dot-to-wordmark logo motion, tactile sound design placed from one timeline, loudness mastering and a draft-then-final review loop. 16:9 and 9:16.

<p>
  <img src="samples/gifs/full-16x9.gif" alt="Sample film, 16:9" width="560">
  <img src="samples/gifs/full-9x16.gif" alt="Sample film, 9:16" width="150">
</p>

*The sample film (a fictional product) built entirely with this skill. [Full-quality MP4s with sound](samples/), [scene-by-scene GIFs, edit notes, sound map and generated concepts](samples/SAMPLES.md).*

## What is inside

| | |
|---|---|
| [`SKILL.md`](SKILL.md) | The skill: the workflow, the style and the sound on one screen, the rules that never bend |
| [`references/`](references/) | `workflow` (phases, review loop), `editing-style` (the full house style with numbers), `sound-design`, `voice-over`, `recording`, `stack`, `prompts` |
| [`scripts/`](scripts/) | `director.py` (Playwright recorder + click log), `cursor.js`, `analyze_refs.py`, `sfx_designer.py`, `make_bed.py`, `vo_tts.py`, `master.py` |
| [`templates/remotion/`](templates/remotion/) | The film as code. One `timeline.json` drives the picture and the sound |
| [`templates/hyperframes-hook/`](templates/hyperframes-hook/) | The 3-second hook as HyperFrames pages |
| [`samples/`](samples/SAMPLES.md) | Rendered sample film in both formats, GIFs, storyboard, sound map, edit notes, three more generated concepts |

## The stack

Playwright + an installed Chrome/Edge (scripted capture) · FFmpeg (encode, loudness) · **Remotion** (the edit as React) · **HyperFrames** (HTML + GSAP motion graphics) · faster-whisper (captions, reference analysis) · yt-dlp (references, analysis only) · **earshot** (sound effects rendered from code, MIT) · Chatterbox TTS (optional voice, MIT) · IBM Plex Sans (OFL). Versions and install in [`references/stack.md`](references/stack.md).

## Install it as a Claude Code skill

```powershell
git clone https://github.com/Abdulrahmann-Omar/viral-video-studio "$env:USERPROFILE\.claude\skills\viral-video-studio"
```

Then ask for it by what you want: *"Make a viral 15 s vertical reel for my app, here is the demo URL"*, *"re-time the zoom at 0:31"*, *"fix the SFX, they are scattered"*. The prompts that reproduce the workflow are in [`references/prompts.md`](references/prompts.md).

## Try the sample

```powershell
Copy-Item -Recurse templates\remotion edit
cd edit; npm install
npm run draft            # half resolution, 30 fps
npm run still            # one frame: npx remotion still src/index.ts Film-16x9 out/s.png --frame=450
```

Change a time in `edit/src/timeline.json` and the click, its zoom and its sound all move together.

## The style, in six lines

1. Music-led. Words on screen, UI and music carry the story; a voice only when it earns its place.
2. Hook in 3 seconds: a blinking dot, the request types in, cards fan out, a riser lands on a hit.
3. Median shot 2.0 s (1.4 s vertical), nothing still over 1.5 s, waits speed-ramped, transitions motivated by motion.
4. Zoom in before the click, one click per control, the cursor is a character, always show the result.
5. Sound: fast, tactile, no gaps, every sound on a picture event, typing has keys; -14 LUFS, true peak at or below -1 dBTP.
6. Draft first, final only after approval; change the timeline, never nudge rendered files.

## Rules

Inspiration, never copies: reference films are measured, never reused or published. Raw footage is never modified. Free tools only unless told otherwise; every downloaded sound or track is logged with its licence. No client assets or names: the sample is a fictional product.

## Licence

MIT for the code, scripts and documentation. The sample film and GIFs are CC0. IBM Plex Sans is under the SIL Open Font License; earshot and Chatterbox are MIT; Remotion has its own [licence terms](https://www.remotion.dev/docs/license) (a company licence may be needed).
