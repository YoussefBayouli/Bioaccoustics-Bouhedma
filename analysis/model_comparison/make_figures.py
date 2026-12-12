"""Figures for the BirdNET vs Perch comparison (static PNGs for the repository)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from common import *

F = W / "figs"; F.mkdir(exist_ok=True); V = W / "verify"
M = json.load(open(V / "metrics.json")); models = M["models"]
TXT, SUB, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": TXT, "xtick.color": SUB, "ytick.color": SUB,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.axisbelow": True, "legend.frameon": False, "figure.facecolor": "white"})

def title(fig, t, s=None):
    fig.text(0.01, 0.985, t, fontsize=14, weight="bold", color=TXT, va="top")
    if s: fig.text(0.01, 0.935, s, fontsize=10, color=SUB, va="top")

def save(fig, name):
    fig.savefig(F / name, dpi=130, bbox_inches="tight"); plt.close(fig); print(F / name)

def fig_coverage():
    fig, ax = plt.subplots(figsize=(9, 3.6)); fig.subplots_adjust(top=0.78)
    n = M["coverage"]["n_keys"]["strict"]
    rows = [(NAMES[m], M["coverage"][m]["strict"], COLORS[m]) for m in models]
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [n] * len(rows), color="#efefef", height=0.55)
    ax.barh(y, [r[1] for r in rows], color=[r[2] for r in rows], height=0.55)
    for yi, r in zip(y, rows):
        ax.text(r[1] + 1.5, yi, f"{r[1]} of {n}", va="center", fontsize=10, color=TXT)
    ax.set_yticks(y, [r[0] for r in rows]); ax.set_xlim(0, n * 1.15); ax.grid(axis="y", visible=False)
    ax.set_xlabel("species of the strict regional list that the model can name")
    title(fig, "Can each model name the birds expected here?",
          f"Strict list = {n} species recorded near Bouhedma in Aug-Oct or in central Tunisia in September, plus park records.\n"
          "BirdNET 2.4 lacks e.g. Thick-billed Lark, Tristram's Warbler, Fulvous Babbler, Bonelli's Eagle.")
    save(fig, "02_list_coverage.png")

def fig_negative_control():
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3)); fig.subplots_adjust(top=0.78, wspace=0.28)
    for m in models:
        r = pd.DataFrame(M["neg_control"][m])
        axs[0].plot(r.thr, 100 * r.out_of_region, color=COLORS[m], lw=2, marker="o", ms=4, label=NAMES[m])
        axs[1].plot(r.thr, r.species_strict, color=COLORS[m], lw=2, marker="o", ms=4, label=NAMES[m])
    axs[0].set_xlabel("score threshold"); axs[0].set_ylabel("% of bird detections that are\nspecies never recorded in the region")
    axs[0].set_ylim(0, 100); axs[0].legend(loc="upper right")
    axs[1].set_xlabel("score threshold"); axs[1].set_ylabel("strict-list species detected\n(at least one window)")
    axs[1].legend(loc="upper right")
    title(fig, "Without a species list, many detections are impossible species",
          "Left: an error rate we can measure without labels (out-of-region species = certain errors; true errors are higher).\n"
          "Right: what a threshold costs in species found. No species filter applied.")
    save(fig, "03_out_of_region_vs_threshold.png")

def fig_filters():
    rows = []
    for m in models:
        for r in M["filters"][m]:
            if r["thr"] == (0.25 if m == "perch" else 0.5): rows.append({**r, "model": m})
    d = pd.DataFrame(rows); order = ["none", "geo", "broad", "strict"]
    lab = {"none": "no filter", "geo": "BirdNET location filter", "broad": "broad list (273)", "strict": "strict list (148)"}
    fig, ax = plt.subplots(figsize=(11, 4)); fig.subplots_adjust(top=0.76)
    w = 0.8 / len(models)
    for i, m in enumerate(models):
        g = d[d.model == m].set_index("filter").reindex(order)
        x = np.arange(len(order)) + (i - (len(models) - 1) / 2) * w
        ax.bar(x, g.species, width=w * 0.92, color=COLORS[m], label=NAMES[m] + (" (thr 0.25)" if m == "perch" else " (thr 0.5)"))
        for xi, v in zip(x, g.species):
            if not np.isnan(v): ax.text(xi, v + 3, int(v), ha="center", fontsize=8, color=TXT)
    ax.set_xticks(range(len(order)), [lab[o] for o in order]); ax.set_ylabel("bird species reported"); ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    title(fig, "Species reported for the night under each species filter",
          "Same detections, filtered afterwards. The location filter keeps few species; the lists keep only regionally recorded ones.")
    save(fig, "04_filters.png")

def fig_sensitivity():
    bm = [m for m in models if m in M["sensitivity"]]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2)); fig.subplots_adjust(top=0.78, wspace=0.28)
    for m in bm:
        r = pd.DataFrame(M["sensitivity"][m]); r = r[r.thr == 0.5]
        axs[0].plot(r.sens, 100 * r.out_of_region, color=COLORS[m], lw=2, marker="o", ms=5, label=NAMES[m])
        axs[1].plot(r.sens, r.species_strict, color=COLORS[m], lw=2, marker="o", ms=5, label=NAMES[m])
    for ax in axs: ax.axvline(1.0, color="#bdbdbd", lw=1, ls="--"); ax.set_xlabel("sensitivity (BirdNET setting, default 1.0)")
    axs[0].set_ylabel("% out-of-region detections"); axs[0].set_ylim(0, 100); axs[1].set_ylabel("strict-list species detected")
    axs[0].legend(); axs[1].legend()
    title(fig, "BirdNET sensitivity: more species, but more errors",
          "Threshold 0.5. Sensitivity shifts every logit by 10 x (s - 1) before the sigmoid (checked exactly against a real run).")
    save(fig, "05_sensitivity.png")

def fig_overlap():
    fig, ax = plt.subplots(figsize=(9, 3.8)); fig.subplots_adjust(top=0.76)
    for m in models:
        r = pd.DataFrame(M["overlap"][m]); r = r[r.thr == (0.5 if m != "perch" else 0.25)]
        ax.plot(r.overlap, r.species_minutes, color=COLORS[m], lw=2, marker="o", ms=6, label=NAMES[m])
    ax.set_xlabel("window overlap (s)"); ax.set_ylabel("species-minutes detected\n(strict list)"); ax.legend()
    title(fig, "Overlapping windows catch more calls", "BirdNET at threshold 0.5, Perch at 0.25. Same runs, windows sub-sampled.")
    save(fig, "06_overlap.png")

VCOL = {"Confirmed": "#008a17", "Probable": "#257de0", "Possible": "#f2a600", "Unverified": "#9c9c9c", "Rejected": "#ec4647"}

def fig_refcheck():
    R = pd.read_parquet(V / "ref_check.parquet")
    fig, ax = plt.subplots(figsize=(10, 4.2)); fig.subplots_adjust(top=0.76)
    for m in models:
        r = R[R.model == m]
        if not len(r): continue
        q = np.unique(np.quantile(r.score, np.linspace(0, 1, 6)))
        r = r.assign(b=pd.cut(r.score, q, include_lowest=True))
        g = r.groupby("b", observed=True).agg(x=("score", "median"), y=("supported", "mean"), n=("supported", "size"))
        ax.plot(g.x, 100 * g.y, color=COLORS[m], lw=2, marker="o", ms=6, label=f"{NAMES[m]} (n={len(r)})")
    ax.set_xlabel("model score (median of each fifth of the sampled detections)"); ax.set_ylabel("% matching xeno-canto\nreferences of the species")
    ax.set_ylim(0, 100); ax.legend(loc="upper left")
    title(fig, "Higher scores match the reference recordings more often",
          "Detections sampled across score bins (strict list). Match = claimed species ranks 1-2 among 100+ reference species\n"
          "and beats random night audio (Perch embeddings: favours Perch somewhat, independent of BirdNET).")
    save(fig, "07_reference_check.png")

def fig_verdicts():
    S = pd.read_csv(V / "species_verdicts.csv"); S = S[S.verdict != "Unverified"].head(40)
    ms = [m for m in models if f"min_{m}" in S]
    fig, ax = plt.subplots(figsize=(11, 0.32 * len(S) + 2.2)); fig.subplots_adjust(top=1 - 1.25 / (0.32 * len(S) + 2.2))
    y = np.arange(len(S))[::-1]
    for i, m in enumerate(ms):
        v = S[f"min_{m}"].values
        ax.scatter(np.full(len(S), i), y, s=np.where(v > 0, 18 + 6 * np.sqrt(v), 0), color=COLORS[m], zorder=3)
        for yi, vi in zip(y, v):
            if vi > 0: ax.text(i + 0.18, yi, str(vi), va="center", fontsize=7.5, color=SUB)
    for yi, (vd, c) in enumerate(zip(S.verdict[::-1], S.ref_support[::-1])):
        ax.text(len(ms) + 0.1, yi, vd, va="center", fontsize=8.5, color=VCOL[vd], weight="bold")
        ax.text(len(ms) + 1.25, yi, "-" if pd.isna(c) else f"{100 * c:.0f}%", va="center", fontsize=8, color=SUB)
    for yi, vis in enumerate(S.visual[::-1]):
        ax.text(len(ms) + 1.9, yi, vis, va="center", fontsize=8, color=SUB)
    ax.set_yticks(y, [f"{c} ({s})" if isinstance(c, str) and c else s for s, c in zip(S.sci, S.common)], fontsize=8.5)
    ax.set_xticks(list(range(len(ms))) + [len(ms) + 0.4, len(ms) + 1.4, len(ms) + 2.3], [NAMES[m] for m in ms] + ["verdict", "ref.", "spectrogram"], fontsize=8.5)
    ax.set_xlim(-0.5, len(ms) + 3); ax.grid(False); ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(length=0)
    title(fig, "Which birds were really there? Minutes detected per model and final verdict",
          "Dots: minutes (58 s files) with a detection at the operating threshold; size grows with minutes. ref. = share of top detections matching references.")
    save(fig, "08_species_verdicts.png")

def fig_activity():
    S = pd.read_csv(V / "species_verdicts.csv"); keep = S[S.verdict.isin(["Confirmed", "Probable"])]
    P = pd.read_parquet(V / "minute_presence.parquet"); TH = json.load(open(V / "operating_points.json"))["thresholds"]
    P = P[P.model.map(TH).notna()]; P = P[P.score >= P.model.map(TH)]
    P["hour"] = P.file.str[16:18].astype(int); hours = [19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5, 6, 7]
    rows, labels = [], []
    for r in keep.itertuples():
        g = P[P.key.astype(str) == str(r.key)]
        rows.append([g[g.hour == h].file.nunique() for h in hours]); labels.append(r.common or r.sci)
    extra = {"Frogs (Pelophylax, BirdNET 3.0)": (P.model == "bn30") & P.sci.str.startswith("Pelophylax"),
             "Dog (BirdNET 2.4 + 3.0)": P.sci.isin(["Dog", "Canis familiaris"]),
             "Human voice (any model)": P.sci.isin(["Human vocal", "Homo sapiens", "Speech", "Male_speech_and_man_speaking",
                                                   "Female_speech_and_woman_speaking", "Conversation", "Human_voice", "Shout"])}
    for lab, mask in extra.items():
        g = P[mask]; rows.append([g[g.hour == h].file.nunique() for h in hours]); labels.append(lab)
    A = np.array(rows, float)
    fig, ax = plt.subplots(figsize=(11, 0.36 * len(rows) + 2.2)); fig.subplots_adjust(top=1 - 1.2 / (0.36 * len(rows) + 2.2))
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    ax.imshow(A, aspect="auto", cmap=cmap, vmin=0, vmax=60)
    for i in range(A.shape[0]):
        for j in range(A.shape[1]):
            if A[i, j] > 0: ax.text(j, i, int(A[i, j]), ha="center", va="center", fontsize=7.5, color="white" if A[i, j] > 30 else TXT)
    ax.axhline(len(keep) - 0.5, color=TXT, lw=1)
    ax.set_xticks(range(len(hours)), [f"{h:02d}h" for h in hours]); ax.set_yticks(range(len(labels)), labels, fontsize=8.5); ax.grid(False)
    ax.axvline(9.5, color="#f47230", lw=1.5, ls="--"); ax.text(9.55, -0.7, "dawn 05:10-06:05", color="#f47230", fontsize=8)
    title(fig, "When were they calling? Minutes per hour (of 60) with a detection",
          "Confirmed and probable birds above the line; frogs, dogs and people below. Recording 19:12 -> 07:53.")
    save(fig, "09_activity_by_hour.png")

def fig_nonbird():
    P = pd.read_parquet(V / "minute_presence.parquet")
    groups = {"Dog": ["Dog", "Canis familiaris", "Canis latrans", "Bark"], "Human voice": ["Human vocal", "Homo sapiens", "Speech", "Male_speech_and_man_speaking",
              "Female_speech_and_woman_speaking", "Conversation", "Human_voice", "Shout", "Yell"],
              "Vehicle / engine": ["Engine", "Motor vehicle", "Vehicle", "Car", "Car_passing_by", "Truck", "Motorcycle", "Idling", "Accelerating_and_revving_and_vroom", "Traffic_noise_and_roadway_noise"],
              "Gunshot / explosion": ["Gun", "Gunshot_and_gunfire", "Explosion", "Boom", "Fireworks"],
              "Chainsaw / sawing / tools": ["Chainsaw", "Sawing", "Power tool", "Power tools", "Power_tool", "Tools", "Hammer", "Wood"],
              "Livestock": ["Livestock_and_farm_animals_and_working_animals", "Chicken_and_rooster", "Fowl", "Capra hircus", "Ovis aries", "Bos taurus", "Equus asinus"]
              }
    TH = {"bn24": 0.5, "bn30": 0.5, "perch": 0.2}
    fig, ax = plt.subplots(figsize=(12, 4.6)); fig.subplots_adjust(top=0.8)
    t0 = pd.Timestamp("2026-09-16 19:12:02")
    for i, (lab, names) in enumerate(groups.items()):
        for j, m in enumerate(models):
            g = P[(P.model == m) & P.sci.isin(names) & (P.score >= TH[m])]
            if not len(g): continue
            x = (g.file.map(file_time) - t0).dt.total_seconds() / 3600 + 19.2
            ax.scatter(x, np.full(len(g), i + (j - 1) * 0.22), s=12, color=COLORS[m], label=NAMES[m] if i == 0 or lab == "Human voice" else None)
    T = pd.read_csv(W / "events/transients.csv"); T = T[(T.rise_db >= 30) & (T.peak_dbfs > -12)]
    x = (T.file.map(file_time) - t0).dt.total_seconds() / 3600 + 19.2 + T.t / 3600
    ax.scatter(x, np.full(len(T), len(groups)), s=22, marker="|", color=TXT, label="strong impulse (own detector)")
    ax.set_yticks(range(len(groups) + 1), list(groups) + ["Sudden loud impulse"]); ax.invert_yaxis()
    xt = [19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31]
    ax.set_xticks(xt, [f"{h % 24:02d}h" for h in xt]); ax.grid(axis="y", visible=False)
    h, l = ax.get_legend_handles_labels(); d = dict(zip(l, h)); ax.legend(d.values(), d.keys(), loc="upper left", bbox_to_anchor=(0, -0.1), fontsize=8.5, ncol=4)
    title(fig, "Non-bird sounds through the night (possible human disturbance)",
          "Model sound classes (BirdNET >= 0.5, Perch >= 0.2), one dot per minute; strong impulses from a separate energy detector.\n"
          "Perch names the dogs 'Coyote' (Canis latrans). Empty rows: nothing found. Gun-like candidates were checked by spectrogram: none is a shot.")
    save(fig, "10_nonbird_timeline.png")

NAFR = ["MA", "DZ", "TN", "LY", "EG", "EH", "SD"]; HI, LO = "#191919", "#c4c4c4"
SRCS = [("xeno-canto", "BirdNET + Perch"), ("Macaulay Library", "BirdNET"), ("iNaturalist (sounds)", "Perch 2.0"), ("Tierstimmenarchiv", "Perch 2.0")]

def fig_training_regions():
    S = json.load(open(W / "gbif/train_sources.json"))
    regs = [("EUROPE", "Europe"), ("NORTH_AMERICA", "North America"), ("LATIN_AMERICA", "Latin America"), ("ASIA", "Asia"),
            ("OCEANIA", "Oceania"), ("SSA", "Rest of Africa"), ("NAFR", "North Africa")]
    fig, axs = plt.subplots(1, 4, figsize=(14, 4.4), sharey=True); fig.subplots_adjust(top=0.70, wspace=0.12)
    for ax, (src, used) in zip(axs, SRCS):
        x = S[src]["birds"]; t = x["total"]; na = sum(x["country"].get(k, 0) for k in NAFR)
        val = {**x["region"], "NAFR": na, "SSA": x["region"].get("AFRICA", 0) - na}
        y = np.arange(len(regs))[::-1]; v = [100 * val.get(k, 0) / t for k, _ in regs]
        ax.barh(y, v, color=[HI if k == "NAFR" else LO for k, _ in regs], height=0.62)
        for yi, vi, (k, _) in zip(y, v, regs):
            n = val.get(k, 0)
            ax.text(vi + 1.2, yi, f"{vi:.1f}%" + (f"  ({n:,} rec.)" if k == "NAFR" else ""), va="center", fontsize=8.5,
                    color=TXT, weight="bold" if k == "NAFR" else "normal")
        ax.set_yticks(y, [l for _, l in regs]); ax.set_xlim(0, 105); ax.grid(axis="y", visible=False)
        ax.set_title(f"{src}\n{t:,} bird recordings\nused by {used}", fontsize=9.5, color=TXT, loc="left")
        ax.set_xlabel("% of the archive's bird recordings")
    title(fig, "Where the training audio comes from: North Africa is under 0.5 % of every archive",
          "Bird sound records in the archives BirdNET and Perch 2.0 learn from, by GBIF region (North Africa = MA, DZ, TN, LY, EG, EH, SD).\n"
          "Proxy: the models' exact training subsets are not published per region. GBIF holds only the curated Macaulay archive, not all eBird audio.")
    save(fig, "11_training_data_by_region.png")

AREA = {"TN": 163610, "DZ": 2381741, "MA": 446550, "LY": 1759540, "EG": 1001450, "ES": 505990, "PT": 92212, "FR": 551695,
        "IT": 301340, "GR": 131957, "DE": 357022, "GB": 243610}
CNAME = {"TN": "Tunisia", "DZ": "Algeria", "MA": "Morocco", "LY": "Libya", "EG": "Egypt", "ES": "Spain", "PT": "Portugal",
         "FR": "France", "IT": "Italy", "GR": "Greece", "DE": "Germany", "GB": "United Kingdom"}

def fig_training_countries():
    S = json.load(open(W / "gbif/train_sources.json"))
    cs = ["GB", "FR", "DE", "ES", "IT", "PT", "GR", "MA", "EG", "TN", "DZ", "LY"]
    n = {c: sum(S[s]["birds"]["country"].get(c, 0) for s, _ in SRCS) for c in cs}
    dens = {c: 1e4 * n[c] / AREA[c] for c in cs}
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True); fig.subplots_adjust(top=0.78, wspace=0.08)
    y = np.arange(len(cs))[::-1]; col = [HI if c in NAFR else LO for c in cs]
    for ax, val, lab, fmt in [(axs[0], n, "bird recordings in the 4 archives", "{:,.0f}"), (axs[1], dens, "recordings per 10,000 km2", "{:,.1f}")]:
        v = [val[c] for c in cs]; ax.barh(y, v, color=col, height=0.62)
        for yi, vi, c in zip(y, v, cs):
            ax.text(vi + max(v) * 0.01, yi, fmt.format(vi), va="center", fontsize=8.5, color=TXT, weight="bold" if c == "TN" else "normal")
        ax.set_xlabel(lab); ax.grid(axis="y", visible=False); ax.set_xlim(0, max(v) * 1.15)
    axs[0].set_yticks(y, [CNAME[c] for c in cs])
    title(fig, f"Tunisia has {n['TN']:,} recordings in the training archives; Spain {n['ES']:,}, France {n['FR']:,}",
          "xeno-canto + Macaulay (GBIF) + iNaturalist sounds + Tierstimmenarchiv, birds only. Right: the same counts per land area.")
    save(fig, "12_training_data_by_country.png")

def fig_species_bias():
    R = json.load(open(W / "gbif/train_species.json")); N = json.load(open(W / "gbif/key_names.json")); LS, J = lists()
    S = pd.read_csv(V / "species_verdicts.csv") if (V / "species_verdicts.csv").exists() else pd.DataFrame(columns=["key", "verdict"])
    vd = {str(k): v for k, v in zip(S.key, S.verdict)}
    tot = lambda r, k: sum(r[s][k] for s in ["xeno-canto", "Macaulay Library", "iNaturalist (sounds)"])
    rows = []
    for r in R:
        k = str(r["key"]); has = {m: k in J["match"].get(m, {}) for m in MODELS}
        rows.append({"key": k, "name": N[k]["name"], "eng": N[k]["vernacular"], "total": tot(r, "total"), "eu": tot(r, "europe"),
                     "na": tot(r, "nafrica"), "tn": tot(r, "tunisia"), "verdict": vd.get(k, ""), **has})
    D = pd.DataFrame(rows); D["share"] = D.na / D.total.clip(lower=1)
    D = D[D.total >= 5].sort_values("total", ascending=False).drop_duplicates("eng")   # drops stale synonym keys
    pick = pd.concat([D[D.verdict.isin(["Confirmed", "Probable", "Possible", "Rejected"])],
                      D[~D.bn24 & (D.verdict == "")].sort_values("total").head(12)]).drop_duplicates("key")
    pick = pick.assign(o=pick.verdict.map({"Confirmed": 0, "Probable": 1, "Possible": 2, "Rejected": 3}).fillna(4)).sort_values(["o", "total"], ascending=[True, False])
    D.to_csv(V / "training_bias_species.csv", index=False)
    h = 0.27 * len(pick) + 2.4
    fig, ax = plt.subplots(figsize=(12, h)); fig.subplots_adjust(top=1 - 1.35 / h, left=0.27, right=0.70)
    y = np.arange(len(pick))[::-1]
    for yi, r in zip(y, pick.itertuples()):
        ax.plot([max(r.na, 0.8), max(r.eu, 0.8)], [yi, yi], color="#e0e0e0", lw=2, zorder=1)
    ax.scatter(pick.eu.clip(lower=0.8), y, color=LO, s=34, zorder=2, label="recordings from Europe", edgecolor="white", linewidth=1)
    ax.scatter(pick.na.clip(lower=0.8), y, color=HI, s=34, zorder=3, label="recordings from North Africa", edgecolor="white", linewidth=1)
    ax.set_xscale("log"); ax.set_xlim(0.6, 6e4); ax.set_xlabel("recordings in xeno-canto + Macaulay + iNaturalist (log scale; 0 drawn at the left edge)")
    ax.set_yticks(y, [f"{r.eng} ({r.name})" if r.eng else r.name for r in pick.itertuples()], fontsize=8)
    for yi, r in zip(y, pick.itertuples()):
        lab = " ".join(("" if getattr(r, m) else "no ") + NAMES[m].replace("BirdNET ", "BN").replace("Perch 2.0", "Perch") for m in MODELS)
        ax.text(1.01, yi, f"{100 * r.share:4.1f}%  {r.verdict}", transform=ax.get_yaxis_transform(), va="center", fontsize=8,
                color=VCOL.get(r.verdict, SUB))
        miss = [NAMES[m] for m in MODELS if not getattr(r, m)]
        if miss: ax.text(1.22, yi, ", ".join(miss), transform=ax.get_yaxis_transform(), va="center", fontsize=7.5, color=SUB)
    ax.text(1.22, len(pick) - 0.2, "missing from", transform=ax.get_yaxis_transform(), fontsize=8, color=TXT, weight="bold")
    ax.text(1.01, len(pick) - 0.2, "N. Africa share, verdict", transform=ax.get_yaxis_transform(), fontsize=8, color=TXT, weight="bold")
    ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8.5, frameon=True, facecolor="white", edgecolor="white")
    split = (pick.o < 4).sum(); ax.axhline(len(pick) - split - 0.5, color=TXT, lw=0.8)
    title(fig, "Even the Bouhedma birds are learned mostly from European recordings",
          "Above the line: species detected tonight, with their verdict. Below: regional species never detected, with the fewest recordings.\n"
          "Desert and Maghreb specialists have tens of recordings at most; several are missing from a model's label set.")
    save(fig, "13_training_data_per_species.png")

if __name__ == "__main__":
    which = sys.argv[1:] or ["coverage", "negative_control", "filters", "sensitivity", "overlap"]
    for w in which: globals()["fig_" + w]()
