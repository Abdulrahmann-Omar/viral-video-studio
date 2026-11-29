# Prompt library (the way the author talks to the video assistant)

Short, direct, specific, times and numbers included. Copy, then replace the angle-bracket parts.

## 1. The master prompt (phased, stop-and-report)

```
You are my video production assistant. Work through the phases below in order, and stop to report after each phase before moving on.

PROJECT STRUCTURE
Make sure these folders exist in the project root (create any that are missing):
- raw-footage/   → every unedited recording, never modified or deleted
- references/    → reference videos and links, for inspiration only
- exports/       → final rendered videos
Name every file with a date and short description, e.g. raw-footage/<date>_full-demo_take1.mp4.

PHASE 1: SETUP & VERIFY TOOLS
Install and verify these tools using the right method for my OS. Check whether each one is already installed before installing:
- Remotion (video built with React)
- HyperFrames (motion graphics)
- FFmpeg (screen capture, cutting, encoding, export)
- Whisper (transcription/subtitles, Arabic supported)
- yt-dlp (downloading reference videos)
- Playwright (only if the demo is a web app, for scripted, repeatable recordings)
Run a small test for each: render a 3-second Remotion clip, run ffmpeg -version, transcribe a short sample with Whisper, run yt-dlp --version, and record a 5-second test screen capture with FFmpeg into raw-footage/.
Finish with a short report: what was installed, versions, and anything that needs my action.

PHASE 2: RECORD THE RAW DEMO
Capture the full demo as raw footage. Everything must be recorded:
- The entire demo from start to finish, played through completely
- Every click, hover, keystroke, scroll, page transition and loading state
- Mouse cursor visible, with click positions logged (timestamp + x/y) to raw-footage/<name>_clicks.json so I can add click highlights and zooms later
- Record at the screen's native resolution, at least 30 fps (60 preferred), using a lossless or high-quality codec
- If I'm narrating, record microphone audio on a separate track; also save system audio if the demo has sound
- If the demo is a web app, use Playwright to script the flow so it can be re-recorded identically if needed
Save every take in raw-footage/, including failed or partial ones. Never overwrite or delete raw files. After recording, list every file with its duration, resolution, fps and audio tracks, and confirm the full demo was captured without missing sections.

PHASE 3: BUILD MY STYLE GUIDE FROM REFERENCES
Search for well-made reference videos that match this type of demo (product demos, app walkthroughs, SaaS launch videos), suggest a shortlist with links, and wait for my approval. Then download the approved ones with yt-dlp into references/, along with any links I give you.
Analyze each video using ffmpeg and Whisper to inspect pacing, cuts, captions, music and on-screen text. Build STYLE.md covering:
- Average shot length and pacing
- Cut types and transitions
- Caption style (font feel, size, position, highlight colors)
- Motion-graphics and text-animation patterns
- How cursor, clicks and UI zooms are emphasized
- Music energy and how it sits under the voice
- Color and overall mood
- Hook structure in the first 3 seconds
Important rule: take inspiration and do NOT copy. Never reuse their footage, music, logos or exact designs. Extract the principles so my edits feel like my own. From now on, apply STYLE.md to every edit.

FREE SUBTITLES & SFX (no paid tools or services)
- Transcribe locally with Whisper (use large-v3 for Arabic dialects), save the .srt/.vtt files next to the export, and burn captions in with Remotion or FFmpeg.
- Build an SFX kit in a new folder sfx/:
  • First, synthesize UI sounds with FFmpeg/SoX/Python: mouse clicks, soft pops for callouts, whooshes for transitions and zooms, a light typing sound, and a short riser for the hook. Keep them subtle and consistent with STYLE.md.
  • Only if a sound can't be synthesized well, use free libraries (Pixabay, Mixkit, or CC0 sounds from Freesound). Log every downloaded sound's source and license in sfx/CREDITS.md.
- Use the click log from Phase 2 to place click sounds exactly on each click, and sync whooshes to zooms and transitions.
- Mix SFX under the voice and music so they support the edit without being distracting, then normalize the final mix to about -14 LUFS.

PHASE 4: EDIT THE PROFESSIONAL VIDEO
Edit the newest recording in raw-footage/ following STYLE.md, using Remotion and HyperFrames for composition and motion graphics and FFmpeg for cutting and encoding:
1) Cut dead time: long loading screens, idle cursor moments, mistakes, silences, repeated or false starts, keeping natural breathing room. Speed up unavoidable waits instead of cutting them abruptly.
2) Use the click log to add subtle click highlights and smooth zoom-ins on the area being used, only where it helps the viewer follow along.
3) If there's narration: transcribe with Whisper and add burned-in captions in the same spoken language and dialect, styled per STYLE.md, with key words highlighted. If there's no narration: add short on-screen text callouts explaining each step.
4) Add a strong 3-second hook at the start and a clear ending (product name / call to action).
5) Add royalty-free or properly licensed background music that matches the mood, ducked under the voice so speech stays clear, and normalize final loudness to about -14 LUFS.
6) Export to exports/:
   - Horizontal 1920x1080 MP4 (main version)
   - Vertical 1080x1920 MP4 (reframed with smart crops/zooms so the UI stays readable)
Finally, summarize everything you changed, with timestamps, so I can request edits (for example: "make the opening title bigger" or "slow down the zoom at 0:42").
```

## 2. Starting from this skill (shorter)

```
Use the viral-video-studio skill. Product: <name>, <one line>. Demo: <url or path>. Audience: <who>. Formats: 16:9 and 9:16.
Primary reference: <link>. Skip Phase 3 questions if references/ already has a STYLE.md.
Draft first (half resolution, 30 fps) and stop for my comments; the final only after I accept.
```

## 3. Reference search

```
Search for viral motion-graphics reels and SaaS walkthroughs that match <the product's> style. Shortlist 8-10 with links, length, format and one line on why each is worth measuring. Wait for my approval. Stress on <link>: treat it as the primary reference.
```

## 4. Review comments (the author's voice, by time)

```
At 0:10 you click on <control> and click again on it. This is not acceptable, remove the repeat.
The writing step should show the writing bar, like the primary reference, not the whole screen.
The camera should move smoothly from left to right and zoom in with the cursor, then click Continue. Then the question part: the camera moves to each question, shows the choosing, then clicks <Build>.
Also show the results at the end of the video.
For the scenes from 0:06 to 0:16, fake this scene with Remotion: professional, simple, flowy, glassy and smooth, with professional cursor movements and clicks.
There are a lot of gaps in the SFX, the sounds are scattered and have a lot of silence. It should be fast, viral, with millisecond movements.
Fix the SFX, use earshot to hear it and add suggestions. Some effects do not match the timeline, some are not well chosen, and we need tech types too (typing).
The logo should be on the right of the wordmark, not on the left. The mark is too high, lower it to match the baseline.
Estimate the time to finish. You take too much time.
Is there a professional, realistic English voice-over? Suggest repos. Which one is used in marketing SaaS reels? Use it, tuned to the video's feeling and speed.
First render is only to show me what is done. I will comment until it is the most professional, fast reel. After I accept, make the final render at full resolution. Deal?
```

## 5. Creative prompts the skill uses to write content

**Hook (first 3 s):**
```
Write 5 hooks for <product>, each as: typed request (6-9 words), the result that fans out of it (three named cards with a 2-3 word tag each), and the one-line promise. The request must read like something a real user would type. No adjectives like "powerful" or "seamless".
```

**Title and callouts:**
```
For each product beat write one callout of 2-6 words. Verb or result first ("Notes in seconds", "Tasks, owners, dates"). No full stops, no questions. Then write the 2-line title that follows the hook: line 1 two words, line 2 three words with one key word.
```

**Voice-over (if wanted):**
```
Write the voice-over as lines of 4-9 words, one idea each, 210-230 words a minute overall. For each line give: the scene id, the offset in seconds, and the key word to accent in the caption. No line over the hook's typing.
```

**Peak montage:**
```
Give 6 one-word beats for a 3-second montage cutting every 0.5 s at 120 BPM. Each word is a real output or benefit of the product, ending with a full stop in the accent colour.
```

**Sound map review:**
```
Render the SFX table. For every row name the picture event it belongs to. List any gap longer than 0.8 s, any two sounds closer than 90 ms, any whoosh without camera movement, and the accents per 10 s. Propose fixes in the timeline, not in the audio files.
```

**One-shot viral reel (when speed matters most):**
```
Make a 15 s vertical reel for <product>: hook (typing, cards fan, riser into a hit at 3.0 s), two product beats with callouts, a 2 s montage on the beat, end card with the dot-to-wordmark logo motion. Music-led, no voice, -14 LUFS. Render a half-resolution draft first and stop.
```
