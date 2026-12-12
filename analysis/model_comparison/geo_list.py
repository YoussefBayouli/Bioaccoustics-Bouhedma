import json, birdnet
res = {}
for ver, be in [("2.4", "tf"), ("3.0", "pb")]:
    m = birdnet.load("geo", ver, be)
    for thr in [0.03, 0.01]:
        r = m.predict(34.41696, 9.62469, week=35, min_confidence=thr)
        a = r.to_structured_array()
        res[f"{ver}_{thr}"] = {str(x[0]): float(x[1]) for x in a}
        print(ver, thr, len(a))
json.dump(res, open("lists/geo_w35.json", "w"), indent=0)
