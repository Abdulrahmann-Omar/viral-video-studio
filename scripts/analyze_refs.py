"""Measure every reference video for STYLE.md: cuts, loudness, speech, overview frames.

    python scripts/analyze_refs.py

Writes references/analysis/<video>.json and references/analysis/<video>/sheet*.png,
plus references/analysis/summary.json. Uses ffmpeg, faster-whisper and `npx hyperframes measure`.
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

from faster_whisper import WhisperModel

ROOT = Path.cwd()   # run from the project root (references/ sits there; the Remotion project is copied to edit/)
REFS = ROOT / "references"
OUT = REFS / "analysis"
OUT.mkdir(exist_ok=True)
NPX = "npx.cmd" if sys.platform == "win32" else "npx"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def cuts(video: Path):
    r = run([NPX, "hyperframes", "measure", "cuts", str(video)], cwd=ROOT / "edit")
    data = json.loads(r.stdout[r.stdout.index("{"):])
    # merge cuts closer than 0.2 s (flashes / two-frame transitions count once)
    ts = []
    for c in data["cuts"]:
        if c["t"] < 0.1:
            continue
        if not ts or c["t"] - ts[-1] > 0.2:
            ts.append(round(c["t"], 2))
    return ts, data.get("end")


def loudness(video: Path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    err = r.stderr
    integ = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    lra = re.findall(r"LRA:\s+([\d.]+) LU", err)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    # short-term loudness, one value a second
    st = {}
    for m in re.finditer(r"t:\s*([\d.]+)\s+TARGET.*?S:\s*(-?[\d.]+|-inf)", err):
        sec = int(float(m.group(1)))
        if m.group(2) != "-inf":
            st[sec] = float(m.group(2))
    return {"integrated_lufs": float(integ[-1]) if integ else None, "lra_lu": float(lra[-1]) if lra else None,
            "true_peak_dbfs": float(peak[-1]) if peak else None,
            "short_term_per_second": [st.get(s) for s in range(max(st) + 1)] if st else []}


def main():
    model = WhisperModel("small", device="cpu", compute_type="int8")
    summary = []
    for video in sorted(REFS.glob("*.mp4")):
        name = video.stem
        print("==", name, flush=True)
        ts, end = cuts(video)
        bounds = [0.0, *ts, end]
        shots = [round(b - a, 2) for a, b in zip(bounds, bounds[1:]) if b - a > 0.05]
        segs, info = model.transcribe(str(video), word_timestamps=True, vad_filter=True)
        segs = list(segs)
        words = [w for s in segs for w in (s.words or [])]
        speech_s = sum(s.end - s.start for s in segs)
        lo = loudness(video)
        sheet_dir = OUT / name
        every = 1.0 if end <= 25 else 2.0 if end <= 70 else 3.0
        run([NPX, "hyperframes", "measure", "frames", str(video), "--every", str(every), "--width", "320", "--out", str(sheet_dir)],
            cwd=ROOT / "edit")
        rec = {
            "video": video.name, "duration_s": end,
            "cuts": ts, "shots": len(shots),
            "avg_shot_s": round(statistics.mean(shots), 2), "median_shot_s": round(statistics.median(shots), 2),
            "cuts_per_minute": round(len(ts) / end * 60, 1),
            "first_cut_s": ts[0] if ts else None, "cuts_in_first_3s": sum(t < 3 for t in ts),
            "language": info.language, "language_p": round(info.language_probability, 2),
            "speech_seconds": round(speech_s, 1), "speech_share": round(speech_s / end, 2),
            "words": len(words), "words_per_minute_of_speech": round(len(words) / speech_s * 60) if speech_s else 0,
            "first_words": " ".join(w.word.strip() for w in words if w.start < 3.5),
            "transcript": [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segs],
            "loudness": lo, "sheet_every_s": every,
        }
        (OUT / f"{name}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
        summary.append({k: v for k, v in rec.items() if k not in ("transcript", "cuts", "loudness")} |
                       {"lufs": lo["integrated_lufs"], "lra": lo["lra_lu"]})
        print(json.dumps(summary[-1], ensure_ascii=False), flush=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
