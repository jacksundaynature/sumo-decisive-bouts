"""Birth dates and other public profile fields of all wrestlers, from sumo-api.com, into rikishi_info.json (keyed by rikishi id; no names are stored)."""
import urllib.request, json, time, os
out = {}; skip = 0
while True:
    for t in range(3):
        try:
            req = urllib.request.Request(f"https://www.sumo-api.com/api/rikishis?intai=true&limit=1000&skip={skip}", headers={"User-Agent": "research-script"})
            j = json.loads(urllib.request.urlopen(req, timeout=60).read()); break
        except Exception as e: print(e); time.sleep(3)
    recs = j.get("records") or []
    for r in recs: out[r["id"]] = {k: r.get(k) for k in ("birthDate", "debut", "intai", "shusshin", "height", "weight")}
    skip += len(recs)
    if not recs or skip >= j["total"]: break
    time.sleep(1)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "rikishi_info.json"), "w"))
print(len(out), sum(1 for v in out.values() if v["birthDate"]))
