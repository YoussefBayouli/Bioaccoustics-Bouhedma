"""Pick, in every reference WAV, the 5 s windows that contain the labelled species: the 3 best BirdNET 3.0 windows
for that species (names matched through GBIF synonyms). Fallback: loudest 1-10 kHz windows (flagged).
Writes verify/ref_windows.json: {key: [{file, start, src, score}]}"""
import os
import json, numpy as np, pandas as pd, soundfile as sf
from pathlib import Path
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)); J = json.load(open(W / "lists/lists.json"))
d = pd.read_parquet(W / "runs/refs_bn30/BirdNET_CombinedTable.parquet")
d["key"] = d["File"].str.split("/").str[-2]; d["fn"] = d["File"].str.split("refs_wav/").str[-1]
syn = J["syn"]; out = {}; n_model = n_fb = 0
for wav in sorted((W / "refs_wav").glob("*/*.wav")):
    key = wav.parent.name; rel = f"{key}/{wav.name}"; names = set(syn.get(key, []))
    h = d[(d.fn == rel) & d["Scientific name"].isin(names)].sort_values("Confidence", ascending=False)
    dur = sf.info(wav).duration; wins = []
    for r in h.itertuples():
        st = max(0.0, min(r[1] - 1.0, dur - 5.0))
        if all(abs(st - w["start"]) >= 2.5 for w in wins): wins.append({"file": f"refs_wav/{rel}", "start": round(st, 2), "src": "bn30", "score": float(r[5])})
        if len(wins) == 3: break
    if wins: n_model += 1
    else:
        x, sr = sf.read(wav, dtype="float32"); seg = 5 * sr; best = []
        for i in range(0, max(len(x) - seg, 0) + 1, seg // 2):
            S = np.abs(np.fft.rfft(x[i:i + seg])) ** 2; f = np.fft.rfftfreq(len(x[i:i + seg]), 1 / sr)
            best.append((S[(f > 1000) & (f < 10000)].sum(), i / sr))
        wins = [{"file": f"refs_wav/{rel}", "start": round(s, 2), "src": "energy", "score": None} for _, s in sorted(best, reverse=True)[:2]]
        n_fb += 1
    out.setdefault(key, []).extend(wins)
json.dump(out, open(W / "verify/ref_windows.json", "w"), indent=0)
print("recordings with species located by BirdNET 3.0:", n_model, "fallback:", n_fb)
