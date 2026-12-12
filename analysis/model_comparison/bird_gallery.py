"""Picture of every bird species kept by the analysis (confirmed / probable / possible), with names and photo credits."""
import json, sys, textwrap
from pathlib import Path
import pandas as pd
from PIL import Image, ImageOps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent))
idx = {o["sci"]: o for o in json.load(open(W / "birdpics/index.json"))}
S = pd.read_csv(W / "verify/species_verdicts.csv"); S = S[S.verdict.isin(["Confirmed", "Probable", "Possible"])]
VCOL = {"Confirmed": "#008a17", "Probable": "#257de0", "Possible": "#c98a00"}
INFO = {"Confirmed": "spectrogram matches a reference + a second line of evidence",
        "Probable": "spectrogram plausible + a second line of evidence",
        "Possible": "one supporting line only; needs listening"}
TXT, SUB = "#191919", "#666666"
NC = 7
groups = [(v, S[S.verdict == v]) for v in ["Confirmed", "Probable", "Possible"]]
rows = sum(-(-len(g) // NC) for _, g in groups)
tile_w, tile_h, head_h = 2.25, 3.05, 0.55
fig = plt.figure(figsize=(NC * tile_w, rows * tile_h + len(groups) * head_h + 1.75), facecolor="white")
H = fig.get_figheight(); Wd = fig.get_figwidth()
fig.text(0.012, 1 - 0.25 / H, "Birds detected at Bouhedma, night of 16-17 September 2026", fontsize=18, weight="bold", color=TXT, va="top")
fig.text(0.012, 1 - 0.75 / H, "BirdNET 2.4, BirdNET 3.0 and Perch 2.0 on 762 one-minute recordings; verdicts from five lines of evidence "
         "(not yet confirmed by listening). Minutes = most minutes any model detected the species.", fontsize=10.5, color=SUB, va="top")
y = H - 1.3
def crop(im):
    im = ImageOps.exif_transpose(im).convert("RGB"); w, h = im.size; s = min(w, h)
    top = max(0, int((h - s) * 0.35)); left = (w - s) // 2
    return im.crop((left, top, left + s, top + s)).resize((500, 500), Image.LANCZOS)
for v, g in groups:
    fig.text(0.012, (y - 0.12) / H, f"{v}  ({len(g)})", fontsize=13.5, weight="bold", color=VCOL[v], va="top")
    fig.text(2.4 / Wd, (y - 0.17) / H, INFO[v], fontsize=9.5, color=SUB, va="top")
    y -= head_h
    for i, r in enumerate(g.itertuples()):
        row, col = divmod(i, NC)
        x0 = col * tile_w; y0 = y - (row + 1) * tile_h
        ax = fig.add_axes([(x0 + 0.1) / Wd, (y0 + 1.0) / H, (tile_w - 0.2) / Wd, (tile_h - 1.05) / H])
        o = idx.get(r.sci, {})
        if o.get("path"): ax.imshow(crop(Image.open(W / o["path"])))
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values(): s.set_edgecolor(VCOL[v]); s.set_linewidth(2.5)
        mins = int(max(getattr(r, c) for c in ["min_bn24", "min_bn30", "min_perch"]))
        cx = (x0 + 0.12) / Wd
        fig.text(cx, (y0 + 0.88) / H, textwrap.shorten(r.common, 26, placeholder="..."), fontsize=10.5, weight="bold", color=TXT, va="top")
        fig.text(cx, (y0 + 0.66) / H, r.sci, fontsize=9.5, style="italic", color=TXT, va="top")
        fig.text(cx, (y0 + 0.45) / H, f"{mins} min", fontsize=9, color=VCOL[v], weight="bold", va="top")
        cred = f"Photo: {textwrap.shorten(o.get('artist', '?'), 30, placeholder='...')}, {o.get('license', '')}"
        fig.text(cx, (y0 + 0.24) / H, cred, fontsize=6.3, color=SUB, va="top")
    y -= -(-len(g) // NC) * tile_h
fig.text(0.012, 0.12 / H, "Photos: Wikimedia Commons (licences and links in figures/14_birds_detected_credits.md). "
         "Photos show the species, not the individuals recorded.", fontsize=8.5, color=SUB)
out = Path(sys.argv[1]); fig.savefig(out, dpi=110, facecolor="white", pil_kwargs={"quality": 88} if out.suffix == ".jpg" else {})
cr = ["# Photo credits for `14_birds_detected.jpg`", "", "All photos from Wikimedia Commons (lead image of the species' English Wikipedia article), "
      "cropped and resized.", "", "| Species | Author | Licence | Source |", "|---|---|---|---|"]
for v, g in groups:
    for r in g.itertuples():
        o = idx.get(r.sci, {})
        cr.append(f"| {r.common} (*{r.sci}*) | {o.get('artist', '').replace('|', '/')} | {o.get('license', '')} | {o.get('page', '')} |")
open(out.parent / "14_birds_detected_credits.md", "w").write("\n".join(cr) + "\n"); print(out)
