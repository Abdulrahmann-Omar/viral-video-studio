"""Final audio master: music + voice + SFX mixed, loudness-normalised, muxed onto the finished picture.

    python scripts/master.py --picture out/final_16x9_picture.mp4 --sfx samples/sfx.wav --music samples/bed.wav \
        [--vo public/vo_horizontal.wav] [--music-offset 0] [--music-db -10] --out exports/film_16x9_FINAL.mp4

* The voice is always on top: the music is ducked 8-12 dB under speech by a sidechain compressor (only when --vo is given).
* The music fades out under the logo sting (last 2.4 s).
* Loudness: two-pass loudnorm to -14 LUFS integrated, true peak targeted at -1.5 dBTP so the AAC encode stays at or below -1 dBTP (platform norm: -14 LUFS, keeps headroom).
* The video stream is copied untouched; only the audio is encoded (AAC 320k, 48 kHz).
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path


def run(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-y", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--picture", required=True); ap.add_argument("--sfx", required=True); ap.add_argument("--music")
    ap.add_argument("--vo"); ap.add_argument("--music-offset", type=float, default=0.0)
    ap.add_argument("--music-db", type=float, default=-10.0); ap.add_argument("--sfx-gain", type=float, default=0.85)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.picture],
                             capture_output=True, text=True).stdout)
    inputs = ["-i", a.sfx]
    parts = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.sfx_gain}[sfx]"]
    mix = ["[sfx]"]
    if a.music:
        inputs += ["-i", a.music]
        mus = (f"[1:a]atrim=start={a.music_offset}:duration={d},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
               f"volume={a.music_db}dB,afade=t=in:d=0.25,afade=t=out:st={d - 2.4:.2f}:d=2.4")
        if a.vo:
            inputs += ["-i", a.vo]
            parts.append("[2:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][key]")
            parts.append(mus + "[mus0]")
            parts.append("[mus0][key]sidechaincompress=threshold=0.015:ratio=6:attack=12:release=320[mus]")
            mix += ["[mus]", "[vo]"]
        else:
            parts.append(mus + "[mus]")
            mix += ["[mus]"]
    parts.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=duration={d}[mix]")
    tmp = Path(tempfile.mkdtemp()) / "mix.wav"
    r = run(inputs + ["-filter_complex", ";".join(parts), "-map", "[mix]", "-c:a", "pcm_s24le", str(tmp)])
    assert r.returncode == 0, r.stderr[-800:]
    r = run(["-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])      # pass 1: measure
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    r = run(["-i", a.picture, "-i", str(tmp), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln,       # pass 2: apply and mux
             "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out])
    assert r.returncode == 0, r.stderr[-800:]
    r = run(["-i", a.out, "-af", "ebur128=peak=true", "-f", "null", "-"])
    i_ = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1]
    print(f"{Path(a.out).name}: {d:.2f} s, {i_} LUFS, true peak {tp} dBFS")


if __name__ == "__main__":
    main()
