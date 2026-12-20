import urllib.request, json, os, time
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data_basho")
os.makedirs(D, exist_ok=True)
for y in range(1958, 2027):
    for m in (1,3,5,7,9,11):
        f = f"{D}/{y}{m:02d}.json"
        if os.path.exists(f): continue
        for t in range(3):
            try:
                req = urllib.request.Request(f"https://www.sumo-api.com/api/basho/{y}{m:02d}", headers={"User-Agent":"research-script"})
                b = urllib.request.urlopen(req, timeout=30).read(); json.loads(b); open(f,"wb").write(b); break
            except Exception as e:
                print(y,m,e,flush=True); time.sleep(3)
        time.sleep(0.4)
