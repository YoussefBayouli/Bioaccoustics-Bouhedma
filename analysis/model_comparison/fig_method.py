"""Methodology diagram for the BirdNET vs Perch comparison (one PNG, for readers new to the project)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import sys, json
out = sys.argv[1]; N = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
TXT, SUB, LINE = "#191919", "#666666", "#9c9c9c"
C = {"data": "#cce3fd", "list": "#ddf3ec", "model": "#fde6d8", "evid": "#efe9fc", "out": "#efefef"}
fig, ax = plt.subplots(figsize=(16, 9.6)); ax.set_xlim(0, 160); ax.set_ylim(10, 105); ax.axis("off")
def box(x, y, w, h, title, lines, fill):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.6", fc=fill, ec="none"))
    ax.text(x + 1.5, y + h - 2.2, title, fontsize=11.5, weight="bold", color=TXT, va="top")
    ax.text(x + 1.5, y + h - 6.4, "\n".join(lines), fontsize=9, color=TXT, va="top", linespacing=1.45)
def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=1.6, color=LINE))
ax.text(0, 103, "How the BirdNET vs Perch comparison was done", fontsize=17, weight="bold", color=TXT, va="top")
ax.text(0, 98.5, "One night at Bouhedma (16-17 Sep 2026). Nobody listened to the audio, so 'ground truth' is built from five independent lines of evidence.",
        fontsize=10.5, color=SUB, va="top")
# row 1
box(0, 68, 36, 24, "1  Recordings", [f"762 files x 58 s = 12.3 h", "48 kHz mono, one per minute", "19:12 -> 07:53 (night + dawn)", "GPS from the recorder log:", "34.417 N, 9.625 E"], C["data"])
box(41, 68, 52, 24, "2  Which species are possible here?", [f"GBIF records within ~50 km, Aug-Oct: {N.get('gbif_local_season','88')} species",
    f"GBIF records within ~50 km, any month: {N.get('gbif_local','234')}", f"Central Tunisia in September: {N.get('gbif_region_sep','119')}",
    "+ species documented for the park (KBA, BirdLife, literature)", f"-> strict list {N.get('strict','148')}, broad list {N.get('broad','273')}",
    f"(BirdNET's own location filter: only {N.get('geo','36')})"], C["list"])
box(98, 68, 62, 24, "3  Three models, every species, all scores kept", ["BirdNET 2.4  - 3 s windows, 6,521 classes, 1 s hop",
    "BirdNET 3.0  - 3 s windows, 11,725 classes, 1 s hop", "Perch 2.0     - 5 s windows, 14,795 classes, 2.5 s hop",
    "score floor 0.001, top 20 labels per window", "-> settings tested afterwards without re-running:",
    "threshold, sensitivity (exact), overlap (exact), species filter"], C["model"])
arrow(36, 80, 41, 80); arrow(93, 80, 98, 80)
# row 2: evidence
ax.text(0, 63.5, "4  Evidence used instead of labelled data", fontsize=12, weight="bold", color=TXT, va="top")
ev = [("A  Out-of-region control", ["Detections of species never", "recorded in the region are", "counted as errors: a lower", "bound on the false-positive rate"]),
      ("B  Model agreement", ["Same species in the same", "minute by models trained", "on different data"]),
      ("C  Reference recordings", ["Each clip compared with", f"{N.get('refs','810')} xeno-canto recordings", f"of {N.get('ref_species','102')} species (Perch embeddings),", "against random night audio"]),
      ("D  Spectrogram review", ["Clip next to a reference", "of the claimed species,", "checked by eye (Claude),", "not by listening"]),
      ("E  Time and season", ["Night vs dawn activity,", "September status in", "Tunisia (GBIF records)"])]
for i, (t, l) in enumerate(ev):
    box(i * 32.2, 38, 30, 19.5, t, l, C["evid"])
arrow(67, 68, 67, 58.3); arrow(129, 68, 129, 58.3)
# row 3
box(0, 11, 76, 19, "5  Decision for every species", ["Confirmed: spectrogram matches + (reference check >= 50 % or >= 2 models)",
    "Probable: spectrogram plausible + (reference check or >= 2 models)",
    "Possible: one supporting line;  Rejected: spectrogram mismatch / day bird only at night",
    "-> species list for the night, activity by hour",
    "-> best settings per model; training-data bias per species (GBIF archives)"], C["out"])
box(80, 11, 80, 19, "6  Non-bird sounds (poaching, people, vehicles)", ["Model sound classes: gun, engine, chainsaw, human voice, dog (BirdNET),",
    "  gunshot, speech, vehicle, sawing, power tool ... (Perch, 198 classes)",
    "+ independent detector of sudden broadband impulses (shot-like)",
    "+ spectrogram review of every strong candidate"], C["out"])
for x in [15, 47, 70, 111, 143]: arrow(x, 38, x, 30.8)
fig.savefig(out, dpi=110, bbox_inches="tight", facecolor="white"); print(out)
