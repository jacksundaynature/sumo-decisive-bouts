"""Data check: tournament-days on which no wrestler in Makuuchi or Juryo has a result in the source
records (every entry blank or 'absent'). In such a tournament the pre-bout records after the empty day
are short by one bout, so record-based selections (e.g. 7-7 before day 15) are affected.
Also reports the main day-15 statistic with these tournaments removed."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from extra_common import load, views, boot

B = load(("Makuuchi", "Juryo"))
empty = []
for bid, R in sorted(B.items()):
    if bid < "196001":
        continue
    for d in range(15):
        c = Counter(R[a][3][d] for a in R if len(R[a][3]) > d)
        if c.get("win", 0) + c.get("fusen win", 0) == 0:
            empty.append((bid, d + 1, dict(c)))
print("== Tournament-days with no result for any Makuuchi/Juryo wrestler (1960/01 on) ==")
for e in empty:
    print(f"  {e[0]} day {e[1]}: entries {e[2]}")

V = views(B)
sel = [v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7)]
bad = {e[0] for e in empty}
for lab, rows in (("all tournaments", sel), ("without the tournaments above", [v for v in sel if v[0] not in bad])):
    n = len(rows); w = sum(r[4] for r in rows); e = sum(r[7] for r in rows); lo, hi = boot(rows)
    print(f"Day 15, 7-7 vs not 7-7, {lab}: n={n} observed={w/n:.3f} expected={e/n:.3f} "
          f"diff={100*(w-e)/n:+.1f}pt 95%[{lo:+.1f},{hi:+.1f}]  rows in affected tournaments={sum(v[0] in bad for v in sel)}")
