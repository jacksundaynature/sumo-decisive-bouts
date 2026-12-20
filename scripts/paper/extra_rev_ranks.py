"""Revision computations for kadoban (item 9) and promotion runs (item 10).
Reads *_Makuuchi.json and *_Juryo.json directly (all entries, whatever the record length), and the
two-division Elo views of extra_common.py for bout residuals (1600/1500, K = 12).
'Previous tournament' = previous tournament in the data with a non-empty roster (2011/03 and 2020/05 are empty)."""
import sys, os, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, views, boot, D

P = print
E = {}  # basho -> rikishi -> dict(div, rank, res)
for dv in ("Makuuchi", "Juryo"):
    for f in sorted(glob.glob(f"{D}/*_{dv}.json")):
        j = json.load(open(f))
        for s in ("east", "west"):
            for r in j.get(s) or []:
                E.setdefault(j["bashoId"], {})[r["rikishiID"]] = dict(div=dv, rank=r["rank"].split()[0],
                                                                    res=[x["result"] for x in (r.get("record") or [])])
bashos = sorted(b for b in E if E[b])
prev = dict(zip(bashos[1:], bashos[:-1]))
fw = lambda e: sum(x in ("win", "fusen win") for x in e["res"])

# ---------------- kadoban ----------------
P("== (9) Kadoban (operational): ozeki now, ozeki in the previous tournament, fewer than 8 wins there (walkover wins count); 1969/07 on ==")
kad = []
for b in bashos:
    if b < "196907" or b not in prev: continue
    for i, e in E[b].items():
        if e["rank"] != "Ozeki": continue
        q = E[prev[b]].get(i)
        if q and q["rank"] == "Ozeki" and fw(q) < 8: kad.append((b, i))
P(f"  kadoban wrestler-tournaments, all entries: {len(kad)}")
k15 = [(b, i) for b, i in kad if len(E[b][i]["res"]) == 15]
P(f"  with a 15-entry daily record: {len(k15)}")
defs = {"15 recorded outcomes incl. both walkover types (win, loss, walkover win, walkover loss)": ("win", "loss", "fusen win", "fusen loss"),
        "15 entries restricted to win, loss, walkover win": ("win", "loss", "fusen win"),
        "15 actual bouts (win, loss only)": ("win", "loss")}
for lab, ok in defs.items():
    sel = [(b, i) for b, i in k15 if all(x in ok for x in E[b][i]["res"])]
    P(f"  {lab}: {len(sel)} tournaments, exactly 8 wins {sum(fw(E[b][i]) == 8 for b, i in sel)}, "
      f"8 or more {sum(fw(E[b][i]) >= 8 for b, i in sel)}, 7 wins {sum(fw(E[b][i]) == 7 for b, i in sel)}")

# ---------------- promotion runs ----------------
P("\n== (10) Promotion runs: sekiwake/komusubi now, previous tournament >= 10 wins, previous two >= 20 wins; 1960/01 on ==")
B = load(("Makuuchi", "Juryo")); V = views(B)


def runs(strict):
    out = {}
    for b in bashos:
        if b < "196001" or b not in prev or prev[b] not in prev: continue
        p1, p2 = prev[b], prev[prev[b]]
        for i, e in E[b].items():
            if e["rank"] not in ("Sekiwake", "Komusubi"): continue
            q1, q2 = E[p1].get(i), E[p2].get(i)
            if not q1 or not q2: continue
            if strict and (q1["div"] != "Makuuchi" or q2["div"] != "Makuuchi" or q1["rank"] == "Ozeki"): continue
            if fw(q1) >= 10 and fw(q1) + fw(q2) >= 20: out[(b, i)] = fw(q1) + fw(q2)
    return out


for lab, strict in (("as written (previous two tournaments present in the Makuuchi/Juryo data)", False),
                    ("as coded (also: both previous tournaments in Makuuchi, previous rank not ozeki)", True)):
    R = runs(strict)
    t32 = [v for v in V if (v[0], v[2]) in R and R[(v[0], v[2])] + v[5][0] == 32]
    n = len(t32); d = 100 * sum(v[4] - v[7] for v in t32) / n
    P(f"  {lab}: {len(R)} wrestler-tournaments; T=32 bouts {n}, diff {d:+.2f}pt")
    if strict:
        allb = [v for v in V if (v[0], v[2]) in R]
        oth = [v for v in allb if R[(v[0], v[2])] + v[5][0] != 32]
        P(f"     all bouts in qualifying runs {len(allb)}; bouts other than T=32 {len(oth)}, diff {100*sum(v[4]-v[7] for v in oth)/len(oth):+.2f}pt")
        extra = set(runs(False)) - set(R)
        why = collections.Counter()
        for b, i in extra:
            q1, q2 = E[prev[b]][i], E[prev[prev[b]]][i]
            why[("prev rank ozeki" if q1["rank"] == "Ozeki" else "") + (" a previous tournament in Juryo" if "Juryo" in (q1["div"], q2["div"]) else "")] += 1
        P(f"     runs added by the written rule: {len(extra)}; reasons: {dict(why)}")
