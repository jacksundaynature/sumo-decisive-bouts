"""Revision (ANS-305, items 1-3): simulation of the estimator on the actual schedule.
Truth: the probability that a wins bout k is the Elo expectation computed from the real results (so the true strengths
follow the real rating trajectories), plus a home effect delta (0, +1 or +2 pp) for a wrestler at home against an
opponent who is not (minus delta in the reverse case), under the definition analysed. Outcomes are drawn for every bout
of the schedule (from 1958/01); a fresh Elo rating is computed from the simulated outcomes exactly as in the paper
(K = 12, sequential), and the four primary within-wrestler contrasts (at least 30 bout-sides per side, opponents not at
home) are computed from the simulated residuals. Per setting: mean estimate, its SD over replications, mean reported SE,
share of nominal 95% intervals containing delta (coverage), and the mean estimate divided by delta (recovery).
Limitation: the true strengths are themselves a smoothed (Elo) trajectory, so lags of the real ratings behind real
changes in strength beyond those of this model are not represented. Only aggregates are printed."""
import collections
import numpy as np
from extra_home_common import bout_sides, schedule, elo_run, home_venue, is_home, ven, REGIONAL

rng = np.random.default_rng(20261238)
B, V = bout_sides()
S = schedule(B)
P0 = np.array(elo_run(S))
REPS = {0.0: 200, 1.0: 100, 2.0: 100}
first = next(k for k, s in enumerate(S) if int(s[0]) >= 196001)


def design(defn, comp, min_n=30):
    """Index arrays over bout-sides (2 per bout from 1960, side 0 = a, side 1 = b): wrestler group and home/comparison flag."""
    rows = collections.defaultdict(lambda: ([], []))
    for k in range(first, len(S)):
        bid, d, a, b = S[k][:4]; vn = ven(bid)
        for side, (x, y) in enumerate(((a, b), (b, a))):
            hv = home_venue(x, defn)
            if hv not in REGIONAL or is_home(y, vn, defn): continue
            j = 2 * (k - first) + side
            if vn == hv: rows[x][0].append(j)
            elif (comp == "other" and vn in REGIONAL) or (comp == "tokyo" and vn == "Tokyo"): rows[x][1].append(j)
    keep = [(np.array(h), np.array(c)) for x, (h, c) in sorted(rows.items()) if len(h) >= min_n and len(c) >= min_n]
    return keep


def estimate(res, des):
    d = np.array([res[h].mean() - res[c].mean() for h, c in des]) * 100
    return d.mean(), d.std(ddof=1) / np.sqrt(len(d))


print("== Revision: simulation with known home effects on the actual schedule ==")
for defn in ("pref", "region"):
    H = np.array([[is_home(a, ven(b), defn), is_home(o, ven(b), defn)] for (b, d, a, o, aw, ia, ib) in S], float)
    des = {comp: design(defn, comp) for comp in ("other", "tokyo")}
    print(f"-- definition {defn}: wrestlers {len(des['other'])} (other regional), {len(des['tokyo'])} (Tokyo)")
    for delta, reps in REPS.items():
        out = {comp: [] for comp in des}
        for r in range(reps):
            pt = np.clip(P0 + delta / 100 * (H[:, 0] - H[:, 1]), 0.001, 0.999)
            y = rng.random(len(S)) < pt
            Ps = np.array(elo_run(S, outcome=y))
            ya = y[first:].astype(float); pa = Ps[first:]
            res = np.empty(2 * len(ya)); res[0::2] = ya - pa; res[1::2] = (1 - ya) - (1 - pa)
            for comp in des: out[comp].append(estimate(res, des[comp]))
        for comp in des:
            m = np.array(out[comp]); est, se = m[:, 0], m[:, 1]
            cov = np.mean((est - 1.96 * se <= delta) & (delta <= est + 1.96 * se))
            rec = f"; recovery {est.mean()/delta:.2f}" if delta else ""
            print(f"   delta {delta:+.0f} pp, minus {comp:5s}, {reps} replications: mean estimate {est.mean():+.3f} pp; SD over replications {est.std(ddof=1):.3f}; "
                  f"mean reported SE {se.mean():.3f}; coverage of nominal 95% intervals {100*cov:.1f}%{rec}")
