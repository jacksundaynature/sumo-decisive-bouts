"""Item 6: tournament-clustered normal approximation for the four 2011/05- day-13/day-14 cells
(win side / loss side), with Bonferroni adjustment over these four comparisons.
Two-division Elo views of extra_common.py (1600/1500, K = 12)."""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, views

V = views(load(("Makuuchi", "Juryo")))
neither = lambda r: r[0] != 7 and r[1] != 7


def clustered(rows):
    g = collections.defaultdict(lambda: [0.0, 0])
    for r in rows: g[r[0]][0] += r[4] - r[7]; g[r[0]][1] += 1
    n = sum(x[1] for x in g.values()); m = sum(x[0] for x in g.values()) / n
    var = sum((x[0] - m * x[1]) ** 2 for x in g.values()) / n ** 2 * len(g) / (len(g) - 1)
    z = m / math.sqrt(var); p = math.erfc(abs(z) / math.sqrt(2))
    return n, 100 * m, z, p


print("== 2011/05-, opponent with neither 7 wins nor 7 losses; tournament-clustered normal approximation ==")
for day in (14, 13):
    for side, f in (("win side", lambda r: r[0] == 7 and r[1] < 7), ("loss side", lambda r: r[1] == 7 and r[0] < 7)):
        rows = [v for v in V if v[1] == day and v[0] >= "201105" and f(v[5]) and neither(v[6])]
        n, d, z, p = clustered(rows)
        print(f"  day {day}, {side}: n={n} diff={d:+.3f}pt z={z:+.3f} p={p:.5f} Bonferroni(x4) p={min(1, 4*p):.5f}")
