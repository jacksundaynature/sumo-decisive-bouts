"""Revision computations on the two-division (Makuuchi + Juryo) Elo views of extra_common.py
(initial ratings 1600/1500, K = 12, updated on Makuuchi and Juryo bouts only).
Sections: (3) log loss by K; (8) day-14 win side minus loss side; (12) trigger-rematch links;
(13) day-15 7-7 bouts recovered for the three tournaments with a missing day; (15) Suzuki (1979)
eligibility variants; (16) category counts and observation units.
Only *_Makuuchi.json and *_Juryo.json files are read."""
import sys, os, json, math, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, views, boot, pre_records, D

B = load(("Makuuchi", "Juryo"))
V = views(B)
P = print


def res(rows):
    n = len(rows); w = sum(r[4] for r in rows); e = sum(r[7] for r in rows)
    return n, w, e, (100 * (w - e) / n if n else float("nan"))


def fmt(rows, lab):
    n, w, e, d = res(rows)
    ci = boot(rows) if rows else None
    s = f"[{ci[0]:+.1f},{ci[1]:+.1f}]" if ci else ""
    P(f"  {lab}: n={n} won={w} observed={w/n:.4f} expected={e/n:.4f} diff={d:+.3f}pt {s}")


pre = lambda b: b <= "201101"
post = lambda b: b >= "201105"

# ---------------- (3) log loss ----------------
P("== (3) Log loss of the two-division Elo (1600/1500 initial ratings), bouts from 1960/01, one row per bout ==")
for K in (8, 12, 16):
    VK = views(B, K) if K != 12 else V
    ll = 0.0; n = 0
    for r in VK[::2]:
        p = min(max(r[7], 1e-9), 1 - 1e-9); ll -= math.log(p if r[4] else 1 - p); n += 1
    P(f"  K={K}: log loss {ll/n:.6f} over {n} bouts")
    if K != 12:
        sel = [v for v in VK if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7)]
        P(f"     day-15 7-7 vs not 7-7 at K={K}: diff {res(sel)[3]:+.3f}pt")

main = [v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7)]
P("\n== Main selection (check) =="); fmt(main, "day 15, 7-7 vs not 7-7")
for opp in ((8, 6), (6, 8), (5, 9), (9, 5)):
    P(f"  opponent {opp}: diff {res([v for v in main if v[6] == opp])[3]:+.3f}pt (n={len([v for v in main if v[6] == opp])})")

# ---------------- (8) day 14 ----------------
P("\n== (8) Day 14: win side (7 wins, <7 losses) and loss side (7 losses, <7 wins); opponent has neither 7 wins nor 7 losses ==")
neither = lambda r: r[0] != 7 and r[1] != 7
WS = [v for v in V if v[1] == 14 and v[5][0] == 7 and v[5][1] < 7 and neither(v[6])]
LS = [v for v in V if v[1] == 14 and v[5][1] == 7 and v[5][0] < 7 and neither(v[6])]


def joint(ws, ls, nb=2000, seed=8):
    g = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for r in ws: g[r[0]][0] += r[4] - r[7]; g[r[0]][1] += 1
    for r in ls: g[r[0]][2] += r[4] - r[7]; g[r[0]][3] += 1
    ks = list(g); rng = random.Random(seed); out = []
    for _ in range(nb):
        a = n1 = c = n2 = 0
        for k in rng.choices(ks, k=len(ks)):
            x = g[k]; a += x[0]; n1 += x[1]; c += x[2]; n2 += x[3]
        out.append(100 * (a / n1 - c / n2))
    out.sort(); return out[int(.025 * nb)], out[int(.975 * nb) - 1]


for lab, f in (("all years", lambda b: True), ("2000/01-2011/01", lambda b: "200001" <= b <= "201101"), ("2011/05-", post)):
    ws = [v for v in WS if f(v[0])]; ls = [v for v in LS if f(v[0])]
    lo, hi = joint(ws, ls)
    P(f"  {lab}: win side {res(ws)[3]:+.3f} (n={len(ws)}), loss side {res(ls)[3]:+.3f} (n={len(ls)}), "
      f"difference {res(ws)[3]-res(ls)[3]:+.3f}pt, joint tournament bootstrap 95% [{lo:+.2f},{hi:+.2f}] (B=2000)")
ws13 = [v for v in WS if sum(v[5]) == 13]; ls13 = [v for v in LS if sum(v[5]) == 13]
P(f"  rows with fewer than 13 recorded pre-bout outcomes: win side {len(WS)-len(ws13)}, loss side {len(LS)-len(ls13)}")
lo, hi = joint(ws13, ls13)
P(f"  restricted to 13 recorded outcomes (7-6 / 6-7): win side {res(ws13)[3]:+.3f} (n={len(ws13)}), loss side {res(ls13)[3]:+.3f} (n={len(ls13)}), "
  f"difference {res(ws13)[3]-res(ls13)[3]:+.3f} [{lo:+.2f},{hi:+.2f}]")
for lab, f in (("2011/05-", post),):
    a = [v for v in ws13 if f(v[0])]; b = [v for v in ls13 if f(v[0])]
    P(f"  13 outcomes, {lab}: win side {res(a)[3]:+.3f} (n={len(a)}), loss side {res(b)[3]:+.3f} (n={len(b)})")

# ---------------- (12) rematch links ----------------
P("\n== (12) Trigger-rematch links ==")
P("  trigger: day-15 bout, focal at 7-7, opponent with >= 8 wins before the bout.")
P("  rematch: first later bout of the same pair in which none of the four pre-bout counts (wins or losses of either) equals 7.")
pairs = collections.defaultdict(list)
for i, v in enumerate(V):
    pairs[frozenset((v[2], v[3]))].append(i)
links = []
for i, v in enumerate(V):
    if not (v[1] == 15 and v[5] == (7, 7) and v[6][0] >= 8): continue
    key = (v[0], v[1])
    for j in pairs[frozenset((v[2], v[3]))]:
        u = V[j]
        if u[2] != v[2] or (u[0], u[1]) <= key: continue
        if 7 in (u[5][0], u[5][1], u[6][0], u[6][1]): continue
        links.append((v, u)); break
for won in (True, False):
    for lab, f in (("to 2011/01", pre), ("from 2011/05", post)):
        L = [(v, u) for v, u in links if v[4] == won and f(v[0])]
        rows = [u for v, u in L]
        n, w, e, d = res(rows)
        distinct = len({(u[0], u[1], frozenset((u[2], u[3]))) for u in rows})
        cross = sum(1 for v, u in L if pre(v[0]) and post(u[0]))
        trig = len([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6][0] >= 8 and v[4] == won and f(v[0])])
        P(f"  7-7 side {'won' if won else 'lost'}, trigger {lab}: triggers {trig}, links {n}, distinct rematch bouts {distinct}, "
          f"diff {d:+.3f}pt, links whose rematch is from 2011/05 on: {cross}")
allrows = [u for v, u in links]
P(f"  all cohorts: links {len(allrows)}, distinct rematch bouts {len({(u[0], u[1], frozenset((u[2], u[3]))) for u in allrows})}")

# ---------------- (13) missing days ----------------
P("\n== (13) Tournaments with a missing day: pre-day-15 records restored from the aggregate wins/losses ==")
MISS = ("196503", "196505", "197811")
agg = {}
for bid in MISS:
    for dv in ("Makuuchi", "Juryo"):
        j = json.load(open(os.path.join(D, f"{bid}_{dv}.json")))
        for s in ("east", "west"):
            for r in j.get(s) or []:
                agg[(bid, r["rikishiID"])] = (r.get("wins"), r.get("losses"))
WIN = ("win", "fusen win"); LOSS = ("loss", "fusen loss")


def pre15(bid, i):
    w, l = agg.get((bid, i), (None, None))
    if w is None: return None
    x = B[bid][i][3][14]
    return (w - (x in WIN), l - (x in LOSS))


rec = []; both77 = 0
for v in V:
    if v[0] in MISS and v[1] == 15:
        a, b = pre15(v[0], v[2]), pre15(v[0], v[3])
        if a == (7, 7) and b is not None and b != (7, 7): rec.append(v)
        if a == (7, 7) and b == (7, 7): both77 += 1
for bid in MISS:
    r = [v for v in rec if v[0] == bid]; P(f"  {bid}: recovered rows {len(r)}, wins {sum(v[4] for v in r)}")
P(f"  total recovered {len(rec)} rows, {sum(v[4] for v in rec)} wins; 7-7 vs 7-7 bouts (not selected): {both77 // 2}")
n, w, e, d = res(main + rec)
P(f"  main selection plus recovered rows: {w}/{n} = {100*w/n:.3f}% , expected {100*e/n:.3f}%, diff {d:+.3f}pt "
  f"(Elo predictions of the incomplete history kept as they are)")

# ---------------- (15) Suzuki ----------------
P("\n== (15) Suzuki (1979) Table 3 comparison, Makuuchi, 1976/01-1978/11 ==")
SUZ = {"197601": (4, 3), "197603": (6, 5), "197605": (4, 4), "197607": (9, 8), "197609": (3, 2), "197611": (7, 6),
       "197701": (3, 3), "197703": (0, 0), "197705": (5, 5), "197707": (7, 6), "197709": (6, 4), "197711": (1, 1),
       "197801": (5, 5), "197803": (4, 4), "197805": (5, 5), "197807": (2, 1), "197809": (6, 4), "197811": (6, 3)}
for lab, restore, needres in (("7-7 before day 15 with a day-15 result (bout or walkover)", False, True),
                              ("everyone at 7-7 before day 15", False, False),
                              ("everyone at 7-7 before day 15, 1978/11 restored from aggregates", True, False)):
    N = W = agree = 0; diffs = []
    for bid in SUZ:
        R = B[bid]; PR = pre_records(R); n = w = 0
        for i, x in R.items():
            if x[0] != "Makuuchi": continue
            r = pre15(bid, i) if (restore and bid in MISS) else PR[i][14]
            if r != (7, 7): continue
            if needres and x[3][14] not in WIN + LOSS: continue
            n += 1; w += x[3][14] in WIN
        N += n; W += w; agree += (n, w) == SUZ[bid]
        if (n, w) != SUZ[bid]: diffs.append(f"{bid}: ours {n}/{w} vs table {SUZ[bid][0]}/{SUZ[bid][1]}")
    P(f"  {lab}: {W}/{N}; tournaments agreeing with Table 3: {agree} of 18; differing: {'; '.join(diffs)}")
P(f"  Table 3 totals: {sum(v[1] for v in SUZ.values())}/{sum(v[0] for v in SUZ.values())}")

# ---------------- (16) counts ----------------
P("\n== (16) Category counts and units ==")
g8w = [v for v in main if v[6][0] >= 8]; g8l = [v for v in main if v[6][1] >= 8]
P(f"  opponents with >=8 wins {len(g8w)}, with >=8 losses {len(g8l)}, neither {len(main)-len(g8w)-len(g8l)}")
oth = [v for v in main if v[6][0] < 8 and v[6][1] < 8]
P(f"     the 'neither' opponents' records: {collections.Counter(v[6] for v in oth).most_common()}")
rk = lambda v: B[v[0]][v[2]][2]
P(f"  focal rank Yokozuna: {sum(rk(v).startswith('Yokozuna') for v in main)}")
P(f"  focal rank Maegashira or Juryo: {sum(rk(v).startswith(('Maegashira', 'Juryo')) for v in main)}")
dec = lambda r: r[0] >= 8 or r[1] >= 8
for f in ((8, 6), (6, 8)):
    rows = [v for v in V if v[1] == 15 and v[5] == f and dec(v[6])]
    P(f"  control {f} vs opponent with >=8 wins or >=8 losses: focal rows {len(rows)}, distinct bouts "
      f"{len({(v[0], frozenset((v[2], v[3]))) for v in rows})}, diff {res(rows)[3]:+.2f}")
kk1 = [v for v in V if v[1] == 15 and v[5][0] == 7 and v[5][1] != 7]
P(f"  day-15 focal rows with 7 wins and not 7 losses (kk = 1 without 7-7): {len(kk1)}")
