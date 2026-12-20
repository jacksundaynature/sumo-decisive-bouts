"""Review item 14: multiplicity adjustment applied to full-precision p-values (extra2_multi.py used the rounded printed values).
Recomputes, with numpy permutations (20,000 per test, seed 20261224, p = (count+1)/(20,000+1)):
  family A: 12 boundary items x 3 periods (promoted vs passed over), yokozuna boundary set;
  family B: 12 composition items, early vs late, boundary set;
  family C: 6 career measures x 3 comparisons (YY vs other, early vs late, rank correlation with the two-tournament total), all 29;
  family D: the same for the 27 retired.
and the two band tests with Fisher's exact test. Holm within each family; full-precision values are printed.
The permutation p-values differ from the first implementation's by Monte Carlo variation only."""
import numpy as np
from scipy import stats
from extra2_common import load, make_cat, yokozuna_candidates, holm

rng = np.random.default_rng(20261224); NP = 20000
M, bs, Y = load(keep_rec=True); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}; LAST = bs[-1]
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]; tot = lambda c: c["w1"] + c["w2"]


def perm(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); z = np.r_[a, b]; na = len(a); obs = abs(a.mean() - b.mean())
    P = np.argsort(rng.random((NP, len(z))), axis=1); zz = z[P]
    d = np.abs(zz[:, :na].mean(1) - zz[:, na:].mean(1))
    return (np.sum(d >= obs - 1e-12) + 1) / (NP + 1)


def spear(x, y):
    rx = stats.rankdata(x); ry = stats.rankdata(y); rho = np.corrcoef(rx, ry)[0, 1]
    P = np.argsort(rng.random((NP, len(ry))), axis=1); RY = ry[P]
    r = np.array([np.corrcoef(rx, row)[0, 1] for row in RY])
    return rho, (np.sum(np.abs(r) >= abs(rho) - 1e-12) + 1) / (NP + 1)


def report(name, items):
    ps = [p for _, p in items]; h = holm(ps)
    print(f"\n== {name}: {len(ps)} tests; nominal p < 0.05: {sum(p < 0.05 for p in ps)}; surviving Holm: {sum(x < 0.05 for x in h)}; minimum Holm-adjusted {min(h):.6f}")
    for (l, p), a in zip(items, h):
        if p < 0.10: print(f"   {l:64s} p={p:.6f}  Holm {a:.6f}")


def vs_top(b, i):
    w = n = 0
    for res, o in M[b][i]["rec"]:
        if res in ("win", "loss") and o in M[b] and M[b][o]["rank"] in ("Yokozuna", "Ozeki"): n += 1; w += res == "win"
    return w, n


G = [c for c in C if tot(c) >= 25 and c["c2"] in "YDJ" and pat(c) != "YY"]
F = {}
for c in G:
    k = pos[c["q"]]; i = c["i"]; q = c["q"]; tw, tn = vs_top(q, i); tw1, tn1 = vs_top(c["p"], i)
    c["late"] = c["n"] > 198801
    c["f"] = {"two-tournament total": tot(c), "wins in q": c["w2"], "wins in p": c["w1"],
              "wins before p": M[bs[k - 2]][i]["w"] if i in M[bs[k - 2]] else None,
              "championship in q": int(c["c2"] == "Y"), "championships in p and q": (c["c1"] == "Y") + (c["c2"] == "Y"),
              "gap to the most wins in q": max(x["w"] for x in M[q].values()) - c["w2"],
              "win rate vs yokozuna/ozeki": (tw + tw1) / (tn + tn1) if tn + tn1 else None,
              "yokozuna on the ranking": sum(x["rank"] == "Yokozuna" for x in M[q].values()),
              "yokozuna with full attendance": sum(x["rank"] == "Yokozuna" and x["w"] + x["l"] >= 10 and x["ab"] == 0 for x in M[q].values()),
              "tournaments as ozeki up to q": sum(1 for b in bs[:k + 1] if i in M[b] and M[b][i]["rank"] == "Ozeki"),
              "earlier championships": sum(Y.get(b) == i for b in bs[:k - 1])}
items = []
for lab, R in (("all", G), ("early", [c for c in G if not c["late"]]), ("late", [c for c in G if c["late"]])):
    for nm in G[0]["f"]:
        a = [c["f"][nm] for c in R if c["prom"] and c["f"][nm] is not None]; b = [c["f"][nm] for c in R if not c["prom"] and c["f"][nm] is not None]
        items.append((f"[{lab}] {nm}", perm(a, b)))
report("A. boundary items, promoted vs passed over (candidate-level)", items)
items = []
for nm in G[0]["f"]:
    a = [c["f"][nm] for c in G if not c["late"] and c["f"][nm] is not None]; b = [c["f"][nm] for c in G if c["late"] and c["f"][nm] is not None]
    items.append((nm, perm(a, b)))
report("B. composition, early vs late (candidate-level)", items)

T = []
for c in C:
    if not c["prom"]: continue
    i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
    w = sum(M[b][i]["w"] for b in yb); l = sum(M[b][i]["l"] for b in yb); fl = sum(r == "fusen loss" for b in yb for r, _ in M[b][i]["rec"])
    T.append(dict(act=yb[-1] == LAST, yy=pat(c) == "YY", late=c["n"] > 198801, tot=tot(c),
                  m={"tenure": len(yb), "championships": sum(Y.get(b) == i for b in yb), "championships per tournament": sum(Y.get(b) == i for b in yb) / len(yb),
                     "win rate": w / (w + l - fl), "absence rate": sum(M[b][i]["ab"] for b in yb) / (15 * len(yb)),
                     "full attendance share": sum(M[b][i]["ab"] == 0 and M[b][i]["w"] + M[b][i]["l"] == 15 for b in yb) / len(yb)}))
for lab, R in (("C. careers, all 29", T), ("D. careers, 27 retired", [t for t in T if not t["act"]])):
    items = []
    for nm in T[0]["m"]:
        v = [t["m"][nm] for t in R]
        items.append((f"{nm}: YY vs other", perm([x for x, t in zip(v, R) if t["yy"]], [x for x, t in zip(v, R) if not t["yy"]])))
        items.append((f"{nm}: early vs late", perm([x for x, t in zip(v, R) if not t["late"]], [x for x, t in zip(v, R) if t["late"]])))
        items.append((f"{nm}: rank correlation with total", spear([t["tot"] for t in R], v)[1]))
    report(lab, items)

print("\n== E. band tests (Fisher exact, full precision)")
E = [c for c in G if not c["late"]]; L = [c for c in G if c["late"]]
ps = []
for lab, f in (("band 1", lambda c: c["c2"] == "Y"), ("band 2", lambda c: c["c2"] in "DJ")):
    e = [c for c in E if f(c)]; l = [c for c in L if f(c)]; a1 = sum(c["prom"] for c in e); a2 = sum(c["prom"] for c in l)
    p = stats.fisher_exact([[a1, len(e) - a1], [a2, len(l) - a2]])[1]; ps.append(p)
    print(f"   {lab}: {a1}/{len(e)} vs {a2}/{len(l)}, Fisher p = {p:.6f}")
h = holm(ps); print(f"   Holm-adjusted: band 1 {h[0]:.6f}, band 2 {h[1]:.6f}")
