"""Extra 2: is the spread of the within-wrestler differences larger than chance alone would produce (heterogeneity)?
For each wrestler with at least 30 bout-sides on each side, d_i = mean residual at the home regional tournament minus mean
residual at the comparator, with sampling variance v_i = s_home^2/n_home + s_comp^2/n_comp (residual variances of that
wrestler). Statistics: Cochran's Q = sum (d_i - d_w)^2 / v_i with inverse-variance mean d_w, compared with chi-square
(k-1); I^2; the DerSimonian-Laird tau; the ratio of the observed variance of d_i to the mean v_i.
Two reference distributions:
 (a) permutation: within each wrestler, the home/comparator labels are shuffled among that wrestler's bout-sides
     (counts kept), 2,000 times. This breaks any time order within a career, so it is too optimistic if residuals drift
     over a career (an Elo lag), which also spreads d_i.
 (b) placebo: the same statistics for the difference between the two regional tournaments that are NOT the wrestler's
     home (in the fixed order Osaka, Nagoya, Fukuoka), which keeps the time structure and contains no direct home
     observations (it may contain carry-over of home results through the ratings, and its cohort differs).
v_i omits serial and home-comparison covariance; neither reference is an established randomisation distribution.
Only aggregate statistics are printed."""
import math
import numpy as np
from scipy.stats import chi2
from extra_home_common import bout_sides, within, home_venue, is_home, ven, REGIONAL
import collections

rng = np.random.default_rng(20261232)
B, V = bout_sides()
NPERM = 2000


def stats(pairs):
    d = np.array([100 * (h.mean() - c.mean()) for h, c in pairs])
    v = np.array([1e4 * (h.var(ddof=1) / len(h) + c.var(ddof=1) / len(c)) for h, c in pairs])
    w = 1 / v; dw = (w * d).sum() / w.sum(); Q = (w * (d - dw) ** 2).sum(); k = len(d)
    tau2 = max(0.0, (Q - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    return dict(k=k, Q=Q, p=chi2.sf(Q, k - 1), I2=max(0.0, (Q - (k - 1)) / Q), tau=math.sqrt(tau2), ratio=d.var(ddof=1) / v.mean(),
                sd=d.std(ddof=1), rmse=math.sqrt(v.mean()))


def perm_Q(pairs):
    obs = stats(pairs)["Q"]; b = 0
    for _ in range(NPERM):
        sh = []
        for h, c in pairs:
            a = rng.permutation(np.concatenate([h, c])); sh.append((a[:len(h)], a[len(h):]))
        b += stats(sh)["Q"] >= obs - 1e-12
    return b


def show(lab, pairs, perm=True):
    s = stats(pairs)
    line = (f"   {lab}: wrestlers {s['k']}; SD of d_i {s['sd']:.2f} pp vs root mean sampling variance {s['rmse']:.2f} pp; "
            f"variance ratio {s['ratio']:.2f}; Q {s['Q']:.1f} on {s['k']-1} df, chi-square p {s['p']:.3f}; I^2 {100*s['I2']:.0f}%; tau {s['tau']:.2f} pp")
    if perm:
        b = perm_Q(pairs); line += f"; permutation p {(b+1)/(NPERM+1):.3f} (b={b}, B={NPERM})"
    print(line)


def placebo(defn, min_n=30):
    per = collections.defaultdict(lambda: collections.defaultdict(list))
    for v in V:
        x, y = v[2], v[3]; hv = home_venue(x, defn)
        if hv not in REGIONAL: continue
        vn = ven(v[0])
        if vn not in REGIONAL or vn == hv or is_home(y, vn, defn): continue
        per[x][vn].append(v[4] - v[7])
    pairs = []
    for x in sorted(per):
        hv = home_venue(x, defn); a, b = [r for r in REGIONAL if r != hv]
        if len(per[x][a]) >= min_n and len(per[x][b]) >= min_n: pairs.append((np.array(per[x][a]), np.array(per[x][b])))
    return pairs


print("== Extra 2: heterogeneity of the within-wrestler differences (minimum 30 bout-sides on each side) ==")
for defn in ("pref", "region"):
    print(f"-- definition {defn}")
    for comp in ("other", "tokyo"):
        show(f"home regional minus {comp}", within(V, defn, comp, collect=True)[3])
    show("placebo: one non-home regional tournament minus the other", placebo(defn))
