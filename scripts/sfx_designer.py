"""Sound design from the edit timeline: every sound sits on a picture event, nothing is scattered.

    <earshot python> scripts/sfx_designer.py templates/remotion/src/timeline.json samples/sfx

Reads the same timeline.json the picture uses (Remotion: templates/remotion/src/Film.tsx), so a click, its zoom and its
click sound all come from one number. Writes <out>.wav (48 kHz stereo, 24-bit, effects only), <out>_map.json (every sound:
time, event, sound id, level, pan) and <out>_table.md.

Every sound is rendered from code by earshot (MIT, https://github.com/Leonxlnx/earshot): nothing to license, nothing to download.
Install:  uv tool install earshot   (or pip install earshot), then run this script with that Python.

Placement rules (from references/sound-design.md):
  * clicks and key taps start just BEFORE the press; pops land 20-30 ms AFTER an element appears;
  * whooshes and whips peak on the camera's ARRIVAL or on the cut; risers END on the hit; dings ring on the reveal;
  * each sound is panned with the motion (equal power); slow camera drifts get no sound;
  * two sounds closer than 90 ms blur into one: keep the more important (runs of keys excepted);
  * while a voice speaks (optional captions.json) everything but the accents drops 5 dB.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from earshot.forge import bank

SR = 48000

# role -> (bank ids to rotate through, peak dBFS, sync point inside the sound, offset in s against the cue)
PALETTE = {
    "click":    (["fit/click/floss_lid", "pro_click/mouse"], -9.0, "onset", -0.01),
    "select":   (["knock/plastic", "knock/snap"], -10.0, "onset", -0.02),
    "key":      (["fit/key/thock", "fit/key/medium", "fit/key/lubed"], -15.0, "onset", 0.0),
    "space":    (["fit/key.space/thock_space"], -14.0, "onset", 0.0),
    "enter":    (["fit/key/thock"], -11.0, "onset", 0.0),
    "appear":   (["ui_pop/soft", "ui_pop/step"], -12.0, "onset", 0.02),
    "land":     (["pro_pop_in/round", "knock/wood"], -10.0, "onset", 0.025),
    "cut":      (["cut_hit/punch"], -9.0, "onset", 0.0),
    "cut_soft": (["knock/desk", "pro_tap/soft"], -17.0, "onset", -0.01),
    "whip":     (["whoosh_fast/whip"], -10.0, "peak", 0.0),
    "snap":     (["shutter/snap", "shutter/quick"], -12.0, "onset", 0.0),
    "swell_in": (["reverse_swell/cymbal"], -14.0, "peak", 0.04),
    "done":     (["notify/mid_tine", "mallet/glock"], -13.0, "onset", 0.0),
    "chimes":   (["mallet/flourish"], -12.0, "onset", 0.0),
    "riser":    (["riser/build"], -9.0, "end", 0.0),
    "hit":      (["cut_hit/punch"], -4.0, "onset", 0.0),
    "sub":      (["cut_hit/sub"], -7.0, "onset", 0.0),
    "tap":      (["knock/snap", "cut_hit/punch"], -10.0, "onset", -0.01),
    "swell":    (["reverse_swell/cymbal"], -10.0, "peak", 0.04),
    "drop":     (["pro_sub_drop/soft"], -6.0, "onset", 0.0),
    "sting":    (["logo_sting/soft_bloom"], -7.0, "onset", 0.0),
    "swish":    (["swish/soft"], -16.0, "peak", 0.0),
}
RUNS = ("key", "space")          # typing runs are never thinned
_cache, _rot = {}, {}


def render(sid, seed):
    k = (sid, seed)
    if k not in _cache:
        y, meta = bank.render(sid, seed=seed, peak_db=-1.0)
        y = np.asarray(y, dtype=np.float64)
        if y.ndim == 1:
            y = np.stack([y, y], axis=1)
        _cache[k] = (y, meta)
    return _cache[k]


class Mix:
    def __init__(self, duration, words=None):
        self.dur, self.items, self.words = duration, [], words or []

    def add(self, t, role, event, x=None, prio=2, gain=0.0):
        """x = horizontal position 0..1 on screen (for panning), None = centre."""
        ids, peak, align, off = PALETTE[role]
        i = _rot.get(role, 0)
        _rot[role] = i + 1
        sid = ids[i % len(ids)]
        seed = 1 + (i // len(ids)) % 4                     # a different take each time round
        y, meta = render(sid, seed)
        sync = {"onset": meta["onset_s"], "peak": meta["peak_s"], "end": meta["end_s"]}[align]
        pan = 0.0 if x is None else float(np.clip((x - 0.5) * 1.2, -0.6, 0.6))
        self.items.append({"t": round(t, 3), "event": event, "sound": sid, "role": role, "seed": seed,
                           "start": round(t + off - float(sync), 4), "peak_dbfs": peak + gain, "pan": round(pan, 2),
                           "prio": prio, "sync": align})

    def thin(self, gap=0.09):
        keep = []
        for it in sorted(self.items, key=lambda a: (-a["prio"], a["t"])):
            if it["role"] in RUNS or all(abs(it["t"] - k["t"]) >= gap or k["role"] in RUNS for k in keep):
                keep.append(it)
        self.items = sorted(keep, key=lambda a: a["t"])

    def duck(self):
        for it in self.items:
            if it["prio"] < 3 and any(w["t0"] - 0.05 <= it["t"] <= w["t1"] + 0.05 for w in self.words):
                it["peak_dbfs"] -= 5.0
                it["ducked"] = True

    def write(self, path):
        n = int((self.dur + 2) * SR)
        mix = np.zeros((n, 2))
        for it in self.items:
            y, meta = render(it["sound"], it["seed"])
            g = 10 ** ((it["peak_dbfs"] - meta["peak_db"]) / 20)
            a = (it["pan"] + 1) * np.pi / 4                  # equal-power pan
            y = y * g * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
            s = int(round(it["start"] * SR))
            if s < 0:
                y, s = y[-s:], 0
            e = min(n, s + len(y))
            mix[s:e] += y[: e - s]
        mix = mix[: int(self.dur * SR)]
        pk = np.max(np.abs(mix))
        if pk > 0.89:
            mix *= 0.89 / pk
        sf.write(path, mix.astype(np.float32), SR, subtype="PCM_24")
        return 20 * np.log10(max(pk, 1e-9))


def typing_run(M, text, t0, t1, x=0.5, every_other=True, gain=0.0):
    """Real key sounds: every other letter (a human's rhythm), the spacebar on each gap."""
    n = max(1, len(text))
    for i, ch in enumerate(text):
        t = t0 + i * (t1 - t0) / n
        if ch == " ":
            M.add(t, "space", "spacebar", x, gain=gain)
        elif i % 2 == 0:
            M.add(t, "key", "typing", x, gain=gain)


def cues_from_timeline(TL):
    """The mapping from picture events to sound roles. Adapt this one function when your timeline has other scenes."""
    M = Mix(TL["duration"])
    H, T, P, MO, E = TL["hook"], TL["title"], TL["product"], TL["montage"], TL["end"]
    px = lambda x: x / 1280.0                                    # design space -> screen fraction

    # hook: the brand dot appears, the request types in, becomes a chip, three cards land, riser ends on the hit
    M.add(0.05, "click", "hook: the dot appears", prio=3, gain=-3)
    typing_run(M, H["text"], H["typeStart"], H["typeEnd"])
    M.add(H["chip"] + 0.15, "appear", "hook: the request becomes a chip")
    for i, c in enumerate(H["cards"]):
        M.add(c["t"] + 0.1, "land", f"hook: card {i + 1} lands", x=0.5 + (i - 1) * 0.2)
    M.add(H["hit"], "riser", "hook: riser ends on the hit", prio=3)
    M.add(H["hit"], "hit", "hook: the hit", prio=3)

    # title: one pop per line, the key word gets its own
    for ln in T["lines"]:
        M.add(ln["t"] + 0.1, "appear", f"title: '{' '.join(ln['words'][:2])}'")
        for j, w in enumerate(ln["words"]):
            if w in ln["key"]:
                M.add(ln["t"] + 0.1 + j * 0.075, "appear", f"title: key word '{w}'", gain=1)
    M.add(T["end"] - 0.15, "whip", "into the product", prio=3)

    # product: window in, camera arrivals, clicks, keys, results landing
    M.add(P["windowIn"][0] + 0.2, "swish", "the window glides in")
    cam = P["camera"]
    for a, b in zip(cam, cam[1:]):
        moved = abs(b["x"] - a["x"]) + abs(b["y"] - a["y"])
        if moved > 80 or abs(b["s"] - a["s"]) > 0.3:             # slow drifts get no sound
            M.add(b["t"], "whip", f"camera arrives (x{b['s']:.1f})", x=b["x"] / 1280)
    for c in P["clicks"]:
        M.add(c["t"], "click", f"click: {c['target']}", x=px(c["x"]), prio=3)
    typing_run(M, P["prompt"], P["typing"]["t0"], P["typing"]["t1"], x=0.5)
    M.add(P["speedChip"][0], "appear", "speed chip")
    for i, t in enumerate(P["bullets"]):
        M.add(t + 0.03, "appear", f"bullet {i + 1}", x=0.32)
    for i, t in enumerate(P["tasks"]):
        M.add(t + 0.04, "land", f"task {i + 1}", x=0.78)
    M.add(P["counter"][0], "tap", "counter starts")
    M.add(P["counter"][1], "done", "counter done: ding", prio=3)

    # peak montage: a hit on every beat, a swell into the first
    M.add(MO["start"] - 0.1, "swell_in", "swell peaks just before the first hit", prio=3)
    M.add(MO["start"], "sub", "peak: sub hit", prio=3)
    n = int(round((MO["end"] - MO["start"]) / MO["beat"]))
    for i in range(n):
        M.add(MO["start"] + i * MO["beat"], "cut", f"cut {i + 1} on the beat", prio=3)

    # end card: swell into the dot, the dot lands, letters drawn, sting, mark, tagline, call to action
    M.add(E["dotGrow"][0], "swell", "swell into the logo", prio=3)
    M.add(E["dotShrink"][1], "drop", "the dot lands", prio=3)
    M.add(E["letters"][0] + 0.1, "whip", "letters drawn right to left", prio=2)
    M.add(E["letters"][1], "sting", "logo sting", prio=3)
    M.add(E["mark"][1] - 0.08, "done", "the mark completes", prio=2)
    M.add(E["tagline"], "appear", "tagline")
    M.add(E["cta"], "appear", "call to action")
    return M


def table(M, name):  # name = the film or brand
    rows = ["| Time | Event | Sound | Peak | Pan |", "|---|---|---|---|---|"]
    for it in M.items:
        tt = f"{int(it['t'] // 60)}:{it['t'] % 60:05.2f}"
        rows.append(f"| {tt} | {it['event']} | `{it['sound']}` | {it['peak_dbfs']:.0f} dBFS{' (ducked)' if it.get('ducked') else ''} | {it['pan']:+.2f} |")
    per10 = len([i for i in M.items if i["role"] not in RUNS]) / M.dur * 10
    return f"# SFX table: {name}\n\n{len(M.items)} sounds, {per10:.1f} accents per 10 s (typing excluded).\n\n" + "\n".join(rows) + "\n"


if __name__ == "__main__":
    tl_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    TL = json.loads(tl_path.read_text(encoding="utf-8"))
    M = cues_from_timeline(TL)
    cap = tl_path.with_name("captions.json")
    if cap.exists():
        M.words = json.loads(cap.read_text(encoding="utf-8"))
    M.thin()
    M.duck()
    out.parent.mkdir(parents=True, exist_ok=True)
    peak = M.write(out.with_suffix(".wav"))
    out.with_name(out.name + "_map.json").write_text(json.dumps({"duration": M.dur, "sounds": len(M.items), "items": M.items}, indent=1), encoding="utf-8")
    out.with_name(out.name + "_table.md").write_text(table(M, TL["brand"]["name"]), encoding="utf-8")
    print(f"{len(M.items)} sounds, stem peak {peak:.1f} dBFS -> {out.with_suffix('.wav')}")
