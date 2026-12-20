"""Day 15, rikishi at 7-7 against an opponent not at 7-7 (Makuuchi + Juryo bouts),
five-year series. Elo = analyze4.views on Makuuchi + Juryo bouts, K = 12.
Bootstrap: basho-level resampling, 2000 replicates, fixed seed."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, views, boot

B = load(("Makuuchi", "Juryo")); V = views(B)
sel = [v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7)]


def line(rows, lab):
    n = len(rows); w = sum(r[4] for r in rows); e = sum(r[7] for r in rows)
    lo, hi = boot(rows)
    nb = len({r[0] for r in rows})
    print(f"{lab:12s} bashos={nb:3d} n={n:5d} observed={w/n:.3f} expected={e/n:.3f} "
          f"diff={100*(w-e)/n:+5.1f}pt  95%[{lo:+5.1f},{hi:+5.1f}]")


print("== All periods (check: should equal result_v1 section 1, n=2983, +19.0) ==")
line(sel, "1960-2026")
print("\n== Five-year bins (calendar years of the basho) ==")
for y in range(1960, 2030, 5):
    rows = [v for v in sel if y <= int(v[0][:4]) < y + 5]
    if rows: line(rows, f"{y}-{min(y+4, 2026)}")
print("\n== Era bins used in the paper ==")
for lab, f in (("1960-79", lambda b: b < "198001"), ("1980-99", lambda b: "198001" <= b < "200001"),
               ("2000-2011/01", lambda b: "200001" <= b <= "201101"), ("2011/05-2026", lambda b: b > "201101")):
    line([v for v in sel if f(v[0])], lab)
