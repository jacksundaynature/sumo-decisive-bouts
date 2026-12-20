"""Response to ANS-304 (items 3 and 11): (a) counts of §3-§4, §4.5, §8 and §8.4 under the aggregate wins field instead of
the day-by-day count; (b) number of wrestlers in the 264-record yokozuna regression set; (c) the ozeki age coefficient in
the reduced model of age.py and in the full §8.3 specification plus age (ridge 0.5 as in age.py). Only counts and
coefficients are printed."""
import collections, sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "public", "scripts_promotion")]   # repository layout: scripts/promotion; working copy: paper2
from extra2_common import load, make_cat, yokozuna_candidates, ozeki_candidates
from extra3_common import age_month


def mixed(keys, y):
    d = collections.defaultdict(list)
    for k, v in zip(keys, y): d[k].append(v)
    mx = [v for v in d.values() if 0 < sum(v) < len(v)]
    return len(d), len(mx), sum(sum(v) for v in mx), sum(len(v) - sum(v) for v in mx)


def counts(M, bs, Y):
    cat = make_cat(M, Y); C = yokozuna_candidates(M, bs, Y, cat); OC = ozeki_candidates(M, bs, Y)
    for c in C: c["typ"] = c["c1"] + c["c2"]; c["tot"] = c["w1"] + c["w2"]; c["e"] = int(c["n"] > 198801)
    for c in OC: c["e"] = 0 if c["n"] < 198001 else 1 if c["n"] < 200001 else 2 if c["n"] < 201201 else 3
    y = [c["prom"] for c in C]; yo = [c["prom"] for c in OC]
    R = [c for c in C if c["tot"] >= 22]; RO = [c for c in OC if c["tot"] >= 28]
    out = collections.OrderedDict()
    out["yokozuna candidates / promoted"] = (len(C), sum(y))
    out["yokozuna regression set (total >= 22): records, promotions, wrestlers"] = (len(R), sum(c["prom"] for c in R), len({c["i"] for c in R}))
    out["type counts (JJ, XX)"] = (sum(c["typ"] == "JJ" for c in C), sum(c["typ"] == "XX" for c in C))
    out["boundary set (tot>=25, q in Y/D/J, not YY): records, promotions"] = (sum(c["tot"] >= 25 and c["c2"] in "YDJ" and c["typ"] != "YY" for c in C),
                                                                          sum(c["prom"] for c in C if c["tot"] >= 25 and c["c2"] in "YDJ" and c["typ"] != "YY"))
    out["(type,total) cells, mixed, prom in mixed, nonprom in mixed"] = mixed([(c["typ"], c["tot"]) for c in C], y)
    out["(type,total,period)"] = mixed([(c["typ"], c["tot"], c["e"]) for c in C], y)
    out["(type,wins p,wins q,period)"] = mixed([(c["typ"], c["w1"], c["w2"], c["e"]) for c in C], y)
    out["ozeki candidates / promoted"] = (len(OC), sum(yo))
    out["ozeki regression set (total >= 28): records, promotions, wrestlers"] = (len(RO), sum(c["prom"] for c in RO), len({c["i"] for c in RO}))
    out["(total,san3)"] = mixed([(c["tot"], c["san3"]) for c in OC], yo)
    out["(total,san3,period)"] = mixed([(c["tot"], c["san3"], c["e"]) for c in OC], yo)
    out["(wins a,p,q,san3,period)"] = mixed([(c["w"], c["san3"], c["e"]) for c in OC], yo)
    return out, C, OC


M, bs, Y = load()
A, C, OC = counts(M, bs, Y)
M2 = {b: {i: dict(v, w=(v["agg"] if v["agg"] is not None else v["w"])) for i, v in d.items()} for b, d in M.items()}
B, _, _ = counts(M2, bs, Y)
print("== (a) day-by-day wins against the aggregate wins field")
for k in A: print(f"   {k}: {A[k]} -> {B[k]}{'' if A[k] == B[k] else '   (changes)'}")


def fit(X, y, lam=0.5):
    X = np.c_[np.ones(len(y)), X]; b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * lam; P[0, 0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); b = b + np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + P, X.T @ (y - p) - P @ b)
    return b


print("\n== (c) ozeki age coefficient (ridge 0.5, 409 records with total >= 28)")
R = [c for c in OC if c["tot"] >= 28]
for c in R:
    q = c["q"]; c["noz"] = sum(v["rank"] == "Ozeki" for v in M[q].values()); c["yu3"] = sum(Y.get(b) == c["i"] for b in (c["a"], c["p"], q))
    c["e"] = 0 if c["n"] < 198001 else 1 if c["n"] < 200001 else 2 if c["n"] < 201201 else 3; c["age"] = age_month(c["i"], q)
y = np.array([c["prom"] for c in R], float)
base = lambda c: [c["tot"] - 33, c["wq"] - 11, c["san3"], c["noz"] - 3, c["e"] == 1, c["e"] == 2, c["e"] == 3]
Xr = np.array([base(c) + [c["age"] - 25] for c in R], float)
Xf = np.array([base(c) + [c["minw"] - 8, c["yu3"], c["age"] - 25] for c in R], float)
print(f"   records {len(R)}, promotions {int(y.sum())}")
print(f"   reduced model of age.py (total, wins in q, san'yaku, number of ozeki, periods, age): age {fit(Xr, y)[-1]:+.6f}")
print(f"   full §8.3 specification (adds smallest win count and championships) plus age: age {fit(Xf, y)[-1]:+.6f}")
