"""Reference-based check of detections (no listening): compare each detection clip with real xeno-canto recordings
of the claimed species, in Perch 2.0 embedding space.

For each detection (model, species, file, start, end):
  sim_claimed = max cosine similarity between the 5 s clip and any reference window of the claimed species
  rank        = rank of the claimed species among all reference species by that similarity (1 = best match)
  bg_p95      = 95th percentile of sim_claimed over 300 random 5 s windows of the same night (background):
                how similar ordinary night audio already is to that species' references
  supported   = rank <= 2 and sim_claimed > bg_p95
Reference windows: verify/ref_windows.json (where BirdNET 3.0 finds the labelled species in each xeno-canto recording).
Input: verify/candidates.parquet. Output: verify/ref_check.parquet, verify/ref_emb.npz"""
import os
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf, soxr, birdnet
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)); V = W / "verify"; V.mkdir(exist_ok=True)
DATA = Path(os.environ.get("BH_DATA", Path(__file__).resolve().parents[2] / "data/processed/extracted/Data"))
SR = 32000; SEG = 5 * SR
m = None

def emb(arrays):
    if not arrays: return np.zeros((0, 1536), "float32")
    out = []
    for i in range(0, len(arrays), 64):
        r = m.encode_arrays([(a, SR) for a in arrays[i:i + 64]], n_workers=2)
        e = np.asarray(r.embeddings)[:, 0, :]          # each input is exactly one 5 s segment
        out.append(e)
    e = np.concatenate(out).astype("float32")
    return e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-9)

def band_energy(x):
    S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return S[(f >= 1000) & (f <= 10000)].sum()

def ref_windows(path):
    try:
        x, sr = sf.read(path, dtype="float32", frames=sf.info(path).samplerate * 60)
    except Exception:
        return []
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: x = soxr.resample(x, sr, SR)
    wins = [x[i:i + SEG] for i in range(0, max(len(x) - SEG, 0) + 1, SEG // 2) if len(x[i:i + SEG]) == SEG]
    if not wins and len(x) > SR: wins = [np.pad(x, (0, SEG - len(x)))[:SEG]]
    wins.sort(key=band_energy, reverse=True)
    return wins[:4]

def clip(fn, mid):
    info = sf.info(DATA / fn); a = max(0.0, min(mid - 2.5, info.duration - 5))
    x, sr = sf.read(DATA / fn, start=int(a * info.samplerate), frames=int(5 * info.samplerate), dtype="float32")
    x = soxr.resample(x, sr, SR)
    return np.pad(x, (0, max(0, SEG - len(x))))[:SEG]

def main():
    global m
    m = birdnet.load_perch_v2("CPU")
    RW = json.load(open(V / "ref_windows.json"))
    ref_p = V / "ref_emb.npz"
    if ref_p.exists():
        z = np.load(ref_p, allow_pickle=True); E, K, F = list(z["emb"]), list(z["key"]), list(z["files"])
    else:
        wins, K, F = [], [], []
        for key, ws in RW.items():
            for w in ws:
                x, sr = sf.read(W / w["file"], start=int(w["start"] * 32000), frames=SEG, dtype="float32")
                wins.append(np.pad(x, (0, SEG - len(x)))); K.append(key); F.append(f'{w["file"]}@{w["start"]}')
        E = list(emb(wins))
        np.savez(ref_p, emb=np.array(E, "float32"), key=np.array(K), files=np.array(F))
    E = np.array(E, "float32"); K = np.array(K)
    keys = sorted(set(K)); print("reference windows", len(E), "species", len(keys))

    def per_species_max(e):
        s = E @ e
        return {k: float(s[K == k].max()) for k in keys}

    # background: random windows of the night
    rng = np.random.default_rng(0)
    files = sorted(p.name for p in DATA.glob("*.wav"))
    bg = emb([clip(rng.choice(files), rng.uniform(2.5, 55.5)) for _ in range(300)])
    bg_sims = np.array([[float((E[K == k] @ b).max()) for k in keys] for b in bg])
    bg_p95 = dict(zip(keys, np.percentile(bg_sims, 95, axis=0)))

    np.savez(V / "bg.npz", sims=bg_sims, keys=np.array(keys))
    if not (V / "candidates.parquet").exists(): sys.exit("no candidates yet: references and background done")
    C = pd.read_parquet(V / "candidates.parquet")
    de = emb([clip(r.file, (r.start + r.end) / 2) for r in C.itertuples()])
    rows = []
    for r, e in zip(C.itertuples(), de):
        sims = per_species_max(e)
        order = sorted(sims, key=sims.get, reverse=True)
        k = str(r.key) if r.key is not None else None
        sc = sims.get(k, np.nan) if k else np.nan
        rank = order.index(k) + 1 if k in sims else None
        rows.append({**r._asdict(), "sim_claimed": sc, "rank": rank, "bg_p95": bg_p95.get(k, np.nan),
                     "best_key": order[0], "best_sim": sims[order[0]],
                     "supported": bool(rank is not None and rank <= 2 and sc > bg_p95.get(k, 1))})
    out = pd.DataFrame(rows).drop(columns=["Index"]); out.to_parquet(V / "ref_check.parquet")
    print(out.groupby("model")["supported"].mean())

if __name__ == "__main__":
    main()
