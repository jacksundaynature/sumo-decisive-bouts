import urllib.request, json, os, time, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
os.makedirs(D, exist_ok=True)
for y in range(1958, 2027):
    for m in (1,3,5,7,9,11):
        for div in ("Makuuchi","Juryo"):
            f = f"{D}/{y}{m:02d}_{div}.json"
            if os.path.exists(f): continue
            url = f"https://www.sumo-api.com/api/basho/{y}{m:02d}/banzuke/{div}"
            for t in range(3):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent":"research-script"})
                    b = urllib.request.urlopen(req, timeout=30).read()
                    json.loads(b); open(f,"wb").write(b); break
                except Exception as e:
                    print(y,m,div,e,flush=True); time.sleep(3)
            time.sleep(0.4)
