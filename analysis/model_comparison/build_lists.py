"""Build evidence-based species lists for Bouhedma (week 35, mid-September) and match them to each model's labels.
strict = GBIF records within ~50 km in Aug-Oct  U  central-Tunisia records in September  U  species documented for the park
broad  = strict  U  GBIF records within ~50 km in any month  U  central-Tunisia Aug-Oct  U  expert-expected list (category R)
Names are matched through GBIF synonyms, because the models use different taxonomies (Sylvia/Curruca, Turdoides/Argya ...)."""
import os
import json, csv, sys, time, urllib.request, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import species_candidates as SC
H = {"User-Agent": "bioacoustics-research/1.0"}
def get(url):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))
        except Exception as e: time.sleep(2 + 3 * i); err = e
    raise err
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)); G = json.load(open(W / "gbif/gbif_facets.json"))
cache_p = W / "lists/gbif_names_cache.json"; cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
def key_of(name):
    k = "match:" + name
    if k not in cache:
        r = get("https://api.gbif.org/v1/species/match?" + urllib.parse.urlencode({"name": name, "class": "Aves"}))
        cache[k] = r.get("acceptedUsageKey") or r.get("speciesKey") or r.get("usageKey")
    return cache[k]
def names_of(key):
    k = "syn:" + str(key)
    if k not in cache:
        s = get(f"https://api.gbif.org/v1/species/{key}"); names = {s.get("canonicalName")}
        for x in get(f"https://api.gbif.org/v1/species/{key}/synonyms?limit=100").get("results", []):
            names.add(x.get("canonicalName"))
        cache[k] = sorted(n for n in names if n)
    return cache[k]
cnt = G["counts"]
strict_keys = set(cnt["local_aug_oct"]) | set(cnt["region_sep"])
broad_keys = strict_keys | set(cnt["local_all"]) | set(cnt["region_aug_oct"])
doc = {n: key_of(n) for n in SC.names(SC.D)}; exp = {n: key_of(n) for n in SC.names(SC.R)}
strict_keys |= {str(k) for k in doc.values() if k}; broad_keys |= strict_keys | {str(k) for k in exp.values() if k}
cache_p.write_text(json.dumps(cache))
syn = {k: names_of(k) for k in sorted(broad_keys)}; cache_p.write_text(json.dumps(cache))
# model labels
L = Path.home() / ".local/share/birdnet/acoustic-models"
labels = {
 "bn24": [l.strip() for l in open(L / "v2.4/tf/labels/en_us.txt") if l.strip()],
 "bn30": [r["scientific_name"] + "_" + r["common_name"] for r in csv.DictReader(open(next((L / "v3.0").glob("labels_raw-*.csv"))))],
 "perch": [l.strip() for l in open(L / "perch-v2/perch-v2-cpu/assets/labels.csv") if l.strip() and l.strip() != "inat2024_fsd50k"],
}
out = {"keys": {"strict": sorted(strict_keys), "broad": sorted(broad_keys)}, "match": {}, "unmatched": {}}
for model, labs in labels.items():
    sci = {}
    for lab in labs: sci.setdefault(lab.split("_")[0] if model != "perch" else lab, lab)
    m = {}
    for k, ns in syn.items():
        hit = [sci[n] for n in ns if n in sci]
        if hit: m[k] = hit[0]
    out["match"][model] = m
    out["unmatched"][model] = sorted(syn[k][0] for k in broad_keys if k not in m)
    for lst in ["strict", "broad"]:
        sel = sorted({m[k] for k in out["keys"][lst] if k in m})
        (W / f"lists/{model}_{lst}.txt").write_text("\n".join(sel) + "\n")
        print(model, lst, "species", len(out["keys"][lst]), "matched", len(sel))
out["syn"] = syn; out["documented"] = doc; out["expected"] = exp
json.dump(out, open(W / "lists/lists.json", "w"), indent=1)
print("unmatched bn24:", out["unmatched"]["bn24"][:40])
