"""Re-computation related to Miyake (1988): Makuuchi rikishi at 7-7 before day 15 against an
opponent not at 7-7, wins and losses by calendar year, 1979-1988.
The opponent may be ranked in Juryo. Variant A excludes walkovers (fusen) on day 15;
variant B counts fusen wins/losses as wins/losses."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import load, pre_records

B = load(("Makuuchi", "Juryo"))
for lab, ok, mkonly in (("A: fusen excluded, opponent in Makuuchi or Juryo", ("win", "loss"), False),
                       ("B: fusen counted, opponent in Makuuchi or Juryo", ("win", "loss", "fusen win", "fusen loss"), False),
                       ("C: fusen excluded, opponent in Makuuchi only", ("win", "loss"), True)):
    print(f"\n#### {lab}")
    TW = TL = 0
    for y in range(1979, 1989):
        W = L = 0; per = []
        for bid in sorted(B):
            if int(bid[:4]) != y: continue
            R = B[bid]; PR = pre_records(R); bw = bl = 0
            for a, (dv, rv, rk, res, opp, km) in R.items():
                if dv != "Makuuchi" or PR[a][14] != (7, 7) or res[14] not in ok: continue
                b = opp[14]
                if b in R and PR[b][14] == (7, 7): continue
                if mkonly and (b not in R or R[b][0] != "Makuuchi"): continue
                if res[14] in ("win", "fusen win"): bw += 1
                else: bl += 1
            W += bw; L += bl; per.append(f"{bid[4:]}:{bw}-{bl}")
        TW += W; TL += L
        print(f"{y}: {W}-{L} ({W/(W+L):.3f})   by basho {' '.join(per)}")
        if y == 1988:
            w5 = sum(int(p.split(":")[1].split("-")[0]) for p in per[:4]); l5 = sum(int(p.split(":")[1].split("-")[1]) for p in per[:4])
            print(f"   1988 through the July basho only: {w5}-{l5}")
    print(f"total 1979-1988: {TW}-{TL} ({TW/(TW+TL):.3f})")
