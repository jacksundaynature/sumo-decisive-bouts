"""Version 2, part A: candidates whose record group (cell) contains both outcomes ("mixed" cells), and a chance benchmark.
Cells: yokozuna (type, total), (type, total, period), (type, wins in p, wins in q, period); ozeki (total), (total, san'yaku in a
and p), (total, san'yaku, period of four), (wins in a, p, q, san'yaku, period).
Refinement cannot increase the number of candidates belonging to mixed cells (a candidate in a mixed child cell was in a mixed
parent cell); the number of mixed cells can increase or decrease, because one mixed cell can split into several mixed cells.
Reference distribution: the outcomes are shuffled among the candidate records within each cell of the coarser partition (so
that the number of promotions in each coarse cell is kept), and the mixed counts of the finer partition are recomputed. This
treats records as exchangeable within coarse cells and ignores repeated wrestlers and the order of eligibility. Given are a
simulation (2,000 shuffles, seed 20261225) and the exact distribution (multivariate hypergeometric within each coarse cell,
convolved across cells): mean and the lower tail P(statistic <= observed). These one-sided summaries are reference
calculations and are not part of the Holm family of extra3_multi.py. Only counts are printed; no cell contents."""
import collections
from math import comb
import numpy as np
from extra2_common import load, make_cat, yokozuna_candidates, ozeki_candidates

rng = np.random.default_rng(20261225); NP = 2000
M, bs, Y = load(); cat = make_cat(M, Y)
C = yokozuna_candidates(M, bs, Y, cat); OC = ozeki_candidates(M, bs, Y)
for c in C: c["typ"] = c["c1"] + c["c2"]; c["tot"] = c["w1"] + c["w2"]; c["era2"] = int(c["n"] > 198801)
era4 = lambda n: 0 if n < 198001 else 1 if n < 200001 else 2 if n < 201201 else 3
for c in OC: c["era4"] = era4(c["n"])


def mixed(keys, y):
    g = collections.defaultdict(list)
    for k, v in zip(keys, y): g[k].append(v)
    mx = [v for v in g.values() if 0 < sum(v) < len(v)]
    return len(g), len(mx), sum(sum(v) for v in mx), sum(len(v) - sum(v) for v in mx)


def exact(kc, kf, y):
    """Exact distribution of (mixed cells, promotions in mixed cells, non-promotions in mixed cells) of the finer partition."""
    groups = collections.defaultdict(lambda: collections.Counter())
    prom = collections.Counter()
    for a, b, v in zip(kc, kf, y): groups[a][b] += 1; prom[a] += int(v)
    tot = {(0, 0, 0): 1.0}
    for a, sub in groups.items():
        n = sum(sub.values()); k = prom[a]
        if k == 0 or k == n: continue
        st = {(0, 0, 0, 0): 1}                      # (allocated, mixed, pm, nm) -> number of allocations
        for size in sub.values():
            nst = collections.Counter()
            for (al, mx, pm, nm), w in st.items():
                for j in range(0, min(size, k - al) + 1):
                    mix = 0 < j < size
                    nst[(al + j, mx + mix, pm + (j if mix else 0), nm + (size - j if mix else 0))] += w * comb(size, j)
            st = nst
        den = comb(n, k); g = collections.Counter()
        for (al, mx, pm, nm), w in st.items():
            if al == k: g[(mx, pm, nm)] += w / den
        new = collections.Counter()
        for t1, p1 in tot.items():
            for t2, p2 in g.items(): new[(t1[0] + t2[0], t1[1] + t2[1], t1[2] + t2[2])] += p1 * p2
        tot = new
    return tot


def report(name, R, coarse, fines):
    y = np.array([c["prom"] for c in R]); kc = [coarse(c) for c in R]
    ng, nm, pm, nn = mixed(kc, y)
    print(f"\n== {name}: coarse cells {ng}, mixed {nm}; promotions in mixed cells {pm}/{y.sum()}, non-promotions {nn}/{len(y) - y.sum()}")
    idx = collections.defaultdict(list)
    for k, key in enumerate(kc): idx[key].append(k)
    for lab, f in fines:
        kf = [f(c) for c in R]; ng2, nm2, pm2, nn2 = mixed(kf, y)
        sims = []
        for _ in range(NP):
            yy = y.copy()
            for ks in idx.values():
                if len(ks) > 1: yy[ks] = yy[rng.permutation(ks)]
            sims.append(mixed(kf, yy)[1:])
        S = np.array(sims); ex = exact(kc, kf, y)
        print(f"   finer {lab}: cells {ng2}, mixed {nm2}; promotions in mixed {pm2}, non-promotions {nn2}")
        for j, w in enumerate(("mixed cells", "promotions in mixed cells", "non-promotions in mixed cells")):
            obs = (nm2, pm2, nn2)[j]
            em = sum(t[j] * p for t, p in ex.items()); et = sum(p for t, p in ex.items() if t[j] <= obs)
            print(f"      {w:30s} observed {obs:4d}; simulated mean {S[:, j].mean():7.2f}, 5-95% {np.percentile(S[:, j], 5):.0f}-{np.percentile(S[:, j], 95):.0f}, "
                  f"fraction <= observed {np.mean(S[:, j] <= obs):.3f}; exact mean {em:.6f}, P(<= observed) {et:.6f}")


report("Yokozuna, coarse (type, total)", C, lambda c: (c["typ"], c["tot"]),
       [("(type, total, period)", lambda c: (c["typ"], c["tot"], c["era2"])),
        ("(type, wins p, wins q, period)", lambda c: (c["typ"], c["w1"], c["w2"], c["era2"]))])
report("Ozeki, coarse (total, san'yaku)", OC, lambda c: (c["tot"], c["san3"]),
       [("(total, san'yaku, period of four)", lambda c: (c["tot"], c["san3"], c["era4"])),
        ("(wins a, p, q, san'yaku, period)", lambda c: (c["w"], c["san3"], c["era4"]))])
# a second benchmark for the ozeki: coarse (total, san'yaku, period) -> individual wins
report("Ozeki, coarse (total, san'yaku, period)", OC, lambda c: (c["tot"], c["san3"], c["era4"]),
       [("(wins a, p, q, san'yaku, period)", lambda c: (c["w"], c["san3"], c["era4"]))])
report("Yokozuna, coarse (type, total, period)", C, lambda c: (c["typ"], c["tot"], c["era2"]),
       [("(type, wins p, wins q, period)", lambda c: (c["typ"], c["w1"], c["w2"], c["era2"]))])
