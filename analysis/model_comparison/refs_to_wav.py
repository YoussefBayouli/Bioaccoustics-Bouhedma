"""First 60 s of every reference MP3 -> mono 32 kHz WAV (refs_wav/<key>/<xc>.wav); unreadable files skipped."""
import os
import json, numpy as np, soundfile as sf, soxr
from pathlib import Path
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)); idx = json.load(open(W / "refs/index.json")); ok = bad = 0
for key, recs in idx.items():
    for r in recs:
        out = W / "refs_wav" / key / (r["xc"] + ".wav")
        if out.exists(): ok += 1; continue
        try:
            info = sf.info(W / r["file"]); x, sr = sf.read(W / r["file"], dtype="float32", frames=int(info.samplerate * 60))
            if x.ndim > 1: x = x.mean(1)
            if len(x) < sr: raise ValueError("too short")
            out.parent.mkdir(parents=True, exist_ok=True); sf.write(out, soxr.resample(x, sr, 32000), 32000, subtype="PCM_16"); ok += 1
        except Exception as e:
            bad += 1; print("skip", r["file"], str(e)[:60])
print("ok", ok, "skipped", bad)
