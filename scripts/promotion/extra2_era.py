"""Sensitivity of the yokozuna era comparison to the era boundary.
Main analysis: early = first tournament after the decision (n) <= 1988/01, late = n > 1988/01.
Here the boundary B is also set to 1986/01 and 1990/01 (early = n <= B). Bands as in yokozuna.py:
 band 1 = yusho in q, not YY, two-tournament total >= 25; band 2 = q tied (D) or runner-up (J), total >= 25; band 1+2 = boundary set.
Tests: Fisher exact two-sided; ridge logistic regression of yokozuna.py (penalty 0.5, 264 candidates with total >= 22) for the
sign of the late coefficient. Deterministic."""
import numpy as np
from scipy import stats
from extra2_common import load, make_cat, yokozuna_candidates

M, bs, Y = load(); cat = make_cat(M, Y)
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]; tot = lambda c: c["w1"] + c["w2"]
bands = {"band 1 (yusho in q, not YY, total >= 25)": lambda c: c["c2"] == "Y" and pat(c) != "YY" and tot(c) >= 25,
         "band 2 (q tied or runner-up, total >= 25)": lambda c: c["c2"] in "DJ" and tot(c) >= 25,
         "bands 1+2 (boundary set)": lambda c: c["c2"] in "YDJ" and pat(c) != "YY" and tot(c) >= 25,
         "YY": lambda c: pat(c) == "YY"}

def fit(X, y, lam=0.5):
    X = np.c_[np.ones(len(y)), X]; b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * lam; P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b)); b = b + np.linalg.solve((X.T * (p * (1 - p))) @ X + P, X.T @ (y - p) - P @ b)
    return b

for B in (198601, 198801, 199001):
    early = lambda c: c["n"] <= B
    print(f"\n== boundary: early = n <= {B // 100}/{B % 100:02d}")
    print(f"   candidates early {sum(early(c) for c in C)}, late {sum(not early(c) for c in C)}; promotions early {sum(c['prom'] for c in C if early(c))}, late {sum(c['prom'] for c in C if not early(c))}; "
          f"non-YY promotions early {sum(c['prom'] and pat(c) != 'YY' for c in C if early(c))}, late {sum(c['prom'] and pat(c) != 'YY' for c in C if not early(c))}")
    for lab, f in bands.items():
        E = [c for c in C if f(c) and early(c)]; L = [c for c in C if f(c) and not early(c)]
        a1, a2 = sum(c["prom"] for c in E), sum(c["prom"] for c in L)
        pv = stats.fisher_exact([[a1, len(E) - a1], [a2, len(L) - a2]])[1] if E and L else float("nan")
        print(f"   {lab:44s} early {a1}/{len(E)}  late {a2}/{len(L)}  Fisher two-sided p={pv:.4f}")
    R = [c for c in C if tot(c) >= 22]
    X = np.array([[tot(c) - 26, (c["c1"] == "Y") + (c["c2"] == "Y"), int(c["c2"] == "Y"), (c["c1"] in "DJ") + (c["c2"] in "DJ"), int(not early(c))] for c in R], float)
    y = np.array([c["prom"] for c in R], float); b = fit(X, y)
    print(f"   ridge logistic (penalty 0.5, n={len(R)}, events={int(y.sum())}): late coefficient {b[-1]:+.2f}; total {b[1]:+.2f}, yusho count {b[2]:+.2f}, yusho in q {b[3]:+.2f}, D/J count {b[4]:+.2f}")
# candidates between the alternative boundaries, counts only (no individual dates are printed)
print("\n== boundary-set candidates with n in 1986/03-1990/01 (affected by moving the boundary)")
S = [c for c in C if bands["bands 1+2 (boundary set)"](c) and 198603 <= c["n"] <= 199001]
print(f"   {len(S)} candidates: promoted {sum(c['prom'] for c in S)}, not promoted {sum(1 - c['prom'] for c in S)}; "
      f"with n <= 1988/01: {sum(c['n'] <= 198801 for c in S)} (promoted {sum(c['prom'] for c in S if c['n'] <= 198801)}), "
      f"with n > 1988/01: {sum(c['n'] > 198801 for c in S)} (promoted {sum(c['prom'] for c in S if c['n'] > 198801)})")
print("   YY candidates with n in 1986/03-1990/01:", sum(pat(c) == "YY" and 198603 <= c["n"] <= 199001 for c in C))
