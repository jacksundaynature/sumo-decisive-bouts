"""Re-computation related to Suzuki (1979), Table 3: for each tournament 1976/01-1978/11, the number of
rikishi with exactly 7 wins after day 14 (pre-bout record 7-7 on day 15) and how many of them won on day 15.
Counted separately for Makuuchi and Juryo; a day-15 walkover counts as a win or a loss."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, pre_records
B = load(("Makuuchi", "Juryo"))
for dvsel in ("Makuuchi", "Juryo"):
    N = W = 0; per = []
    for bid in sorted(B):
        if not ("197601" <= bid <= "197811"): continue
        R = B[bid]; PR = pre_records(R); n = w = 0
        for a, (dv, rv, rk, res, opp, km) in R.items():
            if dv != dvsel or PR[a][14] != (7, 7): continue
            if res[14] not in ("win", "loss", "fusen win", "fusen loss"): continue
            n += 1; w += res[14] in ("win", "fusen win")
        N += n; W += w; per.append(f"{bid}:{n}/{w}")
    print(f"{dvsel}: 7-7 before day 15 = {N}, won on day 15 = {W}  ({W/N:.3f})")
    print("   per basho (count/won):", " ".join(per))
