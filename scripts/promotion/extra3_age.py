"""Version 2, part C: age. (1) Checks of the birth dates (missing values, implausible ages); (2) sensitivity of the age bands to
the age formula (first implementation: month approximation; independent implementation: elapsed fraction between birthdays,
both at day 15 of the tournament month); (3) wrestler-level permutation tests of age at the boundary records (unit = wrestler;
label = promoted at some boundary record; value = mean age over the wrestler's boundary records, and age at the first one);
(4) rank correlations of age at promotion and of the promotion total with later outcomes (each promoted wrestler once).
Permutation tests: 20,000 permutations, seed 20261227, p = (b+1)/(B+1) with b printed; group tests use the between-group sum
of squares (right tail), correlations the absolute rank correlation. For the binary outcome "later yokozuna" the exact two-sided
rank test is also given. (5) the accounting identity between age at promotion, age at the end of tenure and elapsed duration.
Disclosure rule: no individual age, tenure or rank; ages only as means of groups of at least 5 (means are not shown for a
comparison in which a group has fewer than 5 units); no age medians or extremes; no age-band breakdown of retired-only careers."""
import collections, hashlib
import numpy as np
from extra3_common import setup, INFO, INFO_PATH, age_month, age_exact, perm_groups, perm_spear, detectable, LAST, exact_ranksum_two_sided

rng = np.random.default_rng(20261227); NP = 20000
M, bs, Y, pos, C, OC = setup()

print("== 1. Birth dates")
ids = {i for b in bs for i in M[b]}
have = [i for i in ids if (INFO.get(i) or {}).get("birthDate")]
print(f"   wrestlers on a Makuuchi roster 1958/03-2026/11: {len(ids)}; with a birth date: {len(have)}; missing: {len(ids) - len(have)}")
yrs = [int(INFO[i]["birthDate"][:4]) for i in have]
print(f"   birth years outside 1900-2010: {sum(y < 1900 or y > 2010 for y in yrs)}")
A = [age_month(i, b) for b in bs for i in M[b] if age_month(i, b) is not None]
print(f"   Makuuchi entries with an age: {len(A)}; ages below 17: {sum(a < 17 for a in A)}; above 42: {sum(a > 42 for a in A)}")
cand = [c for c in C + OC]
t15 = {i for i in ids if (INFO.get(i) or {}).get("birthDate", "")[10:] == "T15:00:00Z"}
print(f"   candidate records whose birth-date time stamp could shift the date by one day: {sum(c['i'] in t15 for c in C + OC)}")
print(f"   candidates without an age: yokozuna {sum(c['age'] is None for c in C)}, ozeki {sum(c['age'] is None for c in OC)}")
print(f"   input rikishi_info.json: {len(INFO)} entries; SHA-256 {hashlib.sha256(open(INFO_PATH, 'rb').read()).hexdigest()}")

print("\n== 2. Age formula: month approximation (F) against elapsed fraction (I)")
d = np.array([c["age"] - c["agex"] for c in cand])
print(f"   candidates {len(cand)}: largest absolute difference {np.max(np.abs(d)):.3f} years; mean difference {d.mean():+.4f}")
def band(a, cuts): return sum(a >= x for x in cuts)
for lab, R, cuts in (("yokozuna promoted, bands <25 / 25-27 / 28+", [c for c in C if c["prom"]], (25, 28)),
                     ("yokozuna boundary set, bands <25 / 25-27 / 28-29 / 30+", [c for c in C if c["tot"] >= 25 and c["c2"] in "YDJ" and c["typ"] != "YY"], (25, 28, 30)),
                     ("ozeki promoted, bands <23 / 23-24 / 25-26 / 27+", [c for c in OC if c["prom"]], (23, 25, 27)),
                     ("ozeki boundary (30-33, san'yaku), bands <23 / 23-24 / 25-26 / 27-28 / 29+", [c for c in OC if 30 <= c["tot"] <= 33 and c["san3"]], (23, 25, 27, 29))):
    ch = sum(band(c["age"], cuts) != band(c["agex"], cuts) for c in R)
    tabF = collections.Counter((band(c["age"], cuts), c["prom"]) for c in R); tabI = collections.Counter((band(c["agex"], cuts), c["prom"]) for c in R)
    print(f"   {lab}: records {len(R)}; records whose band differs {ch}; promoted/records by band F: " +
          " ".join(f"{tabF[(k, 1)]}/{tabF[(k, 0)] + tabF[(k, 1)]}" for k in range(len(cuts) + 1)) + "; I: " +
          " ".join(f"{tabI[(k, 1)]}/{tabI[(k, 0)] + tabI[(k, 1)]}" for k in range(len(cuts) + 1)))

print("\n== 3. Age at the boundary records, wrestler-level permutation")
GB = [c for c in C if c["tot"] >= 25 and c["c2"] in "YDJ" and c["typ"] != "YY"]
OB = [c for c in OC if 30 <= c["tot"] <= 33 and c["san3"]]
for lab, R in (("yokozuna boundary, all", GB), ("yokozuna boundary, early", [c for c in GB if not c["late"]]),
               ("yokozuna boundary, late", [c for c in GB if c["late"]]), ("ozeki boundary (30-33, san'yaku)", OB)):
    g = collections.defaultdict(list)
    for c in sorted(R, key=lambda c: c["q"]): g[c["i"]].append(c)
    lab_ = [int(any(c["prom"] for c in v)) for v in g.values()]
    mean_age = [np.mean([c["age"] for c in v]) for v in g.values()]; first_age = [v[0]["age"] for v in g.values()]
    p1 = perm_groups(mean_age, lab_, NP, rng); b1 = LAST["b"]; p2 = perm_groups(first_age, lab_, NP, rng); b2 = LAST["b"]
    a1 = np.array(mean_age); L = np.array(lab_)
    mm = (f"mean of wrestler mean ages {a1[L == 1].mean():.1f} (promoted) / {a1[L == 0].mean():.1f} (others)" if min(L.sum(), len(L) - L.sum()) >= 5
          else "means not shown (a group has fewer than 5 wrestlers)")
    print(f"   {lab}: records {len(R)}, wrestlers {len(g)} (promoted at a boundary record {sum(lab_)}); {mm}; permutation p {p1:.4f} (b={b1}, B={NP}); "
          f"with age at the first boundary record p {p2:.4f} (b={b2}); one-vs-rest normal benchmark (wrestler level) {detectable(a1[L == 1], a1[L == 0]):.2f} years")
    print(f"PVAL\tage at boundary, wrestler level (mean age): {lab}\t{p1:.6f}\tb={b1}/B={NP}\tbetween-group sum of squares (two-group: two-sided mean difference)\twrestler\t{len(g)} wrestlers")
    print(f"PVALX\tage at boundary, wrestler level (age at first boundary record): {lab}\t{p2:.6f}\tb={b2}/B={NP}\tbetween-group sum of squares\twrestler\t{len(g)} wrestlers")

print("\n== 4. Rank correlations with outcomes (promoted wrestlers; censored outcomes are counts so far)")
P = [c for c in C if c["prom"]]; Pr = [c for c in P if not c["act"]]; OP = [c for c in OC if c["prom"]]
rows = [("yokozuna, tenure, retired 27", Pr, lambda c: c["ten"]), ("yokozuna, championships as yokozuna, retired 27", Pr, lambda c: c["yu"]),
        ("yokozuna, tenure, all 29 (2 censored)", P, lambda c: c["ten"]), ("yokozuna, championships, all 29", P, lambda c: c["yu"]),
        ("ozeki, later yokozuna", OP, lambda c: c["yok"]), ("ozeki, mean wins as ozeki", OP, lambda c: c["mw"]),
        ("ozeki, demoted within n..n+11", OP, lambda c: c["dem12"]), ("ozeki, first tenure as ozeki", OP, lambda c: c["ten"])]
for lab, R, f in rows:
    ra, pa = perm_spear([c["age"] for c in R], [f(c) for c in R], NP, rng); ba = LAST["b"]
    rt, pt = perm_spear([c["tot"] for c in R], [f(c) for c in R], NP, rng); bt = LAST["b"]
    print(f"   {lab:48s} age: rho {ra:+.3f} (p {pa:.6f}, b={ba}, B={NP}) | promotion total: rho {rt:+.3f} (p {pt:.6f}, b={bt})")
    if lab == "ozeki, later yokozuna":
        pe, hit, tot = exact_ranksum_two_sided([c["age"] for c in R], [c["yok"] for c in R])
        print(f"      exact two-sided rank test (mid-ranks): p {pe:.9f} ({hit} of {tot} subsets)")
        print(f"PVALEXACT\trank correlation, age: {lab}\t{pe:.9f}\texact {hit}/{tot}\tabsolute rank correlation (rank-sum), two-sided\twrestler\t{len(R)} promoted")
    print(f"PVAL\trank correlation, age: {lab}\t{pa:.6f}\tb={ba}/B={NP}\tabsolute rank correlation, two-sided\twrestler\t{len(R)}")
    print(f"PVAL\trank correlation, total: {lab}\t{pt:.6f}\tb={bt}/B={NP}\tabsolute rank correlation, two-sided\twrestler\t{len(R)}")
print("\n== 5. Age at promotion (A), age in the last tournament as yokozuna (E) and elapsed duration L = E - A, retired yokozuna (27)")
Aa = np.array([c["age"] for c in Pr]); Ee = np.array([age_month(c["i"], c["yb"][-1]) for c in Pr]); Ll = Ee - Aa
sA, sE = Aa.std(ddof=1), Ee.std(ddof=1); cAL = np.cov(Aa, Ll)[0, 1]
print(f"   standard deviation of A {sA:.2f}, of E {sE:.2f} years; slope of E on A {np.cov(Aa, Ee)[0, 1] / Aa.var(ddof=1):.4f}; "
      f"slope of L on A {cAL / Aa.var(ddof=1):.4f}; Cov(A, L) {cAL:.3f} <= sA (sE - sA) = {sA * (sE - sA):.3f}")
