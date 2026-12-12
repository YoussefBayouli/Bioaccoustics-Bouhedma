"""Download one freely licensed photo per kept species (Wikimedia Commons lead image of the English Wikipedia article),
with author and licence, into birdpics/ (not committed). Then run bird_gallery.py."""
import json, os, re, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
W = Path(os.environ.get("BH_WORK", Path(__file__).resolve().parent)); P = W / "birdpics"; P.mkdir(exist_ok=True)
UA = {"User-Agent": "bioacoustics-figure/1.0 (research)"}
def fetch(url, raw=False):
    for i in range(6):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            return b if raw else json.loads(b)
        except Exception as e: err = e; time.sleep(5 * (i + 1))      # Wikimedia rate-limits (429)
    raise err
S = pd.read_csv(W / "verify/species_verdicts.csv"); S = S[S.verdict.isin(["Confirmed", "Probable", "Possible"])]
out = []
for r in S.itertuples():
    d = fetch("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(r.sci.replace(" ", "_")))
    src = (d.get("thumbnail") or {}).get("source") or (d.get("originalimage") or {}).get("source")
    fn = urllib.parse.unquote(re.search(r"/([^/]+\.(?:jpe?g|png|JPG|JPEG|PNG))(?:/|$)", src).group(1))
    m = fetch("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=600&titles="
              + urllib.parse.quote("File:" + fn))
    ii = list(m["query"]["pages"].values())[0]["imageinfo"][0]; em = ii.get("extmetadata", {})
    p = P / f"{r.sci.replace(' ', '_')}.jpg"; p.write_bytes(fetch(ii["thumburl"], raw=True))
    out.append({"sci": r.sci, "common": r.common, "verdict": r.verdict, "file": fn, "page": ii["descriptionurl"], "path": str(p.relative_to(W)),
                "artist": re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "")).strip(), "license": em.get("LicenseShortName", {}).get("value", "")})
    print(r.sci, out[-1]["license"]); time.sleep(3)
json.dump(out, open(P / "index.json", "w"), indent=1)
