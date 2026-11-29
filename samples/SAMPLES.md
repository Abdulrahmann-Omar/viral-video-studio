# Samples

Everything on this page was generated with the skill. The product is **fictional** ("Kettle", an AI meeting-notes app) so nothing here belongs to a client; the names, people and numbers in the film are invented.

| | |
|---|---|
| Film | 18 s, 60 fps, music-led, no voice |
| Formats | [16:9, 1920x1080](kettle-sample_16x9_1080p60.mp4) and [9:16, 1080x1920](kettle-sample_9x16_1080x1920p60.mp4) |
| Picture | Remotion, one [`timeline.json`](../templates/remotion/src/timeline.json) drives everything (scene times, camera keyframes, cursor path, clicks, callouts) |
| Sound | 67 sounds from earshot placed from the same timeline, an original synthesized music bed (120 BPM), no licences needed |
| Master | -14.4 LUFS integrated, true peak -1.0 dBTP, AAC 320 k |
| Render | draft pass first (half resolution, 30 fps), final at 1080p60 CRF 20 |

## The whole film

<p>
  <img src="gifs/full-16x9.gif" alt="Sample film, 16:9" width="560">
  <img src="gifs/full-9x16.gif" alt="Sample film, 9:16" width="150">
</p>

GIFs are silent and 12 fps. The MP4s above have the sound.

## Scene by scene

### 1. The hook (0:00-0:03)

The brand dot blinks as a cursor, the request types in, it lifts into a chip, three finished cards fan out, a riser ends on a soft hit at 3.0 s. Built twice: as a Remotion scene (the one in the film) and as a **HyperFrames** page (`templates/hyperframes-hook`, below), which is the lighter way to make a 3-second motion-graphics hook.

<p>
  <img src="gifs/1-hook.gif" alt="Hook, Remotion" width="400">
  <img src="gifs/hyperframes-hook.gif" alt="Hook, HyperFrames" width="400">
</p>

### 2. Product beats with camera, cursor and callouts (0:05-0:11)

A floating glassy window glides in. The camera zooms onto the writing bar **before** the click (arrives 300-500 ms ahead), holds while the prompt types, eases to a macro on the button, clicks once, then follows the results as notes and tasks arrive and a counter ticks up. Callouts pop in 250 ms in empty space, never over the action. A "4x" chip marks the sped-up wait. One click per control, no back-and-forth.

<p><img src="gifs/2-product-beats.gif" alt="Product beats" width="560"></p>

### 3. Peak montage on the beat (0:11-0:14)

Six hard cuts of exactly 0.5 s at 120 BPM, on the one dark field, with a swell peaking just before the first hit and a punch on every cut.

<p><img src="gifs/3-peak-montage.gif" alt="Peak montage" width="560"></p>

### 4. Logo motion and end card (0:14-0:18)

The UI gathers inside a growing gradient dot (mask), the dot shrinks to the wordmark's dot size and lands, the letters are revealed right to left, the mark draws in on the **right** of the wordmark on the baseline, then the promise and the call to action, held 2 s.

<p><img src="gifs/4-logo-end-card.gif" alt="Logo motion and end card" width="560"></p>

## Storyboard

<img src="storyboard.png" alt="Storyboard of the sample film, nine frames" width="760">

## Edit notes (the format to ask for changes by time)

| Time | What | Notes |
|---|---|---|
| 0:00.00-0:03.00 | **Hook** | Brand dot blinks as a cursor, "Summarize Monday's design review" types itself (26 letters per second), becomes a chip, three cards fan out; riser into a hit at 0:03.00 |
| 0:03.00-0:05.50 | **Title** | "One click." then "The whole follow-up." word by word, key word in the accent colour |
| 0:05.30-0:05.95 | Window in | Floating card tilts in (rotateX 9 degrees to 0), glides up 50 px |
| 0:05.95-0:07.05 | **Prompt bar** · callout "Say it in your own words" | Camera 1.65x on the writing bar; click at 0:06.10; typing 0:06.20-0:07.05 |
| 0:07.05-0:07.90 | **Macro on the button** | Camera 2.4x arrives 0:07.30; click "Summarize" at 0:07.50 (ring + 5 % press); "4x" chip 0:07.55-0:07.95 |
| 0:08.00-0:09.00 | **Notes** · callout "Notes in seconds" | Camera 1.45x on the summary; bullets at 0:08.00, 0:08.30, 0:08.60 |
| 0:08.95-0:10.50 | **Tasks** · callout "Tasks, owners, dates" | Camera 1.45x on the tasks; cards land 0:08.95, 0:09.10, 0:09.25; counter 0:09.80-0:10.60 (1h 12m saved) |
| 0:10.30-0:11.00 | Wide | Camera eases back to 1.0x; window leaves on the cut |
| 0:11.00-0:14.00 | **Peak montage** | 6 cuts of 0.5 s on the beat: Notes, Tasks, Owners, Dates, Recap, Sent |
| 0:14.00-0:18.00 | **End card** | Dot grows (0:14.00), shrinks and lands (0:14.75), letters right to left (0:15.00), mark draws in on the right (0:15.45), tagline 0:16.00, call to action 0:16.30 |

Vertical uses the same timeline: the window sits in the middle band, zooms are 55 % as strong (the frame is already narrow), callouts and the speed chip move into the safe zone (top 12 % and bottom 20 % clear).

## Sound

[`sfx_table.md`](sfx_table.md) lists every sound with time, event, sound id, level and pan; [`sfx_map.json`](sfx_map.json) is the same as data.

- **67 sounds**, 20.6 accents per 10 s (typing excluded). A 15-20 s teaser is denser than a long film (the 65 s film this style came from runs at 12 per 10 s).
- Typing has real keys on every other letter and the spacebar on each gap, in the hook and in the prompt bar.
- Clicks lead the frame by 10 ms, pops follow an appearing element by 20-30 ms, whips peak on the camera's arrival, the riser ends on the hit.
- The first montage hit is preceded by a swell that peaks 0.1 s earlier, so the hit is heard clean.

| Moment | Event | Sound |
|---|---|---|
| 0:03.00 | riser ends on the hit | `riser/build` + `cut_hit/punch` |
| 0:06.10 | click: prompt bar | `pro_click/mouse` |
| 0:07.50 | click: Summarize | `fit/click/floss_lid` |
| 0:10.60 | counter done | `notify/mid_tine` |
| 0:11.00-0:13.50 | six cuts on the beat | `cut_hit/punch` |
| 0:14.75 | the dot lands | `pro_sub_drop/soft` |
| 0:15.45 | logo sting | `logo_sting/soft_bloom` |

## Generated content: three more concepts

Each is the output of the prompts in [`references/prompts.md`](../references/prompts.md) for an invented product. Same style rules, different story.

### A. 15 s vertical teaser, "Kettle"

| Time | Beat |
|---|---|
| 0:00-0:03 | **Hook.** Typed: "Summarize Monday's design review". Cards: Summary (5 points), Tasks (4 owners), Recap (ready to send). Riser to a hit at 3.0 |
| 0:03-0:09 | Beat 1: zoom on the bar, click once, bullets arrive. Callout "Notes in seconds". Beat 2: tasks land. Callout "Tasks, owners, dates" |
| 0:09-0:12 | **Montage**, 6 cuts of 0.5 s: Notes. Tasks. Owners. Dates. Recap. Sent. |
| 0:12-0:15 | **End card.** Dot to wordmark, "One click. The whole follow-up." |

### B. 30 s vertical launch, "Tidepool" (an invented budgeting app)

| Time | Beat |
|---|---|
| 0:00-0:03 | **Hook.** Typed: "Where did my money go in October". Cards: Spend (by category), Surprises (3 found), Plan (next month) |
| 0:03-0:05 | Title: "Ask your money." / "Get *answers*." |
| 0:05-0:12 | Beat 1: bar zoom, click, a donut chart draws in (callout "Every category, sorted") |
| 0:12-0:18 | Beat 2: three "surprise" cards slide in with counters (callout "Fees you forgot about") |
| 0:18-0:22 | Beat 3: a slider moves, the next-month plan reflows (callout "A plan that adjusts") |
| 0:22-0:26 | **Montage**, 8 cuts of 0.5 s: Rent. Food. Travel. Fees. Save. Plan. Done. Go. |
| 0:26-0:30 | **End card.** Dot to wordmark "tidepool.", "Know where it goes." |

### C. 60 s horizontal walkthrough, "Plumb" (an invented open-source CLI)

| Time | Beat |
|---|---|
| 0:00-0:03 | **Hook.** A terminal line types: `plumb run deploy.yml`. Cards: Plan, Diff, Rollback |
| 0:03-0:08 | Title: "Pipelines that explain themselves." |
| 0:08-0:50 | Six beats of 5-8 s each (init, run, a failing step with a speed-ramped wait at 6x, the diff view, rollback, the report). Every beat: one idea, one callout of 2-6 words, one click per control |
| 0:50-0:56 | **Montage**, 7 cuts of 0.86 s: Init. Run. Diff. Fix. Roll back. Report. Ship. |
| 0:56-1:00 | **End card.** Dot to wordmark, `npm i -g plumb`, a star-us call to action |

## Voice-over sample (not rendered in this film)

The sample is music-led. If a voice were added, this is the script and the job file the skill would use (`scripts/vo_tts.py`, the "energetic" mood). Lines are slotted by scene id and offset; key words become the accent words in the captions.

```json
[
  {"at": "hook",    "offset": 0.25, "text": "One sentence in.",              "key": ["sentence"]},
  {"at": "hook",    "offset": 1.70, "text": "A whole follow-up out.",        "key": ["follow-up"]},
  {"at": "title",   "offset": 0.15, "text": "Meet Kettle.",                  "key": ["Kettle"]},
  {"at": "prompt",  "offset": 0.35, "text": "Say what you need.",            "key": ["need"]},
  {"at": "notes",   "offset": 0.20, "text": "Notes in seconds.",             "key": ["seconds"]},
  {"at": "tasks",   "offset": 0.20, "text": "Tasks, owners and dates.",      "key": ["owners"]}
]
```

## Reproduce this film

```powershell
Copy-Item -Recurse templates\remotion edit; cd edit; npm install
npm run draft                                   # half resolution, 30 fps: look, comment, change timeline.json
npm run final; npm run final:vertical           # only after the draft is accepted
cd ..
python scripts\make_bed.py samples\bed.wav --bpm 120 --duration 18
<earshot python> scripts\sfx_designer.py edit\src\timeline.json samples\sfx
python scripts\master.py --picture edit\out\final_16x9_picture.mp4 --sfx samples\sfx.wav --music samples\bed.wav --music-db -12 --out exports\kettle_16x9.mp4
```

## What was and was not run for this sample

- **Run:** the Remotion film (both formats), the HyperFrames hook (both formats), the earshot sound map and stem, the synthesized bed, the loudness master, the GIFs and storyboard, and the scripted recorder on a small test page (it produced a 1920x1200, 60 fps take and a click log, and kept a failed step as a partial take).
- **Not run for the sample:** a voice-over (needs a GPU model), the reference analysis (needs reference films, which are never published), a live-app recording. These scripts were used on a real project; their documentation is in `references/`.
- The sample mock is rebuilt in Remotion on purpose (`references/editing-style.md`, section 11): it is the fastest way to a smooth, professional scene.
