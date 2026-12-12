"""Download reference recordings from xeno-canto (via GBIF's mirror of the xeno-canto bird dataset) for a list of
GBIF species keys. Prefers recordings from North Africa and the Mediterranean (same subspecies / dialects).
Usage: python fetch_refs.py keys.json [per_species]   -> refs/<key>/XC<id>.mp3 + refs/index.json
Recordings are used locally for verification only (licences are CC BY-NC*), never redistributed."""
import os
import json, sys, time, urllib.request, urllib.parse
from pathlib import Path
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)); R = W / "refs"; R.mkdir(exist_ok=True)
H = {"User-Agent": "bioacoustics-research/1.0"}
XC = "b1047888-ae52-4179-9dd5-5448ea342a24"
PREF = ["TN", "DZ", "MA", "LY", "EG", "ES", "PT", "IT", "MT", "GR", "CY", "IL", "JO", "FR", "TR", "SA", "SN", "MR"]
def get(url):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))
        except Exception as e: time.sleep(2 + 3 * i); err = e
    raise err
keys = json.load(open(sys.argv[1])); per = int(sys.argv[2]) if len(sys.argv) > 2 else 8
idx_p = R / "index.json"; idx = json.loads(idx_p.read_text()) if idx_p.exists() else {}
def one(key):
    key = str(key)
    kp = R / key / "index.json"
    got = json.loads(kp.read_text()) if kp.exists() else idx.get(key, [])
    if len(got) >= per: return key, got
    seen = {g["xc"] for g in got}
    for countries in [PREF[:5], PREF[5:], None]:
        if len(got) >= per: break
        q = {"datasetKey": XC, "taxonKey": key, "mediaType": "Sound", "limit": 50}
        if countries: q["country"] = countries
        res = get("https://api.gbif.org/v1/occurrence/search?" + urllib.parse.urlencode(q, doseq=True)).get("results", [])
        for r in res:
            if len(got) >= per: break
            mp3 = [m["identifier"] for m in r.get("media", []) if m.get("format") == "audio/mpeg"]
            xc = (r.get("references") or "").rsplit("/", 1)[-1]
            if not mp3 or not xc or xc in seen: continue
            out = R / key / f"{xc}.mp3"; out.parent.mkdir(exist_ok=True)
            try:
                if not out.exists():
                    data = urllib.request.urlopen(urllib.request.Request(mp3[0], headers=H), timeout=120).read()
                    if len(data) > 15_000_000: continue
                    out.write_bytes(data)
            except Exception as e:
                print("fail", key, xc, e); continue
            got.append({"xc": xc, "country": r.get("country"), "species": r.get("species"), "file": str(out.relative_to(W)),
                        "license": next((m.get("license") for m in r.get("media", []) if m.get("format") == "audio/mpeg"), None),
                        "remarks": (r.get("occurrenceRemarks") or "")[:120]})
            seen.add(xc)
    (R / key).mkdir(exist_ok=True); kp.write_text(json.dumps(got))
    print(key, got[0]["species"] if got else "?", len(got), sorted({g["country"] for g in got if g["country"]}), flush=True)
    return key, got
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex:
    for key, got in ex.map(one, keys): idx[key] = got
idx_p.write_text(json.dumps(idx, indent=1))
