"""Independent detector of impulsive sounds (gunshot-like: sudden, loud, broadband), no machine learning.
Per 10 ms frame: energy in 300-12000 Hz. An event = a frame >= 18 dB above the median of the previous 2 s,
reached within 30 ms (fast onset). For each event: peak dBFS, rise in dB, spectral flatness (broadband ~ 1),
low/high band ratio, decay time to -10 dB. Writes events/transients.csv."""
import os
import sys, csv, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import stft
D = Path(os.environ.get("BH_DATA", Path(__file__).resolve().parents[2] / "data/processed/extracted/Data"))
rows = []
for p in sorted(D.glob("*.wav")):
    x, fs = sf.read(p, dtype="float32")
    f, t, Z = stft(x, fs=fs, nperseg=480, noverlap=0, padded=False, boundary=None)   # 10 ms frames
    P = np.abs(Z) ** 2
    band = (f >= 300) & (f <= 12000)
    e = 10 * np.log10(P[band].sum(0) + 1e-12)
    n = len(e); hop = 0.01
    i = 200
    while i < n:
        base = np.median(e[i - 200:i])
        if e[i] - base >= 18 and (e[i] - e[max(i - 3, 0)] >= 12):
            j = i + int(np.argmax(e[i:i + 5])); pk = e[j]
            k = j
            while k < n - 1 and e[k] > pk - 10: k += 1
            spec = P[band, j] + 1e-12
            flat = float(np.exp(np.mean(np.log(spec))) / np.mean(spec))
            lo = P[(f >= 300) & (f < 2000), j].sum(); hi = P[(f >= 2000) & (f <= 12000), j].sum()
            seg = x[int(j * 480): int(j * 480) + 480]
            rows.append({"file": p.name, "t": round(j * hop, 2), "peak_dbfs": round(20 * np.log10(np.abs(seg).max() + 1e-9), 1),
                         "rise_db": round(pk - base, 1), "flatness": round(flat, 3), "lo_hi_db": round(10 * np.log10((lo + 1e-12) / (hi + 1e-12)), 1),
                         "decay_s": round((k - j) * hop, 2)})
            i = k + 50
        else:
            i += 1
w = csv.DictWriter(open(Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)) / "events/transients.csv", "w"), fieldnames=list(rows[0]) if rows else ["file"])
w.writeheader(); w.writerows(rows); print("events", len(rows))
