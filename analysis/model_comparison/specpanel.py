"""Render a grid of spectrograms for (file, start, end, title) items -> one PNG (for visual review)."""
import os
import sys, json, numpy as np, soundfile as sf, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from pathlib import Path
D = Path(os.environ.get("BH_DATA", Path(__file__).resolve().parents[2] / "data/processed/extracted/Data"))
def panel(items, out, fmax=12000, cols=2, vmin=-110, vmax=-40):
    rows = (len(items) + cols - 1) // cols
    fig, axs = plt.subplots(rows, cols, figsize=(7.5 * cols, 2.6 * rows), squeeze=False)
    for ax, (fn, a, b, title) in zip(axs.flat, items):
        p = Path(fn) if "/" in fn else D / fn
        info = sf.info(p); a = max(0, a); b = min(info.duration, b)
        x, fs = sf.read(p, start=int(a * info.samplerate), stop=int(b * info.samplerate), dtype="float32")
        if x.ndim > 1: x = x.mean(1)
        f, t, S = spectrogram(x, fs=fs, window="hann", nperseg=1024, noverlap=768)
        ax.pcolormesh(t + a, f / 1000, 10 * np.log10(S + 1e-14), shading="auto", cmap="magma", vmin=vmin, vmax=vmax)
        ax.set_ylim(0, fmax / 1000); ax.set_title(title, fontsize=9); ax.set_ylabel("kHz", fontsize=8); ax.tick_params(labelsize=7)
    for ax in list(axs.flat)[len(items):]: ax.axis("off")
    fig.tight_layout(); fig.savefig(out, dpi=80); plt.close(fig)
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); panel([tuple(i) for i in spec["items"]], sys.argv[2], **spec.get("opts", {}))
