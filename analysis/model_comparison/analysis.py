"""Settings sweep and model comparison (all post-hoc on the full-night runs, exact for BirdNET sensitivity/overlap).
Writes verify/metrics.json and verify/minute_presence.parquet."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import *

V = W / "verify"; V.mkdir(exist_ok=True)
models = [m for m in MODELS if (W / f"runs/{m}/BirdNET_CombinedTable.parquet").exists()]
LS, J = lists(); KEY = key_of_sci(J)
THRS = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
M = {"models": models, "neg_control": {}, "sensitivity": {}, "overlap": {}, "filters": {}, "coverage": {}}
D = {m: load(m) for m in models}

# 1. coverage of the evidence-based lists by each model's labels
for m in models:
    M["coverage"][m] = {lst: len(LS[m][lst]) for lst in LS[m]}
M["coverage"]["n_keys"] = {lst: len(J["keys"][lst]) for lst in ["strict", "broad"]}

# 2. negative control: share of bird detections that are species with no record in the region (not on the broad list)
for m in models:
    b = D[m][D[m].cat == "bird"]
    rows = []
    for t in THRS:
        x = b[b.score >= t]
        rows.append({"thr": t, "n": int(len(x)), "out_of_region": float((~x.sci.isin(LS[m]["broad"])).mean()) if len(x) else np.nan,
                     "species_all": int(x.sci.nunique()), "species_strict": int(x[x.sci.isin(LS[m]["strict"])].sci.nunique()),
                     "n_strict": int(x.sci.isin(LS[m]["strict"]).sum())})
    M["neg_control"][m] = rows

# 3. sensitivity (BirdNET only; logit shift verified exactly against a real run)
for m in [x for x in models if x != "perch"]:
    b = D[m][D[m].cat == "bird"]
    rows = []
    for s in [0.75, 0.9, 1.0, 1.1, 1.25, 1.5]:
        p = rescore_sensitivity(b.score.values, s)
        for t in [0.25, 0.5, 0.7]:
            keep = p >= t; x = b[keep]
            rows.append({"sens": s, "thr": t, "n": int(keep.sum()),
                         "out_of_region": float((~x.sci.isin(LS[m]["broad"])).mean()) if len(x) else np.nan,
                         "species_strict": int(x[x.sci.isin(LS[m]["strict"])].sci.nunique())})
    M["sensitivity"][m] = rows

# 4. overlap: subsets of the 1 s hop windows (BirdNET: overlap 0/1/2 s = starts on multiples of 3/2/1 s; Perch: 0/2.5 s)
for m in models:
    b = D[m][(D[m].cat == "bird") & D[m].sci.isin(LS[m]["strict"])]
    opts = {"bn24": {0: 3.0, 1: 2.0, 2: 1.0}, "bn30": {0: 3.0, 1: 2.0, 2: 1.0}, "perch": {0: 5.0, 2.5: 2.5}}[m]
    rows = []
    for ov, hop in opts.items():
        x = b[np.isclose(np.mod(b.start, hop), 0) | np.isclose(np.mod(b.start, hop), hop)]
        for t in [0.25, 0.5]:
            y = x[x.score >= t]
            rows.append({"overlap": ov, "thr": t, "windows": int(len(y)), "species": int(y.sci.nunique()),
                         "minutes_with_detection": int(y.file.nunique()),
                         "species_minutes": int(y.groupby(["sci", "file"]).ngroups)})
    M["overlap"][m] = rows

# 5. filters: none / geo / broad / strict at a fixed threshold
for m in models:
    b = D[m][D[m].cat == "bird"]
    rows = []
    for t in [0.25, 0.5]:
        x = b[b.score >= t]
        for f in ["none", "geo", "broad", "strict"]:
            if f == "geo" and "geo" not in LS[m]: continue
            y = x if f == "none" else x[x.sci.isin(LS[m][f])]
            rows.append({"filter": f, "thr": t, "n": int(len(y)), "species": int(y.sci.nunique()),
                         "strict_species": int(y[y.sci.isin(LS[m]["strict"])].sci.nunique())})
    M["filters"][m] = rows

# 6. per-minute presence (max score per species per 58 s file), keyed by GBIF key so models are comparable
pres = []
for m in models:
    d = D[m]
    keymap = KEY[m]
    x = d[d.sci.isin(keymap) | (d.cat != "bird")]
    g = x.groupby(["file", "sci", "cat"], as_index=False).agg(score=("score", "max"), t_file=("t_file", "first"),
                                                               best_start=("start", lambda s: float(s.iloc[0])))
    # start of the best window
    idx = x.loc[x.groupby(["file", "sci"])["score"].idxmax(), ["file", "sci", "start", "end"]]
    g = g.drop(columns="best_start").merge(idx, on=["file", "sci"])
    g["key"] = g.sci.map(keymap); g["model"] = m
    g["in_strict"] = g.sci.isin(LS[m]["strict"])
    pres.append(g)
P = pd.concat(pres, ignore_index=True); P.to_parquet(V / "minute_presence.parquet")
json.dump(M, open(V / "metrics.json", "w"), indent=1, default=float)
print("models", models, "presence rows", len(P))
for m in models:
    print(m, [(r["thr"], r["n"], round(r["out_of_region"], 2), r["species_strict"]) for r in M["neg_control"][m]])
