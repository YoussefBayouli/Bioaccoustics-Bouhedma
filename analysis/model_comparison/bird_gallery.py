"""Picture of the bird species detected with high confidence (default: Confirmed only), with names and photo credits.
Usage: bird_gallery.py <out.jpg> [Confirmed,Probable,...]"""
import json, sys, textwrap
from pathlib import Path
import pandas as pd
from PIL import Image, ImageOps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent))
idx = {o["sci"]: o for o in json.load(open(W / "birdpics/index.json"))}
KEEP = sys.argv[2].split(",") if len(sys.argv) > 2 else ["Confirmed"]
S = pd.read_csv(W / "verify/species_verdicts.csv"); S = S[S.verdict.isin(KEEP)]
VCOL = {"Confirmed": "#008a17", "Probable": "#257de0", "Possible": "#c98a00"}
INFO = {"Confirmed": "spectrogram matches a reference + a second line of evidence",
        "Probable": "spectrogram plausible + a second line of evidence",
        "Possible": "one supporting line only; needs listening"}
TXT, SUB = "#191919", "#666666"
NOTE = {"Galerida cristata": "or Thekla's Lark (similar voice)"}
groups = [(v, S[S.verdict == v]) for v in ["Confirmed", "Probable", "Possible"] if v in KEEP]
NC = 3 if len(S) <= 6 else 7
rows = sum(-(-len(g) // NC) for _, g in groups)
tile_w, tile_h, head_h = (3.4, 4.3, 0.55) if NC == 3 else (2.25, 3.05, 0.55)
fig = plt.figure(figsize=(NC * tile_w, rows * tile_h + len(groups) * head_h + 2.5), facecolor="white")
H = fig.get_figheight(); Wd = fig.get_figwidth()
fig.text(0.012, 1 - 0.25 / H, "Birds confirmed at Bouhedma, night of 16-17 Sep 2026", fontsize=17, weight="bold", color=TXT, va="top")
fig.text(0.012, 1 - 0.68 / H, "Only species whose spectrogram matches a reference recording AND have a second line of evidence.\n"
         "Detected by all three models (BirdNET 2.4, BirdNET 3.0, Perch 2.0). Minutes = most minutes any model detected it.\n"
         "Not yet confirmed by listening.", fontsize=10, color=SUB, va="top", linespacing=1.4)
y = H - 1.75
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
        fig.text(cx, (y0 + 0.88) / H, textwrap.shorten(r.common, 26, placeholder="..."), fontsize=12 if NC == 3 else 10.5, weight="bold", color=TXT, va="top")
        fig.text(cx, (y0 + 0.66) / H, r.sci, fontsize=11 if NC == 3 else 9.5, style="italic", color=TXT, va="top")
        fig.text(cx, (y0 + 0.45) / H, f"{mins} min", fontsize=9, color=VCOL[v], weight="bold", va="top")
        if r.sci in NOTE: fig.text(cx + 0.75 / Wd, (y0 + 0.45) / H, "* " + NOTE[r.sci], fontsize=8.5, color=SUB, va="top")
        cred = f"Photo: {textwrap.shorten(o.get('artist', '?'), 30, placeholder='...')}, {o.get('license', '')}"
        fig.text(cx, (y0 + 0.24) / H, cred, fontsize=6.3, color=SUB, va="top")
    y -= -(-len(g) // NC) * tile_h
fig.text(0.012, 0.75 / H, "Not shown (less certain): Little Owl, House / Spanish Sparrow and Thekla's Lark (only the genus is sure),\n"
         "Stone-curlew, Spotted Flycatcher, Greenfinch; and 12 'possible' species, incl. waterbirds detected in 1-3 minutes only.",
         fontsize=8.5, color=SUB, va="top", linespacing=1.4)
fig.text(0.012, 0.12 / H, "Photos: Wikimedia Commons (credits in 14_birds_detected_credits.md). They show the species, not the birds recorded.",
         fontsize=8, color=SUB)
out = Path(sys.argv[1]); fig.savefig(out, dpi=110, facecolor="white", pil_kwargs={"quality": 88} if out.suffix == ".jpg" else {})
cr = ["# Photo credits for `14_birds_detected.jpg`", "", "All photos from Wikimedia Commons (lead image of the species' English Wikipedia article), "
      "cropped and resized.", "", "| Species | Author | Licence | Source |", "|---|---|---|---|"]
for v, g in groups:
    for r in g.itertuples():
        o = idx.get(r.sci, {})
        cr.append(f"| {r.common} (*{r.sci}*) | {o.get('artist', '').replace('|', '/')} | {o.get('license', '')} | {o.get('page', '')} |")
open(out.parent / "14_birds_detected_credits.md", "w").write("\n".join(cr) + "\n"); print(out)
