"""Item 11: consistency of Makushita daily records with the aggregate wins/losses fields, by period.
Reads *_Makushita.json only. An entry is inconsistent if the daily wins+losses (walkovers included)
differ from the aggregate wins+losses."""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import D
per = {}
for f in sorted(glob.glob(f"{D}/*_Makushita.json")):
    j = json.load(open(f)); b = j["bashoId"]
    if b < "196001": continue
    lab = "1960-1989" if b < "199001" else "1990-2026"
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = [x["result"] for x in (r.get("record") or [])]
            d = sum(x in ("win", "fusen win", "loss", "fusen loss") for x in rec)
            a = (r.get("wins") or 0) + (r.get("losses") or 0)
            c = per.setdefault(lab, [0, 0]); c[0] += 1; c[1] += d != a
for lab, (n, bad) in sorted(per.items()):
    print(f"{lab}: Makushita entries {n}, daily win+loss total differs from aggregate {bad} ({100*bad/n:.1f}%)")
