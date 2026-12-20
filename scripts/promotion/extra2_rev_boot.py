"""Review item 6: accounting of the wrestler-bootstrap replicates of the yokozuna regressions (paper §4.2 and §4.3).
The fitting routines of the first implementation (ridge 0.5, raw scale) and of the independent implementation (ridge on the
raw scale, ridge on standardised covariates, Firth) are re-implemented with the same settings, but every replicate is
classified as
  one-class   : the resample contains only promoted or only non-promoted candidates (not fitted);
  singular    : the linear system is singular;
  nonfinite   : a coefficient is not finite;
  nonconverged: the iteration limit was reached with a last step larger than 1e-8;
  large       : converged and finite, but some coefficient has |value| >= 50 (the exclusion rule of the independent code);
  retained    : everything else.
Intervals: 95% percentile of the late coefficient (a) among 'retained' (the original rule), and (b) among converged finite fits
without the magnitude rule. 1,000 replicates per fit (seed 20261223). The replicate draws differ from those of the original
runs, so the intervals agree with the paper's only up to Monte Carlo variation."""
import collections
import numpy as np
from extra2_common import load, make_cat, yokozuna_candidates

rng = np.random.default_rng(20261223); NB = 1000
M, bs, Y = load(keep_rec=True); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]; tot = lambda c: c["w1"] + c["w2"]


class Singular(Exception): pass


def newton(X, y, step_fn, iters, cap, tol):
    b = np.zeros(X.shape[1]); last = np.inf
    for _ in range(iters):
        try: s = step_fn(X, y, b)
        except np.linalg.LinAlgError: raise Singular
        if not np.all(np.isfinite(s)): return b + s, "nonfinite"
        mx = np.max(np.abs(s))
        if cap and mx > cap: s = s * cap / mx
        b = b + s; last = np.max(np.abs(s))
        if last < tol: return b, "ok"
    return b, ("ok" if last < 1e-8 else "nonconverged")


def ridge_step(lam, std=False):
    def f(X, y, b):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); P = lam * np.eye(X.shape[1]); P[0, 0] = 0
        return np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + P, X.T @ (y - p) - P @ b)
    return f


def firth_step(X, y, b):
    p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); Wd = p * (1 - p)
    Ii = np.linalg.inv(X.T @ (X * Wd[:, None])); Xs = X * np.sqrt(Wd)[:, None]
    h = np.einsum("ij,jk,ik->i", Xs, Ii, Xs)
    return Ii @ (X.T @ (y - p + h * (0.5 - p)))


def fitter(kind):
    """Returns f(X, y) -> (coefficients on the scale of X, status). X includes the intercept column."""
    if kind == "F ridge 0.5": return lambda X, y: newton(X, y, ridge_step(0.5), 200, None, 0)
    if kind.startswith("I ridge raw"):
        lam = float(kind.split()[-1]); return lambda X, y: newton(X, y, ridge_step(lam), 200, 5, 1e-10)
    if kind == "I Firth (indep.py)": return lambda X, y: newton(X, y, firth_step, 500, 5, 1e-10)
    if kind == "I Firth (indep_fgh.py)": return lambda X, y: newton(X, y, firth_step, 300, 2, 1e-9)
    if kind == "I ridge std 1":
        def f(X, y):
            mu = X[:, 1:].mean(0); sd = X[:, 1:].std(0); sd[sd == 0] = 1
            Z = np.c_[np.ones(len(X)), (X[:, 1:] - mu) / sd]
            b, st = newton(Z, y, ridge_step(1.0), 200, 3, 1e-10); beta = b[1:] / sd
            return np.r_[b[0] - np.sum(beta * mu), beta], st
        return f


def run(label, X, y, groups, kind, col, B=NB):
    f = fitter(kind); b0, st0 = f(X, y)
    ug = np.unique(groups); gi = {g: np.where(groups == g)[0] for g in ug}
    cnt = collections.Counter(); keep_a = []; keep_b = []
    for _ in range(B):
        ii = np.concatenate([gi[g] for g in rng.choice(ug, len(ug), replace=True)])
        if y[ii].min() == y[ii].max(): cnt["one-class"] += 1; continue
        try: b, st = f(X[ii], y[ii])
        except Singular: cnt["singular"] += 1; continue
        if st == "nonfinite" or not np.all(np.isfinite(b)): cnt["nonfinite"] += 1; continue
        if st == "nonconverged": cnt["nonconverged"] += 1; continue
        keep_b.append(b[col])
        if np.max(np.abs(b)) >= 50:
            cnt["large"] += 1; big = np.argmax(np.abs(b)); cnt[f"large: column {big}"] += 1; continue
        cnt["retained"] += 1; keep_a.append(b[col])
    ia = np.percentile(keep_a, [2.5, 97.5]); ib = np.percentile(keep_b, [2.5, 97.5])
    print(f"   {label:40s} {kind:24s} full-sample late {b0[col]:+.3f} ({st0}) | " +
          ", ".join(f"{k} {cnt[k]}" for k in ("retained", "one-class", "singular", "nonfinite", "nonconverged", "large")) +
          (" [" + ", ".join(f"{k} {v}" for k, v in cnt.items() if k.startswith("large:")) + "]" if cnt["large"] else ""))
    print(f"   {'':40s} {'':24s} interval (a) retained: [{ia[0]:+.3f}, {ia[1]:+.3f}]  (b) converged finite, no magnitude rule ({len(keep_b)}): [{ib[0]:+.3f}, {ib[1]:+.3f}]")


print("== §4.2: all candidates with total >= 22 (columns: intercept, total-26, championships, championship in q, D/J count, late)")
R = [c for c in C if tot(c) >= 22]
X = np.array([[1.0, tot(c) - 26, (c["c1"] == "Y") + (c["c2"] == "Y"), float(c["c2"] == "Y"), (c["c1"] in "DJ") + (c["c2"] in "DJ"), float(c["n"] > 198801)] for c in R])
y = np.array([c["prom"] for c in R], float); g = np.array([c["i"] for c in R])
for kind in ("F ridge 0.5", "I ridge raw 0.1", "I ridge raw 1", "I ridge raw 10", "I Firth (indep.py)"):
    run("all candidates, n=264", X, y, g, kind, 5)

print("\n== §4.3: boundary set, 47 candidates (late first, then covariates added)")
Gs = [c for c in C if tot(c) >= 25 and c["c2"] in "YDJ" and pat(c) != "YY"]
def vs_top(b, i):
    w = n = 0
    for res, o in M[b][i]["rec"]:
        if res in ("win", "loss") and o in M[b] and M[b][o]["rank"] in ("Yokozuna", "Ozeki"): n += 1; w += res == "win"
    return w, n
rows = []
for c in Gs:
    tw, tn = vs_top(c["q"], c["i"]); tw1, tn1 = vs_top(c["p"], c["i"])
    rows.append(dict(late=float(c["n"] > 198801), tot=tot(c), qY=float(c["c2"] == "Y"), gap=max(x["w"] for x in M[c["q"]].values()) - c["w2"],
                     yo=(tw + tw1) / (tn + tn1), nyoko=sum(x["rank"] == "Yokozuna" for x in M[c["q"]].values())))
y = np.array([c["prom"] for c in Gs], float); g = np.array([c["i"] for c in Gs])
steps = [("M1 late", ["late"]), ("M2 + total, championship in q", ["late", "tot", "qY"]),
         ("M3 + gap, rate vs yokozuna/ozeki", ["late", "tot", "qY", "gap", "yo"]), ("M4 + number of yokozuna", ["late", "tot", "qY", "gap", "yo", "nyoko"])]
centre = dict(late=0, tot=26, qY=0, gap=0, yo=.5, nyoko=2)
for lab, vs in steps:
    # first implementation: centred covariates, late last
    order = [v for v in vs if v != "late"] + ["late"]
    XF = np.array([[1.0] + [r[v] - centre[v] for v in order] for r in rows])
    run(lab, XF, y, g, "F ridge 0.5", len(order))
    XI = np.array([[1.0] + [r[v] for v in vs] for r in rows])     # independent implementation: raw values, late first
    run(lab, XI, y, g, "I Firth (indep_fgh.py)", 1)
    run(lab, XI, y, g, "I ridge std 1", 1)
