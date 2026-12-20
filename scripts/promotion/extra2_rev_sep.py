"""Review item 1: does the design of the all-candidate regression (paper §4.2) have a finite unpenalised maximum-likelihood
estimate? Design as in yokozuna.py: candidates with two-tournament total >= 22; columns intercept, total-26, number of
championships (0-2), championship in q, number of D/J results (0-2), late period (n > 1988/01).
(1) Unpenalised Newton-Raphson: coefficients, maximum absolute score, condition of the information matrix.
(2) Linear-programming check for a separating direction: maximise sum of slacks subject to s_i * x_i'beta >= 0
    (s_i = +1 promoted, -1 not), |beta_j| <= 1. A finite MLE exists iff the optimum is 0 (no direction with any slack).
(3) The same with a separate YY indicator added (expected: quasi-complete separation). Deterministic."""
import numpy as np
from scipy.optimize import linprog
from extra2_common import load, make_cat, yokozuna_candidates

M, bs, Y = load(); cat = make_cat(M, Y)
C = yokozuna_candidates(M, bs, Y, cat)
R = [c for c in C if c["w1"] + c["w2"] >= 22]
pat = lambda c: c["c1"] + c["c2"]
base = lambda c: [1.0, c["w1"] + c["w2"] - 26, (c["c1"] == "Y") + (c["c2"] == "Y"), float(c["c2"] == "Y"),
                  (c["c1"] in "DJ") + (c["c2"] in "DJ"), float(c["n"] > 198801)]
names = ["intercept", "total-26", "championships", "championship in q", "D/J count", "late"]
y = np.array([c["prom"] for c in R], float)


def newton(X, y, it=200):
    b = np.zeros(X.shape[1]); conv = False
    for k in range(it):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -35, 35)))
        I = X.T @ (X * (p * (1 - p))[:, None]); g = X.T @ (y - p)
        step = np.linalg.solve(I, g); b = b + step
        if np.max(np.abs(step)) < 1e-12: conv = True; break
    p = 1 / (1 + np.exp(-np.clip(X @ b, -35, 35)))
    return b, conv, k + 1, np.max(np.abs(X.T @ (y - p))), np.linalg.cond(X.T @ (X * (p * (1 - p))[:, None]))


def lp_separation(X, y):
    s = np.where(y == 1, 1.0, -1.0); n, k = X.shape
    # variables: beta (k), slack t (n) ; maximise sum t  <=>  minimise -sum t
    # constraints: t_i - s_i x_i'beta <= 0 ; 0 <= t_i <= 1 ; -1 <= beta_j <= 1
    A = np.c_[-(s[:, None] * X), np.eye(n)]
    res = linprog(np.r_[np.zeros(k), -np.ones(n)], A_ub=A, b_ub=np.zeros(n),
                  bounds=[(-1, 1)] * k + [(0, 1)] * n, method="highs")
    return -res.fun, res.x[:k]


X = np.array([base(c) for c in R])
print(f"== design of §4.2: n={len(R)}, promotions={int(y.sum())}, columns={X.shape[1]}")
b, conv, it, sc, cond = newton(X, y)
print(f"   unpenalised MLE converged={conv} in {it} iterations; max |score| = {sc:.2e}; condition number of information = {cond:.1f}")
for nm, v in zip(names, b): print(f"   {nm:20s} {v:+.6f}")
opt, d = lp_separation(X, y)
print(f"   LP separation check: maximal total slack = {opt:.3e} (0 means no separating direction, so the MLE is finite)")

X2 = np.c_[X, [float(pat(c) == "YY") for c in R]]
print(f"\n== the same design with a separate YY indicator (YY: {int(X2[:, -1].sum())} candidates, all promoted)")
opt2, d2 = lp_separation(X2, y)
print(f"   LP separation check: maximal total slack = {opt2:.3e}; direction (rounded): " + " ".join(f"{v:+.2f}" for v in d2))
n_strict = int(np.sum(np.abs(X2 @ d2) > 1e-9))
print(f"   observations strictly separated by that direction: {n_strict} of {len(R)} (quasi-complete separation if 0 < count < n)")
try:
    b2, conv2, it2, sc2, cond2 = newton(X2, y, it=60)
    print(f"   Newton without penalty after {it2} iterations: YY coefficient {b2[-1]:+.2f}, converged={conv2} (diverges if separation)")
except np.linalg.LinAlgError:
    print("   Newton without penalty: information matrix singular (divergence)")
