"""Review item 2: inference that keeps each wrestler's complete contribution (a wrestler can have several candidate-tournaments
and can appear in both groups of a comparison). Definitions as in yokozuna.py / yokozuna2.py / ozeki.py.
Methods, used side by side with the candidate-level reference tests of the paper:
 CR1  = difference in means as an OLS slope on a group indicator with a wrestler-clustered (CR1) standard error,
        t reference with G-1 degrees of freedom (G = number of wrestlers in the comparison);
 CB   = wrestler-cluster bootstrap: resample wrestlers with replacement, keep all of each wrestler's records in whichever
        group they belong to (overlap preserved), 2,000 replicates, 95% percentile interval;
 WL   = wrestler-level table: one unit per wrestler and period (promoted at a boundary record of that period or not).
Seed 20261222."""
import collections
import numpy as np
from scipy import stats
from extra2_common import load, make_cat, yokozuna_candidates, ozeki_candidates, post6, cr_diff, cluster_boot, holm

rng = np.random.default_rng(20261222); NB = 2000
M, bs, Y = load(keep_rec=True); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]; tot = lambda c: c["w1"] + c["w2"]
G = [c for c in C if tot(c) >= 25 and c["c2"] in "YDJ" and pat(c) != "YY"]


def vs_top(b, i):
    w = n = 0
    for res, o in M[b][i]["rec"]:
        if res in ("win", "loss") and o in M[b] and M[b][o]["rank"] in ("Yokozuna", "Ozeki"): n += 1; w += res == "win"
    return w, n


for c in G:
    k = pos[c["q"]]; i = c["i"]; q = c["q"]
    tw, tn = vs_top(q, i); tw1, tn1 = vs_top(c["p"], i)
    c["late"] = int(c["n"] > 198801)
    c["f"] = {
        "two-tournament total": tot(c), "wins in q": c["w2"], "wins in p": c["w1"],
        "wins in the tournament before p": M[bs[k - 2]][i]["w"] if i in M[bs[k - 2]] else None,
        "championship in q": int(c["c2"] == "Y"), "championships in p and q": (c["c1"] == "Y") + (c["c2"] == "Y"),
        "gap to the most wins in q": max(x["w"] for x in M[q].values()) - c["w2"],
        "win rate against yokozuna and ozeki": (tw + tw1) / (tn + tn1) if tn + tn1 else None,
        "yokozuna on the ranking": sum(x["rank"] == "Yokozuna" for x in M[q].values()),
        "yokozuna with full attendance (>=10 w+l, no absence)": sum(x["rank"] == "Yokozuna" and x["w"] + x["l"] >= 10 and x["ab"] == 0 for x in M[q].values()),
        "yokozuna with full attendance (15 w+l, no absence)": sum(x["rank"] == "Yokozuna" and x["w"] + x["l"] == 15 and x["ab"] == 0 for x in M[q].values()),
        "tournaments as ozeki up to q": sum(1 for b in bs[:k + 1] if i in M[b] and M[b][i]["rank"] == "Ozeki"),
        "earlier championships": sum(Y.get(b) == i for b in bs[:k - 1])}

print("== A. Yokozuna boundary set: early (n <= 1988/01) against late")
E = [c for c in G if not c["late"]]; L = [c for c in G if c["late"]]
wE = {c["i"] for c in E}; wL = {c["i"] for c in L}; both = wE & wL
print(f"   records early {len(E)} (wrestlers {len(wE)}), late {len(L)} (wrestlers {len(wL)}); all {len(G)} records of {len(wE | wL)} wrestlers; "
      f"wrestlers with boundary records in both periods: {len(both)}")
print(f"   records per wrestler: " + ", ".join(f"{k} record(s): {v} wrestlers" for k, v in sorted(collections.Counter(collections.Counter(c['i'] for c in G).values()).items())))
a1, a2 = sum(c["prom"] for c in E), sum(c["prom"] for c in L)
print(f"   [candidate-level reference] promoted {a1}/{len(E)} vs {a2}/{len(L)}; difference {a2/len(L) - a1/len(E):+.4f}; "
      f"Fisher p = {stats.fisher_exact([[a1, len(E)-a1], [a2, len(L)-a2]])[1]:.6f}")
d, se, p, g = cr_diff([c["prom"] for c in G], [c["late"] for c in G], [c["i"] for c in G])
print(f"   [CR1] late minus early promotion fraction {d:+.4f}, cluster SE {se:.4f}, t({g-1}) p = {p:.4f}  (a wrestler in both periods is one cluster contributing to both groups)")
lo, hi, nk, ne = cluster_boot([c["prom"] for c in G], [c["late"] for c in G], [c["i"] for c in G], NB, rng)
print(f"   [CB] 95% interval for the difference: [{lo:+.4f}, {hi:+.4f}] ({nk} retained of {NB}; {ne} with an empty period)")
# wrestler-level table: one unit per wrestler-period
cell = collections.defaultdict(int)
for c in G: cell[(c["i"], c["late"])] |= c["prom"]
we = [v for (i, l), v in cell.items() if l == 0]; wl = [v for (i, l), v in cell.items() if l == 1]
print(f"   [WL] wrestler-period units: early {sum(we)}/{len(we)} promoted, late {sum(wl)}/{len(wl)}; Fisher p = {stats.fisher_exact([[sum(we), len(we)-sum(we)], [sum(wl), len(wl)-sum(wl)]])[1]:.4f}")
we2 = [v for (i, l), v in cell.items() if l == 0 and i not in both]; wl2 = [v for (i, l), v in cell.items() if l == 1 and i not in both]
print(f"   [WL] excluding the {len(both)} wrestlers present in both periods: early {sum(we2)}/{len(we2)}, late {sum(wl2)}/{len(wl2)}; "
      f"Fisher p = {stats.fisher_exact([[sum(we2), len(we2)-sum(we2)], [sum(wl2), len(wl2)-sum(wl2)]])[1]:.4f}")
first = {}
for c in sorted(G, key=lambda c: c["q"]): first.setdefault(c["i"], c["late"])
wf = collections.defaultdict(list)
for (i, l), v in cell.items(): wf[i].append(v)
we3 = [max(wf[i]) for i in wf if first[i] == 0]; wl3 = [max(wf[i]) for i in wf if first[i] == 1]
print(f"   [WL] each wrestler once, in the period of the first boundary record (promoted at any boundary record): early {sum(we3)}/{len(we3)}, late {sum(wl3)}/{len(wl3)}; "
      f"Fisher p = {stats.fisher_exact([[sum(we3), len(we3)-sum(we3)], [sum(wl3), len(wl3)-sum(wl3)]])[1]:.4f}")

print("\n== B. Yokozuna boundary set: the 12 items, promoted against passed over, CR1 (wrestler-clustered), with Holm over 36")
P_all = []
for lab, R in (("all", G), ("early", E), ("late", L)):
    for nm, _ in G[0]["f"].items():
        if "15 w+l" in nm: continue
        S = [c for c in R if c["f"][nm] is not None]
        v = [c["f"][nm] for c in S]; gg = [c["prom"] for c in S]; cl = [c["i"] for c in S]
        if np.var(v) == 0: P_all.append((lab, nm, float("nan"), float("nan"), 1.0, 0)); continue
        d, se, p, g = cr_diff(v, gg, cl); P_all.append((lab, nm, d, se, p, g))
adj = holm([x[4] for x in P_all])
for (lab, nm, d, se, p, g), a in zip(P_all, adj):
    print(f"   [{lab:5s}] {nm:52s} diff {d:+7.3f}  SE {se:6.3f}  p {p:.4f}  Holm {a:.4f}  (G={g})")
print(f"   nominal p < 0.05: {sum(x[4] < 0.05 for x in P_all)}; surviving Holm: {sum(a < 0.05 for a in adj)}")
v = [c["f"]["two-tournament total"] for c in G]
lo, hi, nk, ne = cluster_boot(v, [c["prom"] for c in G], [c["i"] for c in G], NB, rng)
print(f"   [CB] two-tournament total, promoted minus passed over, all years: [{lo:+.3f}, {hi:+.3f}] ({nk} retained)")
m10 = np.mean([c["f"]["yokozuna with full attendance (>=10 w+l, no absence)"] for c in G]); m15 = np.mean([c["f"]["yokozuna with full attendance (15 w+l, no absence)"] for c in G])
diff = sum(c["f"]["yokozuna with full attendance (>=10 w+l, no absence)"] != c["f"]["yokozuna with full attendance (15 w+l, no absence)"] for c in G)
print(f"   item 'yokozuna with full attendance': mean {m10:.4f} (>=10 w+l) vs {m15:.4f} (15 w+l); records where the two definitions differ: {diff}")

print("\n== C. Yokozuna boundary set: composition early against late (12 items), CR1")
for nm, _ in G[0]["f"].items():
    if "15 w+l" in nm: continue
    S = [c for c in G if c["f"][nm] is not None]
    d, se, p, g = cr_diff([c["f"][nm] for c in S], [c["late"] for c in S], [c["i"] for c in S])
    print(f"   {nm:52s} late-early {d:+7.3f}  SE {se:6.3f}  p {p:.4f}")

print("\n== D. Six tournaments after the decision: promoted against passed over (boundary sets)")
def post_cmp(lab, R):
    S = [c for c in R if post6(M, bs, pos, c["i"], c["n"]) is not None]
    v = [post6(M, bs, pos, c["i"], c["n"]) for c in S]; gg = [c["prom"] for c in S]; cl = [c["i"] for c in S]
    wp = {c["i"] for c in S if c["prom"]}; wn = {c["i"] for c in S if not c["prom"]}
    d, se, p, g = cr_diff(v, gg, cl)
    lo, hi, nk, ne = cluster_boot(v, gg, cl, NB, rng)
    print(f"   {lab}: promoted {sum(gg)} records / {len(wp)} wrestlers; passed over {len(gg)-sum(gg)} records / {len(wn)} wrestlers; in both groups {len(wp & wn)}; clusters {g}")
    print(f"      difference {d:+.4f}; [CR1] SE {se:.4f}, p {p:.4f}; [CB] 95% [{lo:+.3f}, {hi:+.3f}] ({nk} retained of {NB})")
    return se
se_y = post_cmp("yokozuna boundary set", G)
OC = ozeki_candidates(M, bs, Y)
NBo = [c for c in OC if 31 <= c["tot"] <= 33 and c["wq"] >= 10]
se_o = post_cmp("ozeki boundary (totals 31-33, >= 10 wins in q)", NBo)

print("\n== E. Units of the comparisons of §6.2 (records / distinct wrestlers)")
P = [c for c in C if c["prom"]]
print(f"   promoted yokozuna: {len(P)} records / {len({c['i'] for c in P})} wrestlers (YY {sum(pat(c)=='YY' for c in P)}, other {sum(pat(c)!='YY' for c in P)}; early {sum(c['n']<=198801 for c in P)}, late {sum(c['n']>198801 for c in P)})")
for lab, R in (("yokozuna boundary promoted", [c for c in G if c["prom"]]), ("yokozuna boundary passed over", [c for c in G if not c["prom"]]),
               ("ozeki boundary promoted", [c for c in NBo if c["prom"]]), ("ozeki boundary passed over", [c for c in NBo if not c["prom"]])):
    print(f"   {lab}: {len(R)} records / {len({c['i'] for c in R})} wrestlers")
print(f"   cluster-robust benchmark 2.80 x SE(CR1) for the boundary comparisons: yokozuna {2.8*se_y:.2f}, ozeki {2.8*se_o:.2f} wins per tournament")
