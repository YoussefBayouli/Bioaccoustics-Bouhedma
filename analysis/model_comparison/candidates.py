"""Sample detections for the reference check, stratified by score (Wood & Kahl 2024: verify across score bins, then
model precision as a function of score). Unit = best window of a species in a 58 s file (one per species-minute).
Per model and species (broad list, birds): up to 3 species-minutes in each score bin."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import *
P = pd.read_parquet(W / "verify/minute_presence.parquet")
P = P[(P.cat == "bird") & P.key.notna()]
BINS = {"bn24": [0.1, 0.25, 0.5, 0.75, 1.01], "bn30": [0.1, 0.25, 0.5, 0.75, 1.01], "perch": [0.05, 0.15, 0.3, 0.6, 1.01]}
rng = np.random.default_rng(1); out = []
for m, g in P.groupby("model"):
    b = BINS[m]; g = g[g.score >= b[0]].copy(); g["bin"] = pd.cut(g.score, b, right=False, labels=False)
    for (sci, bn), h in g.groupby(["sci", "bin"]):
        out.append(h.sample(min(3, len(h)), random_state=int(rng.integers(1e9))))
C = pd.concat(out)[["model", "sci", "key", "file", "start", "end", "score", "bin", "in_strict"]].reset_index(drop=True)
C.to_parquet(W / "verify/candidates.parquet"); print(C.groupby("model").size().to_dict(), "species", C.sci.nunique())
