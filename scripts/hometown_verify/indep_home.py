#!/usr/bin/env python3
"""Independent re-implementation: does win rate change at a rikishi's home basho?

Inputs (relative to this script): ../../data/{YYYYMM}_{Makuuchi|Juryo}.json, ../../rikishi_info.json
Output: printed to stdout (redirect to out_home.txt). Aggregates only.
"""
import json, os, glob, math, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data")
INFO = os.path.join(HERE, "..", "..", "rikishi_info.json")   # built by scripts/promotion/fetch_rikishi.py; not published
SEED = 20261220
NBOOT = 2000
NPERM = 20000
rng = np.random.default_rng(SEED)

K = 12.0
INIT = {"Makuuchi": 1600.0, "Juryo": 1500.0}
START = 196001

PREFS = ["Hokkaido", "Aomori", "Iwate", "Miyagi", "Akita", "Yamagata", "Fukushima", "Ibaraki", "Tochigi",
         "Gunma", "Saitama", "Chiba", "Tokyo", "Kanagawa", "Niigata", "Toyama", "Ishikawa", "Fukui", "Yamanashi",
         "Nagano", "Gifu", "Shizuoka", "Aichi", "Mie", "Shiga", "Kyoto", "Osaka", "Hyogo", "Nara", "Wakayama",
         "Tottori", "Shimane", "Okayama", "Hiroshima", "Yamaguchi", "Tokushima", "Kagawa", "Ehime", "Kochi",
         "Fukuoka", "Saga", "Nagasaki", "Kumamoto", "Oita", "Miyazaki", "Kagoshima", "Okinawa"]
REGION = {}
for p in ["Fukuoka", "Saga", "Nagasaki", "Kumamoto", "Oita", "Miyazaki", "Kagoshima"]: REGION[p] = "Kyushu"
for p in ["Osaka", "Hyogo", "Kyoto", "Nara", "Wakayama", "Shiga"]: REGION[p] = "Kinki"
for p in ["Aichi", "Gifu", "Mie", "Shizuoka"]: REGION[p] = "Tokai"
for p in ["Tokyo", "Kanagawa", "Saitama", "Chiba", "Ibaraki", "Tochigi", "Gunma"]: REGION[p] = "Kanto"
REGIONAL_VENUES = ("Osaka", "Aichi", "Fukuoka")


def venue(bid):
    if bid in (202007, 202011, 202103):
        return "Tokyo"
    return {1: "Tokyo", 3: "Osaka", 5: "Tokyo", 7: "Aichi", 9: "Tokyo", 11: "Fukuoka"}[bid % 100]


def norm_pref(s):
    if not s:
        return None
    t = s.split(",")[0].strip()
    for suf in ("-ken", "-to", "-fu"):
        if t.endswith(suf):
            t = t[: -len(suf)]
    return t if t in PREFS else None  # None = foreign or unknown


def era(bid):
    y = bid // 100
    if y < 1980: return "1960-79"
    if y < 2000: return "1980-99"
    if y < 2012: return "2000-11"
    return "2012-26"


# ------------------------------------------------------------------ load
info = json.load(open(INFO))
shusshin = {}
n_foreign = n_unknown = 0
for k, v in info.items():
    s = v.get("shusshin") or ""
    p = norm_pref(s)
    shusshin[int(k)] = p

files = collections.defaultdict(dict)
for f in glob.glob(os.path.join(DATA, "*.json")):
    b = os.path.basename(f)
    bid, div = b[:6], b[7:-5]
    if div in ("Makuuchi", "Juryo"):
        files[int(bid)][div] = f
bashos = sorted(files)

rows = {}        # bid -> {rid: dict(div, rankValue, record)}
empty_bashos, short_rows, dup_rows = [], 0, 0
for bid in bashos:
    R = {}
    for div in ("Makuuchi", "Juryo"):
        if div not in files[bid]:
            continue
        d = json.load(open(files[bid][div]))
        for r in (d.get("east") or []) + (d.get("west") or []):
            rec = r.get("record") or []
            if len(rec) != 15:
                short_rows += 1
                continue
            rid = r["rikishiID"]
            if rid in R:
                dup_rows += 1
                continue
            R[rid] = dict(div=div, rv=r.get("rankValue"), side=r.get("side", ""), rec=rec)
    if not R:
        empty_bashos.append(bid)
    rows[bid] = R

# banzuke position (ordinal over Makuuchi+Juryo) per basho
for bid, R in rows.items():
    order = sorted(R, key=lambda x: (R[x]["rv"] or 9999, 0 if R[x]["side"].lower().startswith("e") else 1))
    for i, rid in enumerate(order):
        R[rid]["pos"] = i

# ------------------------------------------------------------------ bouts + Elo
WL = {"win": 1, "loss": 0}
elo = {}
bouts = []  # (bid, day, a, b, ya, ea, ea_frozen)
mismatch = 0
matched = 0
for bid in bashos:
    R = rows[bid]
    if not R:
        continue
    for rid, r in R.items():
        if rid not in elo:
            elo[rid] = INIT[r["div"]]
    frozen = dict(elo)
    for day in range(15):
        today = []
        for a, r in R.items():
            x = r["rec"][day]
            res = x.get("result")
            if res not in WL:
                continue
            b = x.get("opponentID")
            if b is None or b not in R:
                mismatch += 1
                continue
            y = R[b]["rec"][day]
            if y.get("opponentID") != a or y.get("result") not in WL or WL[y["result"]] + WL[res] != 1:
                mismatch += 1
                continue
            if a < b:
                today.append((a, b, WL[res]))
        upd = []
        for a, b, ya in today:
            ea = 1.0 / (1.0 + 10 ** ((elo[b] - elo[a]) / 400.0))
            ef = 1.0 / (1.0 + 10 ** ((frozen[b] - frozen[a]) / 400.0))
            bouts.append((bid, day, a, b, ya, ea, ef))
            upd.append((a, b, ya - ea))
            matched += 1
        for a, b, d in upd:
            elo[a] += K * d
            elo[b] -= K * d

out_lines = []
def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)

P("# Independent hometown analysis (indep_home.py)")
P(f"seed={SEED} NBOOT={NBOOT} NPERM={NPERM} K={K} init M=1600 J=1500")
P(f"bashos with files: {len(bashos)} ({bashos[0]}..{bashos[-1]}); empty rosters: {empty_bashos}")
P(f"rows with record!=15 dropped: {short_rows}; duplicate rikishi rows in a basho dropped: {dup_rows}")
P(f"matched bouts (all years): {matched}; one-sided decided entries without consistent partner: {mismatch}")

# ------------------------------------------------------------------ side-level records
def home_pref(rid):
    return shusshin.get(rid)

def is_home(rid, bid, defn):
    p = home_pref(rid)
    if p is None:
        return False
    v = venue(bid)
    if defn == "pref":
        return p == v
    if defn == "region":
        return REGION.get(p) is not None and REGION.get(p) == REGION.get(v)
    if defn == "fake":
        return {"Osaka": "Aichi", "Aichi": "Fukuoka", "Fukuoka": "Osaka"}.get(p) == v
    raise ValueError

sides = []  # list of dict per bout-side, from 1960
for (bid, day, a, b, ya, ea, ef) in bouts:
    if bid < START:
        continue
    for x, y, r, rf in ((a, b, ya - ea, ya - ef), (b, a, (1 - ya) - (1 - ea), (1 - ya) - (1 - ef))):
        sides.append((bid, day, x, y, r, rf, ya if x == a else 1 - ya))
S = np.array([(s[0], s[1], s[2], s[3], s[4], s[5], s[6]) for s in sides], dtype=float)
s_bid = S[:, 0].astype(int); s_day = S[:, 1].astype(int); s_x = S[:, 2].astype(int); s_y = S[:, 3].astype(int)
s_res = S[:, 4]; s_resf = S[:, 5]; s_win = S[:, 6]
s_ven = np.array([venue(b) for b in s_bid])
s_era = np.array([era(b) for b in s_bid])
s_div = np.array([rows[b][x]["div"] for b, x in zip(s_bid, s_x)])
P(f"bout-sides from {START}: {len(s_res)} (bouts {len(s_res)//2}); mean residual check {s_res.mean()*100:.4f} pp")
n_pref_known = sum(1 for r in set(s_x) if shusshin.get(int(r)))
P(f"distinct rikishi 1960+: {len(set(s_x))}, with Japanese prefecture: {n_pref_known}")

H = {}
for defn in ("pref", "region", "fake"):
    hx = np.array([is_home(int(x), int(b), defn) for x, b in zip(s_x, s_bid)])
    hy = np.array([is_home(int(y), int(b), defn) for y, b in zip(s_y, s_bid)])
    H[defn] = (hx, hy)


def cluster_boot(vals, clusters, nboot=NBOOT):
    u, inv = np.unique(clusters, return_inverse=True)
    sums = np.bincount(inv, weights=vals); cnts = np.bincount(inv).astype(float)
    m = len(u)
    if m < 2:
        return (float("nan"), float("nan"))
    idx = rng.integers(0, m, size=(nboot, m))
    bs = sums[idx].sum(1) / cnts[idx].sum(1)
    return tuple(np.percentile(bs, [2.5, 97.5]))


def summarize(mask, res=s_res):
    v = res[mask]
    n = int(mask.sum())
    if n == 0:
        return None
    nr = len(set(s_x[mask]))
    lo_b, hi_b = cluster_boot(v, s_bid[mask])
    lo_r, hi_r = cluster_boot(v, s_x[mask])
    return n, nr, v.mean() * 100, lo_b * 100, hi_b * 100, lo_r * 100, hi_r * 100, s_win[mask].mean() * 100


def table(title, defn, groups, res=s_res, min_r=3, withhold=()):
    # withhold: groups whose rikishi count is not printed (complementary suppression of counts)
    hx, hy = H[defn]
    base = hx & ~hy
    P(f"\n## {title}  [definition={defn}; home rikishi vs non-home opponent; 'sides' = selected bout-sides]")
    P(f"{'group':<16}{'sides':>8}{'rikishi':>8}{'mean_res_pp':>12}{'basho-boot 95%':>20}{'rikishi-boot 95%':>20}{'raw win%':>9}")
    for name, m in groups:
        r = summarize(base & m, res)
        if r is None:
            P(f"{name:<16}{0:>8}")
            continue
        n, nr, mu, lb, hb, lr, hr, w = r
        if nr < min_r:
            P(f"{name:<16}{'(suppressed: <3 rikishi)':>30}")
            continue
        nrs = "wh." if name in withhold else nr
        P(f"{name:<16}{n:>8}{nrs:>8}{mu:>+12.2f}{f'[{lb:+.2f},{hb:+.2f}]':>20}{f'[{lr:+.2f},{hr:+.2f}]':>20}{w:>9.1f}")


ALL = np.ones(len(s_res), bool)
groups = [("all", ALL),
          ("regional", np.isin(s_ven, REGIONAL_VENUES)),
          ("Tokyo", s_ven == "Tokyo")]
groups += [(f"venue={v}", s_ven == v) for v in ("Osaka", "Aichi", "Fukuoka", "Tokyo")]
groups += [(f"era {e}", s_era == e) for e in ("1960-79", "1980-99", "2000-11", "2012-26")]
groups += [(f"div {d}", s_div == d) for d in ("Makuuchi", "Juryo")]
groups += [(f"days {a+1}-{a+5}", (s_day >= a) & (s_day < a + 5)) for a in (0, 5, 10)]
groups += [(f"reg x {e}", np.isin(s_ven, REGIONAL_VENUES) & (s_era == e)) for e in ("1960-79", "1980-99", "2000-11", "2012-26")]

P("\n# 3. Pooled mean residual (pp = percentage points of win prob)")
table("3a prefecture", "pref", groups, withhold=("days 11-15",))
table("3b region", "region", groups, withhold=("days 11-15",))
P("wh. = rikishi count withheld (complementary suppression: with the other day groups it would reveal a group of <3 rikishi)")

P("\n# 6. Fake mapping (Osaka-born->Aichi venue, Aichi-born->Fukuoka, Fukuoka-born->Osaka)")
table("6 fake", "fake", [("all", ALL)] + [(f"venue={v}", s_ven == v) for v in REGIONAL_VENUES], withhold=("venue=Aichi", "venue=Fukuoka"))
P("wh. = rikishi count withheld (complementary suppression of the count comparison with the real cohorts)")
# real counterpart restricted to the same three prefectures
three = np.isin(np.array([shusshin.get(int(x)) or "" for x in s_x]), REGIONAL_VENUES)
table("6 real counterpart (same 3 prefectures, pref def)", "pref", [("all", three)])

# ------------------------------------------------------------------ 4. within-rikishi
def within(defn_home_venue, label, comparator, res=s_res, min_n=30, verbose=True):
    """defn_home_venue: function rid -> home regional venue (Osaka/Aichi/Fukuoka) or None.
    Opponent must be non-home in that basho under the same definition."""
    per = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for i in range(len(res)):
        x = int(s_x[i]); hv = defn_home_venue(x)
        if hv is None:
            continue
        y = int(s_y[i]); v = s_ven[i]
        if is_home(y, int(s_bid[i]), label_def[label]):
            continue  # opponent is home in this basho
        if v == hv:
            per[x][0] += res[i]; per[x][1] += 1
        elif (comparator == "other_regional" and v in REGIONAL_VENUES) or (comparator == "tokyo" and v == "Tokyo"):
            per[x][2] += res[i]; per[x][3] += 1
    d, w, nh, no = [], [], [], []
    for x, (sh, ch, so, co) in per.items():
        if ch >= min_n and co >= min_n:
            d.append(sh / ch - so / co); w.append(ch * co / (ch + co)); nh.append(ch); no.append(co)
    d = np.array(d) * 100; w = np.array(w)
    n = len(d)
    if n < 2:
        P(f"{label} vs {comparator}: n={n} (too few)")
        return None
    mean = d.mean(); se = d.std(ddof=1) / math.sqrt(n)
    npos = int((d > 0).sum()); nz = int((d != 0).sum())
    # two-sided sign test
    from math import comb
    k = min(npos, nz - npos)
    p_sign = min(1.0, 2 * sum(comb(nz, j) for j in range(k + 1)) / 2 ** nz)
    flips = rng.choice([-1.0, 1.0], size=(NPERM, n))
    pm = (flips * d).mean(1)
    p_perm = (np.sum(np.abs(pm) >= abs(mean) - 1e-12) + 1) / (NPERM + 1)
    wm = (w * d).sum() / w.sum()
    wse = math.sqrt(((w ** 2) * (d - wm) ** 2).sum()) / w.sum()
    pw = (flips * d * w).sum(1) / w.sum()
    p_wperm = (np.sum(np.abs(pw) >= abs(wm) - 1e-12) + 1) / (NPERM + 1)
    if verbose:
        pos_s, ps_s = (f'{npos}/{n}', f'{p_sign:.3f}') if min_n == 30 else ("wh.", "wh.")   # nested cohorts: sign counts withheld
        P(f"{label:<28}{comparator:<16}{n:>6}{mean:>+9.2f}{se:>7.2f}{pos_s:>9}{ps_s:>8}{p_perm:>8.3f}"
          f"{wm:>+9.2f}{wse:>7.2f}{p_wperm:>8.3f}{int(sum(nh)):>8}{int(sum(no)):>8}")
    return dict(n=n, mean=mean, se=se, wm=wm, wse=wse)


def hv_pref(rid):
    p = shusshin.get(rid)
    return p if p in REGIONAL_VENUES else None

def hv_region(rid):
    r = REGION.get(shusshin.get(rid) or "")
    return {"Kinki": "Osaka", "Tokai": "Aichi", "Kyushu": "Fukuoka"}.get(r)

label_def = {"pref": "pref", "region": "region", "pref (frozen Elo)": "pref", "region (frozen Elo)": "region",
             "pref (min 20)": "pref", "pref (min 50)": "pref"}
P("\n# 4. Within-rikishi: home regional basho minus comparator (pp); opponents non-home; >=30 bout-sides on each side; s_home/s_comp = selected bout-sides")
P(f"{'definition':<28}{'comparator':<16}{'n_rik':>6}{'mean':>9}{'SE':>7}{'pos':>9}{'p_sign':>8}{'p_perm':>8}"
  f"{'w_mean':>9}{'w_SE':>7}{'p_wperm':>8}{'s_home':>8}{'s_comp':>8}")
W = {}
W["pref_or"] = within(hv_pref, "pref", "other_regional")
W["pref_tk"] = within(hv_pref, "pref", "tokyo")
W["reg_or"] = within(hv_region, "region", "other_regional")
W["reg_tk"] = within(hv_region, "region", "tokyo")
P("-- sensitivity")
within(hv_pref, "pref (frozen Elo)", "other_regional", res=s_resf)
within(hv_region, "region (frozen Elo)", "other_regional", res=s_resf)
within(lambda r: hv_pref(r), "pref (min 20)", "other_regional", min_n=20)
within(lambda r: hv_pref(r), "pref (min 50)", "other_regional", min_n=50)
P("wh. = positive count and binomial sign p withheld for the min-20/min-50 rows (with the min-30 row they would reveal groups of <3 rikishi)")

# ------------------------------------------------------------------ 8. MDE
P("\n# 8. Minimum detectable effect (two-sided alpha=0.05, power 0.80 => (1.96+0.84)*SE)")
P("Assumes the estimator is approx. normal with the observed SE and that the true effect is constant across rikishi.")
for k, lab in (("pref_or", "pref, home-regional vs other regional"), ("pref_tk", "pref, home-regional vs Tokyo"),
               ("reg_or", "region, home-regional vs other regional"), ("reg_tk", "region, home-regional vs Tokyo")):
    r = W[k]
    if r:
        P(f"{lab:<44} unweighted SE={r['se']:.2f} -> MDE={2.80*r['se']:.2f} pp ; weighted SE={r['wse']:.2f} -> MDE={2.80*r['wse']:.2f} pp"
          f" ; 95% CI unweighted [{r['mean']-1.96*r['se']:+.2f},{r['mean']+1.96*r['se']:+.2f}]")

# ------------------------------------------------------------------ 5. No-Elo check (wins)
P("\n# 5. No-Elo check: wins in full-attendance bashos (15 days each 'win'/'loss'/'fusen win'; wins incl. fusen win)")
P("Unit: rikishi x year. home = home-regional basho of that year; others = other regional bashos same year.")
P("Rank adjustment: OLS of (wins_home - mean wins_others) on (banzuke position diff), intercept reported;")
P("position = ordinal over Makuuchi+Juryo by rankValue (East before West), larger = lower rank.")

def basho_wins(bid, rid):
    r = rows[bid].get(rid)
    if r is None:
        return None
    rs = [x.get("result") for x in r["rec"]]
    if all(z in ("win", "loss", "fusen win") for z in rs):
        return sum(z in ("win", "fusen win") for z in rs), r["pos"]
    return None

def no_elo(hvf, label):
    recs = collections.defaultdict(dict)  # (rid, year) -> {venue: (wins,pos)}
    for bid in bashos:
        if bid < START or not rows[bid]:
            continue
        v = venue(bid)
        if v not in REGIONAL_VENUES:
            continue
        for rid in rows[bid]:
            hv = hvf(rid)
            if hv is None:
                continue
            bw = basho_wins(bid, rid)
            if bw is None:
                continue
            recs[(rid, bid // 100)][v] = bw
    dw, dp, rids = [], [], []
    for (rid, yr), m in recs.items():
        hv = hvf(rid)
        if hv not in m:
            continue
        others = [m[v] for v in m if v != hv]
        if not others:
            continue
        dw.append(m[hv][0] - np.mean([o[0] for o in others]))
        dp.append(m[hv][1] - np.mean([o[1] for o in others]))
        rids.append(rid)
    dw = np.array(dw); dp = np.array(dp); rids = np.array(rids)
    n = len(dw)
    X = np.column_stack([np.ones(n), dp])
    beta = np.linalg.lstsq(X, dw, rcond=None)[0]
    # rikishi-cluster bootstrap
    u, inv = np.unique(rids, return_inverse=True)
    groups_idx = [np.where(inv == g)[0] for g in range(len(u))]
    bm, bi = [], []
    for _ in range(NBOOT):
        pick = rng.integers(0, len(u), len(u))
        ii = np.concatenate([groups_idx[g] for g in pick])
        bm.append(dw[ii].mean())
        Xi = X[ii]
        bi.append(np.linalg.lstsq(Xi, dw[ii], rcond=None)[0][0])
    sem = np.std(bm, ddof=1); sei = np.std(bi, ddof=1)
    P(f"{label:<8} pairs={n} rikishi={len(u)}  raw diff={dw.mean():+.3f} wins (cluster SE {sem:.3f}, "
      f"95% [{np.percentile(bm,2.5):+.3f},{np.percentile(bm,97.5):+.3f}]);  mean pos diff={dp.mean():+.2f}; "
      f"rank-adjusted={beta[0]:+.3f} wins (SE {sei:.3f}, 95% [{np.percentile(bi,2.5):+.3f},{np.percentile(bi,97.5):+.3f}]), slope={beta[1]:+.4f} wins/position;"
      f" in pp of 15 bouts: raw {dw.mean()/15*100:+.2f}, adj {beta[0]/15*100:+.2f} (SE {sei/15*100:.2f})")

no_elo(hv_pref, "pref")
no_elo(hv_region, "region")

# ------------------------------------------------------------------ 7. attendance
P("\n# 7. Non-decided days (no win/loss bout that day: absent, fusen win/loss, blank) / 15")
def attendance(hvf, label):
    per = collections.defaultdict(lambda: [0, 0, 0, 0])
    tot = [0, 0, 0, 0]
    for bid in bashos:
        if bid < START or not rows[bid]:
            continue
        v = venue(bid)
        if v not in REGIONAL_VENUES:
            continue
        for rid, r in rows[bid].items():
            hv = hvf(rid)
            if hv is None:
                continue
            nd = sum(1 for x in r["rec"] if x.get("result") not in WL)
            k = 0 if v == hv else 2
            per[rid][k] += nd; per[rid][k + 1] += 15
            tot[k] += nd; tot[k + 1] += 15
    d = [a / b - c / e for a, b, c, e in per.values() if b > 0 and e > 0]
    d = np.array(d) * 100
    P(f"{label:<8} pooled: home-regional {tot[0]/tot[1]*100:.2f}% ({tot[1]//15} basho-rows), other regional {tot[2]/tot[3]*100:.2f}% ({tot[3]//15} basho-rows);"
      f" within-rikishi diff mean {d.mean():+.2f} pp (SE {d.std(ddof=1)/math.sqrt(len(d)):.2f}, n={len(d)})")
attendance(hv_pref, "pref")
attendance(hv_region, "region")

# ------------------------------------------------------------------ 9. pitfalls
P("\n# 9. Pitfall checks")
# (i) frozen-at-basho-start Elo: pooled values
P("(i) Expectations from ratings frozen at basho start (no within-basho absorption):")
table("9i pooled, frozen Elo, pref", "pref", [("all", ALL), ("regional", np.isin(s_ven, REGIONAL_VENUES)), ("Tokyo", s_ven == "Tokyo")], res=s_resf)
table("9i pooled, frozen Elo, region", "region", [("all", ALL), ("regional", np.isin(s_ven, REGIONAL_VENUES)), ("Tokyo", s_ven == "Tokyo")], res=s_resf)
# (ii) home-vs-home bouts
for defn in ("pref", "region"):
    hx, hy = H[defn]
    m = hx & hy
    P(f"(ii) {defn}: home-vs-home bout-sides={int(m.sum())} ({int(m.sum())//2} bouts) ; share of all home bout-sides={m.sum()/hx.sum()*100:.1f}%;"
      f" mean residual incl. them: {s_res[hx].mean()*100:+.2f} pp vs excl. {s_res[hx & ~hy].mean()*100:+.2f} pp")
# (iii) opponent strength: mean Elo-expected win prob of home rikishi in home vs non-home bouts
for defn in ("pref", "region"):
    hx, hy = H[defn]
    exp_ = s_win - s_res
    P(f"(iii) {defn}: mean expected win prob for home rikishi (vs non-home opp) {exp_[hx & ~hy].mean()*100:.2f}%"
      f" vs all other bout-sides of Japanese-born rikishi {exp_[~hx & np.array([shusshin.get(int(x)) is not None for x in s_x])].mean()*100:.2f}%")
# (iv) mean residual of non-home bout-sides per venue (prefecture definition; mechanically constrained: venue residuals sum to zero)
hx, hy = H["pref"]
for v in ("Tokyo", "Osaka", "Aichi", "Fukuoka"):
    m = (~hx) & (s_ven == v)
    P(f"(iv) mean residual of non-home rikishi at venue {v}: {s_res[m].mean()*100:+.3f} pp (n={int(m.sum())})")
# (v) composition: same home rikishi's residual when NOT at home (vs non-home opponents)
for defn in ("pref", "region"):
    hx, hy = H[defn]
    homers = set(s_x[hx].tolist())
    is_homer = np.array([int(x) in homers for x in s_x])
    m_away = is_homer & ~hx & ~hy
    P(f"(v) {defn}: rikishi who ever fight at home: residual at home {s_res[hx & ~hy].mean()*100:+.2f} pp (n={int((hx&~hy).sum())});"
      f" same rikishi away from home {s_res[m_away].mean()*100:+.2f} pp (n={int(m_away.sum())}); difference {(s_res[hx & ~hy].mean()-s_res[m_away].mean())*100:+.2f} pp")
# (vi) why decided entries lacked a consistent partner (all years)
why = collections.Counter()
for bid in bashos:
    R = rows[bid]
    for a, r in R.items():
        for day in range(15):
            x = r["rec"][day]
            if x.get("result") not in WL:
                continue
            b = x.get("opponentID")
            if b is None or b not in R:
                why["opponent not in Makuuchi/Juryo tables (e.g. Makushita) or missing id"] += 1
                continue
            y = R[b]["rec"][day]
            if y.get("opponentID") != a:
                why["opponent's record names someone else"] += 1
            elif y.get("result") not in WL:
                why[f"opponent result='{y.get('result')}'"] += 1
            elif WL[y["result"]] + WL[x["result"]] != 1:
                why["both win or both loss"] += 1
P("(vi) unmatched decided entries by reason:", dict(why))
jp = np.array([shusshin.get(int(x)) is not None for x in s_x])
P(f"(v') mean residual, Japanese-prefecture rikishi: {s_res[jp].mean()*100:+.3f} pp (n={int(jp.sum())}); foreign/unknown: {s_res[~jp].mean()*100:+.3f} pp (n={int((~jp).sum())})")
