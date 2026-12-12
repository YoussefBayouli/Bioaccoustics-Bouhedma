"""Combine the five lines of evidence into one verdict per bird species. Writes verify/species_verdicts.csv.

Operating points (per model): BirdNET 2.4 / 3.0 at score >= 0.5 (common default) restricted to the strict list;
Perch 2.0 at the threshold whose out-of-region rate matches BirdNET 3.0 at 0.5 (Perch scores are softmax, not sigmoid).

Evidence per species:
 A  regional plausibility: on the strict list; GBIF records within ~50 km in Aug-Oct
 B  agreement: number of models detecting it; minutes where >= 2 models detect it
 C  reference check: share of its top-scoring sampled detections that match xeno-canto references (Perch embeddings)
 D  spectrogram review (Claude, by eye): match / plausible / inconclusive / mismatch
 E  time: diurnal-only species detected only between 20:00 and 05:00 is implausible
Verdict:
 Rejected  : D = mismatch, or E implausible with C < 0.5
 Confirmed : D = match and (C >= 0.5 or B >= 2 models)
 Probable  : D = plausible and (C >= 0.5 or B >= 2); or, if not reviewed, B >= 2 models with same-minute agreement and C >= 0.5
             (an inconclusive spectrogram review caps a species at Possible)
 Possible  : one supporting line (B >= 2, C >= 0.5, or D plausible)
 Unverified: detected, nothing else supports it"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from common import *

V = W / "verify"
P = pd.read_parquet(V / "minute_presence.parquet"); M = json.load(open(V / "metrics.json"))
LS, J = lists(); G = json.load(open(W / "gbif/gbif_facets.json"))
models = sorted(P.model.unique(), key=MODELS.index)

def matched_perch_thr():
    if "perch" not in models: return None
    target = [r for r in M["neg_control"]["bn30"] if r["thr"] == 0.5][0]["out_of_region"]
    best = min(M["neg_control"]["perch"], key=lambda r: abs(r["out_of_region"] - target))
    return best["thr"]
THR = {"bn24": 0.5, "bn30": 0.5, "perch": matched_perch_thr()}
NOCTURNAL_OK = {"Athene noctua", "Tyto alba", "Bubo bubo", "Bubo ascalaphus", "Otus scops", "Asio otus", "Strix aluco",
    "Caprimulgus ruficollis", "Caprimulgus europaeus", "Caprimulgus aegyptius", "Burhinus oedicnemus", "Coturnix coturnix",
    "Nycticorax nycticorax", "Ardea cinerea", "Ardea purpurea", "Botaurus stellaris", "Actitis hypoleucos", "Tringa ochropus",
    "Tringa glareola", "Tringa nebularia", "Tringa totanus", "Numenius arquata", "Numenius phaeopus", "Charadrius dubius",
    "Charadrius hiaticula", "Charadrius alexandrinus", "Calidris alpina", "Calidris minuta", "Gallinago gallinago",
    "Himantopus himantopus", "Erithacus rubecula", "Turdus philomelos", "Turdus merula", "Luscinia megarhynchos",
    "Anthus trivialis", "Motacilla flava", "Emberiza hortulana", "Phoenicurus phoenicurus", "Ficedula hypoleuca",
    "Rallus aquaticus", "Gallinula chloropus", "Fulica atra", "Porzana porzana", "Anas platyrhynchos", "Alectoris barbara",
    "Anas crecca", "Spatula querquedula", "Mareca penelope", "Egretta garzetta", "Ardea alba", "Bubulcus ibis", "Platalea leucorodia",
    "Phoenicopterus roseus", "Tadorna tadorna", "Chroicocephalus genei", "Chroicocephalus ridibundus", "Larus michahellis",
    "Hydroprogne caspia", "Calidris ferruginea", "Limosa limosa", "Recurvirostra avosetta", "Melanitta nigra", "Tachybaptus ruficollis"}  # waterbirds move and call at night

B = P[(P.cat == "bird") & P.key.notna()].copy()
B["thr"] = B.model.map(THR); B = B[B.score >= B.thr]
B = B[B.apply(lambda r: r.sci in LS[r.model]["strict"], axis=1)]
B["hour"] = B.file.str[16:18].astype(int)
names = {}
for k, ns in J["syn"].items(): names[k] = ns[0]
pref = {}  # display name = BirdNET 3.0 label if possible
for m in ["perch", "bn24", "bn30"]:
    for k, lab in J["match"].get(m, {}).items(): pref[k] = lab.split("_")[0] if m != "perch" else lab
common = {}
for m in ["perch", "bn24", "bn30"]:
    if m in models:
        for r in P[(P.model == m) & P.key.notna()][["key", "sci"]].drop_duplicates().itertuples(): pass
cn = {}
for f in [W / "runs/bn30/BirdNET_CombinedTable.parquet", W / "runs/bn24/BirdNET_CombinedTable.parquet"]:
    if f.exists():
        x = pd.read_parquet(f, columns=["Scientific name", "Common name"]).drop_duplicates()
        for s, c in x.itertuples(index=False): cn.setdefault(s, c)

ref = pd.read_parquet(V / "ref_check.parquet") if (V / "ref_check.parquet").exists() else None
vis = json.load(open(V / "visual_notes.json")) if (V / "visual_notes.json").exists() else {}
local_season = G["counts"]["local_aug_oct"]; local_all = G["counts"]["local_all"]
rows = []
for key, g in B.groupby("key"):
    sci = pref.get(key, g.sci.iloc[0])
    per_model = {m: int(g[g.model == m].file.nunique()) for m in models}
    n_models = sum(v > 0 for v in per_model.values())
    mins = g.groupby("file").model.nunique(); same_minute = int((mins >= 2).sum())
    C = np.nan; n_ref = 0
    if ref is not None:
        r = ref[ref.key.astype(str) == str(key)].sort_values("score", ascending=False)
        r = r.groupby("model").head(3)            # top-scoring samples per model
        n_ref = len(r); C = float(r.supported.mean()) if n_ref else np.nan
    names_all = set(J["syn"].get(key, [])) | {sci}
    vv = next((vis[n] for n in names_all if n in vis), None); D = vv[0] if vv else "not reviewed"
    hours = sorted(g.hour.unique()); night_only = all(h >= 20 or h < 5 for h in hours)
    E_bad = night_only and not (names_all & NOCTURNAL_OK)
    Cok = (not np.isnan(C)) and C >= 0.5
    if D == "mismatch" or (E_bad and not Cok): verdict = "Rejected"
    elif D == "match" and (Cok or n_models >= 2): verdict = "Confirmed"
    elif (D == "plausible" and (Cok or n_models >= 2)) or (D == "not reviewed" and n_models >= 2 and same_minute > 0 and Cok): verdict = "Probable"
    elif n_models >= 2 or Cok or D in ("plausible", "match"): verdict = "Possible"
    else: verdict = "Unverified"
    rows.append({"key": key, "sci": sci, "common": cn.get(sci, ""), **{f"min_{m}": per_model[m] for m in models},
                 "n_models": n_models, "same_minute": same_minute, "ref_support": C, "n_ref": n_ref, "visual": D,
                 "visual_note": vv[1] if vv else "", "gbif_local_augoct": local_season.get(key, 0), "gbif_local_any": local_all.get(key, 0),
                 "hours": ",".join(f"{h:02d}" for h in hours), "night_only_diurnal": E_bad, "verdict": verdict})
S = pd.DataFrame(rows)
order = {"Confirmed": 0, "Probable": 1, "Possible": 2, "Unverified": 3, "Rejected": 4}
S["o"] = S.verdict.map(order); S = S.sort_values(["o", "n_models"], ascending=[True, False]).drop(columns="o")
S.to_csv(V / "species_verdicts.csv", index=False)
json.dump({"thresholds": THR}, open(V / "operating_points.json", "w"))
print("thresholds", THR); print(S.verdict.value_counts().to_dict())
print(S[["sci", "common"] + [f"min_{m}" for m in models] + ["ref_support", "visual", "verdict"]].to_string(index=False))
