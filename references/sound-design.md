# Sound design

The sound is half the edit. The rule that came out of the review rounds: **fast, tactile, in milliseconds, matched to the picture, with no gaps and no scattered one-offs.** A bed of music, then small precise sounds that each belong to something you can see.

## What went wrong first (do not repeat)

- Sounds scattered with long silences between them: it feels amateur. Every beat of the film should have something, even a quiet tick.
- Effects that did not match the timeline (a click sound 100 ms after the click, a whoosh with no movement).
- Synth bleeps and zips that sound like 2012. Use tactile, real-sounding UI: keys, plastic clicks, shutters, a chat pop, percussive hits on cuts.
- Two sounds on top of each other, or a stack of three at one moment.
- No typing sound while text types in. Add "tech" sounds: keys, a spacebar, enter.

## Build the kit from code first (free, nothing to license)

1. **earshot** renders every sound from code. List and audition with `earshot` (`earshot kit`, `earshot sfx`, `earshot describe`, `earshot match`), listen to the result, then decide. Suggest changes from what you hear, not from names.
2. Only if a sound cannot be made well, use a free library (Pixabay, Mixkit, or CC0 from Freesound) and log its source and licence in `sfx/CREDITS.md`.
3. Place every sound from the **same timeline that drives the picture** (`scripts/sfx_designer.py`), so a click, its zoom and its sound come from one number.

## Palette (roles, then sounds)

| Role | Used for | Sounds (earshot bank ids) | Peak | Sync point |
|---|---|---|---|---|
| click | every recorded click | `fit/click/floss_lid`, `pro_click/mouse` | -9 dBFS | onset, 10 ms before the press |
| key / space / enter | typing | `fit/key/thock`, `fit/key/medium`, `fit/key/lubed`, `fit/key.space/thock_space` | -15 / -14 / -11 | onset |
| appear | a callout or chip appears | `ui_pop/soft`, `ui_pop/step` | -12 | onset, 20 ms after it appears |
| land | a card lands | `pro_pop_in/round`, `knock/wood` | -10 | onset, 25 ms after |
| whip | a fast camera move or slide | `whoosh_fast/whip` | -10 | **peak on the camera's arrival** |
| swish | a soft glide | `swish/soft` | -16 | peak |
| riser | into a hook or a reveal | `riser/build` | -9 | **end on the hit** |
| hit / sub | the hit, the peak | `cut_hit/punch`, `cut_hit/sub` | -4 / -7 | onset |
| cut | every cut in the peak montage | `cut_hit/punch` | -9 | onset on the beat |
| swell | into the peak and into the logo | `reverse_swell/cymbal` | -14 / -10 | peak |
| done | a result lands, a counter ends | `notify/mid_tine`, `mallet/glock`, `mallet/flourish` | -13 | onset (the ding rings on the reveal) |
| drop / sting | the dot lands, the logo completes | `pro_sub_drop/soft`, `logo_sting/soft_bloom` | -6 / -7 | onset |

## Placement rules

- Clicks and key taps start just **before** the press (-10 ms). Pops land 20-30 ms **after** an element appears.
- Whooshes peak on the camera's **arrival**, not its start. Risers **end** on the hit. Dings ring on the reveal.
- **Slow camera drifts get no sound.** Only moves larger than about 80 px or a zoom change over 0.3x.
- Pan each sound with the movement (equal power, +-0.6 at most).
- Typing: real key sounds on every other letter (a human's rhythm), the spacebar on each gap, three key samples rotating, a different take each time round (seeds 1-4).
- Two sounds closer than 90 ms blur into one: keep the more important (typing runs excepted).
- Each effect sits 3-10 dB over the music bed at its moment. Never three at once.
- Accent density: about **12 to 20 accents per 10 seconds** (typing excluded) on a fast reel.
- With a voice: voice on top, everything but the accents drops 5 dB while a word is spoken, and the music is ducked 8-12 dB by a sidechain compressor.

## Music

- **Music leads.** Pick an instrumental, modern, light-electronic or warm-pop track around **105-120 BPM** that builds: sparse intro (first 8-10 s), a lift on the hook's hit, product beats, a short breakdown (about -7 dB, a primary reference drops 7 dB at 50-58 s), then the biggest section for the peak montage and the end card.
- **Cut the picture to the beat grid at the peak.** At 120 BPM a beat is 0.5 s: a montage of 6 cuts is exactly 3 s.
- Start the track so its first lift lands on the hook's hit (a real track was offset 4.15 s for that).
- Measured tempos of references: 91 BPM (half-time 120 feel), 108, 118, 140.
- Do not use a reference film's music. Use `scripts/make_bed.py` for an original bed, or a licensed track (log it).

## Loudness

Deliver at **-14 LUFS integrated**, true peak at or below **-1 dBTP** (references span -22 to -9.5; -14 is the platform norm and keeps headroom). `scripts/master.py` does two-pass `loudnorm` and checks the result with `ebur128`.

## The review loop for sound

1. Render the sound map as a table (`*_table.md`): time, event, sound, peak, pan. Review it like a script: every row needs a picture event.
2. Listen to the stem alone, then with music. Use earshot's `critique`/`profile` tools if you want numbers: density per 10 s, gaps longer than 0.8 s, peaks.
3. Fix by editing the **timeline or the palette**, not by nudging wav files.
