# Voice-over and captions

Most launch films are **music-led with no voice** (6 of 10 measured). Add a voice only when it earns its place, and then make it sound like a person who is excited about the product, not a screen reader.

## Pick the voice by listening

1. Render the hook line in 6-8 candidate voices (`scripts/vo_tts.py` with a jobs file) and compare them side by side.
2. Choose by the platform's norm: warm, energetic, close-mic'd English; slightly fast. Reels with a voice run **210 to 236 words a minute**.
3. Realistic English beats a multilingual model's English. The first attempt used a multilingual TTS and was rejected; an English-first model (Chatterbox, MIT) was kept.

## Tune it to the film's feeling

Chatterbox has two dials, plus speed:

| Mood | exaggeration | cfg_weight | Use |
|---|---|---|---|
| calm | 0.40 | 0.50 | explainers, walkthroughs |
| confident | 0.55 | 0.42 | B2B launch |
| **energetic** | **0.68** | **0.33** | **reels, product films (the house default)** |
| hype | 0.85 | 0.28 | teasers, countdowns |

`exaggeration` = emotion intensity (0.25 flat to 1.0 dramatic). `cfg_weight` = how closely it follows the reference voice (lower = faster, livelier pacing). Speed 1.05 on top. Pass a 10-second clean reference clip as `audio_prompt` to choose a voice; keep a seed per line (`seed`) so a line sounds the same on every re-render.

## Script rules

- One idea per line, 4-9 words, verbs first: "One sentence in." "A whole result out." "It asks only what it still needs."
- Every line has a slot: `at` (a scene id) and `offset` (seconds into it). The builder fits each line to the time the cut allows (speed it up to 1.15x at most, otherwise shorten the line).
- Mark **key words** per line; they become the accent-coloured words in the captions.
- No narration over the hook's typing: the typing sound is the voice there.

## Captions

- Transcribe the final voice with faster-whisper (`word_timestamps=True`) for word timing; the captions come from the **script**, the timing from the transcript.
- Style and placement: editing-style.md section 4. Save `.srt` and `.vtt` next to the export.
- For Arabic, use `large-v3`, the real dialect in the captions, IBM Plex Sans Arabic, right-aligned.

## Mixing

Voice on top at all times; music ducked 8-12 dB by sidechain (`scripts/master.py --vo`); SFX drop 5 dB while a word plays (`captions.json` next to the timeline makes `sfx_designer.py` do it). Effects only where the voice pauses.

## Sample job file (`jobs.json` for `scripts/vo_tts.py`)

```json
[
  {"text": "One sentence in.",       "out": "vo_lines/01.wav", "exaggeration": 0.68, "cfg_weight": 0.33, "seed": 7},
  {"text": "A whole result out.",    "out": "vo_lines/02.wav", "exaggeration": 0.68, "cfg_weight": 0.33, "seed": 7},
  {"text": "Meet Kettle.",           "out": "vo_lines/03.wav", "exaggeration": 0.75, "cfg_weight": 0.30, "seed": 7}
]
```
