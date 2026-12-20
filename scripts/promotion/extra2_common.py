"""Shared loader for the extra2_*.py scripts (same definitions as yokozuna.py / yokozuna2.py / ozeki.py).
Reads only the Makuuchi files of data/ and the yusho lists of data_basho/. No wrestler names are read or printed.

Project root: the environment variable SUMO_ROOT if set; otherwise the first folder, going up from this file's folder,
that contains both data/ and data_basho/ (so the scripts run unchanged from paper2/ or from scripts/promotion/)."""
import json, glob, os, collections
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))


def find_root():
    if os.environ.get("SUMO_ROOT"): return os.path.abspath(os.environ["SUMO_ROOT"])
    d = H
    while True:
        if os.path.isdir(os.path.join(d, "data")) and os.path.isdir(os.path.join(d, "data_basho")): return d
        up = os.path.dirname(d)
        if up == d: raise SystemExit("data/ and data_basho/ not found above " + H + "; set SUMO_ROOT")
        d = up


ROOT = find_root()
DATA = os.path.join(ROOT, "data")
DATA_BASHO = os.path.join(ROOT, "data_basho")
WIN = ("win", "fusen win"); LOS = ("loss", "fusen loss")


def find_output(name):
    """First implementation's outputs: outputs/promotion/ in the repository layout, the project root in the working layout."""
    for d in (os.path.join(ROOT, "outputs", "promotion"), ROOT):
        if os.path.exists(os.path.join(d, name)): return os.path.join(d, name)
    raise SystemExit(name + " not found")


def load(keep_rec=False):
    M = {}
    for f in sorted(glob.glob(os.path.join(DATA, "*_Makuuchi.json"))):
        j = json.load(open(f)); b = int(os.path.basename(f)[:6]); M[b] = {}
        for s in ("east", "west"):
            for r in j.get(s) or []:
                rec = r.get("record") or []
                d = dict(rank=r["rank"].split()[0],
                         w=sum(x["result"] in WIN for x in rec),
                         l=sum(x["result"] in LOS for x in rec),
                         ab=sum(x["result"] in ("absent", "fusen loss") for x in rec),
                         agg=r.get("wins"))
                if keep_rec: d["rec"] = [(x["result"], x.get("opponentID")) for x in rec]
                M[b][r["rikishiID"]] = d
    bs = [b for b in sorted(M) if M[b]]          # empty rosters (1958/01, 2011/03, 2020/05) are skipped
    Y = {}
    for f in glob.glob(os.path.join(DATA_BASHO, "*.json")):
        j = json.load(open(f)); y = [x["rikishiId"] for x in (j.get("yusho") or []) if x["type"] == "Makuuchi"]
        if len(y) == 1: Y[int(os.path.basename(f)[:6])] = y[0]
    return M, bs, Y


def make_cat(M, Y):
    def cat(b, i):
        """Y yusho / D tied on most wins without the yusho / J most wins among all but the yusho winner / X other"""
        best = max(v["w"] for v in M[b].values()); w = M[b][i]["w"]
        if Y.get(b) == i: return "Y"
        if w == best: return "D"
        return "J" if w == max(v["w"] for k, v in M[b].items() if k != Y.get(b)) else "X"
    return cat


def yokozuna_candidates(M, bs, Y, cat):
    """Candidate = ozeki in q and in the previous tournament p (in the data), on the banzuke of the next tournament n;
    q >= 1960/01 and the yusho of p and q known. prom = yokozuna in n."""
    C = []
    for p, q, n in zip(bs, bs[1:], bs[2:]):
        if q < 196001 or p not in Y or q not in Y: continue
        for i, v in M[q].items():
            if v["rank"] == "Ozeki" and i in M[p] and M[p][i]["rank"] == "Ozeki" and i in M[n]:
                C.append(dict(p=p, q=q, n=n, i=i, w1=M[p][i]["w"], w2=v["w"], c1=cat(p, i), c2=cat(q, i),
                              prom=int(M[n][i]["rank"] == "Yokozuna")))
    return C


SAN = ("Sekiwake", "Komusubi")


def ozeki_candidates(M, bs, Y):
    """Same definition as ozeki.py: sekiwake/komusubi in q (q >= 1960/01), Makuuchi in a and p, on the roster of n,
    never ozeki or yokozuna before q. prom = ozeki in n."""
    OC = []
    for k in range(2, len(bs) - 1):
        a, p, q, n = bs[k - 2], bs[k - 1], bs[k], bs[k + 1]
        if q < 196001: continue
        for i, v in M[q].items():
            if v["rank"] not in SAN or i not in M[n] or i not in M[p] or i not in M[a]: continue
            if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k]): continue
            w = (M[a][i]["w"], M[p][i]["w"], v["w"])
            OC.append(dict(a=a, p=p, q=q, n=n, i=i, w=w, tot=sum(w), wq=v["w"], minw=min(w),
                           san3=int(M[a][i]["rank"] in SAN and M[p][i]["rank"] in SAN),
                           prom=int(M[n][i]["rank"] == "Ozeki")))
    return OC


def post6(M, bs, pos, i, n):
    """Mean wins over the six tournaments n..n+5 (off the Makuuchi roster = 0); None if fewer than six remain."""
    B = bs[pos[n]:pos[n] + 6]
    return sum(M[b][i]["w"] if i in M[b] else 0 for b in B) / 6 if len(B) == 6 else None


# ---------- wrestler-clustered inference ----------
def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda k: ps[k]); adj = [0.0] * m; run = 0.0
    for r, k in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[k])); adj[k] = run
    return adj


def cr_diff(vals, grp, cl):
    """Difference in means (grp==1 minus grp==0) as the OLS slope on a group indicator, with a CR1 cluster-robust
    standard error (clusters = wrestlers; a wrestler may contribute to both groups) and a t reference with G-1 df.
    Returns (difference, se, two-sided p, number of clusters)."""
    from scipy import stats
    v = np.asarray(vals, float); g = np.asarray(grp, float); cl = np.asarray(cl)
    X = np.c_[np.ones(len(v)), g]; XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ v; e = v - X @ b
    meat = np.zeros((2, 2)); U = np.unique(cl)
    for c in U:
        s = X[cl == c].T @ e[cl == c]; meat += np.outer(s, s)
    G = len(U); n, k = X.shape
    V = XtXi @ meat @ XtXi * (G / (G - 1)) * ((n - 1) / (n - k))
    se = float(np.sqrt(V[1, 1])); t = b[1] / se if se > 0 else float("nan")
    return float(b[1]), se, float(2 * stats.t.sf(abs(t), G - 1)), G


def cluster_boot(vals, grp, cl, B, rng, stat=None):
    """Percentile interval of a two-group statistic, resampling wrestlers with replacement and keeping all of each
    wrestler's records in both groups (group overlap preserved). Default statistic: difference in record-level means.
    Returns (lo, hi, retained replicates, replicates with an empty group)."""
    v = np.asarray(vals, float); g = np.asarray(grp, int); cl = np.asarray(cl)
    U = np.unique(cl); idx = {c: np.where(cl == c)[0] for c in U}
    stat = stat or (lambda vv, gg: vv[gg == 1].mean() - vv[gg == 0].mean())
    out = []; empty = 0
    for _ in range(B):
        ii = np.concatenate([idx[c] for c in rng.choice(U, len(U), replace=True)])
        if g[ii].min() == g[ii].max(): empty += 1; continue
        out.append(stat(v[ii], g[ii]))
    lo, hi = np.percentile(out, [2.5, 97.5])
    return float(lo), float(hi), len(out), empty
