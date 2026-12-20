"""Response to ANS-304, item 9: reconstruction check of the age statistics in the revised public outputs.
Attacker model (deliberately strong): every promotion and candidate record, the dates, types, totals, tenures, championships,
first-tenure mean wins and later promotions of every promoted wrestler are known (version-1 outputs and the public results);
the ages of all non-promoted candidates who never were promoted are known exactly; only the ages of the promoted wrestlers
(29 yokozuna promotions and 67 ozeki promotions, one unknown birth date per wrestler) are unknown.
Published constraints used: every age mean, age-band count and age-band outcome summary printed in result_age.txt,
extra3_age.txt and out_ijk.txt, at its printed precision (function stats below; 35 summaries). Not used: rank correlations,
regression coefficients, standard deviations and slopes (continuous summaries of the whole sample).
Method: every printed summary is a linear condition on the unknown ages once each record's age band is fixed, so the set of
age vectors compatible with the publication is described exactly by a mixed-integer linear system (ages continuous, one 0/1
indicator per record and band; printed values are replaced by their rounding intervals, shrunk by 1e-9). Search for witnesses:
the solver (HiGHS) is given the system with the ages and band indicators of all wrestlers fixed at their true values except
two (every pair of wrestlers) or a random set of 24 (containing a wrestler with a record not yet moved), and looks for a
compatible solution that moves records of the free wrestlers out of their true bands. Every solution found is compatible with
all printed summaries, so a record moved in some solution is shown not to be forced. Records never moved are not thereby
proven forced (a larger exchange might move them); their number is reported.
Option: DISC_MW_DECIMALS=2 DISC_POOLED=1 adds the mean wins by ozeki age band at two decimals, as printed in the draft
(the revised outputs print none). Only counts are printed."""
import collections, sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "public", "scripts_promotion")]   # repository layout: scripts/promotion; working copy: paper2
from extra3_common import setup

M, bs, Y, pos, C, OC = setup()
YP = [c for c in C if c["prom"]]; OP = [c for c in OC if c["prom"]]
persons = sorted({c["i"] for c in YP} | {c["i"] for c in OP}); idx = {i: k for k, i in enumerate(persons)}
ref = {}
for c in OP: ref[c["i"]] = c["q"]
for c in YP: ref.setdefault(c["i"], c["q"])
def months(b): return (b // 100) * 12 + b % 100
def ofs(c): return (months(c["q"]) - months(ref[c["i"]])) / 12          # age at the record minus age at the reference record
a0 = np.zeros(len(persons))
for c in C + OC:
    if c["i"] in idx and c["q"] == ref[c["i"]]: a0[idx[c["i"]]] = c["age"]


class Rec:
    """Ages of a list of records: from the state for promoted wrestlers, fixed otherwise."""
    def __init__(self, R):
        self.k = np.array([idx.get(c["i"], -1) for c in R]); self.o = np.array([ofs(c) if c["i"] in idx else 0.0 for c in R])
        self.fix = np.array([c["age"] for c in R]); self.var = self.k >= 0
    def ages(self, a): return np.where(self.var, a[np.maximum(self.k, 0)] + self.o, self.fix)


def band(x, cuts): return sum((x >= t).astype(int) for t in cuts)
def f1(v): return f"{np.mean(v):.1f}" if len(v) else "-"
def ytype(c): return "YY" if c["typ"] == "YY" else "Y-other" if "Y" in c["typ"] else "noY"

MWD = int(os.environ.get("DISC_MW_DECIMALS", "0")); POOLED = os.environ.get("DISC_POOLED", "0") == "1"   # the outputs print no mean wins by age band
print("mean wins by ozeki age band: " + (f"{MWD} decimals" + (" (person mean and pooled)" if POOLED else " (person mean only)") if MWD else "not printed in the outputs, not used"))
rY = Rec(YP); rO = Rec(OP)
GB = [c for c in C if c["tot"] >= 25 and c["c2"] in "YDJ" and c["typ"] != "YY"]; rGB = Rec(GB)
OB = [c for c in OC if 30 <= c["tot"] <= 33 and c["san3"]]; rOB = Rec(OB)
gbP = np.array([c["prom"] for c in GB]); gbL = np.array([c["late"] for c in GB]); obP = np.array([c["prom"] for c in OB])
def wl(R):
    g = collections.defaultdict(list)
    for k, c in enumerate(R): g[c["i"]].append(k)
    return list(g.values()), np.array([any(R[k]["prom"] for k in v) for v in g.values()])
gbW, gbWP = wl(GB); gbWe, gbWeP = wl([c for c in GB if not c["late"]]); obW, obWP = wl(OB)
gbE = np.array([not c["late"] for c in GB])
yLate = np.array([c["late"] for c in YP]); yT = np.array([ytype(c) for c in YP])
oEra = np.array([c["era4"] for c in OP]); oTot = np.array([c["tot"] for c in OP]); oY = np.array([c["yok"] for c in OP])
oMW = np.array([c["mw"] for c in OP]); oTen = np.array([c["ten"] for c in OP])


def stats(a):
    s = []
    y = rY.ages(a); s.append(f1(y)); s += [f1(y[yLate == e]) for e in (0, 1)] + [f1(y[yT == t]) for t in ("YY", "Y-other", "noY")]
    by = band(y, (25, 28)); s.append(tuple(np.bincount(by, minlength=3)))
    g = rGB.ages(a); bg = band(g, (25, 28, 30))
    s.append(tuple((int(((bg == k) & (gbP == 1)).sum()), int((bg == k).sum())) for k in range(4)))
    for sel in (np.ones(len(GB), bool), gbE):                                         # record level, both groups >= 5
        s += [f1(g[sel & (gbP == 1)]), f1(g[sel & (gbP == 0)])]
    ge = g[gbE]
    for W, P, v in ((gbW, gbWP, g), (gbWe, gbWeP, ge)):                                # wrestler level
        m = np.array([v[k].mean() for k in W]); s += [f1(m[P]), f1(m[~P])]
    o = rO.ages(a); s.append(f1(o)); s += [f1(o[oEra == e]) for e in range(4)]
    s += [f1(o[oTot <= 32]), f1(o[oTot == 33]), f1(o[oTot >= 34])]
    bo = band(o, (23, 25, 27))
    for k in range(4):
        z = bo == k
        mwp = f"{oMW[z].mean():.{MWD}f}" if z.any() and MWD > 0 else "-"
        mwq = f"{(oMW[z] * oTen[z]).sum() / oTen[z].sum():.{MWD}f}" if z.any() and MWD > 0 and POOLED else "-"
        s.append((int(z.sum()), int(oY[z].sum()), mwp, mwq))
    s += [f1(o[oY == 1]), f1(o[oY == 0])]
    b = rOB.ages(a); bb = band(b, (23, 25, 27, 29))
    s.append(tuple((int(((bb == k) & (obP == 1)).sum()), int((bb == k).sum())) for k in range(5)))
    s += [f1(b[obP == 1]), f1(b[obP == 0])]
    m = np.array([b[k].mean() for k in obW]); s += [f1(m[obWP]), f1(m[~obWP])]
    return s


target = stats(a0)
print(f"unknown ages: {len(persons)} wrestlers (29 yokozuna promotions, 67 ozeki promotions); printed summaries used: {len(target)}")

# ---------- exact formulation: mixed-integer feasibility (HiGHS through scipy.optimize.milp) ----------
from scipy.optimize import milp, LinearConstraint, Bounds
NP_ = len(persons); EPS = 1e-6; BIG = 40.0
sets = [("Y", YP, rY, (25, 28)), ("O", OP, rO, (23, 25, 27)), ("GB", GB, rGB, (25, 28, 30)), ("OB", OB, rOB, (23, 25, 27, 29))]
zcol = {}; ncol = NP_
for nm, R, r, cuts in sets:
    for j in range(len(R)):
        if r.var[j]:
            for k in range(len(cuts) + 1): zcol[(nm, j, k)] = ncol; ncol += 1
rows, lo, hi = [], [], []
def add(coef, l, h):
    v = np.zeros(ncol)
    for c, x in coef: v[c] += x
    rows.append(v); lo.append(l); hi.append(h)
def iv(t, d):                       # interval of values printed as t with d decimals (shrunk slightly: conservative)
    x = float(t); w = 0.5 * 10 ** -d; return x - w + 1e-9, x + w - 1e-9
for nm, R, r, cuts in sets:         # band indicators
    edges = [-BIG] + list(cuts) + [BIG]
    for j in range(len(R)):
        if not r.var[j]: continue
        p = r.k[j]; o = r.o[j]; zs = [zcol[(nm, j, k)] for k in range(len(cuts) + 1)]
        add([(z, 1) for z in zs], 1, 1)
        for k, z in enumerate(zs):
            if k > 0: add([(p, 1), (z, -BIG * 2)], edges[k] - o - BIG * 2, np.inf)          # a + o >= cut_k when z = 1
            if k < len(cuts): add([(p, 1), (z, BIG * 2)], -np.inf, edges[k + 1] - EPS - o + BIG * 2)
def band_terms(nm, R, r, cuts, k, w=None):
    """linear terms and constant of sum over records in band k of weight w"""
    terms, const = [], 0.0
    for j in range(len(R)):
        ww = 1.0 if w is None else w[j]
        if r.var[j]: terms.append((zcol[(nm, j, k)], ww))
        elif band(np.array([r.fix[j]]), cuts)[0] == k: const += ww
    return terms, const
def mean_terms(r, sel):
    terms, const = [], 0.0
    for j in np.where(sel)[0]:
        if r.var[j]: terms.append((r.k[j], 1.0)); const += r.o[j]
        else: const += r.fix[j]
    return terms, const, int(sel.sum())
def add_mean(r, sel, t):
    if t == "-": return
    terms, const, n = mean_terms(r, sel); l, h = iv(t, 1); add(terms, l * n - const, h * n - const)
def add_wmean(r, W, P, t):          # mean over wrestlers in P of the wrestler mean of records W[w]
    if t == "-": return
    terms, const = [], 0.0; n = int(P.sum())
    for w, recs in enumerate(W):
        if not P[w]: continue
        for j in recs:
            if r.var[j]: terms.append((r.k[j], 1.0 / len(recs))); const += r.o[j] / len(recs)
            else: const += r.fix[j] / len(recs)
    l, h = iv(t, 1); add(terms, l * n - const, h * n - const)

T = iter(target)
add_mean(rY, np.ones(len(YP), bool), next(T)); add_mean(rY, yLate == 0, next(T)); add_mean(rY, yLate == 1, next(T))
for t_ in ("YY", "Y-other", "noY"): add_mean(rY, yT == t_, next(T))
cnts = next(T)
for k in range(3): tm, c = band_terms("Y", YP, rY, (25, 28), k); add(tm, cnts[k] - c, cnts[k] - c)
gbc = next(T)
for k in range(4):
    tm, c = band_terms("GB", GB, rGB, (25, 28, 30), k); add(tm, gbc[k][1] - c, gbc[k][1] - c)
    tm, c = band_terms("GB", GB, rGB, (25, 28, 30), k, w=gbP.astype(float)); add(tm, gbc[k][0] - c, gbc[k][0] - c)
allGB = np.ones(len(GB), bool)
add_mean(rGB, allGB & (gbP == 1), next(T)); add_mean(rGB, allGB & (gbP == 0), next(T))
add_mean(rGB, gbE & (gbP == 1), next(T)); add_mean(rGB, gbE & (gbP == 0), next(T))
add_wmean(rGB, gbW, gbWP, next(T)); add_wmean(rGB, gbW, ~gbWP, next(T))
ei = np.where(gbE)[0]; gbWe_full = [[ei[j] for j in w] for w in gbWe]
add_wmean(rGB, gbWe_full, gbWeP, next(T)); add_wmean(rGB, gbWe_full, ~gbWeP, next(T))
add_mean(rO, np.ones(len(OP), bool), next(T))
for e in range(4): add_mean(rO, oEra == e, next(T))
add_mean(rO, oTot <= 32, next(T)); add_mean(rO, oTot == 33, next(T)); add_mean(rO, oTot >= 34, next(T))
for k in range(4):
    n_, ny, mwp, mwq = next(T)
    tm, c = band_terms("O", OP, rO, (23, 25, 27), k); add(tm, n_ - c, n_ - c)
    tm, c = band_terms("O", OP, rO, (23, 25, 27), k, w=oY.astype(float)); add(tm, ny - c, ny - c)
    if mwp != "-":
        l, h = iv(mwp, MWD); tm, c = band_terms("O", OP, rO, (23, 25, 27), k, w=oMW); add(tm, l * n_ - c, h * n_ - c)
    if mwq != "-":
        l, h = iv(mwq, MWD)          # pooled (tournament-weighted) mean: sum z (mw - l) ten >= 0 and sum z (mw - h) ten <= 0
        tm1, _ = band_terms("O", OP, rO, (23, 25, 27), k, w=oMW * oTen - l * oTen); add(tm1, 0, np.inf)
        tm2, _ = band_terms("O", OP, rO, (23, 25, 27), k, w=oMW * oTen - h * oTen); add(tm2, -np.inf, 0)
add_mean(rO, oY == 1, next(T)); add_mean(rO, oY == 0, next(T))
obc = next(T)
for k in range(5):
    tm, c = band_terms("OB", OB, rOB, (23, 25, 27, 29), k); add(tm, obc[k][1] - c, obc[k][1] - c)
    tm, c = band_terms("OB", OB, rOB, (23, 25, 27, 29), k, w=obP.astype(float)); add(tm, obc[k][0] - c, obc[k][0] - c)
add_mean(rOB, obP == 1, next(T)); add_mean(rOB, obP == 0, next(T))
add_wmean(rOB, obW, obWP, next(T)); add_wmean(rOB, obW, ~obWP, next(T))
assert next(T, None) is None
A = np.array(rows); LO = np.array(lo); HI = np.array(hi)
integ = np.zeros(ncol); integ[NP_:] = 1
lb = np.r_[np.full(NP_, 16.0), np.zeros(ncol - NP_)]; ub = np.r_[np.full(NP_, 40.0), np.ones(ncol - NP_)]
x0 = np.zeros(ncol); x0[:NP_] = a0
for nm, R, r, cuts in sets:
    bb = band(r.ages(a0), cuts)
    for j in range(len(R)):
        if r.var[j]: x0[zcol[(nm, j, bb[j])]] = 1
viol = np.maximum(LO - A @ x0, 0).max(), np.maximum(A @ x0 - HI, 0).max()
print(f"variables: {NP_} ages and {ncol - NP_} band indicators; linear constraints: {len(rows)}; true state satisfies them: {max(viol) < 1e-6}")
true_band = {key: x0[c] for key, c in zcol.items()}
varied = set(); solved = 0; found = 0
recs_of = collections.defaultdict(list)            # person -> indicator columns of all its records
for key, c in zcol.items():
    nm, j, k = key; R, r = {"Y": (YP, rY), "O": (OP, rO), "GB": (GB, rGB), "OB": (OB, rOB)}[nm]
    recs_of[int(r.k[j])].append(c)
def solve_free(free):
    """feasibility with the band indicators of the persons in `free` left free and all others fixed at their true values"""
    l2 = lb.copy(); u2 = ub.copy()
    for key, c in zcol.items():
        if true_band[key] == 1: l2[c] = 1
        else: u2[c] = 0
    for p in free:
        l2[p], u2[p] = 16.0, 40.0
        for c in recs_of[p]: l2[c], u2[c] = 0, 1
    cobj = np.zeros(ncol)
    for p in free:
        for c in recs_of[p]:
            if x0[c] == 1: cobj[c] = 1.0                  # prefer moving out of the true bands
    return milp(cobj, constraints=LinearConstraint(A, LO, HI), integrality=integ, bounds=Bounds(l2, u2), options={"time_limit": 300})
def take(res):
    global found
    if res.x is None: return 0
    n0 = len(varied)
    for key, c in zcol.items():
        if res.x[c] > 0.5 and true_band[key] == 0: varied.add(key[:2])
    found += len(varied) > n0
    return len(varied) - n0
def moved_persons():
    out = set()
    for (nm, j) in varied:
        R, r = {"Y": (YP, rY), "O": (OP, rO), "GB": (GB, rGB), "OB": (OB, rOB)}[nm]; out.add(int(r.k[j]))
    return out
# phase 1: pairs of wrestlers; phase 2: triples containing a wrestler none of whose promotion-record bands moved yet
import itertools
for p, q in itertools.combinations(range(NP_), 2):
    res = solve_free([p, q]); solved += 1; take(res)
print(f"   phase 1 (pairs): problems {solved}; solutions that moved a record {found}", flush=True)
rng = np.random.default_rng(20261228); GROUP = int(os.environ.get("DISC_GROUP", "24"))
def unmoved_keys(): return [(nm, j) for nm, R, r, cuts in sets for j in range(len(R)) if r.var[j] and (nm, j) not in varied]
for _ in range(int(os.environ.get("DISC_TRIPLES", "1000"))):
    um = unmoved_keys()
    if not um: break
    nm, j = um[rng.integers(len(um))]; R, r = {"Y": (YP, rY), "O": (OP, rO), "GB": (GB, rGB), "OB": (OB, rOB)}[nm]
    p = int(r.k[j]); others = [x for x in range(NP_) if x != p]; extra = rng.choice(others, GROUP - 1, replace=False)
    res = solve_free([p] + [int(x) for x in extra]); solved += 1; take(res)
print(f"   phase 2 (random sets of {GROUP} wrestlers containing one with a record not yet moved): problems {solved}; solutions that moved a record {found}", flush=True)
print(f"mixed-integer problems solved: {solved}")
for lab, nm, R, r in (("yokozuna promotion records (bands <25 / 25-27 / 28+)", "Y", YP, rY), ("ozeki promotion records (bands <23 / 23-24 / 25-26 / 27+)", "O", OP, rO),
                      ("yokozuna boundary records of promoted wrestlers (bands <25 / 25-27 / 28-29 / 30+)", "GB", GB, rGB),
                      ("ozeki boundary records of promoted wrestlers (bands <23 / 23-24 / 25-26 / 27-28 / 29+)", "OB", OB, rOB)):
    v = [j for j in range(len(R)) if r.var[j]]
    print(f"   {lab}: records {len(v)}; another band compatible with every printed summary {sum((nm, j) in varied for j in v)}; not moved {len(v) - sum((nm, j) in varied for j in v)}")
