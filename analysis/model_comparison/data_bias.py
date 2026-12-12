"""Where do the recordings that BirdNET and Perch learn from come from? Proxy via GBIF-indexed sound archives.

BirdNET (Kahl et al.) trains mainly on xeno-canto + Macaulay Library; Perch 2.0 (van Merriënboer et al. 2025,
arXiv 2508.04665) on xeno-canto, iNaturalist, Tierstimmenarchiv (Animal Sound Archive Berlin) and FSD50K.
The exact training subsets are not published per region, so we count the archives themselves (sound records only).
Writes gbif/train_sources.json and gbif/train_species.json."""
import json, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
W = Path(__file__).parent
SRC = {"xeno-canto": "b1047888-ae52-4179-9dd5-5448ea342a24", "Macaulay Library": "7f6dd0f7-9ed4-49c0-bb71-b2a9c7fed9f1",
       "iNaturalist (sounds)": "50c9509d-22c7-4a22-a47d-8c48425ef4a7", "Tierstimmenarchiv": "b7ec1bf8-819b-11e2-bad2-00145eb45e9a"}
NAFR = ["MA", "DZ", "TN", "LY", "EG", "EH", "SD"]          # UN 'Northern Africa'

NO_MEDIA_TAG = {"7f6dd0f7-9ed4-49c0-bb71-b2a9c7fed9f1"}   # GBIF's Macaulay records carry no media type (all are recordings)

def q(**kw):
    kw = {"limit": 0, **({} if kw.get("datasetKey") in NO_MEDIA_TAG else {"mediaType": "Sound"}), **kw}
    url = "https://api.gbif.org/v1/occurrence/search?" + urllib.parse.urlencode(kw, doseq=True)
    import time
    for i in range(8):
        try: return json.load(urllib.request.urlopen(url, timeout=60))
        except Exception as e: err = e; time.sleep(2 * 2 ** min(i, 5))
    raise err

def facets(d):
    return {f["field"]: {c["name"]: c["count"] for c in f["counts"]} for f in d.get("facets", [])}

def source_summary(name, key):
    out = {}
    for scope, extra in [("birds", {"taxonKey": 212}), ("all", {})]:
        d = q(datasetKey=key, facet=["gbifRegion", "country"], facetLimit=300, **extra)
        f = facets(d); out[scope] = {"total": d["count"], "region": f.get("GBIF_REGION", {}), "country": f.get("COUNTRY", {})}
    print(name, out["birds"]["total"], out["all"]["total"], flush=True)
    return name, out

def species_counts(item):
    key, name = item
    r = {"key": key, "name": name}
    for s, dk in SRC.items():
        if s == "Tierstimmenarchiv": continue
        d = q(datasetKey=dk, speciesKey=key, facet=["gbifRegion", "country"], facetLimit=300)
        f = facets(d); c = f.get("COUNTRY", {})
        r[s] = {"total": d["count"], "europe": f.get("GBIF_REGION", {}).get("EUROPE", 0),
                "nafrica": sum(c.get(k, 0) for k in NAFR), "tunisia": c.get("TN", 0)}
    return r

if __name__ == "__main__":
    fs = W / "gbif/train_sources.json"
    if not fs.exists():
        S = dict(source_summary(*kv) for kv in SRC.items())
        json.dump(S, open(fs, "w"), indent=1)
    J = json.load(open(W / "lists/lists.json"))
    items = [(int(k), J["syn"][str(k)][0]) for k in J["keys"]["strict"] if str(k) in J["syn"]]
    with ThreadPoolExecutor(2) as ex:
        R = list(ex.map(species_counts, items))
    json.dump(R, open(W / "gbif/train_species.json", "w"), indent=1)
    print("species", len(R))
