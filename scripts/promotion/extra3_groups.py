"""Version 2, part B: outcomes after promotion by group of the promotion record, with permutation tests and detectable differences.
Each promoted wrestler appears once (29 yokozuna, 67 first promotions to ozeki), so permuting records permutes wrestlers.
Tests: k-group permutation test on the between-group sum of squares, right tail (20,000 permutations, seed 20261226;
p = (b+1)/(B+1), b printed); tenure also by a k-group log-rank test treating ongoing tenures in 2026/11 as censored.
Benchmark: 2.80 sqrt(sA^2/nA + sB^2/nB) from the observed variances, for each group against the others: an unadjusted,
two-sided, one-group-versus-the-rest normal approximation. It is not the power of the omnibus, log-rank or Holm-adjusted tests.
Interval tables: each cell is total wins divided by the number of observed wrestler-tournaments in the interval of the tenure
(tournament-weighted); the count is the number of wrestlers with at least one tournament in the interval; only wrestlers
still holding the rank contribute (survivor selection); tournaments 19 and later are pooled so that no cell has fewer than
three wrestlers. The equal-wrestler-weight mean is shown for comparison only in cells with at least 8 wrestlers.
Disclosure rule: counts of a binary attribute in a group are shown as '<=2' or '>=n-2' when k or n-k is 1 or 2 (or 0).
Ongoing tenures are reported only in total. Lines starting with 'PVAL' are read by extra3_multi.py."""
import numpy as np
from extra3_common import setup, perm_groups, logrank_k, km_median, detectable, cnt, LAST

rng = np.random.default_rng(20261226); NP = 20000
M, bs, Y, pos, C, OC = setup()
P = [c for c in C if c["prom"]]; OP = [c for c in OC if c["prom"]]


def block(name, R, groups, outs, tenure_key="ten", binary=()):
    lab = []
    for c in R:
        for g, f in groups:
            if f(c): lab.append(g); break
    print(f"\n== {name}")
    print("   groups: " + ", ".join(f"{g} n={lab.count(g)}" for g, _ in groups) + f"; ongoing tenures in total: {sum(c['act'] for c in R)}")
    for oname, f in outs:
        v = np.array([f(c) for c in R], float)
        if oname in binary: means = ", ".join(f"{g} {cnt(int(v[[l == g for l in lab]].sum()), lab.count(g))}" for g, _ in groups)
        else: means = ", ".join(f"{g} {v[[l == g for l in lab]].mean():.2f}" for g, _ in groups)
        p = perm_groups(v, lab, NP, rng); b = LAST["b"]
        det = ", ".join(f"{g} vs rest {detectable(v[[l == g for l in lab]], v[[l != g for l in lab]]):.2f}" for g, _ in groups if lab.count(g) >= 2)
        print(f"   {oname:44s} {'counts' if oname in binary else 'means'}: {means} | permutation p {p:.4f} (b={b}, B={NP}) | one-vs-rest benchmark: {det}")
        print(f"PVAL\t{name}: {oname}\t{p:.6f}\tb={b}/B={NP}\tbetween-group sum of squares, right tail\twrestler\t{len(R)} promoted")
    t = [c[tenure_key] for c in R]; e = [1 - c["act"] for c in R]
    chi, p = logrank_k(t, e, lab)
    print(f"   tenure, Kaplan-Meier median: " + ", ".join(f"{g} {km_median([x for x, l in zip(t, lab) if l == g], [x for x, l in zip(e, lab) if l == g]):.0f}" for g, _ in groups) +
          f" | log-rank chi2 {chi:.2f} (df {len(groups) - 1}), p {p:.4f}")
    print(f"PVAL\t{name}: tenure (log-rank)\t{p:.6f}\tasymptotic\tlog-rank chi-square, df {len(groups) - 1}\twrestler\t{len(R)} promoted")


Ygr = [("YY", lambda c: c["typ"] == "YY"), ("Y-other", lambda c: "Y" in c["typ"]), ("noY", lambda c: True)]
Ttot = [("<=25", lambda c: c["tot"] <= 25), ("26-27", lambda c: c["tot"] <= 27), (">=28", lambda c: True)]
youts = [("six-tournament mean wins", lambda c: c["w6"]), ("championships as yokozuna (observed)", lambda c: c["yu"]),
         ("championships per tournament as yokozuna", lambda c: c["yu"] / c["ten"]), ("tenure, observed (tournaments)", lambda c: c["ten"])]
block("Yokozuna by type of the promotion record", P, Ygr, youts)
block("Yokozuna by two-tournament total", P, Ttot, youts)
noY = [c for c in P if "Y" not in c["typ"]]
print(f"   type without a championship: {len(noY)} promotions, all early: {all(not c['late'] for c in noY)}")

Otot = [("<=31", lambda c: c["tot"] <= 31), ("32", lambda c: c["tot"] == 32), ("33", lambda c: c["tot"] == 33), ("34", lambda c: c["tot"] == 34), (">=35", lambda c: True)]
Oera = [("<=32, 1960-79", lambda c: c["tot"] <= 32 and c["era4"] == 0), (">=33, 1960-79", lambda c: c["era4"] == 0),
        ("<=32, 1980-", lambda c: c["tot"] <= 32), (">=33, 1980-", lambda c: True)]
oouts = [("six-tournament mean wins", lambda c: c["w6"]), ("mean wins as ozeki (first tenure)", lambda c: c["mw"]),
         ("championships in the first tenure as ozeki", lambda c: c["yu"]), ("later yokozuna (observed by 2026/11)", lambda c: c["yok"]),
         ("demoted within n..n+11", lambda c: c["dem12"]), ("first tenure as ozeki, observed", lambda c: c["ten"])]
BIN = ("later yokozuna (observed by 2026/11)", "demoted within n..n+11")
block("Ozeki by three-tournament total", OP, Otot, oouts, binary=BIN)
block("Ozeki by total and period", OP, Oera, oouts, binary=BIN)

print("\n== Intervals of the tenure (tournaments 1-6, 7-12, 13-18, 19 and later): wrestlers contributing, tournament-weighted mean wins")
for name, R, groups in (("yokozuna by type", P, Ygr), ("ozeki by total", OP, [("<=32", lambda c: c["tot"] <= 32), ("33", lambda c: c["tot"] == 33), (">=34", lambda c: True)])):
    for g, f in groups:
        S = []
        for c in R:
            if f(c) and not any(f2(c) for g2, f2 in groups[:[x for x, _ in groups].index(g)]): S.append(c)
        key = "yb" if "yokozuna" in name else "ob"
        row = []
        for lo, hi in ((0, 6), (6, 12), (12, 18), (18, 9999)):
            who = [c for c in S if len(c[key]) > lo]
            W = [M[b][c["i"]]["w"] for c in who for b in c[key][lo:hi]]
            We = np.mean([np.mean([M[b][c["i"]]["w"] for b in c[key][lo:hi]]) for c in who]) if who else float("nan")
            eq = f" (equal wrestler weight {We:.2f})" if len(who) >= 8 else ""
            row.append(f"{len(who)} wrestlers, {np.mean(W):.2f} wins{eq}" if len(who) >= 3 else "fewer than 3 wrestlers, not shown")
        print(f"   {name}, {g:5s}: " + " | ".join(row))
