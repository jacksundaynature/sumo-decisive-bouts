"""Shared definitions for the extra3_*.py scripts (version 2). Uses the loader and candidate definitions of extra2_common.py.
Birth dates are read from rikishi_info.json in the project root (built by scripts/promotion/fetch_rikishi.py; not in the
repository). Nothing individual (names, single ages, single tenures) is printed by the extra3 scripts."""
import json, os, datetime
import numpy as np
from scipy import stats
from extra2_common import ROOT, load, make_cat, yokozuna_candidates, ozeki_candidates, post6, holm

INFO_PATH = os.path.join(ROOT, "rikishi_info.json")   # built at the repository root by scripts/promotion/fetch_rikishi.py; not published
INFO = {int(k): v for k, v in json.load(open(INFO_PATH)).items()}
LAST = {}   # exceedance count b and number of permutations B of the last permutation test, for the test ledger


def age_month(i, b):
    """First implementation (age.py): years + months/12 + (15 - day)/365.25 at day 15 of the tournament month."""
    d = (INFO.get(i) or {}).get("birthDate")
    if not d: return None
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:10])
    return (b // 100 - y) + (b % 100 - m) / 12 + (15 - dd) / 365.25


def age_exact(i, b):
    """Independent implementation (indep_ijk.py): completed years + elapsed fraction between birthdays, at day 15."""
    v = (INFO.get(i) or {}).get("birthDate")
    if not v: return None
    bd = datetime.date.fromisoformat(v[:10]); d = datetime.date(b // 100, b % 100, 15)
    yrs = d.year - bd.year - ((d.month, d.day) < (bd.month, bd.day))
    def shift(n):
        try: return bd.replace(year=bd.year + n)
        except ValueError: return datetime.date(bd.year + n, 3, 1)
    last, nxt = shift(yrs), shift(yrs + 1)
    return yrs + (d - last).days / (nxt - last).days


def setup():
    M, bs, Y = load(keep_rec=True); cat = make_cat(M, Y); pos = {b: k for k, b in enumerate(bs)}
    C = yokozuna_candidates(M, bs, Y, cat); OC = ozeki_candidates(M, bs, Y)
    last = bs[-1]
    for c in C:
        c["typ"] = c["c1"] + c["c2"]; c["tot"] = c["w1"] + c["w2"]; c["late"] = int(c["n"] > 198801)
        c["age"] = age_month(c["i"], c["q"]); c["agex"] = age_exact(c["i"], c["q"])
        if c["prom"]:
            yb = [b for b in bs[pos[c["n"]]:] if c["i"] in M[b] and M[b][c["i"]]["rank"] == "Yokozuna"]
            c["ten"] = len(yb); c["act"] = int(yb[-1] == last); c["yu"] = sum(Y.get(b) == c["i"] for b in yb)
            c["w6"] = post6(M, bs, pos, c["i"], c["n"]); c["yb"] = yb
    for c in OC:
        c["era4"] = 0 if c["n"] < 198001 else 1 if c["n"] < 200001 else 2 if c["n"] < 201201 else 3
        c["age"] = age_month(c["i"], c["q"]); c["agex"] = age_exact(c["i"], c["q"])
        if c["prom"]:
            i = c["i"]; fut = [b for b in bs[pos[c["n"]]:] if i in M[b]]; ob = []
            for b in fut:                                   # first ozeki tenure as in ozeki2.py
                if M[b][i]["rank"] == "Ozeki": ob.append(b)
                else: break
            c["ob"] = ob; c["ten"] = len(ob); c["act"] = int(len(ob) == len(fut) and bool(ob) and ob[-1] == last)
            c["yok"] = int(any(M[b][i]["rank"] == "Yokozuna" for b in fut)); c["mw"] = float(np.mean([M[b][i]["w"] for b in ob]))
            c["yu"] = sum(Y.get(b) == i for b in ob); c["w6"] = post6(M, bs, pos, i, c["n"])
            c["dem12"] = int(any(i in M[b] and M[b][i]["rank"] not in ("Ozeki", "Yokozuna") for b in bs[pos[c["n"]]:pos[c["n"]] + 12]))
            c["still_oz"] = int(i in M[last] and M[last][i]["rank"] == "Ozeki")
    return M, bs, Y, pos, C, OC


def perm_groups(vals, grp, B, rng):
    """Permutation p for differences among k groups: statistic = between-group sum of squares (equivalent to F for fixed n).
    For k = 2 this is the two-sided test of a difference in means. Unit = one value per wrestler."""
    v = np.asarray(vals, float); g = np.asarray(grp); labs = np.unique(g)
    def ss(gg): return sum((gg == l).sum() * (v[gg == l].mean() - v.mean()) ** 2 for l in labs)
    obs = ss(g); cnt = sum(ss(rng.permutation(g)) >= obs - 1e-12 for _ in range(B))
    LAST.update(b=int(cnt), B=B)
    return (cnt + 1) / (B + 1)


def perm_spear(x, y, B, rng):
    rx = stats.rankdata(x); ry = stats.rankdata(y); rho = np.corrcoef(rx, ry)[0, 1]
    cnt = sum(abs(np.corrcoef(rx, rng.permutation(ry))[0, 1]) >= abs(rho) - 1e-12 for _ in range(B))
    LAST.update(b=int(cnt), B=B)
    return rho, (cnt + 1) / (B + 1)


def cnt(k, n):
    """Disclosure rule for counts of an attribute in a group: k <= 2 is shown as '<=2', n - k <= 2 as '>=n-2'."""
    return f"<=2/{n}" if k <= 2 else f">={n - 2}/{n}" if n - k <= 2 else f"{k}/{n}"


def exact_ranksum_two_sided(x, sel):
    """Exact two-sided permutation p for the sum of mid-ranks of the selected units (ties kept as mid-ranks):
    P(|S - E S| >= |s_obs - E S|) over all subsets of the same size. Equivalent to the two-sided rank-correlation test
    of x with a binary variable. Dynamic programming over doubled mid-ranks; exact integer counts."""
    r2 = [int(round(2 * v)) for v in stats.rankdata(x)]; k = int(sum(sel)); n = len(r2)
    obs = sum(r for r, s in zip(r2, sel) if s)
    dp = [dict() for _ in range(k + 1)]; dp[0][0] = 1
    for r in r2:
        for j in range(min(k, n) - 1, -1, -1):
            for t, c in dp[j].items(): dp[j + 1][t + r] = dp[j + 1].get(t + r, 0) + c
    tot = sum(dp[k].values()); mu2 = k * sum(r2) / n
    hit = sum(c for t, c in dp[k].items() if abs(t - mu2) >= abs(obs - mu2) - 1e-9)
    return hit / tot, hit, tot


def logrank_k(t, e, g):
    """k-group log-rank test (chi-square with k-1 df)."""
    t = np.asarray(t, float); e = np.asarray(e, int); g = np.asarray(g); labs = list(np.unique(g)); k = len(labs)
    O = np.zeros(k); E = np.zeros(k); V = np.zeros((k, k))
    for u in np.unique(t[e == 1]):
        at = t >= u; n = at.sum(); d = ((t == u) & (e == 1)).sum()
        nj = np.array([(at & (g == l)).sum() for l in labs]); dj = np.array([((t == u) & (e == 1) & (g == l)).sum() for l in labs])
        O += dj; E += d * nj / n
        if n > 1: V += d * (n - d) / (n - 1) * (np.diag(nj / n) - np.outer(nj / n, nj / n))
    z = (O - E)[:-1]; chi = float(z @ np.linalg.pinv(V[:-1, :-1]) @ z)
    return chi, float(stats.chi2.sf(chi, k - 1))


def km_median(t, e):
    t = np.asarray(t, float); e = np.asarray(e, int); S = 1.0
    for u in np.unique(t[e == 1]):
        S *= 1 - ((t == u) & (e == 1)).sum() / (t >= u).sum()
        if S <= 0.5: return u
    return float("nan")


def detectable(a, b):
    """Normal-approximation difference detectable with 80% power at two-sided 0.05: 2.80 sqrt(sA^2/nA + sB^2/nB)."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    return 2.80 * np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
