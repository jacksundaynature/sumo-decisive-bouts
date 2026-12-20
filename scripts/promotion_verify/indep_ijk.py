#!/usr/bin/env python3
"""Independent re-implementation of parts I (consistency), J (prognosis), K (age)
for yokozuna / ozeki promotion. Reads only data/, data_basho/, rikishi_info.json.
Usage: python3 indep_ijk.py > out_ijk.txt"""
import json, glob, os, collections, itertools, datetime
import numpy as np
np.seterr(all='ignore')
from scipy import stats

def _find_root():
    """SUMO_ROOT if set; otherwise the first folder above this file containing data/ and data_basho/."""
    if os.environ.get("SUMO_ROOT"): return os.environ["SUMO_ROOT"]
    d = os.path.dirname(os.path.abspath(__file__))
    while not (os.path.isdir(os.path.join(d, "data")) and os.path.isdir(os.path.join(d, "data_basho"))):
        if os.path.dirname(d) == d: raise SystemExit("data/ not found; set SUMO_ROOT")
        d = os.path.dirname(d)
    return d
ROOT = _find_root()
# Public version. Disclosure rule: no individual age, rank, tenure or total; ages only as means (1 decimal) of groups of at
# least 5 units, no age medians or extremes; counts of an attribute in a group shown as '<=2' or '>=n-2' when k or n-k is
# 0-2; no retired-only summary beside an all-member summary of the same group; tenure intervals from tournament 19 pooled;
# no age-by-period or age-by-total cross-tabulations; no age-band breakdown of careers or of rare events.
def cnt(k, n): return f"<=2/{n}" if k <= 2 else f">={n-2}/{n}" if n - k <= 2 else f"{k}/{n}"
rng = np.random.default_rng(20261221)
NPERM = 10000
NBOOT = 1000
log = []

# ---------------- load ----------------
def load(bid):
    d = json.load(open(os.path.join(ROOT, 'data', f'{bid}_Makuuchi.json')))
    out = {}
    for s in ('east', 'west'):
        for e in d.get(s) or []:
            rec = e.get('record') or []
            res = [x.get('result', '') for x in rec]
            out[e['rikishiID']] = dict(
                rank=e['rank'], w=sum(x in ('win', 'fusen win') for x in res),
                win=sum(x == 'win' for x in res), fwin=sum(x == 'fusen win' for x in res),
                loss=sum(x == 'loss' for x in res), floss=sum(x == 'fusen loss' for x in res),
                absent=sum(x == 'absent' for x in res), nrec=len(rec))
    return out

all_ids = sorted({os.path.basename(f)[:6] for f in glob.glob(os.path.join(ROOT, 'data', '*_Makuuchi.json'))})
M, Y = {}, {}
for b in all_ids:
    M[b] = load(b)
    Y[b] = None
    fb = os.path.join(ROOT, 'data_basho', f'{b}.json')
    if os.path.exists(fb):
        ys = [x['rikishiId'] for x in (json.load(open(fb)).get('yusho') or []) if x.get('type') == 'Makuuchi']
        if len(ys) == 1: Y[b] = ys[0]
        elif len(ys) > 1: log.append(f'multiple yusho {b}')
basho = [b for b in all_ids if M[b]]
idx = {b: i for i, b in enumerate(basho)}
LAST = basho[-1]
log.append(f'basho {basho[0]}..{LAST}, n={len(basho)}; skipped empty: {[b for b in all_ids if not M[b]]}')

INFO = json.load(open(os.path.join(ROOT, 'rikishi_info.json')))
def age(r, b):
    v = INFO.get(str(r), {}).get('birthDate')
    if not v: return float('nan')
    bd = datetime.date.fromisoformat(v[:10])
    d = datetime.date(int(b[:4]), int(b[4:]), 15)
    yrs = d.year - bd.year - ((d.month, d.day) < (bd.month, bd.day))
    last = bd.replace(year=bd.year + yrs) if not (bd.month == 2 and bd.day == 29) else datetime.date(bd.year + yrs, 3, 1)
    nxt = bd.replace(year=bd.year + yrs + 1) if not (bd.month == 2 and bd.day == 29) else datetime.date(bd.year + yrs + 1, 3, 1)
    return yrs + (d - last).days / (nxt - last).days

def rk(b, r): return M[b][r]['rank'].split()[0] if r in M[b] else None
def isO(b, r): return rk(b, r) == 'Ozeki'
def isYk(b, r): return rk(b, r) == 'Yokozuna'
def nrank(b, name): return sum(v['rank'].startswith(name) for v in M[b].values())
def wins(b, r): return M[b][r]['w'] if r in M[b] else 0

cls = {}
for b in basho:
    W = Y[b]
    if W is None: cls[b] = None; continue
    mx = max(v['w'] for v in M[b].values())
    mxn = max(v['w'] for r, v in M[b].items() if r != W)
    cls[b] = {r: ('Y' if r == W else 'D' if v['w'] == mx else 'J' if v['w'] == mxn else 'X') for r, v in M[b].items()}

# ---------------- helpers ----------------
def nm(x):
    x = [v for v in x if v == v]
    return float(np.mean(x)) if x else float('nan')
def md(x):
    x = [v for v in x if v == v]
    return float(np.median(x)) if x else float('nan')
def perm(a, b, B=NPERM):
    a = np.asarray([x for x in a if x == x], float); b = np.asarray([x for x in b if x == x], float)
    if len(a) == 0 or len(b) == 0: return float('nan')
    allv = np.concatenate([a, b]); na = len(a)
    obs = abs(a.mean() - b.mean())
    P = np.array([rng.permutation(len(allv)) for _ in range(B)])
    d = np.abs(allv[P[:, :na]].mean(1) - allv[P[:, na:]].mean(1))
    return (np.sum(d >= obs - 1e-12) + 1) / (B + 1)
def spear(x, y, B=NPERM):
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y)); x, y = x[m], y[m]
    rho = stats.spearmanr(x, y)[0]
    rx = stats.rankdata(x); ry = stats.rankdata(y)
    rx = (rx - rx.mean()) / np.sqrt(((rx - rx.mean()) ** 2).sum()); ry = (ry - ry.mean())
    obs = abs(rx @ ry)
    P = np.array([ry[rng.permutation(len(ry))] for _ in range(B)])
    cnt = np.sum(np.abs(P @ rx) >= obs - 1e-12)
    return rho, (cnt + 1) / (B + 1), len(x)
def pr_ct(L): return f'{sum(c["prom"] for c in L)}/{len(L)}'

def fit_firth(X, y, iters=300):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b)); Wd = p * (1 - p)
        I = X.T @ (X * Wd[:, None]); Ii = np.linalg.inv(I)
        Xs = X * np.sqrt(Wd)[:, None]
        h = np.einsum('ij,jk,ik->i', Xs, Ii, Xs)
        step = Ii @ (X.T @ (y - p + h * (0.5 - p)))
        mx = np.max(np.abs(step))
        if mx > 2: step *= 2 / mx
        b += step
        if np.max(np.abs(step)) < 1e-9: break
    return b
def fit_ridge_std(X, y, lam, iters=200):
    mu = X[:, 1:].mean(0); sd = X[:, 1:].std(0); sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X[:, 1:] - mu) / sd])
    b = np.zeros(Z.shape[1]); P = lam * np.eye(Z.shape[1]); P[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-Z @ b))
        g = Z.T @ (y - p) - P @ b
        H = Z.T @ (Z * (p * (1 - p))[:, None]) + P
        step = np.linalg.solve(H, g)
        mx = np.max(np.abs(step))
        if mx > 3: step *= 3 / mx
        b += step
        if np.max(np.abs(step)) < 1e-10: break
    beta = b[1:] / sd
    return np.concatenate([[b[0] - np.sum(beta * mu)], beta])
def fit_mle(X, y): return fit_ridge_raw(X, y, 0.0)
def fit_ridge_raw(X, y, lam, iters=200):
    b = np.zeros(X.shape[1]); P = lam * np.eye(X.shape[1]); P[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        g = X.T @ (y - p) - P @ b
        H = X.T @ (X * (p * (1 - p))[:, None]) + P + 1e-12 * np.eye(len(b))
        step = np.linalg.solve(H, g)
        mx = np.max(np.abs(step))
        if mx > 3: step *= 3 / mx
        b += step
        if np.max(np.abs(step)) < 1e-10: break
    return b
def loglik(X, y, b):
    p = np.clip(1 / (1 + np.exp(-X @ b)), 1e-12, 1 - 1e-12)
    return float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
def boot(fitf, X, y, groups, B=NBOOT):
    ug = np.unique(groups); gi = {g: np.where(groups == g)[0] for g in ug}
    res = []; bad = 0
    for _ in range(B):
        ii = np.concatenate([gi[g] for g in rng.choice(ug, len(ug), replace=True)])
        if y[ii].min() == y[ii].max(): bad += 1; continue
        try:
            bb = fitf(X[ii], y[ii])
            if np.all(np.isfinite(bb)) and np.max(np.abs(bb)) < 50: res.append(bb)
            else: bad += 1
        except np.linalg.LinAlgError:
            bad += 1
    return np.array(res), bad
def report_fit(lab, fitf, X, y, g, names, show=None):
    b = fitf(X, y); bs, bad = boot(fitf, X, y, g)
    print(f'   [{lab}] n={len(y)} events={int(y.sum())} rikishi={len(set(g))} bootB={len(bs)} drop={bad} logL={loglik(X, y, b):.2f}')
    for j, v in enumerate(names):
        if show and v not in show: continue
        lo, hi = np.percentile(bs[:, j + 1], [2.5, 97.5])
        print(f'     {v:14} {b[j+1]:+.4f}  95%[{lo:+.4f},{hi:+.4f}]  P(>0)={np.mean(bs[:, j+1] > 0):.3f}')
    return b

def groups_report(L, keyf, label):
    d = collections.defaultdict(list)
    for c in L: d[keyf(c)].append(c['prom'])
    mixed = [k for k, v in d.items() if any(v) and not all(v)]
    npr = sum(sum(d[k]) for k in mixed); nps = sum(len(d[k]) - sum(d[k]) for k in mixed)
    print(f'  {label:42} groups={len(d):4} mixed={len(mixed):3}  promoted in mixed={npr:3} (of {sum(c["prom"] for c in L)})  passed in mixed={nps:4} (of {sum(not c["prom"] for c in L)})')

# =====================================================================
# candidates
# =====================================================================
YC = []
for i in range(1, len(basho) - 1):
    p, q, n = basho[i - 1], basho[i], basho[i + 1]
    if q < '196001': continue
    for r in M[q]:
        if not (isO(q, r) and isO(p, r)) or r not in M[n]: continue
        if cls[p] is None or cls[q] is None: continue
        cp, cq = cls[p][r], cls[q][r]
        YC.append(dict(r=r, p=p, q=q, n=n, cp=cp, cq=cq, typ=cp + cq, wp=M[p][r]['w'], wq=M[q][r]['w'],
                       tot=M[p][r]['w'] + M[q][r]['w'], prom=isYk(n, r), late=n > '198801',
                       nY=(cp == 'Y') + (cq == 'Y'), qY=float(cq == 'Y'), nDJ=(cp in 'DJ') + (cq in 'DJ'),
                       age=age(r, q)))
def yera(n): return 0 if n <= '197911' else 1 if n <= '199911' else 2 if n <= '201111' else 3
for c in YC: c['era4'] = yera(c['n'])
YP = [c for c in YC if c['prom']]
print('yokozuna candidates', len(YC), 'promoted', len(YP), 'rikishi', len({c['r'] for c in YP}))

SAN = ('Sekiwake', 'Komusubi')
ERAS = ['~1979', '1980-99', '2000-11', '2012~']
OC = []
for i in range(2, len(basho) - 1):
    a, p, q, n = basho[i - 2], basho[i - 1], basho[i], basho[i + 1]
    if q < '196001': continue
    for r in M[q]:
        if rk(q, r) not in SAN or r not in M[a] or r not in M[p] or r not in M[n]: continue
        if any(rk(b, r) in ('Ozeki', 'Yokozuna') for b in basho if b < q): continue
        ws = [M[a][r]['w'], M[p][r]['w'], M[q][r]['w']]
        OC.append(dict(r=r, a=a, p=p, q=q, n=n, wa=ws[0], wp=ws[1], wq=ws[2], tot=sum(ws),
                       ap_san=rk(a, r) in SAN and rk(p, r) in SAN, nozeki=nrank(q, 'Ozeki'),
                       era=yera(n), prom=isO(n, r), age=age(r, q),
                       mk_ten=sum(r in M[b] for b in basho if b <= q),
                       san_ten=sum(rk(b, r) in SAN for b in basho if b <= q)))
OP = [c for c in OC if c['prom']]
print('ozeki candidates', len(OC), 'promoted', len(OP), 'rikishi', len({c['r'] for c in OP}))

# data checks on age
allc = YC + OC
miss = [c for c in allc if c['age'] != c['age']]
log.append(f'candidates with missing birthDate: yokozuna {sum(c["age"]!=c["age"] for c in YC)}, ozeki {sum(c["age"]!=c["age"] for c in OC)}')
ages = [c['age'] for c in allc if c['age'] == c['age']]
log.append(f'candidate ages: {len(ages)}; <18 or >40: {sum(a < 18 or a > 40 for a in ages)}')
ap = [age(r, b) for b in basho for r in M[b]]
apv = [a for a in ap if a == a]
log.append(f'all makuuchi entries: {len(ap)}, missing age {len(ap)-len(apv)}, <17 {sum(a<17 for a in apv)} >42 {sum(a>42 for a in apv)}')
log.append(f'ozeki first-time promotees missing age: {sum(c["age"]!=c["age"] for c in OP)}; yokozuna promotees missing age: {sum(c["age"]!=c["age"] for c in YP)}')

# =====================================================================
# I
# =====================================================================
print('\n' + '=' * 30, 'I', '=' * 30)
print(' Yokozuna (era2 = early/late by n<=198801; era4 = ozeki eras)')
groups_report(YC, lambda c: (c['typ'], c['tot']), '(type, tot)')
groups_report(YC, lambda c: (c['typ'], c['tot'], c['late']), '(type, tot, era2)')
groups_report(YC, lambda c: (c['typ'], c['wp'], c['wq'], c['late']), '(type, wp, wq, era2)')
groups_report(YC, lambda c: (c['typ'], c['tot'], c['era4']), '(type, tot, era4)')
groups_report(YC, lambda c: (c['typ'], c['wp'], c['wq'], c['era4']), '(type, wp, wq, era4)')
for lab, f in [('early', lambda c: not c['late']), ('late', lambda c: c['late'])] + [(ERAS[e], (lambda e: lambda c: c['era4'] == e)(e)) for e in range(4)]:
    s = [c for c in YC if f(c)]; pr = [c['tot'] for c in s if c['prom']]
    ps = [c for c in s if not c['prom'] and c['tot'] >= 26]
    mm = f'tot min={min(pr)} median={md(pr)}' if len(pr) >= 3 else 'tot min/median not shown (fewer than 3 promotions)'
    print(f'  {lab:8} cands={len(s):4} promoted={len(pr):2} {mm}  passed tot>=26: {len(ps)} (q=Y: {sum(c["cq"]=="Y" for c in ps)})')
print('\n Ozeki')
groups_report(OC, lambda c: c['tot'], '(tot)')
groups_report(OC, lambda c: (c['tot'], c['ap_san']), '(tot, ap_san)')
groups_report(OC, lambda c: (c['tot'], c['ap_san'], c['era']), '(tot, ap_san, era)')
groups_report(OC, lambda c: (c['wa'], c['wp'], c['wq'], c['ap_san'], c['era']), '(wa, wp, wq, ap_san, era)')
print('  ap_san candidates: promoted/count by tot (34 and more pooled)')
print('   ' + '  '.join(f'{T}: {pr_ct([c for c in OC if c["ap_san"] and c["tot"]==T])}' for T in range(28, 34)) + f'  34+: {pr_ct([c for c in OC if c["ap_san"] and c["tot"]>=34])}')
print('  non-ap_san candidates: promoted/count by tot (reference; pooled 28-32 and 33+)')
print(f'   28-32: {pr_ct([c for c in OC if not c["ap_san"] and 28 <= c["tot"] <= 32])}  33+: {pr_ct([c for c in OC if not c["ap_san"] and c["tot"] >= 33])}')
for e in range(4):
    pr = [c['tot'] for c in OP if c['era'] == e]
    print(f'  {ERAS[e]:8} promoted={len(pr)} tot min={min(pr)} median={md(pr)}')

# =====================================================================
# J  yokozuna careers
# =====================================================================
print('\n' + '=' * 30, 'J', '=' * 30)
def ytype(c): return 'YY' if c['typ'] == 'YY' else ('Y-other' if 'Y' in c['typ'] else 'noY')
def ytot(c): return '<=25' if c['tot'] <= 25 else ('26-27' if c['tot'] <= 27 else '>=28')
car = []
for c in YP:
    r = c['r']; i0 = idx[c['n']]
    bs = []
    for b in basho[i0:]:
        if isYk(b, r): bs.append(b)
        else: break
    allyk = [b for b in basho if b >= c['n'] and isYk(b, r)]
    if len(allyk) != len(bs): log.append('non-contiguous yokozuna tenure')
    six = basho[i0:i0 + 6]
    ab = 0
    for b in bs:
        e = M[b][r]; ab += e['absent'] + e['floss'] + (15 - e['nrec'] if e['nrec'] < 15 else 0)
    car.append(dict(c=c, r=r, bs=bs, ten=len(bs), yu=sum(Y[b] == r for b in bs), active=isYk(LAST, r),
                    six_w=np.mean([wins(b, r) for b in six]), six_y=sum(Y[b] == r for b in six), nsix=len(six),
                    abs_rate=ab / (15 * len(bs)), ytype=ytype(c), ytot=ytot(c), age=c['age'],
                    lastage=age(r, bs[-1])))
print(f' promotees {len(car)}; active {sum(x["active"] for x in car)}; six-basho window shorter than 6: {sum(x["nsix"]<6 for x in car)}')
log.append('yokozuna absence rate = (absent + fusen loss + missing record days up to 15) / (15*tenure)')
def ysum(S, lab):
    ret = [x for x in S if not x['active']]
    print(f'  {lab:8} n={len(S):2}  six mean W={nm([x["six_w"] for x in S]):.3f} six yusho total={sum(x["six_y"] for x in S)} (per person {nm([x["six_y"] for x in S]):.3f})'
          f'  tenure mean={nm([x["ten"] for x in S]):.2f} med={md([x["ten"] for x in S])}'
          f'  yusho mean={nm([x["yu"] for x in S]):.2f} med={md([x["yu"] for x in S])}'
          + (f' tenure<12 among retired={cnt(sum(x["ten"]<12 for x in ret), len(ret))}' if lab != 'all' else '')
          + f' absence rate (pooled)={sum(x["abs_rate"]*x["ten"] for x in S)/sum(x["ten"] for x in S):.3f} (mean of persons {nm([x["abs_rate"] for x in S]):.3f})')
print(' by type')
for t in ['YY', 'Y-other', 'noY']: ysum([x for x in car if x['ytype'] == t], t)
print(' by tot')
for t in ['<=25', '26-27', '>=28']: ysum([x for x in car if x['ytot'] == t], t)
ysum(car, 'all')
BK = [('1-6', 1, 6), ('7-12', 7, 12), ('13-18', 13, 18), ('19+', 19, 10 ** 6)]
def tenure_buckets(S, rankcheck):
    for lab, lo, hi in BK:
        ppl = 0; nb = 0; W = 0; w2 = l2 = 0; yu = 0; lt8 = 0
        for x in S:
            sub = x['bs'][lo - 1:hi]
            if not sub: continue
            ppl += 1
            for b in sub:
                e = M[b][x['r']]; nb += 1; W += e['w']; w2 += e['win']; l2 += e['loss']; yu += Y[b] == x['r']; lt8 += e['w'] < 8
        if ppl < 3:
            print(f'     {lab:6} people={ppl:2} (fewer than 3 wrestlers: basho count and means not shown)'); continue
        print(f'     {lab:6} people={ppl:2} basho={nb:4} meanW={W/nb if nb else float("nan"):.3f} winrate(win/loss)={w2/(w2+l2) if w2+l2 else float("nan"):.3f} yusho/basho={yu/nb if nb else float("nan"):.3f} <8W share={lt8/nb if nb else float("nan"):.3f}')
print(' yokozuna tenure buckets by type')
for t in ['YY', 'Y-other', 'noY', None]:
    print(f'   type={t or "all"}')
    tenure_buckets([x for x in car if t is None or x['ytype'] == t], 'Yokozuna')
noY = [c for c in YP if 'Y' not in c['typ']]
print(f'\n noY promotions: {len(noY)}; all n early (<=198801): {all(not c["late"] for c in noY)}; types {dict(collections.Counter(c["typ"] for c in noY))}; tot range {min(c["tot"] for c in noY)}-{max(c["tot"] for c in noY)} (individual values not shown)')
sim = [c for c in YC if not c['prom'] and 'Y' not in c['typ'] and c['tot'] >= 25 and c['cq'] in 'DJ']
simr = {c['r'] for c in sim}
later = {r for r in simr if any(isYk(b, r) for b in basho if b > min(c['q'] for c in sim if c['r'] == r))}
print(f' passed with noY, tot>=25, q in D/J: {len(sim)} cases, {len(simr)} rikishi, later yokozuna: {cnt(len(later), len(simr))}; early/late cases {sum(not c["late"] for c in sim)}/{sum(c["late"] for c in sim)}')
sim_pr = [c for c in YC if c['prom'] and 'Y' not in c['typ'] and c['tot'] >= 25 and c['cq'] in 'DJ']
print(f'   (promoted under same condition: {len(sim_pr)})')

# ----- ozeki careers -----
print('\n ozeki first tenure')
oca = []
for c in OP:
    r = c['r']; i0 = idx[c['n']]
    bs = []
    for b in basho[i0:]:
        if isO(b, r): bs.append(b)
        else: break
    six = basho[i0:i0 + 6]
    win12 = basho[i0:i0 + 12]
    oca.append(dict(c=c, r=r, bs=bs, ten=len(bs), six_w=np.mean([wins(b, r) for b in six]),
                    mw=nm([M[b][r]['w'] for b in bs]), s10=np.mean([M[b][r]['w'] >= 10 for b in bs]),
                    s8=np.mean([M[b][r]['w'] < 8 for b in bs]), yu=sum(Y[b] == r for b in bs),
                    lateY=any(isYk(b, r) for b in basho if b > c['n']),
                    dem12=any(r in M[b] and rk(b, r) not in ('Ozeki', 'Yokozuna') for b in win12),
                    active=isO(LAST, r) and len(bs) == len(basho) - i0, tot=c['tot'], n=c['n'], age=c['age']))
print(f'  promotees {len(oca)}; first tenure still running at last basho: {sum(x["active"] for x in oca)}')
log.append('ozeki first tenure = contiguous basho from n with rank Ozeki; ends at first non-Ozeki rank or absence from makuuchi roster')
log.append('demoted within 12 = some basho in n..n+11 where rikishi is on makuuchi roster with rank other than Ozeki/Yokozuna')
def osum(S, lab):
    print(f'  {lab:18} n={len(S):2} six meanW={nm([x["six_w"] for x in S]):.3f} tenure med={md([x["ten"] for x in S])} mean={nm([x["ten"] for x in S]):.2f}'
          f' meanW(person-mean)={nm([x["mw"] for x in S]):.3f} meanW(pooled)={sum(x["mw"]*x["ten"] for x in S)/sum(x["ten"] for x in S):.3f}'
          f' >=10 share(pooled)={sum(x["s10"]*x["ten"] for x in S)/sum(x["ten"] for x in S):.3f} (person-mean {nm([x["s10"] for x in S]):.3f})'
          f' <8 share(pooled)={sum(x["s8"]*x["ten"] for x in S)/sum(x["ten"] for x in S):.3f} (person-mean {nm([x["s8"] for x in S]):.3f})'
          f' yusho (first tenure) mean={nm([x["yu"] for x in S]):.3f} laterY={cnt(sum(x["lateY"] for x in S), len(S))} dem12={cnt(sum(x["dem12"] for x in S), len(S))}')
for lab, f in [('<=31', lambda t: t <= 31), ('32', lambda t: t == 32), ('33', lambda t: t == 33), ('34', lambda t: t == 34), ('>=35', lambda t: t >= 35)]:
    osum([x for x in oca if f(x['tot'])], lab)
osum(oca, 'all')
for lab, f in [('<=32 & n<=1979', lambda x: x['tot'] <= 32 and x['n'] <= '197911'), ('>=33 & n<=1979', lambda x: x['tot'] >= 33 and x['n'] <= '197911'),
               ('<=32 & n>=1980', lambda x: x['tot'] <= 32 and x['n'] >= '198001'), ('>=33 & n>=1980', lambda x: x['tot'] >= 33 and x['n'] >= '198001')]:
    osum([x for x in oca if f(x)], lab)
print(' ozeki first-tenure buckets')
for lab, f in [('<=32', lambda t: t <= 32), ('33', lambda t: t == 33), ('>=34', lambda t: t >= 34), ('all', lambda t: True)]:
    print(f'   tot {lab}')
    tenure_buckets([x for x in oca if f(x['tot'])], 'Ozeki')
def later_oz(r, q): return any(isO(b, r) for b in basho if b > q)
B1 = [c for c in OC if 30 <= c['tot'] <= 32 and c['ap_san'] and c['wq'] >= 10]
B1n = [c for c in B1 if not c['prom']]; r1 = {c['r'] for c in B1n}
print(f'\n tot30-32 & ap_san & q>=10: passed {len(B1n)} cases, {len(r1)} rikishi, later ozeki {cnt(sum(later_oz(r, min(c["q"] for c in B1n if c["r"]==r)) for r in r1), len(r1))}; promoted {sum(c["prom"] for c in B1)}')
B2n = [c for c in OC if c['tot'] >= 33 and not c['prom']]; r2 = {c['r'] for c in B2n}
print(f' tot>=33 passed: {len(B2n)} cases, {len(r2)} rikishi, later ozeki {cnt(sum(later_oz(r, min(c["q"] for c in B2n if c["r"]==r)) for r in r2), len(r2))}')

# =====================================================================
# K  age
# =====================================================================
print('\n' + '=' * 30, 'K', '=' * 30)
ya = [c['age'] for c in YP]
print(f' yokozuna promotees age: mean={nm(ya):.1f}  early mean={nm([c["age"] for c in YP if not c["late"]]):.1f} (n={sum(not c["late"] for c in YP)})  late mean={nm([c["age"] for c in YP if c["late"]]):.1f} (n={sum(c["late"] for c in YP)})')
print('   by type: ' + '  '.join(f'{t}: {nm([c["age"] for c in YP if ytype(c)==t]):.1f} (n={sum(ytype(c)==t for c in YP)})' for t in ['YY', 'Y-other', 'noY']))
GB = [c for c in YC if c['tot'] >= 25 and c['cq'] in 'YDJ' and c['typ'] != 'YY']
print(f' boundary set n={len(GB)} promoted={sum(c["prom"] for c in GB)}')
def alay(a): return '<25' if a < 25 else '25-27' if a < 28 else '28-29' if a < 30 else '30+'
for lab, f in [('all', lambda c: True), ('early', lambda c: not c['late']), ('late', lambda c: c['late'])]:
    s = [c for c in GB if f(c)]
    a1 = [c['age'] for c in s if c['prom']]; a0 = [c['age'] for c in s if not c['prom']]
    pp = perm(a1, a0)
    mm = f'promoted age={nm(a1):.1f} (n={len(a1)}) passed age={nm(a0):.1f} (n={len(a0)})' if min(len(a1), len(a0)) >= 5 else f'promoted n={len(a1)} passed n={len(a0)} (means not shown: a group has fewer than 5)'
    print(f'  {lab:5} n={len(s)} {mm} perm p={pp:.4f}   '
          + ('  '.join(f'{L}: {pr_ct([c for c in s if alay(c["age"])==L])}' for L in ['<25', '25-27', '28-29', '30+']) if lab == 'all' else '(age bands by period not shown)'))

# logistic 264
S = [c for c in YC if c['tot'] >= 22]
print(f'\n yokozuna logistic set tot>=22: n={len(S)}, promoted={sum(c["prom"] for c in S)}, missing age={sum(c["age"]!=c["age"] for c in S)}')
S = [c for c in S if c['age'] == c['age']]
names = ['tot-26', 'nY', 'qY', 'nDJ', 'late', 'age-27']
X = np.array([[1.0, c['tot'] - 26, c['nY'], c['qY'], c['nDJ'], float(c['late']), c['age'] - 27] for c in S])
y = np.array([float(c['prom']) for c in S]); g = np.array([c['r'] for c in S])
print(' base model (Firth = Jeffreys-prior penalised likelihood; ridge = L2 on standardised non-intercept cols; CI = rikishi cluster bootstrap percentile)')
for lab, f in [('Firth', fit_firth), ('ridge lam=1', lambda X, y: fit_ridge_std(X, y, 1.0))]:
    report_fit(lab, f, X, y, g, names)
Xi = np.column_stack([X, X[:, 6] * X[:, 5]]); namesi = names + ['age27*late']
print(' + interaction')
for lab, f in [('Firth', fit_firth), ('MLE', fit_mle), ('ridge lam=0.25', lambda X, y: fit_ridge_std(X, y, 0.25)),
               ('ridge lam=1', lambda X, y: fit_ridge_std(X, y, 1.0)), ('ridge lam=4', lambda X, y: fit_ridge_std(X, y, 4.0)),
               ('ridge lam=16', lambda X, y: fit_ridge_std(X, y, 16.0))]:
    report_fit(lab, f, Xi, y, g, namesi, show=['age-27', 'age27*late', 'late'])
print('  implied age slope in late period (Firth): age + age*late')
b = fit_firth(Xi, y); bs, _ = boot(fit_firth, Xi, y, g)
sl = bs[:, 6] + bs[:, 7]
print(f'    early slope {b[6]:+.4f}  late slope {b[6]+b[7]:+.4f} 95%[{np.percentile(sl,2.5):+.4f},{np.percentile(sl,97.5):+.4f}]')
print('  separate fits by period (Firth, without late dummy)')
for lab, f in [('early', lambda c: not c['late']), ('late', lambda c: c['late'])]:
    s = [c for c in S if f(c)]
    Xs = np.array([[1.0, c['tot'] - 26, c['nY'], c['qY'], c['nDJ'], c['age'] - 27] for c in s])
    ys = np.array([float(c['prom']) for c in s]); gs = np.array([c['r'] for c in s])
    report_fit(f'Firth {lab}', fit_firth, Xs, ys, gs, ['tot-26', 'nY', 'qY', 'nDJ', 'age-27'], show=['age-27'])

# exact tests within late boundary
print('\n boundary late: age vs promotion')
L = [c for c in GB if c['late']]
ages_ = np.array([c['age'] for c in L]); pr_ = np.array([c['prom'] for c in L])
rnk = stats.rankdata(ages_); k = int(pr_.sum()); obs = rnk[pr_].sum()
allsums = np.array([rnk[list(cmb)].sum() for cmb in itertools.combinations(range(len(L)), k)])
mu = allsums.mean()
print(f'  n={len(L)} promoted={k} (means not shown: fewer than 5 promoted)')
print(f'  exact rank-sum (full enumeration C({len(L)},{k})={len(allsums)}): obs rank sum={obs} (null mean {mu:.1f}); one-sided P(<=obs)={np.mean(allsums<=obs+1e-9):.4f}; two-sided P(|.-mu|>=)={np.mean(np.abs(allsums-mu)>=abs(obs-mu)-1e-9):.4f}')
# rikishi level
dd = collections.defaultdict(list)
for c in L: dd[c['r']].append(c)
ra = np.array([np.mean([c['age'] for c in v]) for v in dd.values()]); rp = np.array([any(c['prom'] for c in v) for v in dd.values()])
rr = stats.rankdata(ra); k2 = int(rp.sum()); obs2 = rr[rp].sum()
alls2 = np.array([rr[list(cmb)].sum() for cmb in itertools.combinations(range(len(ra)), k2)]); mu2 = alls2.mean()
print(f'  rikishi-level (mean age over candidacies; promoted-ever): n={len(ra)} promoted={k2}; exact rank-sum one-sided P(<=obs)={np.mean(alls2<=obs2+1e-9):.4f} two-sided={np.mean(np.abs(alls2-mu2)>=abs(obs2-mu2)-1e-9):.4f}')
# first-candidacy age
ra1 = np.array([min(v, key=lambda c: c['q'])['age'] for v in dd.values()])
rr1 = stats.rankdata(ra1); obs3 = rr1[rp].sum()
alls3 = np.array([rr1[list(cmb)].sum() for cmb in itertools.combinations(range(len(ra1)), k2)]); mu3 = alls3.mean()
print(f'  rikishi-level (age at first boundary candidacy): exact one-sided P(<=obs)={np.mean(alls3<=obs3+1e-9):.4f} two-sided={np.mean(np.abs(alls3-mu3)>=abs(obs3-mu3)-1e-9):.4f}')
# early boundary for comparison
E = [c for c in GB if not c['late']]
ae = np.array([c['age'] for c in E]); pe = np.array([c['prom'] for c in E]); re_ = stats.rankdata(ae)
U = stats.mannwhitneyu(ae[pe], ae[~pe], alternative='two-sided')
print(f'  (early boundary for comparison: Mann-Whitney U={U.statistic:.1f} p={U.pvalue:.4f}, promoted mean {ae[pe].mean():.1f} vs {ae[~pe].mean():.1f})')

# tenure vs age
print('\n yokozuna tenure and age at promotion (age-band breakdown of careers not shown)')
ret = [x for x in car if not x['active']]
def ylay(a): return '<25' if a < 25 else '25-27' if a < 28 else '28+'
for lab, key in [('age', 'age'), ('tot', None)]:
    xv = [x['age'] if key else x['c']['tot'] for x in ret]
    for m in ['ten', 'yu']:
        rho, pp, nn = spear(xv, [x[m] for x in ret])
        print(f'  Spearman({lab}, {m}) retired n={nn}: rho={rho:+.3f} perm p={pp:.4f}')
    xv2 = [x['age'] if key else x['c']['tot'] for x in car]
    for m in ['ten', 'yu']:
        rho, pp, nn = spear(xv2, [x[m] for x in car])
        print(f'  Spearman({lab}, {m}) all n={nn}: rho={rho:+.3f} perm p={pp:.4f}')

# ozeki age
print('\n ozeki promotees age')
oa = [c['age'] for c in OP]
print(f'  mean={nm(oa):.1f}')
print('  by era: ' + '  '.join(f'{ERAS[e]}: {nm([c["age"] for c in OP if c["era"]==e]):.1f} (n={sum(c["era"]==e for c in OP)})' for e in range(4)))
print('  by tot: ' + '  '.join(f'{lab}: {nm([c["age"] for c in OP if f(c["tot"])]):.1f} (n={sum(f(c["tot"]) for c in OP)})' for lab, f in [('<=32', lambda t: t <= 32), ('33', lambda t: t == 33), ('>=34', lambda t: t >= 34)]))
OB = [c for c in OC if 30 <= c['tot'] <= 33 and c['ap_san']]
def olay(a): return '<23' if a < 23 else '23-24' if a < 25 else '25-26' if a < 27 else '27-28' if a < 29 else '29+'
OL = ['<23', '23-24', '25-26', '27-28', '29+']
a1 = [c['age'] for c in OB if c['prom']]; a0 = [c['age'] for c in OB if not c['prom']]
print(f' ozeki boundary (tot30-33, ap_san): n={len(OB)} promoted={len(a1)} age prom={nm(a1):.1f} passed={nm(a0):.1f} perm p={perm(a1, a0):.4f}  missing age={sum(c["age"]!=c["age"] for c in OB)}')
print('   all: ' + '  '.join(f'{L_}: {pr_ct([c for c in OB if olay(c["age"])==L_])}' for L_ in OL))
print('   (age bands by total not shown)')

S = [c for c in OC if c['tot'] >= 28]
print(f'\n ozeki logistic set tot>=28: n={len(S)} promoted={sum(c["prom"] for c in S)} missing age={sum(c["age"]!=c["age"] for c in S)}')
S = sorted([c for c in S if c['age'] == c['age']], key=lambda c: c['q'])
cntr = collections.Counter()
for c in S:
    c['nth'] = min(cntr[c['r']], 5); cntr[c['r']] += 1
base = lambda c: [1.0, c['tot'] - 33, c['wq'] - 11, float(c['ap_san']), c['nozeki'], float(c['era'] == 1), float(c['era'] == 2), float(c['era'] == 3), c['age'] - 25]
bn = ['tot-33', 'wq-11', 'ap_san', 'nozeki', 'era80', 'era00', 'era12', 'age-25']
y = np.array([float(c['prom']) for c in S]); g = np.array([c['r'] for c in S])
X = np.array([base(c) for c in S])
for lab, f in [('Firth', fit_firth), ('ridge lam=0.5', lambda X, y: fit_ridge_std(X, y, 0.5)), ('ridge lam=2', lambda X, y: fit_ridge_std(X, y, 2.0)), ('ridge lam=8', lambda X, y: fit_ridge_std(X, y, 8.0))]:
    report_fit(lab, f, X, y, g, bn, show=None if lab == 'Firth' else ['age-25'])
print('  nth distribution:', dict(sorted(collections.Counter(c['nth'] for c in S).items())))
print('  Spearman among set: age~nth={:+.3f} age~mk_ten={:+.3f} age~san_ten={:+.3f}'.format(
    stats.spearmanr([c['age'] for c in S], [c['nth'] for c in S])[0], stats.spearmanr([c['age'] for c in S], [c['mk_ten'] for c in S])[0], stats.spearmanr([c['age'] for c in S], [c['san_ten'] for c in S])[0]))
for extra in [['nth'], ['mk_ten'], ['san_ten'], ['nth', 'mk_ten', 'san_ten']]:
    Xe = np.column_stack([X] + [np.array([c[v] for c in S], float) for v in extra])
    for lab, f in [('Firth', fit_firth), ('ridge lam=2', lambda X, y: fit_ridge_std(X, y, 2.0))]:
        report_fit(f'{lab} +{"+".join(extra)}', f, Xe, y, g, bn + extra, show=['age-25'] + extra)
print('  (mk_ten counts basho on makuuchi roster in data up to q; data starts 1958/03 so left-truncated for early careers)')

print('\n ozeki promotees by age at promotion')
def olay2(a): return '<23' if a < 23 else '23-24' if a < 25 else '25-26' if a < 27 else '27+'
for L_ in ['<23', '23-24', '25-26', '27+']:
    s = [x for x in oca if olay2(x['age']) == L_]
    print(f'  {L_:6} n={len(s):2} laterY={cnt(sum(x["lateY"] for x in s), len(s))}  (mean wins, demotions and tenure by age band not shown)')
for lab, xv in [('age', [x['age'] for x in oca]), ('tot', [x['tot'] for x in oca])]:
    for m in ['lateY', 'mw', 'dem12', 'ten']:
        rho, pp, nn = spear(xv, [float(x[m]) for x in oca])
        print(f'  Spearman({lab}, {m}) n={nn}: rho={rho:+.3f} perm p={pp:.4f}')
a1 = [x['age'] for x in oca if x['lateY']]; a0 = [x['age'] for x in oca if not x['lateY']]
print(f'  age laterY={nm(a1):.1f} (n={len(a1)}) vs not={nm(a0):.1f} (n={len(a0)}) perm p={perm(a1, a0):.4f}')
Xl = np.array([[1.0, x['age'] - 25, x['tot'] - 33] for x in oca]); yl = np.array([float(x['lateY']) for x in oca]); gl = np.array([x['r'] for x in oca])
report_fit('Firth laterY ~ age + tot', fit_firth, Xl, yl, gl, ['age-25', 'tot-33'])

print('\n=== LOG ===')
for x in log: print(x)
