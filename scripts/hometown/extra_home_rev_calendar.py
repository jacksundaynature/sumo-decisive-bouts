"""Revision (ANS-305, item 1): calendar imbalance of the within-wrestler contrasts and a calendar-matched sensitivity.
(a) For the selected wrestlers of each primary contrast: the mean over wrestlers of (mean calendar month of the home
    bout-sides minus mean calendar month of the comparison bout-sides), in absolute months (year*12 + month) and in month
    of year. These multiply any linear trend or seasonal pattern in the baseline residual; they are not estimates of a trend.
(b) A calendar-matched contrast. For each wrestler, home regional tournaments having both an earlier and a later
    other-regional tournament with eligible bout-sides (opponents not at home) are retained. The nearest such tournament
    on each side is used, and the equally weighted mean of their tournament residual means is subtracted from the home
    tournament mean. Differences are averaged equally within wrestlers; wrestlers with at least 30 eligible home
    bout-sides across the retained home tournaments are kept and averaged equally. No separate comparison-side minimum
    is imposed, so the retained wrestlers are not necessarily a subset of the primary cohort. A linear drift cancels
    only when the two neighbours are equally far away (see d). Month of year (season) is not balanced by any contrast
    with a fixed home month.
(c) Tournament-level weighting as in (b) without calendar balance: all home against all other regional tournaments.
(d) For (b): how many matched home tournaments have unequally spaced neighbours, and the coefficient left on a linear trend.
Permutation references: 20,000 sign flips. Only aggregates are printed."""
import collections
import numpy as np
from extra_home_common import bout_sides, within, summary, fmt, home_venue, is_home, ven, REGIONAL

rng = np.random.default_rng(20261236)
B, V = bout_sides()
mon = lambda bid: (int(bid) // 100) * 12 + int(bid) % 100


def imbalance(defn, comp, min_n=30):
    per = collections.defaultdict(lambda: ([], []))
    for v in V:
        x, y = v[2], v[3]; hv = home_venue(x, defn)
        if hv not in REGIONAL: continue
        vn = ven(v[0])
        if is_home(y, vn, defn): continue
        if vn == hv: per[x][0].append(int(v[0]))
        elif (comp == "other" and vn in REGIONAL) or (comp == "tokyo" and vn == "Tokyo"): per[x][1].append(int(v[0]))
    a, m = [], []
    for x, (h, c) in per.items():
        if len(h) >= min_n and len(c) >= min_n:
            a.append(np.mean([mon(b) for b in h]) - np.mean([mon(b) for b in c]))
            m.append(np.mean([b % 100 for b in h]) - np.mean([b % 100 for b in c]))
    return len(a), np.mean(a), np.mean(m)


SPACING = {}


def balanced(defn, min_n=30, neighbours=True):
    T = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0]))   # wrestler -> tournament -> [sum, n]
    for v in V:
        x, y = v[2], v[3]; hv = home_venue(x, defn)
        if hv not in REGIONAL: continue
        vn = ven(v[0])
        if vn not in REGIONAL or is_home(y, vn, defn): continue
        t = T[x][int(v[0])]; t[0] += v[4] - v[7]; t[1] += 1
    d = []; sp = [0, 0, []]   # matched home tournaments, unequally spaced ones, per-wrestler mean time offset
    for x in sorted(T):
        hv = home_venue(x, defn); bs = sorted(T[x]); vals = []; nh = 0; offs = []
        homes = [b for b in bs if ven(b) == hv]; others = [b for b in bs if ven(b) != hv]
        r = lambda q: T[x][q][0] / T[x][q][1]
        if not neighbours:        # (c): every home tournament against every other regional tournament, tournament-weighted
            nh = sum(T[x][q][1] for q in homes); nc = sum(T[x][q][1] for q in others)
            if nh >= min_n and nc >= min_n: d.append(100 * (np.mean([r(q) for q in homes]) - np.mean([r(q) for q in others])))
            continue
        for b in homes:
            prev = [o for o in others if o < b]; nxt = [o for o in others if o > b]
            if not prev or not nxt: continue
            vals.append(r(b) - (r(prev[-1]) + r(nxt[0])) / 2); nh += T[x][b][1]
            offs.append(mon(b) - (mon(prev[-1]) + mon(nxt[0])) / 2)
        if nh >= min_n:
            d.append(100 * np.mean(vals)); sp[0] += len(offs); sp[1] += sum(o != 0 for o in offs); sp[2].append(np.mean(offs))
    if neighbours: SPACING[defn] = sp
    return np.array(d)


print("== Revision: calendar imbalance and a calendar-matched contrast ==")
print("(a) mean home-minus-comparison calendar difference over the selected wrestlers (months)")
for defn in ("pref", "region"):
    for comp in ("other", "tokyo"):
        n, a, m = imbalance(defn, comp)
        print(f"   {defn:6s} minus {comp:5s}: wrestlers {n}; absolute months {a:+.3f}; month of year {m:+.3f}")
print("(b) home regional tournament minus the mean of the nearest earlier and later other regional tournaments")
for defn in ("pref", "region"):
    print(f"   {defn:6s}: " + fmt(summary(balanced(defn), rng)))
print("(c) tournament-weighted but not calendar-matched: mean over all home regional tournaments minus mean over all other")
print("    regional tournaments (tournament means, equal weights; at least 30 bout-sides on each side)")
for defn in ("pref", "region"):
    print(f"   {defn:6s}: " + fmt(summary(balanced(defn, neighbours=False), rng)))
print("(d) spacing in (b): matched home tournaments; those whose two neighbours are not equally far away (in months);")
print("    mean over the retained wrestlers of (home month minus the mean of the two neighbour months), the coefficient left on a linear trend")
for defn in ("pref", "region"):
    m, u, o = SPACING[defn]
    print(f"   {defn:6s}: matched home tournaments {m}; unequally spaced {u}; remaining linear-time coefficient {np.mean(o):+.5f} months")
