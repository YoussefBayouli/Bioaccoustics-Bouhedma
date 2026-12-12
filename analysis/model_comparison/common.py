"""Shared loading for the BirdNET 2.4 / BirdNET 3.0 / Perch 2.0 comparison."""
import os
import csv, json, re
from pathlib import Path
import numpy as np, pandas as pd

W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent))
DATA = Path(os.environ.get("BH_DATA", Path(__file__).resolve().parents[2] / "data/processed/extracted/Data"))
MODELS = ["bn24", "bn30", "perch"]
NAMES = {"bn24": "BirdNET 2.4", "bn30": "BirdNET 3.0", "perch": "Perch 2.0"}
COLORS = {"bn24": "#257de0", "bn30": "#f47230", "perch": "#00b894"}   # dataviz reference slots 1-3
HOP = {"bn24": 1.0, "bn30": 1.0, "perch": 2.5}       # analysis hop (s) of the full runs
SEG = {"bn24": 3.0, "bn30": 3.0, "perch": 5.0}
L = Path.home() / ".local/share/birdnet/acoustic-models"

def _bn30_groups():
    g = {}
    for r in csv.DictReader(open(next((L / "v3.0").glob("labels_raw-*.csv")))):
        g[r["scientific_name"]] = r["taxon_group"]
    return g

_GG = {}
def _genus_groups(gid, groups):
    if gid not in _GG:
        from collections import Counter, defaultdict
        c = defaultdict(Counter)
        for sp, g in groups.items(): c[sp.split(" ")[0]][g] += 1
        _GG[gid] = {ge: cn.most_common(1)[0][0] for ge, cn in c.items()}
    return _GG[gid]

BN24_NONBIRD = {"Dog", "Engine", "Environmental", "Fireworks", "Gun", "Human non-vocal", "Human vocal",
                "Human whistle", "Noise", "Power tools", "Siren"}

def category(model, sci, groups=None):
    """bird / insect / amphibian / mammal / reptile / anthropogenic / geophony / other."""
    groups = groups if groups is not None else _bn30_groups()
    if model == "bn24":
        return "anthropogenic" if sci in BN24_NONBIRD and sci not in ("Dog", "Environmental", "Noise") else (
            "other" if sci in BN24_NONBIRD else "bird")
    if model == "perch" and not re.match(r"^[A-Z][a-z]+ [a-z\-]+$", sci):
        return "sound_event"          # FSD50K classes (Speech, Gunshot_and_gunfire, Engine ...)
    grp = groups.get(sci)
    if grp is None:                    # species BirdNET 3.0 lacks: use the most common group of its genus there
        grp = _genus_groups(id(groups), groups).get(sci.split(" ")[0])
    return {"Aves": "bird", "Insecta": "insect", "Amphibia": "amphibian", "Mammalia": "mammal", "Reptilia": "reptile",
            "Anthropogenic": "anthropogenic", "Geophony": "geophony", "Music": "anthropogenic"}.get(grp, "other" if grp else "unknown")

def file_time(fn):
    m = re.search(r"(\d{8})_(\d{6})", fn)
    return pd.to_datetime(m.group(1) + m.group(2), format="%Y%m%d%H%M%S") if m else pd.NaT

def load(model):
    """All rows of a full run: file, minute start time, start/end in the file, label, scientific name, score."""
    d = pd.read_parquet(W / f"runs/{model}/BirdNET_CombinedTable.parquet")
    d = d.rename(columns={"Start (s)": "start", "End (s)": "end", "Scientific name": "sci", "Common name": "common",
                          "Confidence": "score", "File": "path"})
    d["file"] = d["path"].str.rsplit("/", n=1).str[-1]
    ft = {f: file_time(f) for f in d["file"].unique()}
    d["t_file"] = d["file"].map(ft)
    d["t"] = d["t_file"] + pd.to_timedelta(d["start"], unit="s")
    d["model"] = model
    groups = _bn30_groups()
    cats = {s: category(model, s, groups) for s in d["sci"].unique()}
    d["cat"] = d["sci"].map(cats)
    return d.drop(columns=["path"])

def lists():
    """Species lists as sets of model labels' scientific names, per model."""
    J = json.load(open(W / "lists/lists.json"))
    out = {}
    for m in MODELS:
        match = J["match"][m]
        sci = lambda lab: lab.split("_")[0] if m != "perch" else lab
        out[m] = {lst: {sci(match[k]) for k in J["keys"][lst] if k in match} for lst in ["strict", "broad"]}
    G = json.load(open(W / "lists/geo_w35.json"))
    for m, ver in [("bn24", "2.4"), ("bn30", "3.0")]:
        out[m]["geo"] = {k.split("_")[0] for k in G[f"{ver}_0.03"]}
    return out, J

def key_of_sci(J):
    """model scientific name -> GBIF key (only for species on the broad list)."""
    out = {}
    for m in MODELS:
        for k, lab in J["match"][m].items():
            out.setdefault(m, {})[lab.split("_")[0] if m != "perch" else lab] = k
    return out

def rescore_sensitivity(p, s):
    """BirdNET sensitivity s shifts each logit by 10*(s-1) before the sigmoid (birdnet v2.4/3.0 docs)."""
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return 1 / (1 + np.exp(-(np.log(p / (1 - p)) + 10 * (s - 1))))
