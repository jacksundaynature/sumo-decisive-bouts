"""Detectable differences for the post-promotion comparisons.
For each comparison: the observed group sizes and sample SDs (ddof=1) are taken from the data (same definitions as
yokozuna.py, yokozuna2.py, ozeki.py). Simulated data: group A ~ N(0, sdA), group B ~ N(delta, sdB). Test: two-sided
permutation test of the difference in means (NPERM permutations, p = (count+1)/(NPERM+1)), alpha = 0.05.
Power = share of NSIM simulated data sets with p < 0.05. Reported: the smallest delta on a grid (step 0.05 pooled SD)
with power >= 0.80, linearly interpolated, and the normal-approximation value 2.80 * sqrt(sdA^2/nA + sdB^2/nB)."""
import numpy as np
from extra2_common import load, make_cat, yokozuna_candidates

rng = np.random.default_rng(20261221)
NSIM, NPERM = 1000, 400
M, bs, Y = load(); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]

def six_y(c):   # yokozuna.py: mean over 6 tournaments from n, tournaments off the roster count 0
    B = bs[pos[c["n"]]:pos[c["n"]] + 6]
    return sum(M[b][c["i"]]["w"] for b in B if c["i"] in M[b]) / 6 if len(B) == 6 else None
P = [c for c in C if c["prom"]]
near = lambda c: c["w1"] + c["w2"] >= 25 and c["c2"] in "YDJ"
G = {}
G["yokozuna 6-tournament wins: YY vs other promoted"] = ([six_y(c) for c in P if pat(c) == "YY"], [six_y(c) for c in P if pat(c) != "YY"])
G["yokozuna 6-tournament wins: boundary promoted vs passed over"] = ([six_y(c) for c in C if near(c) and c["prom"] and pat(c) != "YY"],
                                                                    [six_y(c) for c in C if near(c) and not c["prom"] and six_y(c) is not None])
G["yokozuna 6-tournament wins: promoted early vs late"] = ([six_y(c) for c in P if c["n"] <= 198801], [six_y(c) for c in P if c["n"] > 198801])
# careers (yokozuna2.py definitions; all 29)
last = bs[-1]
car = []
for c in P:
    i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
    car.append(dict(yy=pat(c) == "YY", early=c["n"] <= 198801, ten=len(yb), yr=sum(Y.get(b) == i for b in yb) / len(yb),
                    ab=sum(M[b][i]["ab"] for b in yb) / (15 * len(yb))))
for k, lab in (("ten", "tenure (tournaments)"), ("yr", "yusho per tournament as yokozuna"), ("ab", "absence rate (empty record = 0 days)")):
    G[f"yokozuna career {lab}: YY vs other"] = ([x[k] for x in car if x["yy"]], [x[k] for x in car if not x["yy"]])
    G[f"yokozuna career {lab}: early vs late"] = ([x[k] for x in car if x["early"]], [x[k] for x in car if not x["early"]])
# ozeki (ozeki.py definitions)
SAN = ("Sekiwake", "Komusubi"); OC = []
for k in range(2, len(bs) - 1):
    a, p, q, n = bs[k - 2], bs[k - 1], bs[k], bs[k + 1]
    if q < 196001: continue
    for i, v in M[q].items():
        if v["rank"] not in SAN or i not in M[n] or i not in M[p] or i not in M[a]: continue
        if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
        OC.append(dict(n=n, i=i, tot=M[a][i]["w"] + M[p][i]["w"] + v["w"], wq=v["w"], prom=int(M[n][i]["rank"] == "Ozeki")))
def six_o(c):
    B = bs[pos[c["n"]]:pos[c["n"]] + 6]
    return sum(M[b][c["i"]]["w"] if c["i"] in M[b] else 0 for b in B) / 6 if len(B) == 6 else None
OP = [c for c in OC if c["prom"] and six_o(c) is not None]
G["ozeki 6-tournament wins: total >= 34 vs <= 32"] = ([six_o(c) for c in OP if c["tot"] >= 34], [six_o(c) for c in OP if c["tot"] <= 32])
G["ozeki 6-tournament wins: total >= 33 vs <= 32"] = ([six_o(c) for c in OP if c["tot"] >= 33], [six_o(c) for c in OP if c["tot"] <= 32])
nb = [c for c in OC if 31 <= c["tot"] <= 33 and c["wq"] >= 10 and six_o(c) is not None]
G["ozeki 6-tournament wins: boundary promoted vs passed over"] = ([six_o(c) for c in nb if c["prom"]], [six_o(c) for c in nb if not c["prom"]])

def perm_p(a, b):
    z = np.concatenate([a, b]); na = len(a); obs = abs(a.mean() - b.mean())
    idx = np.argsort(rng.random((NPERM, len(z))), axis=1); Z = z[idx]
    d = np.abs(Z[:, :na].mean(1) - Z[:, na:].mean(1))
    return (np.sum(d >= obs - 1e-12) + 1) / (NPERM + 1)

def power(nA, nB, sA, sB, delta):
    hit = 0
    for _ in range(NSIM):
        a = rng.normal(0, sA, nA); b = rng.normal(delta, sB, nB)
        hit += perm_p(a, b) < 0.05
    return hit / NSIM

print(f"NSIM={NSIM}, NPERM={NPERM}, alpha=0.05 two-sided; normal data with the observed group SDs (ddof=1)")
print(f"{'comparison':70s} {'nA':>3} {'nB':>3} {'meanA':>7} {'meanB':>7} {'obs diff':>8} {'sdA':>6} {'sdB':>6} | delta80(sim) | delta80(normal approx) | delta80 / pooled SD")
for lab, (A, B) in G.items():
    A = np.array(A, float); B = np.array(B, float)
    sA, sB = A.std(ddof=1), B.std(ddof=1); sp = np.sqrt(((len(A) - 1) * sA**2 + (len(B) - 1) * sB**2) / (len(A) + len(B) - 2))
    approx = 2.80 * np.sqrt(sA**2 / len(A) + sB**2 / len(B))
    grid = np.arange(0.0, 3.01, 0.05) * sp; prev = (0.0, 0.0); d80 = float("nan")
    start = max(0, int(0.6 * approx / sp / 0.05) - 2)      # begin a little below the normal approximation
    for d in grid[start:]:
        pw = power(len(A), len(B), sA, sB, d)
        if pw >= 0.8:
            d80 = prev[0] + (0.8 - prev[1]) * (d - prev[0]) / (pw - prev[1]) if prev[1] < 0.8 and d > prev[0] else d
            break
        prev = (d, pw)
    print(f"{lab:70s} {len(A):3d} {len(B):3d} {A.mean():7.3f} {B.mean():7.3f} {A.mean() - B.mean():+8.3f} {sA:6.3f} {sB:6.3f} | {d80:8.3f}     | {approx:8.3f}               | {d80 / sp:5.2f}")
