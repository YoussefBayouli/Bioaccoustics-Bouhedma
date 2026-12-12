import json, sys, urllib.request, urllib.parse, time
def q(params):
    url = "https://api.gbif.org/v1/occurrence/search?" + urllib.parse.urlencode(params, doseq=True)
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "bioacoustics-research/1.0"}), timeout=60))
        except Exception as e: time.sleep(2 + 3 * i); err = e
    raise err
def facet(name, lat, lon, months=None):
    p = {"taxonKey": 212, "country": "TN", "decimalLatitude": lat, "decimalLongitude": lon, "limit": 0,
         "facet": "speciesKey", "facetLimit": 1000, "occurrenceStatus": "PRESENT"}
    if months: p["month"] = months
    r = q(p)
    out = {c["name"]: c["count"] for c in r["facets"][0]["counts"]} if r.get("facets") else {}
    print(name, "records", r["count"], "species", len(out)); return out
scopes = {
 "local_all":  ("34.0,34.85", "9.1,10.15", None),
 "local_aug_oct": ("34.0,34.85", "9.1,10.15", "8,10"),
 "region_sep": ("33.0,35.6", "8.0,10.8", "9,9"),
 "region_aug_oct": ("33.0,35.6", "8.0,10.8", "8,10"),
 "tunisia_sep": ("30,38", "7,12", "9,9"),
}
res = {k: facet(k, *v) for k, v in scopes.items()}
keys = set().union(*[set(v) for v in res.values()])
names = {}
for k in keys:
    s = json.load(urllib.request.urlopen(urllib.request.Request("https://api.gbif.org/v1/species/" + k, headers={"User-Agent": "bioacoustics-research/1.0"})))
    names[k] = s.get("canonicalName") or s.get("scientificName")
json.dump({"scopes": {k: list(v) for k, v in scopes.items()}, "counts": res, "names": names}, open("gbif_facets.json", "w"), indent=1)
print("unique species", len(keys))
