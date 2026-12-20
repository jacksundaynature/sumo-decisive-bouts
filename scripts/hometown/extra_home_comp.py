"""Extra 7: why pooled residuals are a poor estimate of a home effect (composition). The Elo expectation lags a wrestler
whose strength changes: a wrestler who is improving wins more than expected, one who is declining less. Groups of
wrestlers that differ in where they are in their careers therefore have pooled residuals away from zero without any home
effect. Printed: mean residual by origin (Japanese prefecture or not) and by the number of tournaments since the wrestler's
first tournament in Makuuchi or Juryo in the data; the career position (mean tournaments since first, counting the first as 1) of the home bout-sides compared with all bout-sides
of Japanese-born wrestlers; the pooled home residual next to the same wrestlers' residual away from home; and the mean
residual of wrestlers not at home by venue (mechanically constrained, not a calibration check). These are observed
associations consistent with an Elo lag; they do not decompose the pooled values."""
import collections
import numpy as np
from extra_home_common import bout_sides, japanese, is_home, ven, REGIONAL

B, V = bout_sides()
order = {b: k for k, b in enumerate(sorted(B))}
first = {}
for b in sorted(B):
    for i in B[b]: first.setdefault(i, order[b])
age = lambda v: order[v[0]] - first[v[2]]       # tournaments since the first tournament in Makuuchi/Juryo (in the data, from 1958/01)
res = lambda v: v[4] - v[7]
def m(rows): return f"{100*np.mean([res(v) for v in rows]):+.2f} pp (n={len(rows)})" if rows else "-"
print("== Extra 7: composition of pooled residuals ==")
print(f"   all bout-sides: {m(V)}")
print(f"   wrestlers born in a Japanese prefecture: {m([v for v in V if japanese(v[2])])}; others: {m([v for v in V if not japanese(v[2])])}")
BINS = ((0, 5), (6, 11), (12, 23), (24, 47), (48, 95), (96, 10**6))
lab = lambda a, b: f"{a+1}-{b+1}" if b < 10**6 else f"{a+1}+"
print("   by tournaments since the first tournament in Makuuchi or Juryo:")
for a, b in BINS:
    print(f"     {lab(a,b):>7}: {m([v for v in V if a <= age(v) <= b])}")
jp = [v for v in V if japanese(v[2])]
for defn in ("pref", "region"):
    home = [v for v in V if is_home(v[2], ven(v[0]), defn) and not is_home(v[3], ven(v[0]), defn)]
    homers = {v[2] for v in home}
    away = [v for v in V if v[2] in homers and not is_home(v[2], ven(v[0]), defn) and not is_home(v[3], ven(v[0]), defn)]
    print(f"-- {defn}: home bout-sides {m(home)}; the same wrestlers away from home {m(away)}")
    print(f"   mean tournaments since first: home bout-sides {np.mean([age(v) for v in home]) + 1:.1f}, all bout-sides of Japanese-born wrestlers {np.mean([age(v) for v in jp]) + 1:.1f}")
    print(f"   share of home bout-sides in the first 12 tournaments: {100*np.mean([age(v) < 12 for v in home]):.1f}% vs {100*np.mean([age(v) < 12 for v in jp]):.1f}%")
    nh = []
    for vn in ("Tokyo",) + REGIONAL:
        r = [v for v in V if ven(v[0]) == vn and not is_home(v[2], vn, defn)]
        nh.append(f"{vn} {100*np.mean([res(v) for v in r]):+.3f}")
    print("   mean residual of bout-sides of wrestlers not at home, by venue: " + ", ".join(nh) +
          " (constrained: all residuals at a venue sum to zero, so this is minus the home sum over a large denominator)")
