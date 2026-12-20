"""Re-tabulation, in our data and under our definitions, of counts published by earlier (mostly non-academic) analyses.
(a) tachiai.org "A Brief History of Yokozuna Runs" (2020-11-28)
(b) Ozeki Analytics "NOkozuna" (2024-02-14): promotion rates for yusho/runner-up combinations
(c) Sumomasen "A Brief(ish) History of Yokozuna" (2025-06-12): wins before and after promotion
(d) Brunello & Yamamura (2023, IZA DP 16536): simple promotion rates by the 33-win (sekiwake) and 36-win (ozeki) thresholds
No wrestler names are read or printed. Deterministic (no random numbers)."""
import collections
from extra2_common import load, make_cat, yokozuna_candidates

M, bs, Y = load(); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}
C = yokozuna_candidates(M, bs, Y, cat)
P = [c for c in C if c["prom"]]
pat = lambda c: c["c1"] + c["c2"]
print(f"candidates {len(C)}, promoted {len(P)}")

# ---------------------------------------------------------------- (a)
print("\n== (a) runs that begin with a yusho won as ozeki")
print("definition: start = tournament q >= 1960/01 in which an ozeki won the yusho and was still ozeki (not yokozuna) in the next tournament q+1;")
print("            success = yokozuna in tournament q+2 (i.e. promoted after q+1). 'second yusho' = also won the yusho in q+1.")
runs = []
for k in range(len(bs) - 2):
    q, n1, n2 = bs[k], bs[k + 1], bs[k + 2]
    if q < 196001 or q not in Y: continue
    i = Y[q]
    if i not in M[q] or M[q][i]["rank"] != "Ozeki": continue
    if i not in M[n1] or M[n1][i]["rank"] != "Ozeki": continue
    succ = int(i in M[n2] and M[n2][i]["rank"] == "Yokozuna")
    runs.append(dict(q=q, i=i, succ=succ, y2=int(Y.get(n1) == i), c2=cat(n1, i) if n1 in Y else "?"))
def rsum(R, lab):
    s = [r for r in R if r["succ"]]
    print(f"   {lab:44s} runs {len(R):3d}, promoted {len(s):2d}, of which with a yusho in q+1 {sum(r['y2'] for r in s):2d}; "
          f"q+1 category among the promoted {dict(collections.Counter(r['c2'] for r in s))}")
rsum([r for r in runs if r["q"] <= 202009], "starts 1960/01-2020/09")
rsum([r for r in runs if r["q"] <= 198811], "starts 1960/01-1988/11")
rsum([r for r in runs if 198901 <= r["q"] <= 202009], "starts 1989/01-2020/09")
rsum(runs, "starts 1960/01-2026/09 (all)")
rsum([r for r in runs if r["q"] >= 198901], "starts 1989/01-2026/09")
print("   promotions (1960 on) whose previous-but-one tournament p was a yusho as ozeki (c1 = Y):",
      sum(c["c1"] == "Y" for c in P), "of", len(P), "; with first yokozuna tournament n <= 2020/11:",
      sum(c["c1"] == "Y" for c in P if c["n"] <= 202011), "of", sum(c["n"] <= 202011 for c in P))
E = [c for c in P if c["n"] <= 198811]; L = [c for c in P if 198901 <= c["n"] <= 202011]; L2 = [c for c in P if c["n"] >= 198901]
print(f"   promotions with n <= 1988/11: {len(E)}; YY {sum(pat(c) == 'YY' for c in E)}; no yusho in q (c2 != Y) {sum(c['c2'] != 'Y' for c in E)} "
      f"(c2 = D {sum(c['c2'] == 'D' for c in E)}, J {sum(c['c2'] == 'J' for c in E)}, X {sum(c['c2'] == 'X' for c in E)})")
for lab, R in (("1989/01-2020/11", L), ("1989/01-2026/11", L2)):
    print(f"   promotions with n in {lab}: {len(R)}; types {dict(collections.Counter(pat(c) for c in R))}; "
          f"yusho in q {sum(c['c2'] == 'Y' for c in R)}; yusho in both p and q {sum(pat(c) == 'YY' for c in R)}; "
          f"at least one yusho in p or q {sum('Y' in pat(c) for c in R)}")
raw_all = sum(1 for a, b in zip(bs, bs[1:]) for i, v in M[b].items() if v["rank"] == "Yokozuna" and i in M[a] and M[a][i]["rank"] == "Ozeki")
print(f"   ozeki->yokozuna transitions in the whole data (from 1958/03): {raw_all}; of which with n < 1960/01: "
      f"{sum(1 for a, b in zip(bs, bs[1:]) if b < 196001 for i, v in M[b].items() if v['rank'] == 'Yokozuna' and i in M[a] and M[a][i]['rank'] == 'Ozeki')}")

# ---------------------------------------------------------------- (b)
print("\n== (b) yusho / runner-up combinations over the two tournaments (candidates of §2, two-tournament total >= 23)")
print("definition: R = runner-up = our D (tied, lost the yusho) or J; order = (p, q) = (earlier, later).")
def g(c): return "Y" if c["c1"] == "Y" else "R" if c["c1"] in "DJ" else "X"
def h(c): return "Y" if c["c2"] == "Y" else "R" if c["c2"] in "DJ" else "X"
for lab, R in (("q <= 2024/01", [c for c in C if c["q"] <= 202401]), ("all (q <= 2026/09)", C)):
    R = [c for c in R if c["w1"] + c["w2"] >= 23]
    print(f"   {lab}: {len(R)} candidates with total >= 23")
    for k in ("YY", "YR", "RY", "RR", "YX", "XY"):
        S = [c for c in R if g(c) + h(c) == k]
        if S: print(f"      {k}: {sum(c['prom'] for c in S)}/{len(S)} = {100*sum(c['prom'] for c in S)/len(S):.0f}%")

# ---------------------------------------------------------------- (c)
print("\n== (c) wins before and after promotion (yokozuna); tournaments missing from the Makuuchi roster count 0 wins")
def wins(i, b): return M[b][i]["w"] if i in M[b] else 0
for lab, R in (("all 29 promotions (n 1961/11-2025/07)", P), ("25 promotions with n 1965/03-2025/03", [c for c in P if 196503 <= c["n"] <= 202503]),
               ("24 promotions with n 1970/03-2025/03", [c for c in P if 197003 <= c["n"] <= 202503])):
    pre3 = []; pre2 = []; pre1 = []; post3 = []; post2 = []; post1 = []
    for c in R:
        k = pos[c["q"]]; i = c["i"]; kn = pos[c["n"]]
        pre1.append(wins(i, bs[k])); pre2.append(wins(i, bs[k]) + wins(i, bs[k - 1])); pre3.append(pre2[-1] + wins(i, bs[k - 2]))
        a = [wins(i, b) for b in bs[kn:kn + 3]]
        post1.append(a[0]); post2.append(sum(a[:2])); post3.append(sum(a))
    m = lambda v: sum(v) / len(v)
    print(f"   {lab}: n={len(R)}; before: last 3 {m(pre3):.1f}, last 2 {m(pre2):.1f}, last 1 {m(pre1):.2f}; "
          f"after: first 3 {m(post3):.1f}, first 2 {m(post2):.1f}, first 1 {m(post1):.2f}; difference 3 vs 3 {m(post3) - m(pre3):+.1f}")

# ---------------------------------------------------------------- (d)
print("\n== (d) simple threshold comparisons in the samples of Brunello & Yamamura (2023), our definitions")
def tot3(i, k): return sum(wins(i, bs[j]) for j in (k - 2, k - 1, k))
def nyu3(i, k): return sum(Y.get(bs[j]) == i for j in (k - 2, k - 1, k))
def rates(R, thr, lab):
    hi = [r for r in R if r["t"] >= thr]; lo = [r for r in R if r["t"] < thr]
    ph = sum(r["prom"] for r in hi) / len(hi) if hi else float("nan"); pl = sum(r["prom"] for r in lo) / len(lo) if lo else float("nan")
    print(f"   {lab}: records {len(R)}, wrestlers {len(set(r['i'] for r in R))}, promoted {sum(r['prom'] for r in R)} ({sum(r['prom'] for r in R)/len(R):.3f}); "
          f">= {thr}: {len(hi)} ({len(hi)/len(R):.3f}), promoted {sum(r['prom'] for r in hi)}/{len(hi)} = {ph:.3f}; "
          f"< {thr}: promoted {sum(r['prom'] for r in lo)}/{len(lo)} = {pl:.3f}; difference {ph - pl:+.3f}; mean yusho in 3 {sum(r['ny'] for r in R)/len(R):.3f}")
# sekiwake, 1972/01-2023/05, records after the first promotion to ozeki excluded
SK = []
for k in range(2, len(bs) - 1):
    q, n = bs[k], bs[k + 1]
    if not (197201 <= q <= 202305): continue
    for i, v in M[q].items():
        if v["rank"] != "Sekiwake": continue
        if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
        SK.append(dict(q=q, i=i, t=tot3(i, k), ny=nyu3(i, k), prom=int(i in M[n] and M[n][i]["rank"] == "Ozeki"),
                       miss=sum(i not in M[bs[j]] for j in (k - 2, k - 1))))
print(f"   sekiwake records with a previous tournament outside the Makuuchi roster (counted as 0 wins): {sum(r['miss'] > 0 for r in SK)}")
rates(SK, 33, "sekiwake 1972/01-2023/05")
rates([r for r in SK if r["q"] <= 200911], 33, "sekiwake 1972/01-2009/11")
rates([r for r in SK if r["q"] >= 201001], 33, "sekiwake 2010/01-2023/05")
OZ = []
for k in range(2, len(bs) - 1):
    q, n = bs[k], bs[k + 1]
    if not (199001 <= q <= 202305): continue
    for i, v in M[q].items():
        if v["rank"] != "Ozeki": continue
        OZ.append(dict(q=q, i=i, t=tot3(i, k), ny=nyu3(i, k), prom=int(i in M[n] and M[n][i]["rank"] == "Yokozuna")))
rates(OZ, 36, "ozeki 1990/01-2023/05")
rates([r for r in OZ if r["q"] <= 200911], 36, "ozeki 1990/01-2009/11")
rates([r for r in OZ if r["q"] >= 201001], 36, "ozeki 2010/01-2023/05")
hi = [r for r in OZ if r["t"] >= 36]
print("   ozeki 1990/01-2023/05 with >= 36: promoted / not, by yusho count in the 3 tournaments: " +
      ", ".join(f"{k} yusho {sum(r['prom'] for r in hi if r['ny'] == k)}/{sum(r['ny'] == k for r in hi)}" for k in (0, 1, 2, 3)))

# ---------------------------------------------------------------- (e)
print("\n== (e) ozeki: counts corresponding to tachiai.org (2019, 2020, 2022), Ozeki Analytics (2024-01-10) and nippon.com (2022)")
print("definition: candidates of ozeki.py (sekiwake/komusubi in q, Makuuchi in a, p, q and on the roster of n, never ozeki before); first-time promotions only")
SAN = ("Sekiwake", "Komusubi"); OC = []
for k in range(2, len(bs) - 1):
    a, p, q, n = bs[k - 2], bs[k - 1], bs[k], bs[k + 1]
    if q < 196001: continue
    for i, v in M[q].items():
        if v["rank"] not in SAN or i not in M[n] or i not in M[p] or i not in M[a]: continue
        if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
        OC.append(dict(q=q, n=n, i=i, tot=M[a][i]["w"] + M[p][i]["w"] + v["w"], prom=int(M[n][i]["rank"] == "Ozeki")))
OP = [c for c in OC if c["prom"]]
t = sorted(c["tot"] for c in OP)
print(f"   first-time promotions {len(OP)}: total < 33 {sum(x < 33 for x in t)}, = 33 {sum(x == 33 for x in t)}, > 33 {sum(x > 33 for x in t)}; mean {sum(t)/len(t):.2f}, median {t[len(t)//2]}")
for lab, R in (("n <= 1989/01", [c for c in OP if c["n"] <= 198901]), ("n >= 1989/03", [c for c in OP if c["n"] >= 198903])):
    print(f"   promotions with {lab}: {len(R)}; total <= 31: {sum(c['tot'] <= 31 for c in R)}; min total {min(c['tot'] for c in R)}")
lo = sorted(c["n"] for c in OP if c["tot"] <= 31); lo33 = sorted(c["n"] for c in OP if c["tot"] < 33)
print(f"   latest promotion with total <= 31: n in {lo[-1] // 100} (year only); promotions with total < 33 after n=1985/11: {sum(x > 198511 for x in lo33)} of {len(lo33)}")
R = [c for c in OC if 199001 <= c["n"] <= 202001 and c["tot"] >= 31]
for lab, f in (("31", lambda x: x == 31), ("32", lambda x: x == 32), ("33-34", lambda x: 33 <= x <= 34), (">=35", lambda x: x >= 35)):
    S = [c for c in R if f(c["tot"])]
    print(f"   candidates with n 1990/01-2020/01, total {lab}: promoted {sum(c['prom'] for c in S)}/{len(S)}")
