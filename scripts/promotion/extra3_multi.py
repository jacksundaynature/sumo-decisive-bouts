"""Version 2: Holm adjustment over a selected, post hoc family of version-2 tests, with a test ledger.
Rule for the family: every test of a pre-defined contrast reported in §6.5, §9.2 and §10.2 of the paper whose p-value is a
valid marginal p-value (permutation with (b+1)/(B+1), exact enumeration, or the log-rank test), at the unit stated in the
ledger. Not in the family: the conditional shuffle benchmarks of extra3_mixed.py (reference distributions), regression
coefficients and their bootstrap intervals (including the age x period interaction; twice a bootstrap sign proportion is not a
calibrated p-value), sensitivity variants that re-test the same contrast with a different summary (age at the first boundary
record, the early-boundary Mann-Whitney test, the comparison of mean age by later promotion, which repeats the rank test of age
with later yokozuna), and all version-1 families.
Inputs: the 'PVAL' lines of extra3_groups.txt and extra3_age.txt (with the exact p-value replacing the simulated one for the
binary outcome 'later yokozuna'), and five p-values of the independent implementation (outputs/promotion_verify/out_ijk.txt):
the record-level permutation tests of age at the yokozuna boundary (all / early / late), the record-level exact rank-sum test at
the late boundary, the ozeki boundary record-level test, and the two wrestler-level exact rank-sum tests at the late boundary.
The previous version of this family (50 tests, with the approximate interaction value and the simulated p-value) is
reproduced at the end for comparison."""
import re, os
from extra2_common import holm, ROOT


def find_output(name):
    """outputs/promotion/ (extra3) or outputs/promotion_verify/out_ijk.txt in the repository layout; this folder otherwise."""
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.path.join(ROOT, "outputs", "promotion", name), os.path.join(here, name)]
    if name == "out_ijk.txt": cands = [os.path.join(ROOT, "outputs", "promotion_verify", "out_ijk.txt"), os.path.join(here, "out_ijk.txt"), os.path.join(here, "out_ijk_public.txt")]
    for p in cands:
        if os.path.exists(p): return p
    raise SystemExit(name + " not found")


rows, excluded, exact = [], [], {}
for f, part in (("extra3_groups.txt", "B"), ("extra3_age.txt", "C")):
    for line in open(find_output(f)):
        t = line.rstrip("\n").split("\t")
        if t[0] == "PVAL": rows.append(dict(part=part, name=t[1], p=float(t[2]), res=t[3], stat=t[4], unit=t[5], sample=t[6], src=f))
        elif t[0] == "PVALX": excluded.append(dict(name=t[1], p=float(t[2]), why="sensitivity summary of a contrast already in the family"))
        elif t[0] == "PVALEXACT": exact[t[1]] = (float(t[2]), t[3])
o = open(find_output("out_ijk.txt")).read()
for lab, pat, stat, unit, sample in (
        ("age at yokozuna boundary, records, all", r"  all   n=47 .*?perm p=([0-9.]+)", "absolute difference in mean age, two-sided", "record", "47 records"),
        ("age at yokozuna boundary, records, early", r"  early n=20 .*?perm p=([0-9.]+)", "absolute difference in mean age, two-sided", "record", "20 records"),
        ("age at yokozuna boundary, records, late", r"  late  n=27 .*?perm p=([0-9.]+)", "absolute difference in mean age, two-sided", "record", "27 records"),
        ("age at yokozuna late boundary, exact rank-sum", r"exact rank-sum \(full enumeration.*?two-sided P\(\|\.-mu\|>=\)=([0-9.]+)", "rank sum, two-sided", "record", "27 records (17,550 subsets)"),
        ("age at yokozuna late boundary, exact rank-sum, wrestler mean age", r"rikishi-level \(mean age.*?two-sided=([0-9.]+)", "rank sum, two-sided", "wrestler", "15 wrestlers (1,365 subsets)"),
        ("age at yokozuna late boundary, exact rank-sum, wrestler first boundary age", r"rikishi-level \(age at first.*?two-sided=([0-9.]+)", "rank sum, two-sided", "wrestler", "15 wrestlers (1,365 subsets)"),
        ("age at ozeki boundary (30-33, san'yaku), records", r"ozeki boundary \(tot30-33, ap_san\).*?perm p=([0-9.]+)", "absolute difference in mean age, two-sided", "record", "86 records")):
    res = "exact" if "exact" in lab else "B=10,000, (b+1)/(B+1)"
    rows.append(dict(part="C", name=lab + " [independent implementation]", p=float(re.search(pat, o).group(1)), res=res, stat=stat, unit=unit, sample=sample, src="out_ijk.txt"))
m = re.search(r"\+ interaction\n   \[Firth\].*?age27\*late +\S+ +95%\[\S+\]  P\(>0\)=([0-9.]+)", o, re.S)
q = float(m.group(1)); approx = 2 * min(q, 1 - q)
excluded.append(dict(name="age x late interaction, Firth, 2 min(P(>0), P(<0)) over 1,000 bootstrap fits", p=approx, why="bootstrap sign proportion, not a calibrated p-value; Monte Carlo SE about 0.01"))

# family of version 2 (revised): simulated p of 'later yokozuna' replaced by the exact value
fam = []
for r in rows:
    r = dict(r)
    if r["name"] in exact: r["p_sim"] = r["p"]; r["p"], r["res"] = exact[r["name"]][0], exact[r["name"]][1]
    fam.append(r)
adj = holm([r["p"] for r in fam])
print(f"selected family: {len(fam)} tests (part B {sum(r['part'] == 'B' for r in fam)}, part C {sum(r['part'] == 'C' for r in fam)})")
print(f"nominal p < 0.05: {sum(r['p'] < 0.05 for r in fam)}; Holm-adjusted < 0.05: {sum(a < 0.05 for a in adj)}")
for part in ("B", "C"):
    sub = [r for r in fam if r["part"] == part]; a2 = holm([r["p"] for r in sub])
    print(f"   within part {part} ({len(sub)}): nominal < 0.05 {sum(r['p'] < 0.05 for r in sub)}, Holm < 0.05 {sum(a < 0.05 for a in a2)}")
print("\nTEST LEDGER (sorted by p)\npart\tp\tHolm\tresolution / exceedances\tstatistic\tunit\tsample\tsource\tquantity")
for r, a in sorted(zip(fam, adj), key=lambda x: x[0]["p"]):
    print(f"{r['part']}\t{r['p']:.6g}\t{a:.4g}\t{r['res']}\t{r['stat']}\t{r['unit']}\t{r['sample']}\t{r['src']}\t{r['name']}")
print("\nNOT IN THE FAMILY (reported in the paper or the outputs)")
for e in excluded: print(f"   p {e['p']:.4f}\t{e['why']}\t{e['name']}")
print("   also not in the family: the early-boundary Mann-Whitney test and the mean age by later promotion (out_ijk.txt K), "
      "the shuffle benchmarks (extra3_mixed.txt), all regression coefficients and intervals, and the version-1 families")

# comparison: the version-2 draft family (50 tests)
old = [r for r in rows if "wrestler mean age" not in r["name"] and "wrestler first boundary age" not in r["name"]]
old_p = [r["p"] for r in old] + [approx]
a3 = holm(old_p)
print(f"\nversion-2 draft family for comparison: {len(old_p)} tests (simulated p for later yokozuna, approximate interaction value); "
      f"nominal < 0.05 {sum(p < 0.05 for p in old_p)}, Holm < 0.05 {sum(a < 0.05 for a in a3)}")
