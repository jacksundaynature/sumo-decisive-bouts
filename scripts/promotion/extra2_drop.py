"""Fall from the pre-decision level, on one scale (wins per tournament), for yokozuna and ozeki candidates;
and later outcomes of the candidates who were passed over. Same candidate definitions as yokozuna.py / ozeki.py.
Post window: the 6 tournaments from n (the first tournament after the decision); a tournament off the Makuuchi roster
counts 0 wins; absences count 0 wins. Deterministic."""
import numpy as np
from extra2_common import load, make_cat, yokozuna_candidates

M, bs, Y = load(); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}
C = yokozuna_candidates(M, bs, Y, cat)
pat = lambda c: c["c1"] + c["c2"]

def post6(i, n):
    B = bs[pos[n]:pos[n] + 6]
    return sum(M[b][i]["w"] if i in M[b] else 0 for b in B) / 6 if len(B) == 6 else None

def line(lab, R, pre):
    d = [(pre(c), post6(c["i"], c["n"])) for c in R if post6(c["i"], c["n"]) is not None]
    a = np.array([x for x, _ in d]); b = np.array([y for _, y in d])
    print(f"   {lab:58s} n={len(d):3d}  before {a.mean():6.2f}  after {b.mean():6.2f}  change {b.mean() - a.mean():+6.2f}  (sd of change {np.std(b - a, ddof=1):.2f})")

print("== yokozuna candidates: before = mean wins in p and q")
pre_y = lambda c: (c["w1"] + c["w2"]) / 2
near = lambda c: c["w1"] + c["w2"] >= 25 and c["c2"] in "YDJ"
line("promoted (all)", [c for c in C if c["prom"]], pre_y)
line("promoted YY", [c for c in C if c["prom"] and pat(c) == "YY"], pre_y)
line("boundary promoted (not YY)", [c for c in C if near(c) and pat(c) != "YY" and c["prom"]], pre_y)
line("boundary passed over", [c for c in C if near(c) and not c["prom"]], pre_y)
line("all other candidates with total 22-24 (not promoted)", [c for c in C if 22 <= c["w1"] + c["w2"] <= 24 and not c["prom"]], pre_y)
bp = [c for c in C if near(c) and not c["prom"]]; ids = {c["i"] for c in bp}
later = {i for i in ids if any(c["i"] == i and c["prom"] and c["q"] > min(x["q"] for x in bp if x["i"] == i) for c in C)}
print(f"   boundary passed over: {len(bp)} candidate-tournaments, {len(ids)} wrestlers; wrestlers promoted later: {len(later)}; "
      f"candidate-tournaments whose wrestler was promoted at a later tournament: {sum(any(x['i'] == c['i'] and x['prom'] and x['q'] > c['q'] for x in C) for c in bp)}")

print("\n== ozeki candidates: before = mean wins in the three tournaments a, p, q")
SAN = ("Sekiwake", "Komusubi"); OC = []
for k in range(2, len(bs) - 1):
    a, p, q, n = bs[k - 2], bs[k - 1], bs[k], bs[k + 1]
    if q < 196001: continue
    for i, v in M[q].items():
        if v["rank"] not in SAN or i not in M[n] or i not in M[p] or i not in M[a]: continue
        if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
        OC.append(dict(q=q, n=n, i=i, tot=M[a][i]["w"] + M[p][i]["w"] + v["w"], wq=v["w"], prom=int(M[n][i]["rank"] == "Ozeki")))
pre_o = lambda c: c["tot"] / 3
line("promoted (all)", [c for c in OC if c["prom"]], pre_o)
line("promoted, total >= 34", [c for c in OC if c["prom"] and c["tot"] >= 34], pre_o)
line("promoted, total <= 32", [c for c in OC if c["prom"] and c["tot"] <= 32], pre_o)
nb = [c for c in OC if 31 <= c["tot"] <= 33 and c["wq"] >= 10]
line("boundary (31-33, q >= 10) promoted", [c for c in nb if c["prom"]], pre_o)
line("boundary (31-33, q >= 10) passed over", [c for c in nb if not c["prom"]], pre_o)
nbp = [c for c in nb if not c["prom"]]; ids = {c["i"] for c in nbp}
def became_oz(i, after_q): return any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs if b > after_q)
print(f"   boundary passed over: {len(nbp)} candidate-tournaments, {len(ids)} wrestlers; "
      f"candidate-tournaments whose wrestler was ozeki or yokozuna in some later tournament: {sum(became_oz(c['i'], c['q']) for c in nbp)}; "
      f"wrestlers ever ozeki after their first passed-over boundary tournament: {sum(became_oz(i, min(c['q'] for c in nbp if c['i'] == i)) for i in ids)}")
print(f"   ozeki candidates: {len(OC)} candidate-tournaments, {len({c['i'] for c in OC})} wrestlers; yokozuna candidates: {len(C)} candidate-tournaments, {len({c['i'] for c in C})} wrestlers")
