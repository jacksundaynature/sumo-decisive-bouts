"""Item 4: monotonicity diagnostic for the smoothed transition-probability tables of the
verification implementation (same construction as its 'all' table and, by two periods, its M2era table,
without the leave-one-out step). Item 14: two-sample proportion tests on the Watanabe (2026) fractions.
Reads *_Makuuchi.json and *_Juryo.json only. Events: a = Juryo -> not in the top two divisions next
tournament; b = maegashira -> not in Makuuchi next; c = Juryo -> Makuuchi next. Positions in half-ranks
(Juryo from the bottom for a, from the top for c; maegashira from the bottom for b), capped at 40."""
import sys, os, json, glob, math, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_common import D

P = print
RX = re.compile(r"^(\w+) (\d+)(?: (East|West))?")
E = {}
for dv in ("Makuuchi", "Juryo"):
    for f in sorted(glob.glob(f"{D}/*_{dv}.json")):
        j = json.load(open(f))
        for s in ("east", "west"):
            for r in j.get(s) or []:
                m = RX.match(r["rank"])
                if not m: continue
                E.setdefault(j["bashoId"], {})[r["rikishiID"]] = dict(
                    div=dv, rn=m.group(1), slot=(int(m.group(2)) - 1) * 2 + (m.group(3) == "West"),
                    w=sum(x["result"] in ("win", "fusen win") for x in (r.get("record") or [])))
bashos = sorted(b for b in E if E[b]); nxt = dict(zip(bashos, bashos[1:]))
KER = {0: 1.0, 1: .5, -1: .5, 2: .25, -2: .25}; PM = 40
obs = {e: [] for e in "abc"}
for b in bashos:
    if b < "196001" or b not in nxt: continue
    R = E[b]; N = E[nxt[b]]
    jur = [e["slot"] for e in R.values() if e["rn"] == "Juryo"]; mae = [e["slot"] for e in R.values() if e["rn"] == "Maegashira"]
    for i, e in R.items():
        n = N.get(i); era = 0 if b <= "201101" else 1; w = min(e["w"], 15)
        if e["rn"] == "Juryo":
            obs["a"].append((era, min(max(jur) - e["slot"], PM), w, float(n is None)))
            obs["c"].append((era, min(e["slot"], PM), w, float(n is not None and n["div"] == "Makuuchi")))
        elif e["rn"] == "Maegashira":
            obs["b"].append((era, min(max(mae) - e["slot"], PM), w, float(n is None or n["div"] != "Makuuchi")))
SIGN = {"a": -1, "b": -1, "c": +1}  # expected direction of the probability as final wins increase


def table(rows):
    N = np.zeros((PM + 1, 16)); Ev = np.zeros((PM + 1, 16))
    for _, p, w, y in rows: N[p, w] += 1; Ev[p, w] += y
    Ns = np.zeros_like(N); Es = np.zeros_like(Ev)
    for d, k in KER.items():
        lo, hi = max(0, -d), min(PM + 1, PM + 1 - d)
        Ns[lo:hi] += k * N[lo + d:hi + d]; Es[lo:hi] += k * Ev[lo + d:hi + d]
    prior = (Ev.sum(0) + .5) / (N.sum(0) + 1)
    return (Es + prior[None]) / (Ns + 1), N


P("== (4) Monotonicity of the smoothed tables in final wins ==")
P("   adjacent pairs (position, w) -> (position, w+1) with at least one observation in both raw cells;")
P("   'reversed' = probability moves against the expected direction by more than 0.001;")
P("   weighted share = share of observations (wrestler-tournaments at w or w+1) attached to reversed pairs.")
for lab, g in (("all years (table of the main section-9 fit)", None), ("to 2011/01 (M2era, period 1)", 0), ("2011/05- (M2era, period 2)", 1)):
    for e in "abc":
        rows = [r for r in obs[e] if g is None or r[0] == g]
        T, N = table(rows)
        pairs = rev = 0; wsum = wrev = 0.0; big = 0
        for p in range(PM + 1):
            for w in range(15):
                if N[p, w] < 1 or N[p, w + 1] < 1: continue
                diff = SIGN[e] * (T[p, w + 1] - T[p, w]); pairs += 1; ww = N[p, w] + N[p, w + 1]; wsum += ww
                if diff < -0.001: rev += 1; wrev += ww
                if diff < -0.05: big += 1
        P(f"  {lab}, event {e}: pairs {pairs}, reversed {rev} ({100*rev/pairs:.1f}%), weighted {100*wrev/wsum:.1f}%, reversed by more than 0.05: {big}")

P("\n== (14) Two-sample proportion tests, Watanabe (2026) fractions 51/87 (2000-2010) vs 61/118 (2011-2025) ==")
def ztest(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2; pp = (x1 + x2) / (n1 + n2)
    zp = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    zu = (p1 - p2) / math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    pv = lambda z: math.erfc(abs(z) / math.sqrt(2))
    return zp, pv(zp), zu, pv(zu)
for a in ((51, 87, 61, 118), (113, 156, 51, 87), (51, 74, 61, 96)):
    zp, pp, zu, pu = ztest(*a)
    P(f"  {a[0]}/{a[1]} vs {a[2]}/{a[3]}: pooled z={zp:.4f} p={pp:.4f}; unpooled z={zu:.4f} p={pu:.4f}")
P(f"  181/227 = {100*181/227:.2f}%")
