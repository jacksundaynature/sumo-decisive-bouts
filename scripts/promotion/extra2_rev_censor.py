"""Review item 7: censoring at the end of the data (2026/11).
(1) Yokozuna tenure (tournaments ranked yokozuna from n) for the 29 promoted: wrestlers still yokozuna in the last tournament
    are right-censored. Kaplan-Meier median and quartiles, overall and by group (YY / other; early / late), and a log-rank test
    (chi-square, 1 df) for each group pair. Retired-only means for comparison.
(2) New ozeki (67 first promotions): observed follow-up in tournaments from n; demotion within the first 12 tournaments
    n..n+11 (index window) and within the first 12 tournaments on the roster; wrestlers with fewer than 12 tournaments of follow-up.
(3) 'Later yokozuna' outcomes: how many non-yokozuna are still ozeki in the last tournament (outcome not yet observed).
Deterministic."""
import numpy as np
from scipy import stats
from extra2_common import load, make_cat, yokozuna_candidates, ozeki_candidates

M, bs, Y = load(); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}; LAST = bs[-1]
C = yokozuna_candidates(M, bs, Y, cat)
P = [c for c in C if c["prom"]]
for c in P:
    yb = [b for b in bs[pos[c["n"]]:] if c["i"] in M[b] and M[b][c["i"]]["rank"] == "Yokozuna"]
    c["ten"] = len(yb); c["act"] = int(yb[-1] == LAST); c["yy"] = int(c["c1"] + c["c2"] == "YY"); c["late"] = int(c["n"] > 198801)
    c["yu"] = sum(Y.get(b) == c["i"] for b in yb)


def km(t, e):
    t = np.asarray(t, float); e = np.asarray(e, int); S = 1.0; curve = []
    for u in np.unique(t[e == 1]):
        n = np.sum(t >= u); d = np.sum((t == u) & (e == 1)); S *= 1 - d / n; curve.append((u, S))
    def q(p):
        for u, s in curve:
            if s <= 1 - p: return u
        return float("nan")
    return q(0.25), q(0.5), q(0.75)


def logrank(t, e, g):
    t = np.asarray(t, float); e = np.asarray(e, int); g = np.asarray(g, int); O = E = V = 0.0
    for u in np.unique(t[e == 1]):
        at = t >= u; n = at.sum(); n1 = (at & (g == 1)).sum(); d = ((t == u) & (e == 1)).sum(); d1 = ((t == u) & (e == 1) & (g == 1)).sum()
        O += d1; E += d * n1 / n
        if n > 1: V += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
    chi = (O - E) ** 2 / V
    return chi, stats.chi2.sf(chi, 1)


t = [c["ten"] for c in P]; e = [1 - c["act"] for c in P]
print(f"== 1. Yokozuna tenure: {len(P)} promoted, {sum(c['act'] for c in P)} still yokozuna in {LAST // 100}/{LAST % 100:02d} (censored); "
      f"their observed tenures: {sorted(c['ten'] for c in P if c['act'])}")
q1, q2, q3 = km(t, e)
print(f"   Kaplan-Meier, all 29: quartiles {q1:.0f} / median {q2:.0f} / {q3:.0f} tournaments; observed mean (censored values as observed) {np.mean(t):.2f}, "
      f"retired-only mean {np.mean([c['ten'] for c in P if not c['act']]):.2f} (median {np.median([c['ten'] for c in P if not c['act']]):.0f})")
for lab, key in (("YY / other", "yy"), ("late / early", "late")):
    g1 = [c for c in P if c[key]]; g0 = [c for c in P if not c[key]]
    a = km([c["ten"] for c in g1], [1 - c["act"] for c in g1]); b = km([c["ten"] for c in g0], [1 - c["act"] for c in g0])
    chi, p = logrank(t, e, [c[key] for c in P])
    print(f"   {lab}: KM median {a[1]:.0f} (n={len(g1)}, censored {sum(c['act'] for c in g1)}) / {b[1]:.0f} (n={len(g0)}, censored {sum(c['act'] for c in g0)}); "
          f"log-rank chi2 = {chi:.3f}, p = {p:.3f}")
print(f"   championships as yokozuna of the two censored wrestlers are counts so far; retired-only championship mean "
      f"{np.mean([c['yu'] for c in P if not c['act']]):.2f} against {np.mean([c['yu'] for c in P]):.2f} for all 29")

print("\n== 2. New ozeki: follow-up and demotion within 12 tournaments")
OC = ozeki_candidates(M, bs, Y); NO = [c for c in OC if c["prom"]]
short = []; dem_idx = dem_ros = 0; dem_short = 0
for c in NO:
    i = c["i"]; k = pos[c["n"]]; W = bs[k:k + 12]; fu = len(bs) - k
    def demoted(blist): return any(i in M[b] and M[b][i]["rank"] not in ("Ozeki", "Yokozuna") for b in blist)
    di = demoted(W); ros = [b for b in bs[k:] if i in M[b]][:12]; dr = demoted(ros)
    dem_idx += di; dem_ros += dr
    if fu < 12: short.append(fu); dem_short += di
print(f"   67 new ozeki; demoted (a rank below ozeki) within n..n+11: {dem_idx}; within the first 12 tournaments on the roster: {dem_ros}")
print(f"   wrestlers with fewer than 12 tournaments of follow-up (n..{LAST}): {len(short)} (follow-up {short}); of them demoted already: {dem_short}")
nonyok = [c for c in NO if not any(c['i'] in M[b] and M[b][c['i']]['rank'] == 'Yokozuna' for b in bs)]
still = [c for c in nonyok if c["i"] in M[LAST] and M[LAST][c["i"]]["rank"] == "Ozeki"]
print(f"\n== 3. 'Later yokozuna' among the 67: {67 - len(nonyok)} observed; of the {len(nonyok)} others, {len(still)} are ranked ozeki in the last tournament "
      f"(outcome not yet observed)")
G = [c for c in C if c["w1"] + c["w2"] >= 25 and c["c2"] in "YDJ" and c["c1"] + c["c2"] != "YY"]
bp = {c["i"] for c in G if not c["prom"]}
later = {i for i in bp if any(x["i"] == i and x["prom"] for x in C)}
still_y = [i for i in bp - later if i in M[LAST] and M[LAST][i]["rank"] == "Ozeki"]
print(f"   yokozuna boundary passed-over wrestlers: {len(bp)}; promoted by the end of the data {len(later)}; of the others, still ozeki in the last tournament: {len(still_y)}")
