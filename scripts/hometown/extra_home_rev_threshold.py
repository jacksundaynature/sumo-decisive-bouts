"""Revision (ANS-305, item 5): the bout minimum changes the population. For the other-regional contrast, the wrestlers
added when the minimum is lowered from 30 to 20 and those removed when it is raised from 30 to 50 are summarised as groups
(number and mean contrast; groups have at least three wrestlers or are not shown). Aggregate decomposition only."""
import collections
import numpy as np
from extra_home_common import bout_sides, home_venue, is_home, ven, REGIONAL

B, V = bout_sides()


def per_wrestler(defn):
    per = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for v in V:
        x, y = v[2], v[3]; hv = home_venue(x, defn)
        if hv not in REGIONAL: continue
        vn = ven(v[0])
        if vn not in REGIONAL or is_home(y, vn, defn): continue
        t = per[x]; r = v[4] - v[7]
        if vn == hv: t[0] += r; t[1] += 1
        else: t[2] += r; t[3] += 1
    return per


def grp(per, cond):
    d = [100 * (s / n - so / no) for s, n, so, no in per.values() if n and no and cond(min(n, no))]
    return f"{len(d)} wrestlers, mean contrast {np.mean(d):+.2f} pp" if len(d) >= 3 else f"{len(d)} wrestlers (not shown)"


print("== Revision: who enters and leaves with the bout minimum (home regional minus other regional) ==")
for defn in ("pref", "region"):
    per = per_wrestler(defn)
    print(f"-- {defn}: minimum 30: {grp(per, lambda m: m >= 30)}; added at minimum 20 (20-29 on the smaller side): {grp(per, lambda m: 20 <= m < 30)};"
          f" removed at minimum 50 (30-49): {grp(per, lambda m: 30 <= m < 50)}; minimum 50: {grp(per, lambda m: m >= 50)}")
