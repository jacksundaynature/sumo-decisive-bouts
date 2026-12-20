"""Re-computation related to Watanabe (2026).
Makuuchi, day 15, walkovers (fusen) excluded.
(1) bouts whose pre-bout records are 7-7 vs 8-6. A 'Makuuchi bout' is a day-15 bout in which at
    least one of the two rikishi is ranked in Makuuchi (a Juryo rikishi may visit the top division);
    the variant 'opponent in Makuuchi only' requires both rikishi to be ranked in Makuuchi;
(2) bouts in which a 6-8 rikishi beat a 9-5 rikishi (final records 7-8 and 9-6);
both by the three periods used by Watanabe (2026), and the sum (2) added as
'losses of the 7-7 side' to (1).
(3) raw win rate of a Makuuchi 7-7 rikishi against any opponent not at 7-7, same periods.
Periods are inclusive basho ranges; 2000/01 belongs to the first two periods, as in Watanabe's
'1989/01-2000/01' and '2000-2010' windows."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, pre_records

B = load(("Makuuchi", "Juryo"))
PER = [("1989/01-2000/01", "198901", "200001"), ("2000/01-2010/11", "200001", "201011"),
       ("2011/01-2025/07", "201101", "202507"),
       ("1989/01-1999/11 (Watanabe Table 2 row)", "198901", "199911")]
D15 = 14


def day15_bouts(lo, hi, opp_makuuchi_only):
    """Yield (bid, a, b, a_won, rec_a, rec_b) once per bout, a = Makuuchi rikishi side."""
    for bid in sorted(B):
        if not (lo <= bid <= hi): continue
        R = B[bid]; PR = pre_records(R); seen = set()
        for a, (dv, rv, rk, res, opp, km) in R.items():
            if dv != "Makuuchi": continue
            if res[D15] not in ("win", "loss"): continue          # fusen excluded
            b = opp[D15]
            if b not in R or R[b][4][D15] != a: continue
            if opp_makuuchi_only and R[b][0] != "Makuuchi": continue
            key = frozenset((a, b))
            if key in seen: continue
            seen.add(key)
            yield bid, a, b, res[D15] == "win", PR[a][D15], PR[b][D15]


for opp_mk in (True, False):
    print(f"\n######## opponent {'in Makuuchi only' if opp_mk else 'in Makuuchi or Juryo'}")
    for lab, lo, hi in PER:
        n77 = w77 = 0; n68 = 0; j77 = j68 = 0
        for bid, a, b, aw, ra, rb in day15_bouts(lo, hi, opp_mk):
            for (x, y, xw, rx, ry) in ((a, b, aw, ra, rb), (b, a, not aw, rb, ra)):
                juryo = B[bid][a][0] != "Makuuchi" or B[bid][b][0] != "Makuuchi"
                if rx == (7, 7) and ry == (8, 6):
                    n77 += 1; w77 += xw; j77 += juryo
                if rx == (6, 8) and ry == (9, 5) and xw:
                    n68 += 1; j68 += juryo
        tot = n77 + n68
        print(f"{lab}: strict 7-7 vs 8-6: 7-7 side won {w77}/{n77} = {w77/n77:.3f} | "
              f"6-8 beat 9-5: {n68} | combined (6-8 wins counted as 7-7 losses): {w77}/{tot} = {w77/tot:.3f} | of which involving a Juryo rikishi: 7-7 vs 8-6 {j77}, 6-8 beat 9-5 {j68}")

print("\n######## Raw win rate, Makuuchi 7-7 rikishi vs any opponent not at 7-7 (opponent in either division)")
for lab, lo, hi in PER:
    n = w = 0
    for bid, a, b, aw, ra, rb in day15_bouts(lo, hi, False):
        for (xw, rx, ry, x) in ((aw, ra, rb, a), (not aw, rb, ra, b)):
            if B[bid][x][0] == "Makuuchi" and rx == (7, 7) and ry != (7, 7):
                n += 1; w += xw
    print(f"{lab}: {w}/{n} = {w/n:.3f}")
print("\n######## Same, opponent in Makuuchi only")
for lab, lo, hi in PER:
    n = w = 0
    for bid, a, b, aw, ra, rb in day15_bouts(lo, hi, True):
        for (xw, rx, ry) in ((aw, ra, rb), (not aw, rb, ra)):
            if rx == (7, 7) and ry != (7, 7):
                n += 1; w += xw
    print(f"{lab}: {w}/{n} = {w/n:.3f}")
