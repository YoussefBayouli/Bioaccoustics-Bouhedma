"""Review sheets for the visual check (evidence D): per species one row =
[best clip of each model that detected it (max 2)] + [loudest 5 s window of a xeno-canto reference of that species].
Usage: python review_panels.py species.json out_prefix   (species.json = list of scientific names, in review order)"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf, soxr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
sys.path.insert(0, str(Path(__file__).parent))
from common import W, DATA, NAMES

P = pd.read_parquet(W / "verify/minute_presence.parquet")
idx = json.load(open(W / "refs/index.json"))
PREF = ["TN", "DZ", "MA", "LY", "EG", "ES", "PT", "IT"]

RW = json.load(open(W / "verify/ref_windows.json"))
def ref_clip(key):
    ws = sorted([w for w in RW.get(str(key), []) if w["src"] == "bn30"], key=lambda w: -w["score"]) or RW.get(str(key), [])
    if not ws: return None
    w = ws[0]; xc = Path(w["file"]).stem
    country = next((r.get("country") for r in idx.get(str(key), []) if r["xc"] == xc), "?")
    x, sr = sf.read(W / w["file"], start=int(w["start"] * 32000), frames=5 * 32000, dtype="float32")
    return x, sr, f"xeno-canto {xc} ({country}){' [loudest window]' if w['src'] != 'bn30' else ''}"

def det_clip(fn, a, b):
    info = sf.info(DATA / fn); mid = (a + b) / 2; a = max(0, min(mid - 2.5, info.duration - 5))
    x, sr = sf.read(DATA / fn, start=int(a * info.samplerate), frames=int(5 * info.samplerate), dtype="float32")
    return x, sr, a

def show(ax, x, sr, title, t0=0.0):
    f, t, S = spectrogram(x, fs=sr, window="hann", nperseg=1024, noverlap=768)
    S = 10 * np.log10(S + 1e-14); vmax = np.percentile(S[(f < 12000)], 99.5)
    ax.pcolormesh(t + t0, f / 1000, S, shading="auto", cmap="magma", vmin=vmax - 55, vmax=vmax)
    ax.set_ylim(0, 12); ax.set_title(title, fontsize=8.5); ax.tick_params(labelsize=7); ax.set_ylabel("kHz", fontsize=7)

species = json.load(open(sys.argv[1])); prefix = sys.argv[2]; per_page = 4
for page in range(0, len(species), per_page):
    sp = species[page:page + per_page]
    fig, axs = plt.subplots(len(sp), 3, figsize=(15, 2.7 * len(sp)), squeeze=False)
    for row, s in zip(axs, sp):
        g = P[P.sci == s].sort_values("score", ascending=False)
        cols = []
        for m in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["bn30", "bn24", "perch"]):
            h = g[g.model == m]
            if len(h): cols.append(h.iloc[0])
            if len(cols) == 2: break
        for ax, r in zip(row[:2], cols):
            x, sr, a = det_clip(r.file, r.start, r.end)
            show(ax, x, sr, f"{s} | {NAMES[r.model]} {r.score:.2f} | {r.file[7:22].replace('_', ' ')} +{r.start:.0f}s", a)
        for ax in row[len(cols):2]: ax.axis("off")
        key = g.key.dropna().iloc[0] if g.key.notna().any() else None
        rc = ref_clip(key) if key is not None else None
        if rc: show(row[2], rc[0], rc[1], f"REFERENCE {s}: {rc[2]}")
        else: row[2].axis("off")
    fig.tight_layout(); fig.savefig(f"{prefix}_{page // per_page + 1:02d}.png", dpi=72); plt.close(fig)
    print(f"{prefix}_{page // per_page + 1:02d}.png", sp)
