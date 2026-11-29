# The stack

Everything is free or open source, runs on one Windows, macOS or Linux laptop, and was used to make a real 65-second launch film plus its vertical cut in about a day. Versions are the ones that worked together (checked November 2026).

| Job | Tool | Version | Why this one |
|---|---|---|---|
| **Scripted, repeatable recording** | [Playwright](https://playwright.dev) (Python) + an installed Chrome or Edge | 1.65.1 | Real mouse and keyboard events, the same take every time, no browser download (`channel="msedge"`) |
| **Frame capture** | Chrome DevTools screencast, piped to FFmpeg | n/a | Lossless PNG frames with timestamps at about 94 fps at 1080p; beats Playwright's own recorder (VP9, 25 fps) and OBS |
| **Cut, encode, probe, loudness** | [FFmpeg](https://ffmpeg.org) 7.x (x264, ProRes, loudnorm, sidechaincompress, ebur128) | 7.1 | One tool for everything that touches pixels or audio. Remotion also ships one in `@remotion/compositor-*` |
| **Picture: the edit** | [Remotion](https://www.remotion.dev) (video as React) | 4.0.543 | Camera, cursor, callouts, captions and end card as code, driven by one `timeline.json` |
| **Picture: hook and motion graphics** | [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML + GSAP, rendered to video) | 0.9.39 | A 3-second hook is a small HTML page with a GSAP timeline; `hyperframes measure cuts/frames` also analyses reference films |
| **Transcription, subtitles, speech timing** | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (`small` for analysis, `large-v3` for Arabic dialects) | 1.2.1 (with `av==15.1.0`) | Local, free, word timestamps for kinetic captions |
| **Reference download** | [yt-dlp](https://github.com/yt-dlp/yt-dlp) | current | For analysis only; references are never published or reused |
| **Sound effects** | [earshot](https://github.com/Leonxlnx/earshot) (MIT): a bank of sounds rendered from code, plus a loudness/placement toolkit | 0.4.1 | No licences, no downloads; fitted clicks and keys are CC0-derived |
| **Voice-over (optional)** | [Chatterbox](https://github.com/resemble-ai/chatterbox) TTS (Resemble AI, MIT) on the GPU | 0.1.x | Realistic English, emotion dial, optional 10 s reference voice; adds an inaudible watermark |
| **Music** | An original synthesized bed (`scripts/make_bed.py`) or a properly licensed track (e.g. Pixabay Content License; log it) | n/a | Never a reference film's track |
| **Optional: generated B-roll, reels, thumbnails** | Higgsfield (image and video generation) | n/a | Only where a shot cannot be recorded or built in Remotion |
| **Fonts** | IBM Plex Sans (+ Arabic) from `@fontsource`, SIL OFL | 5.3.0 | Local files: renders never wait on the network |

## Install (one time)

```powershell
# Python 3.12 venv for the recording and analysis tools
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt        # faster-whisper, av, playwright, yt-dlp
winget install Gyan.FFmpeg                           # or: brew install ffmpeg / apt install ffmpeg
uv tool install earshot                              # sound bank (use its Python for scripts/sfx_designer.py)

# the Remotion + HyperFrames project
Copy-Item -Recurse templates\remotion edit
cd edit; npm install
$env:REMOTION_BROWSER = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"   # optional, skips a browser download
```

`requirements.txt` in this repo lists the Python side. Verify each tool with one small test before building anything (Phase 1 of the workflow): render a 3-second Remotion clip, `ffmpeg -version`, transcribe a short sample, `yt-dlp --version`, record a 5-second capture.

## Choices that were measured, not guessed

- **Recorder:** headless Edge at 1536x960 CSS px, device scale 1.25, is exactly a 1920x1200 laptop screen at 125 % scaling. A real `--force-device-scale-factor` is required; Playwright's emulated scale does not deliver device pixels (take 1 of the real project failed for exactly this reason). Measured: about 41 ms per 2x PNG frame; the DevTools screencast reached about 94 fps at 1080p. Playwright's recorder (VP9 realtime, 25 fps) and OBS (ties up the laptop) were rejected.
- **Frames:** PNG is lossless but delivers about 27 fresh frames per second in motion; JPEG quality 100 delivers about 32. For smooth UI motion prefer JPEG q100 and rebuild weak scenes in Remotion (editing-style.md section 11).
- **Render in two passes:** drafts at 30 fps and half scale (`--scale=0.5 --crf=28 --props='{"fps":30}'`), the final at 60 fps and CRF 16. Never render the final before the draft is approved.
- **Loudness:** two-pass `loudnorm` to -14 LUFS integrated, true peak targeted at -1.5 dBTP so the AAC encode stays at or below -1 dBTP.
- **Windows notes:** put big caches (`pip`, `npm`, Hugging Face) on a drive with space; keep shell commands short; Remotion on Windows needs Chrome or Edge or its own browser download.

## What each script does

| Script | Does |
|---|---|
| `scripts/director.py` | Records a web app from a `flow.json`, writes the raw take and the click log |
| `scripts/cursor.js` | Draws a visible cursor and a click ripple in the page (injected by the director) |
| `scripts/analyze_refs.py` | Measures reference films: cuts, shot lengths, loudness, speech, frame sheets |
| `scripts/sfx_designer.py` | Turns `timeline.json` into a sound map and an SFX stem with earshot |
| `scripts/make_bed.py` | Synthesizes an original music bed that follows the film's structure |
| `scripts/vo_tts.py` | Batch voice-over with Chatterbox (model loaded once) |
| `scripts/master.py` | Mixes music + voice + SFX, ducks, normalises to -14 LUFS, muxes onto the picture |
| `templates/remotion/` | The film as code: camera, cursor, callouts, hook, title, montage, end card |
| `templates/hyperframes-hook/` | The 3-second hook as a HyperFrames page generated by `make.py` |
