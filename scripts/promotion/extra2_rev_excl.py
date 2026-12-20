"""Review items 4, 8 and 9: eligibility and follow-up exclusions, rank changes inside the six-tournament window, the Y/D/J/X
classification, missing record entries, and the win-field sensitivity. Definitions as in yokozuna.py / ozeki.py. Deterministic."""
import collections
import numpy as np
from extra2_common import load, make_cat, yokozuna_candidates, ozeki_candidates, post6

M, bs, Y = load(keep_rec=True); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}; LAST = bs[-1]
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]; tot = lambda c: c["w1"] + c["w2"]
near = lambda c: tot(c) >= 25 and c["c2"] in "YDJ" and pat(c) != "YY"

print("== 1. Eligibility: yokozuna")
ex = []; nolast = 0
for k in range(1, len(bs)):
    p, q = bs[k - 1], bs[k]
    if q < 196001 or p not in Y or q not in Y: continue
    for i, v in M[q].items():
        if v["rank"] == "Ozeki" and i in M[p] and M[p][i]["rank"] == "Ozeki":
            if k + 1 >= len(bs): nolast += 1; continue
            if i not in M[bs[k + 1]]:
                ex.append(dict(q=q, i=i, w1=M[p][i]["w"], w2=v["w"], c1=cat(p, i), c2=cat(q, i)))
print(f"   ozeki in p and q (q >= 1960/01, winners known) but not on the next roster: {len(ex)} records "
      f"({len({c['i'] for c in ex})} wrestlers); of these in the boundary-set definition: {sum(near(c) for c in ex)}; "
      f"largest two-tournament total among them: {max(tot(c) for c in ex)}; records with q = last tournament (no n yet): {nolast}")

print("\n== 2. Eligibility: ozeki")
exo = 0; exo_hi = 0
for k in range(2, len(bs) - 1):
    a, p, q, n = bs[k - 2], bs[k - 1], bs[k], bs[k + 1]
    if q < 196001: continue
    for i, v in M[q].items():
        if v["rank"] not in ("Sekiwake", "Komusubi") or i not in M[p] or i not in M[a]: continue
        if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
        if i not in M[n]:
            exo += 1; exo_hi += M[a][i]["w"] + M[p][i]["w"] + v["w"] >= 31
print(f"   sekiwake/komusubi otherwise eligible but not on the next Makuuchi roster: {exo}; with totals >= 31: {exo_hi}")

print("\n== 3. Follow-up: six complete tournaments")
R = [c for c in C if 22 <= tot(c) <= 24 and not c["prom"]]
print(f"   not promoted, totals 22-24: {len(R)}; with six subsequent tournaments in the data: {sum(post6(M, bs, pos, c['i'], c['n']) is not None for c in R)}")
for lab, S in (("promoted", [c for c in C if c["prom"]]), ("boundary set", [c for c in C if near(c)])):
    print(f"   {lab}: {len(S)} records, incomplete six-tournament windows: {sum(post6(M, bs, pos, c['i'], c['n']) is None for c in S)}")
OC = ozeki_candidates(M, bs, Y)
NBo = [c for c in OC if 31 <= c["tot"] <= 33 and c["wq"] >= 10]
print(f"   ozeki: promoted 67, incomplete windows {sum(post6(M, bs, pos, c['i'], c['n']) is None for c in OC if c['prom'])}; "
      f"boundary {len(NBo)}, incomplete {sum(post6(M, bs, pos, c['i'], c['n']) is None for c in NBo)}")
off = [c for c in C if near(c) and not c["prom"] and any(c["i"] not in M[b] for b in bs[pos[c["n"]]:pos[c["n"]] + 6])]
print(f"   yokozuna boundary passed over with at least one tournament off the roster in the window: {len(off)}")

print("\n== 4. Rank changes inside the six-tournament window (n..n+5) of the passed-over boundary records")
yk = [c for c in C if near(c) and not c["prom"]]
inc = sum(any(c["i"] in M[b] and M[b][c["i"]]["rank"] == "Yokozuna" for b in bs[pos[c["n"]]:pos[c["n"]] + 6]) for c in yk)
print(f"   yokozuna: {inc} of {len(yk)} passed-over records include yokozuna rank within n..n+5")
ozp = [c for c in NBo if not c["prom"]]
inc2 = sum(any(c["i"] in M[b] and M[b][c["i"]]["rank"] in ("Ozeki", "Yokozuna") for b in bs[pos[c["n"]]:pos[c["n"]] + 6]) for c in ozp)
print(f"   ozeki: {inc2} of {len(ozp)} passed-over records include ozeki or yokozuna rank within n..n+5")

print("\n== 5. Classification")
known = [b for b in bs if b in Y]
tie = [b for b in known if sum(v["w"] == max(x["w"] for x in M[b].values()) for v in M[b].values()) > 1]
print(f"   tournaments with a known winner: {len(known)}; with two or more wrestlers on the maximum recorded win total: {len(tie)} "
      f"(the winner is among them in {sum(M[b][Y[b]]['w'] == max(x['w'] for x in M[b].values()) for b in tie)}); "
      f"winner without the maximum: {sum(M[b][Y[b]]['w'] < max(x['w'] for x in M[b].values()) for b in known)}")
print(f"   candidate results classified D: in p {sum(c['c1'] == 'D' for c in C)}, in q {sum(c['c2'] == 'D' for c in C)}; "
      "D means tied for the maximum recorded wins and not listed as champion; playoff results are not read")

print("\n== 6. Missing record entries in the yokozuna careers (29 promoted, tournaments ranked yokozuna from n)")
P = [c for c in C if c["prom"]]; rows = []
for c in P:
    i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
    ab = sum(M[b][i]["ab"] for b in yb); empty = sum(len(M[b][i]["rec"]) == 0 for b in yb)
    short = sum(15 - len(M[b][i]["rec"]) for b in yb if 0 < len(M[b][i]["rec"]) < 15)
    blank = sum(sum(r == "" for r, _ in M[b][i]["rec"]) for b in yb); T = 15 * len(yb)
    rows.append(dict(late=c["n"] > 198801, empty=empty, short=short, blank=blank, ab0=ab / T, ab15=(ab + 15 * empty + short) / T, aball=(ab + 15 * empty + short + blank) / T))
print(f"   empty records {sum(r['empty'] for r in rows)}, entries omitted from short records {sum(r['short'] for r in rows)}, blank result entries {sum(r['blank'] for r in rows)}")
for k, lab in (("ab0", "missing counted as 0 absence days"), ("ab15", "empty = 15 days, omitted entries = absences, blanks unchanged"), ("aball", "empty, omitted and blank entries all absences")):
    e = [r[k] for r in rows if not r["late"]]; l = [r[k] for r in rows if r["late"]]
    print(f"   mean absence rate early / late ({lab}): {np.mean(e):.6f} / {np.mean(l):.6f}")

print("\n== 7. Win-field sensitivity (aggregate 'wins' field instead of the day-by-day count) for the boundary counts")
M2 = {b: {i: dict(v, w=(v["agg"] if v["agg"] is not None else v["w"])) for i, v in M[b].items()} for b in M}
cat2 = make_cat(M2, Y); C2 = yokozuna_candidates(M2, bs, Y, cat2)
for lab, CC in (("day-by-day", C), ("aggregate", C2)):
    G = [c for c in CC if c["w1"] + c["w2"] >= 25 and c["c2"] in "YDJ" and c["c1"] + c["c2"] != "YY"]
    E = [c for c in G if c["n"] <= 198801]; L = [c for c in G if c["n"] > 198801]
    print(f"   {lab:10s}: candidates {len(CC)}, promotions {sum(c['prom'] for c in CC)}, boundary early {sum(c['prom'] for c in E)}/{len(E)}, late {sum(c['prom'] for c in L)}/{len(L)}; "
          f"types: " + " ".join(f"{t} {sum(c['prom'] for c in CC if c['c1']+c['c2']==t)}/{sum(c['c1']+c['c2']==t for c in CC)}" for t in ("YY", "JJ", "XX")))
