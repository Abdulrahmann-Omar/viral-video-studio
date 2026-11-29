"""Voice a batch of lines with Chatterbox (Resemble AI, MIT) on the GPU, loading the model once. Runs in .venv-chatterbox.

    ../.venv-chatterbox/Scripts/python vo_chatterbox.py jobs.json

jobs.json: [{"text": "...", "out": "x.wav", "exaggeration": 0.65, "cfg_weight": 0.35, "seed": 7,
             "audio_prompt": "voice_ref.wav" (optional: the voice to speak in)}, ...]
exaggeration = emotion intensity (0.25 flat .. 1.0 dramatic); cfg_weight = how closely it follows the reference
(lower = faster, livelier pacing). Chatterbox marks its output with an inaudible watermark.
"""
import json
import sys
import time

import soundfile as sf
import torch
from chatterbox.tts import ChatterboxTTS

jobs = json.loads(open(sys.argv[1], encoding="utf-8").read())
dev = "cuda" if torch.cuda.is_available() else "cpu"
t0 = time.time()
model = ChatterboxTTS.from_pretrained(device=dev)
print(f"model loaded on {dev} in {time.time() - t0:.1f}s", flush=True)
for j in jobs:
    t = time.time()
    torch.manual_seed(j.get("seed", 7))
    kw = {"exaggeration": j.get("exaggeration", 0.5), "cfg_weight": j.get("cfg_weight", 0.5)}
    if j.get("audio_prompt"):
        kw["audio_prompt_path"] = j["audio_prompt"]
    wav = model.generate(j["text"], **kw)
    sf.write(j["out"], wav.squeeze(0).cpu().numpy(), model.sr)   # soundfile: torchaudio 2.11 needs torchcodec to save
    print(f"{time.time() - t:5.1f}s  ex {kw['exaggeration']} cfg {kw['cfg_weight']}: {j['text'][:50]}", flush=True)
