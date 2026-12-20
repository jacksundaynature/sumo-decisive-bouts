"""Shared code for extra_home_*.py (AMR-2026-017, hometown tournaments).

Bouts, Elo expectations and residuals are those of the first implementation (hometown.py): the functions load() and
views() of analyze4.py, Makuuchi and Juryo, K = 12, bouts from 1960/01. The project root is the environment variable
SUMO_ROOT if set, otherwise the first folder above this file that contains data/ and rikishi_info.json.
rikishi_info.json (birthplaces from sumo-api.com) is built by scripts/promotion/fetch_rikishi.py and is not published.
All functions return aggregates; no script prints a row for a single wrestler or bout."""
import os, json, collections, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def find_root():
    if os.environ.get("SUMO_ROOT"):
        return os.path.abspath(os.environ["SUMO_ROOT"])
    d = HERE
    while True:
        if os.path.isdir(os.path.join(d, "data")) and os.path.isfile(os.path.join(d, "rikishi_info.json")):
            return d
        up = os.path.dirname(d)
        if up == d:
            raise SystemExit("data/ and rikishi_info.json not found above " + HERE + "; set SUMO_ROOT")
        d = up


ROOT = find_root()
A4 = next(p for p in (os.path.join(HERE, "..", "analysis", "analyze4.py"), os.path.join(ROOT, "scripts", "analysis", "analyze4.py"),
                      os.path.join(ROOT, "analyze4.py")) if os.path.isfile(p))
NS = {"__file__": os.path.abspath(A4), "__name__": "analyze4_defs"}
exec(compile(open(A4).read().split("B3 = load(")[0], A4, "exec"), NS)
NS["D"] = os.path.join(ROOT, "data")          # read the data at the root whatever the location of analyze4.py
load, views, INIT = NS["load"], NS["views"], NS["INIT"]

INFO = {int(k): v for k, v in json.load(open(os.path.join(ROOT, "rikishi_info.json"))).items()}
PREFS = set("Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata "
            "Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane "
            "Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa".split())


def pref(i):
    """Registered birthplace as in hometown.py (the part before the first comma, suffix removed)."""
    return (INFO.get(i, {}).get("shusshin") or "?").split(",")[0].replace("-ken", "").replace("-fu", "").replace("-to", "").strip()


def japanese(i): return pref(i) in PREFS


VEN = {"01": "Tokyo", "05": "Tokyo", "09": "Tokyo", "03": "Osaka", "07": "Aichi", "11": "Fukuoka"}
EXC = {"202007": "Tokyo", "202011": "Tokyo", "202103": "Tokyo"}      # held in Tokyo instead of the usual venue
def nominal(bid): return VEN[str(bid)[4:6]]
def ven(bid): return EXC.get(str(bid), nominal(bid))
REGIONAL = ("Osaka", "Aichi", "Fukuoka")

# home definitions: prefecture -> home regional venue
REG = {"Kyushu": "Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima".split(),
       "Kinki": "Osaka Hyogo Kyoto Nara Wakayama Shiga".split(),
       "Tokai": "Aichi Gifu Mie Shizuoka".split(),
       "Kanto": "Tokyo Kanagawa Saitama Chiba Ibaraki Tochigi Gunma".split()}
P2R = {p: r for r, ps in REG.items() for p in ps}
R2V = {"Kinki": "Osaka", "Tokai": "Aichi", "Kyushu": "Fukuoka", "Kanto": "Tokyo"}
SEMI = {"Osaka": "Osaka Hyogo Kyoto Nara Wakayama".split(),                                   # Osaka and the prefectures bordering it
        "Aichi": "Aichi Mie Gifu Shizuoka Nagano Toyama Ishikawa Fukui".split(),              # local and 'semi-local' for the Nagoya tournament
        "Fukuoka": "Fukuoka Saga Kumamoto Oita".split(),                                      # Fukuoka and the prefectures bordering it
        "Tokyo": REG["Kanto"]}                                                                 # as in the region definition
P2S = {p: v for v, ps in SEMI.items() for p in ps}


def home_venue(i, defn):
    """The venue (Tokyo, Osaka, Aichi or Fukuoka) that is 'home' for wrestler i, or None."""
    p = pref(i)
    if defn == "pref": return p if p in ("Tokyo",) + REGIONAL else None
    if defn == "region": return R2V.get(P2R.get(p))
    if defn == "semi": return P2S.get(p)
    raise ValueError(defn)


def is_home(i, venue, defn): return venue is not None and home_venue(i, defn) == venue


def bout_sides(divs=("Makuuchi", "Juryo")):
    """List of bout-sides from 1960/01 (each bout twice): (bid, day, x, y, win, rec_x, rec_y, p_expected)."""
    B = load(divs)
    return B, views(B)


def within(V, defn, comparator, min_n=30, keep=lambda v: True, venue_of=ven, collect=False):
    """Within-wrestler difference (pp): mean residual at the home regional tournament minus mean residual at the other
    regional tournaments (comparator 'other') or at the Tokyo tournaments ('tokyo'); opponents not at home under the same
    definition; wrestlers with at least min_n bout-sides on each side. Returns arrays (d, n_home, n_comp) and, if collect,
    the residual lists per wrestler (for the heterogeneity checks; never printed)."""
    per = collections.defaultdict(lambda: ([], []))
    for v in V:
        if not keep(v): continue
        x, y = v[2], v[3]; hv = home_venue(x, defn)
        if hv not in REGIONAL: continue
        vn = venue_of(v[0])
        if is_home(y, vn, defn): continue
        r = v[4] - v[7]
        if vn == hv: per[x][0].append(r)
        elif (comparator == "other" and vn in REGIONAL) or (comparator == "tokyo" and vn == "Tokyo"): per[x][1].append(r)
    d, nh, nc, lists = [], [], [], []
    for x in sorted(per):
        h, c = per[x]
        if len(h) >= min_n and len(c) >= min_n:
            d.append(100 * (sum(h) / len(h) - sum(c) / len(c))); nh.append(len(h)); nc.append(len(c))
            if collect: lists.append((np.array(h), np.array(c)))
    out = (np.array(d), np.array(nh), np.array(nc))
    return out + ((lists,) if collect else ())


def summary(d, rng, nperm=20000):
    """mean, SE, number positive, sign-flip permutation p (two-sided, (b+1)/(B+1)) of within-wrestler differences."""
    n = len(d); m = d.mean(); se = d.std(ddof=1) / math.sqrt(n)
    flips = rng.choice([-1.0, 1.0], size=(nperm, n))
    b = int(np.sum(np.abs((flips * d).mean(1)) >= abs(m) - 1e-12))
    return dict(n=n, mean=m, se=se, pos=int((d > 0).sum()), b=b, B=nperm, p=(b + 1) / (nperm + 1))


def fmt(s): return (f"wrestlers {s['n']:4d}  mean {s['mean']:+.2f} pp  SE {s['se']:.2f}  95% [{s['mean']-1.96*s['se']:+.2f}, "
                    f"{s['mean']+1.96*s['se']:+.2f}]  positive {s['pos']}/{s['n']}  sign-flip p {s['p']:.3f} (b={s['b']}, B={s['B']})")


def pooled(rows):
    """Pooled mean residual (pp) with a wrestler-cluster standard error and normal two-sided p."""
    g = collections.defaultdict(lambda: [0.0, 0])
    for v in rows: g[v[2]][0] += v[4] - v[7]; g[v[2]][1] += 1
    S = np.array([a for a, _ in g.values()]); N = np.array([b for _, b in g.values()], float)
    n = N.sum(); m = S.sum() / n; G = len(S)
    if G < 2: return dict(n=int(n), wrestlers=G, mean=100 * m, se=float("nan"), p=float("nan"))
    se = math.sqrt(G / (G - 1) * ((S - m * N) ** 2).sum()) / n
    z = m / se; p = math.erfc(abs(z) / math.sqrt(2))
    return dict(n=int(n), wrestlers=G, mean=100 * m, se=100 * se, p=p)


# ---------------------------------------------------------------- schedule and Elo re-runs (revision, ANS-305)
def schedule(B):
    """All matched bouts in the order in which views() processes them (from 1958/01), as tuples
    (bid, day, a, b, a_won, initial rating of a, initial rating of b). Same matching rule as views()."""
    S = []
    for bid in sorted(B):
        R = B[bid]
        for d in range(15):
            for a in R:
                if R[a][3][d] in ("win", "loss") and R[a][4][d] in R and a < R[a][4][d] and R[R[a][4][d]][4][d] == a:
                    b = R[a][4][d]
                    S.append((bid, d + 1, a, b, R[a][3][d] == "win", INIT[R[a][0]], INIT[R[b][0]]))
    return S


def elo_run(S, outcome=None, update=None, K=12):
    """Sequential Elo over the schedule S. outcome[k] overrides the result of bout k (True = a wins);
    update(k) False means bout k does not change the ratings (its expectation is still computed).
    Returns the list of expected probabilities that a wins, one per bout of S."""
    E = {}; P = []
    for k, (bid, d, a, b, aw, ia, ib) in enumerate(S):
        if a not in E: E[a] = ia
        if b not in E: E[b] = ib
        p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400)); P.append(p)
        if update is None or update(k):
            y = aw if outcome is None else outcome[k]
            E[a] += K * (y - p); E[b] -= K * (y - p)
    return P


def sides_from(S, P, outcome=None, start=196001):
    """Bout-sides in the format of views(): (bid, day, x, y, win, (0,0), (0,0), p) from 1960/01 (pre-bout records not filled)."""
    V = []
    for k, (bid, d, a, b, aw, ia, ib) in enumerate(S):
        if int(bid) < start: continue
        y = aw if outcome is None else outcome[k]
        V.append((bid, d, a, b, y, (0, 0), (0, 0), P[k])); V.append((bid, d, b, a, not y, (0, 0), (0, 0), 1 - P[k]))
    return V
