"""Review items 10, 11 and 12.
(10) Ozeki candidates with three-tournament totals >= 33: the two recorded features (a or p not a san'yaku rank; a tournament
     with fewer than 10 wins) among the promoted and among the not promoted; promotion among those with three san'yaku tournaments.
(11) Run tournaments of the Elo analysis (an ozeki, also ozeki in the previous tournament, who won the previous tournament;
     tournament from 1960/01): number of tournaments and distinct wrestlers; whether any wrestler has two bouts on one day
     (the record lists at most one result per day by construction, so this is a count of records longer than 15 entries).
(12) Brunello and Yamamura (2023): their footnote 15 assigns each wrestler to a sub-period (before 2010 / from 2010) by the
     latest year for which they have data on that wrestler. Applied to our re-tabulated samples (definitions of extra2_prior.py
     (d)): each wrestler's records go to the sub-period of the year of the wrestler's latest record in the sample.
Deterministic."""
import collections
from extra2_common import load, ozeki_candidates

M, bs, Y = load(keep_rec=True); pos = {b: k for k, b in enumerate(bs)}

print("== (10) ozeki candidates with totals >= 33")
OC = ozeki_candidates(M, bs, Y); hi = [c for c in OC if c["tot"] >= 33]
for lab, S in (("promoted", [c for c in hi if c["prom"]]), ("not promoted", [c for c in hi if not c["prom"]])):
    f1 = [c for c in S if not c["san3"]]; f2 = [c for c in S if c["minw"] < 10]
    print(f"   {lab}: {len(S)}; a or p not san'yaku {len(f1)}; a tournament below 10 wins {len(f2)}; both {sum(1 for c in S if not c['san3'] and c['minw'] < 10)}; "
          f"at least one {sum(1 for c in S if not c['san3'] or c['minw'] < 10)}; neither {sum(1 for c in S if c['san3'] and c['minw'] >= 10)}")
s3 = [c for c in hi if c["san3"]]
print(f"   with three san'yaku tournaments: promoted {sum(c['prom'] for c in s3)}/{len(s3)}; all totals >= 33: {sum(c['prom'] for c in hi)}/{len(hi)}")
s3b = [c for c in s3 if c["minw"] >= 10]
print(f"   with three san'yaku tournaments and at least 10 wins in each: promoted {sum(c['prom'] for c in s3b)}/{len(s3b)}")

print("\n== (11) run tournaments")
runs = []
for k in range(1, len(bs)):
    t, pr = bs[k], bs[k - 1]
    if t < 196001 or pr not in Y: continue
    i = Y[pr]
    if i in M[pr] and M[pr][i]["rank"] == "Ozeki" and i in M[t] and M[t][i]["rank"] == "Ozeki": runs.append((t, i))
print(f"   run tournaments: {len(runs)}; distinct wrestlers: {len({i for _, i in runs})}; run tournaments with a 15-entry record: "
      f"{sum(len(M[t][i]['rec']) == 15 for t, i in runs)}")
print(f"   Makuuchi entries with more than 15 day entries (two results on one day): {sum(len(v['rec']) > 15 for b in bs for v in M[b].values())}")


def wins(i, b): return M[b][i]["w"] if i in M[b] else 0
def tot3(i, k): return sum(wins(i, bs[j]) for j in (k - 2, k - 1, k))


def split(R, lab, thr):
    last = collections.defaultdict(int)
    for r in R: last[r["i"]] = max(last[r["i"]], r["q"] // 100)
    E = [r for r in R if last[r["i"]] < 2010]; L = [r for r in R if last[r["i"]] >= 2010]
    def rate(S):
        h = [r for r in S if r["t"] >= thr]; l = [r for r in S if r["t"] < thr]
        return (sum(r["prom"] for r in h), len(h), sum(r["prom"] for r in l), len(l))
    dE = [r for r in R if r["q"] <= 200911]; dL = [r for r in R if r["q"] >= 201001]
    print(f"   {lab}: records {len(R)} of {len(last)} wrestlers")
    print(f"      split by tournament date (draft): {len(dE)} / {len(dL)} records; wrestlers {len({r['i'] for r in dE})} / {len({r['i'] for r in dL})}")
    print(f"      split by the wrestler's latest year (footnote 15): {len(E)} / {len(L)} records; wrestlers {len({r['i'] for r in E})} / {len({r['i'] for r in L})}")
    for nm, S in (("cohort before 2010", E), ("cohort from 2010", L)):
        a, b, c, d = rate(S)
        print(f"      {nm}: >= {thr}: {a}/{b}; < {thr}: {c}/{d}; raw difference {a / b - c / d:+.3f}" if b and d else f"      {nm}: >= {thr}: {a}/{b}; < {thr}: {c}/{d}")


print("\n== (12) Brunello and Yamamura sub-periods")
SK = []
for k in range(2, len(bs) - 1):
    q, n = bs[k], bs[k + 1]
    if not (197201 <= q <= 202305): continue
    for i, v in M[q].items():
        if v["rank"] != "Sekiwake": continue
        if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
        SK.append(dict(q=q, i=i, t=tot3(i, k), prom=int(i in M[n] and M[n][i]["rank"] == "Ozeki")))
split(SK, "sekiwake 1972/01-2023/05 (published Table 2: 626 records, 454 / 172)", 33)
OZ = []
for k in range(2, len(bs) - 1):
    q, n = bs[k], bs[k + 1]
    if not (199001 <= q <= 202305): continue
    for i, v in M[q].items():
        if v["rank"] == "Ozeki": OZ.append(dict(q=q, i=i, t=tot3(i, k), prom=int(i in M[n] and M[n][i]["rank"] == "Yokozuna")))
split(OZ, "ozeki 1990/01-2023/05 (published Table 5: 671 records, 313 / 358; 30 wrestlers, 15 / 15)", 36)
