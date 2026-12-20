"""Extra 1: multiplicity over a selected family. Holm's adjustment is applied (a) to the four within-wrestler comparisons
designated as primary and (b) to a selected family of 41 comparisons (4 primary, 6 sensitivity, 31 pooled); the
exclusions are listed at the end of the output. Holm accommodates dependence between valid p-values; it does not repair
nominal reference distributions whose assumptions are not established.
p-values: within-wrestler differences by sign-flip permutation (20,000 flips, (b+1)/(B+1)); pooled mean residuals by a
normal approximation with a wrestler-cluster standard error. The pooled values are not centred at zero under 'no home
effect' (composition, see extra_home_comp.txt), so their nominal p-values test 'pooled residual = 0', not 'no home effect'.
Prints, for each family, the number of tests and of p-values below 0.05 before and after adjustment, and every test with its
estimate, nominal p and Holm-adjusted p (the cuts are aggregates; no row concerns a single wrestler)."""
import numpy as np
from extra_home_common import bout_sides, within, summary, pooled, ven, is_home, REGIONAL

rng = np.random.default_rng(20261231)
B, V = bout_sides()


def holm(ps):
    o = sorted(range(len(ps)), key=lambda k: ps[k]); adj = [0.0] * len(ps); run = 0.0
    for r, k in enumerate(o):
        run = max(run, min(1.0, (len(ps) - r) * ps[k])); adj[k] = run
    return adj


tests = []   # (family, label, p, note)
for defn in ("pref", "region"):
    for comp in ("other", "tokyo"):
        s = summary(within(V, defn, comp)[0], rng)
        tests.append(("primary", f"within-wrestler, {defn}, home regional minus {comp}", s["p"], f"{s['mean']:+.2f} pp, b={s['b']}"))
for defn, comp, mn in (("pref", "other", 20), ("pref", "other", 50), ("region", "other", 20), ("region", "other", 50),
                       ("semi", "other", 30), ("semi", "tokyo", 30)):
    s = summary(within(V, defn, comp, min_n=mn)[0], rng)
    tests.append(("sensitivity", f"within-wrestler, {defn}, minus {comp}, minimum {mn}", s["p"], f"{s['mean']:+.2f} pp"))
for defn in ("pref", "region"):
    H = [(v, is_home(v[2], ven(v[0]), defn), is_home(v[3], ven(v[0]), defn)) for v in V]
    base = [v for v, a, b in H if a and not b]
    cuts = [("all tournaments", lambda v: True), ("regional", lambda v: ven(v[0]) in REGIONAL), ("Tokyo", lambda v: ven(v[0]) == "Tokyo")]
    cuts += [(f"venue {c}", (lambda c: lambda v: ven(v[0]) == c)(c)) for c in REGIONAL]
    for lo, hi in ((1960, 1979), (1980, 1999), (2000, 2011), (2012, 2026)):
        cuts.append((f"regional {lo}-{hi}", (lambda lo, hi: lambda v: ven(v[0]) in REGIONAL and lo <= int(v[0]) // 100 <= hi)(lo, hi)))
    for dv in ("Makuuchi", "Juryo"):
        cuts.append((f"regional {dv}", (lambda dv: lambda v: ven(v[0]) in REGIONAL and B[v[0]][v[2]][0] == dv)(dv)))
    for d0, d1 in ((1, 5), (6, 10), (11, 15)):
        cuts.append((f"regional days {d0}-{d1}", (lambda d0, d1: lambda v: ven(v[0]) in REGIONAL and d0 <= v[1] <= d1)(d0, d1)))
    for lab, f in cuts:
        s = pooled([v for v in base if f(v)])
        tests.append(("pooled", f"pooled, {defn}, {lab}", s["p"], f"{s['mean']:+.2f} pp"))
FAKE = {"Osaka": "Aichi", "Aichi": "Fukuoka", "Fukuoka": "Osaka"}
from extra_home_common import pref
fh = lambda i, bid: FAKE.get(pref(i)) == ven(bid)
s = pooled([v for v in V if fh(v[2], v[0]) and not fh(v[3], v[0]) and not is_home(v[3], ven(v[0]), "pref")])
tests.append(("pooled", "pooled, fake mapping", s["p"], f"{s['mean']:+.2f} pp"))

print("== Extra 1: multiplicity of the reported comparisons ==")
for fam in (("primary",), ("primary", "sensitivity", "pooled")):
    T = [t for t in tests if t[0] in fam]; adj = holm([t[2] for t in T])
    name = "primary within-wrestler comparisons" if fam == ("primary",) else "selected family of 41 comparisons"
    print(f"\n-- family: {name}: {len(T)} tests; nominal p < 0.05: {sum(t[2] < 0.05 for t in T)}; Holm-adjusted < 0.05: {sum(a < 0.05 for a in adj)}")
    for t, a in sorted(zip(T, adj), key=lambda z: z[0][2]):
        print(f"   p {t[2]:.4f}  Holm {a:.4f}  {t[1]}  ({t[3]})")
print("\ncounts by kind:", {k: sum(t[0] == k for t in tests) for k in ("primary", "sensitivity", "pooled")})
print("not in the family: frozen-Elo, no-Elo win-count and absence comparisons (independent implementation); stake exclusion,")
print("Makushita, heterogeneity, unusual tournaments, calendar-balanced, carry-over and simulation results (extra_home_*)")
