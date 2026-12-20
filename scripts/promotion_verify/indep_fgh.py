#!/usr/bin/env python3
"""Independent re-implementation of parts F, G, H (yokozuna boundary, yokozuna careers, ozeki promotion).
Reads only data/ and data_basho/. Usage: python3 indep_fgh.py [record|field] > out_fgh_<mode>.txt
mode=record: wins = count of 'win'+'fusen win' in record (default)
mode=field : wins = JSON 'wins' field (fallback to record count if field is None)"""
import json, glob, os, sys, collections
import numpy as np
np.seterr(all='ignore')
from scipy import stats

MODE = sys.argv[1] if len(sys.argv) > 1 else 'record'
import os as _os; ROOT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')
rng = np.random.default_rng(20261220)
NPERM = 10000
NBOOT = 1000
log = []

# ---------------- load ----------------
def load(bid):
    d = json.load(open(f'{ROOT}/data/{bid}_Makuuchi.json'))
    out = {}
    for s in ('east', 'west'):
        for e in d.get(s) or []:
            rec = e.get('record') or []
            res = [x.get('result', '') for x in rec]
            wr = sum(x in ('win', 'fusen win') for x in res)
            w = wr
            if MODE == 'field' and e.get('wins') is not None:
                w = e['wins']
            out[e['rikishiID']] = dict(
                rank=e['rank'], w=w, wrec=wr,
                win=sum(x == 'win' for x in res), fwin=sum(x == 'fusen win' for x in res),
                loss=sum(x == 'loss' for x in res), floss=sum(x == 'fusen loss' for x in res),
                absent=sum(x == 'absent' for x in res), blank=sum(x == '' for x in res),
                nrec=len(rec), rec=rec)
    return out

all_ids = sorted({os.path.basename(f)[:6] for f in glob.glob(f'{ROOT}/data/*_Makuuchi.json')})
M, Y = {}, {}
for b in all_ids:
    M[b] = load(b)
    Y[b] = None
    fb = f'{ROOT}/data_basho/{b}.json'
    if os.path.exists(fb):
        ys = [x['rikishiId'] for x in (json.load(open(fb)).get('yusho') or []) if x.get('type') == 'Makuuchi']
        if len(ys) == 1: Y[b] = ys[0]
        elif len(ys) > 1: log.append(f'multiple yusho {b}')
basho = [b for b in all_ids if M[b]]
idx = {b: i for i, b in enumerate(basho)}
LAST = basho[-1]
log.append(f'mode={MODE}; basho {basho[0]}..{LAST}, n={len(basho)}; skipped empty: {[b for b in all_ids if not M[b]]}')
log.append(f'basho with unknown makuuchi yusho: {[b for b in basho if Y[b] is None]}')

def rk(b, r):
    return M[b][r]['rank'].split()[0] if r in M[b] else None
def isO(b, r): return rk(b, r) == 'Ozeki'
def isYk(b, r): return rk(b, r) == 'Yokozuna'
def nrank(b, name): return sum(v['rank'].startswith(name) for v in M[b].values())

cls = {}
maxw = {}
for b in basho:
    maxw[b] = max(v['w'] for v in M[b].values())
    W = Y[b]
    if W is None: cls[b] = None; continue
    mx = maxw[b]
    mxn = max(v['w'] for r, v in M[b].items() if r != W)
    cls[b] = {r: ('Y' if r == W else 'D' if v['w'] == mx else 'J' if v['w'] == mxn else 'X') for r, v in M[b].items()}

# ---------------- stats helpers ----------------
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
    rho = stats.spearmanr(x, y)[0]
    cnt = sum(abs(stats.spearmanr(x, rng.permutation(y))[0]) >= abs(rho) - 1e-12 for _ in range(B))
    return rho, (cnt + 1) / (B + 1)

def nm(x):
    x = [v for v in x if v == v]
    return np.mean(x) if x else float('nan')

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
    """L2-penalised logistic; non-intercept columns standardised (by full-sample sd passed via closure), intercept unpenalised.
    Returns coefficients on the original scale."""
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

def prev_basho(b, k=1):
    i = idx[b] - k
    return basho[i] if i >= 0 else None

# =====================================================================
# F
# =====================================================================
print('=' * 30, 'F', '=' * 30)
cands = []
for i in range(1, len(basho) - 1):
    p, q, n = basho[i - 1], basho[i], basho[i + 1]
    if q < '196001': continue
    for r in M[q]:
        if not (isO(q, r) and isO(p, r)) or r not in M[n]: continue
        if cls[p] is None or cls[q] is None: continue
        cands.append(dict(r=r, p=p, q=q, n=n, cp=cls[p][r], cq=cls[q][r],
                          wp=M[p][r]['w'], wq=M[q][r]['w'], tot=M[p][r]['w'] + M[q][r]['w'],
                          prom=isYk(n, r), late=n > '198801'))
print('all candidates', len(cands), 'promoted', sum(c['prom'] for c in cands))

def yo_rate(b, r):
    w = l = 0
    for x in M[b][r]['rec']:
        o = x.get('opponentID')
        if x.get('result') not in ('win', 'loss') or o is None or o not in M[b]: continue
        if rk(b, o) in ('Yokozuna', 'Ozeki'):
            w += x['result'] == 'win'; l += x['result'] == 'loss'
    return w, l

for c in cands:
    r, p, q = c['r'], c['p'], c['q']
    pp = prev_basho(p)
    c['wpp'] = M[pp][r]['w'] if (pp and r in M[pp]) else float('nan')
    c['qY'] = float(c['cq'] == 'Y')
    c['nY'] = (c['cp'] == 'Y') + (c['cq'] == 'Y')
    c['gap'] = maxw[q] - c['wq']
    w1, l1 = yo_rate(p, r); w2, l2 = yo_rate(q, r)
    c['yo_rate'] = (w1 + w2) / (w1 + w2 + l1 + l2) if (w1 + w2 + l1 + l2) else float('nan')
    c['yo_n'] = w1 + w2 + l1 + l2
    c['nyoko'] = nrank(q, 'Yokozuna')
    c['prior_yusho'] = sum(Y[b] == r for b in basho if b < p)
    c['oz_tenure'] = sum(isO(b, r) for b in basho if b <= q)

G = [c for c in cands if c['tot'] >= 25 and c['cq'] in 'YDJ' and c['cp'] + c['cq'] != 'YY']
print('\nboundary set (tot>=25, cq in YDJ, not YY)')
for lab, s in [('all', G), ('early', [c for c in G if not c['late']]), ('late', [c for c in G if c['late']])]:
    print(f'  {lab:5}: n={len(s)}  promoted={sum(c["prom"] for c in s)}  rikishi={len({c["r"] for c in s})}')
print('  yo_rate undefined (no Y/O bouts):', sum(c['yo_rate'] != c['yo_rate'] for c in G), ' wpp missing:', sum(c['wpp'] != c['wpp'] for c in G))

VARS = [('tot', '2場所計'), ('wq', 'q勝'), ('wp', 'p勝'), ('wpp', 'pの前の場所勝'), ('qY', 'qがY'), ('nY', 'Y回数'),
        ('gap', '最多勝との差'), ('yo_rate', '横綱大関戦勝率'), ('nyoko', 'q横綱数'), ('prior_yusho', 'p前の優勝回数'),
        ('oz_tenure', 'qまで大関在位')]
for lab, s in [('all', G), ('early', [c for c in G if not c['late']]), ('late', [c for c in G if c['late']])]:
    pr = [c for c in s if c['prom']]; ps = [c for c in s if not c['prom']]
    print(f'\n  [{lab}] promoted n={len(pr)} vs passed n={len(ps)}')
    for v, jl in VARS:
        a = [c[v] for c in pr]; bb = [c[v] for c in ps]
        print(f'    {v:12} {nm(a):7.3f} vs {nm(bb):7.3f}  diff={nm(a)-nm(bb):+.3f}  perm p={perm(a, bb):.4f}')

print('\n  promoted/count by number of yokozuna on q banzuke')
for lab, s in [('all', G), ('early', [c for c in G if not c['late']]), ('late', [c for c in G if c['late']])]:
    row = []
    for k, f in [('0', lambda x: x == 0), ('1', lambda x: x == 1), ('2', lambda x: x == 2), ('3+', lambda x: x >= 3)]:
        ss = [c for c in s if f(c['nyoko'])]
        row.append(f'{k}: {sum(c["prom"] for c in ss)}/{len(ss)}')
    print(f'    {lab:5} ' + '  '.join(row))

print('\n  composition early vs late (boundary candidates)')
E_ = [c for c in G if not c['late']]; L_ = [c for c in G if c['late']]
for v, jl in VARS:
    a = [c[v] for c in E_]; bb = [c[v] for c in L_]
    print(f'    {v:12} early {nm(a):7.3f}  late {nm(bb):7.3f}  perm p={perm(a, bb):.4f}')

# logistic
print('\n  stepwise logistic on boundary set (y = promoted)')
yv = np.array([float(c['prom']) for c in G]); grp = np.array([c['r'] for c in G])
Gm = [c for c in G if c['yo_rate'] == c['yo_rate']]
steps = [('M1 late', ['late']), ('M2 +tot,qY', ['late', 'tot', 'qY']),
         ('M3 +gap,yo_rate', ['late', 'tot', 'qY', 'gap', 'yo_rate']),
         ('M4 +nyoko', ['late', 'tot', 'qY', 'gap', 'yo_rate', 'nyoko'])]
for meth, fitf in [('Firth', fit_firth), ('ridge(std, lam=1)', lambda X, y: fit_ridge_std(X, y, 1.0))]:
    print(f'   method: {meth}')
    for lab, vs in steps:
        S = Gm if ('yo_rate' in vs) else G
        X = np.array([[1.0] + [float(c[v]) for v in vs] for c in S])
        y = np.array([float(c['prom']) for c in S]); g = np.array([c['r'] for c in S])
        b = fitf(X, y)
        bs, bad = boot(fitf, X, y, g)
        lo, hi = np.percentile(bs[:, 1], [2.5, 97.5])
        print(f'    {lab:18} n={len(S)} late={b[1]:+.3f} (OR {np.exp(b[1]):.3f}) boot95%=[{lo:+.3f},{hi:+.3f}] B={len(bs)} drop={bad}  | '
              + ' '.join(f'{v}={bb:+.3f}' for v, bb in zip(vs[1:], b[2:])))

# =====================================================================
# G
# =====================================================================
print('\n' + '=' * 30, 'G', '=' * 30)
P = [c for c in cands if c['prom']]
print('promoted candidates', len(P), 'unique rikishi', len({c['r'] for c in P}))
car = []
for c in P:
    r = c['r']; bs = [b for b in basho if b >= c['n'] and isYk(b, r)]
    # check contiguity
    i0 = idx[c['n']]
    contig = all(isYk(basho[i0 + k], r) for k in range(len(bs)))
    if not contig: log.append(f'non-contiguous yokozuna tenure (anon) n={c["n"]}')
    ten = len(bs)
    yu = sum(Y[b] == r for b in bs)
    W = sum(M[b][r]['win'] + M[b][r]['fwin'] for b in bs); L = sum(M[b][r]['loss'] for b in bs)
    W2 = sum(M[b][r]['win'] for b in bs)
    ab_core = sum(M[b][r]['absent'] + M[b][r]['floss'] for b in bs)
    empty = sum(M[b][r]['nrec'] == 0 for b in bs)
    short = sum(15 - M[b][r]['nrec'] for b in bs if 0 < M[b][r]['nrec'] < 15)
    blanks = sum(M[b][r]['blank'] for b in bs)
    ab15 = ab_core + 15 * empty + short
    ab0 = ab_core
    full = sum(M[b][r]['nrec'] == 15 and M[b][r]['absent'] + M[b][r]['floss'] == 0
               and M[b][r]['win'] + M[b][r]['fwin'] + M[b][r]['loss'] == 15 for b in bs)
    full_relax = sum(M[b][r]['nrec'] > 0 and M[b][r]['absent'] + M[b][r]['floss'] == 0 and M[b][r]['nrec'] - M[b][r]['blank'] == M[b][r]['win'] + M[b][r]['fwin'] + M[b][r]['loss']
                     for b in bs)
    car.append(dict(r=r, n=c['n'], YY=c['cp'] + c['cq'] == 'YY', late=c['late'], tot=c['tot'],
                    active=isYk(LAST, r), ten=ten, yu=yu, yrate=yu / ten, wr=W / (W + L), wr_nofusen=W2 / (W2 + L),
                    ab15=ab15 / (15 * ten), ab0=ab0 / (15 * ten), full=full / ten, full_relax=full_relax / ten,
                    empty=empty, short=short, blanks=blanks))
print('tenure total', sum(x['ten'] for x in car), ' empty-record basho', sum(x['empty'] for x in car),
      ' short-record missing days', sum(x['short'] for x in car), ' blank results', sum(x['blanks'] for x in car),
      ' active', sum(x['active'] for x in car))
print('\nper-promotee table (anonymised, sorted by n)')
print('  n       type tot ten yu  yu/ten  wr     ab15   ab0    full  active')
for x in car:
    print(f'  {x["n"]} {"YY " if x["YY"] else "oth"} {x["tot"]:3} {x["ten"]:3} {x["yu"]:3}  {x["yrate"]:.3f}  {x["wr"]:.3f}  {x["ab15"]:.3f}  {x["ab0"]:.3f}  {x["full"]:.3f}  {int(x["active"])}')
MET = [('ten', '在位'), ('yu', '優勝'), ('yrate', '優勝/在位'), ('wr', '勝率'), ('wr_nofusen', '勝率(不戦勝除く)'),
       ('ab15', '休場率(空=15)'), ('ab0', '休場率(空=0)'), ('full', '皆勤率'), ('full_relax', '皆勤率(空白日許容)')]
for setlab, S in [('all', car), ('retired only', [x for x in car if not x['active']])]:
    print(f'\n [{setlab}] n={len(S)}  YY={sum(x["YY"] for x in S)}  early={sum(not x["late"] for x in S)}')
    print('   overall means: ' + ' '.join(f'{m}={nm([x[m] for x in S]):.3f}' for m, _ in MET))
    for glab, f in [('YY vs other', lambda x: x['YY']), ('early vs late', lambda x: not x['late'])]:
        a_ = [x for x in S if f(x)]; b_ = [x for x in S if not f(x)]
        print(f'   {glab}: n={len(a_)} vs {len(b_)}')
        for m, _ in MET:
            a = [x[m] for x in a_]; bb = [x[m] for x in b_]
            print(f'     {m:11} {nm(a):7.3f} vs {nm(bb):7.3f}  perm p={perm(a, bb):.4f}')
    print('   Spearman with tot:')
    for m, _ in MET:
        rho, pp = spear([x['tot'] for x in S], [x[m] for x in S])
        print(f'     {m:11} rho={rho:+.3f}  perm p={pp:.4f}')
    for glab, f in [('YY', lambda x: x['YY']), ('other', lambda x: not x['YY'])]:
        s = [x for x in S if f(x)]
        print(f'   {glab:5}: n={len(s)}  tenure<12: {sum(x["ten"] < 12 for x in s)}  yusho0: {sum(x["yu"] == 0 for x in s)}')

# =====================================================================
# H
# =====================================================================
print('\n' + '=' * 30, 'H', '=' * 30)
SAN = ('Sekiwake', 'Komusubi')
def era(n):
    return 0 if n <= '197911' else 1 if n <= '199911' else 2 if n <= '201111' else 3
ERAS = ['~1979', '1980-99', '2000-11', '2012~']
OH = []
for i in range(2, len(basho) - 1):
    a, p, q, n = basho[i - 2], basho[i - 1], basho[i], basho[i + 1]
    if q < '196001': continue
    for r in M[q]:
        if rk(q, r) not in SAN or r not in M[a] or r not in M[p] or r not in M[n]: continue
        if any(rk(b, r) in ('Ozeki', 'Yokozuna') for b in basho if b < q): continue
        ws = [M[a][r]['w'], M[p][r]['w'], M[q][r]['w']]
        OH.append(dict(r=r, a=a, p=p, q=q, n=n, qrank=rk(q, r), wa=ws[0], wp=ws[1], wq=ws[2], tot=sum(ws),
                       ap_san=rk(a, r) in SAN and rk(p, r) in SAN, a_san=rk(a, r) in SAN, p_san=rk(p, r) in SAN,
                       minw=min(ws), nyu=sum(Y[b] == r for b in (a, p, q)), nozeki=nrank(q, 'Ozeki'),
                       era=era(n), prom=isO(n, r)))
PR = [c for c in OH if c['prom']]
print('candidates', len(OH), 'promoted', len(PR), 'unique promoted rikishi', len({c['r'] for c in PR}))
# raw transitions
tr = []
for i in range(len(basho)):
    b = basho[i]
    if i == 0: continue
    pb = basho[i - 1]
    for r in M[b]:
        if isO(b, r) and rk(pb, r) not in ('Ozeki', 'Yokozuna'):
            prev_oz = any(rk(x, r) in ('Ozeki', 'Yokozuna') for x in basho if x < pb)
            tr.append((pb, b, r, prev_oz, rk(pb, r)))
t60 = [t for t in tr if t[1] >= '196001']
print(f'raw non-O/Y -> Ozeki transitions with new basho >=196001: {len(t60)}; of which previously O/Y (re-promotion): {sum(t[3] for t in t60)};'
      f' prev rank dist: {collections.Counter(t[4] for t in t60)}')
t60q = [t for t in tr if t[0] >= '196001']
print(f'  (with prev basho >=196001: {len(t60q)}, re-promotion {sum(t[3] for t in t60q)})')
promkeys = {(c['n'], c['r']) for c in PR}
first = [t for t in t60q if not t[3]]
miss = [t for t in first if (t[1], t[2]) not in promkeys]
print(f'  first-time promotions (prev>=196001) not captured as candidates: {len(miss)}  ' +
      str([(t[0], t[1], t[4]) for t in miss]))
for t in miss:
    pb = t[0]; r = t[2]
    a_ = prev_basho(pb, 2); p_ = prev_basho(pb, 1)
    log.append(f'missed promotion q={pb}: q-rank={t[4]}, a in makuuchi={r in M[a_]}, p in makuuchi={r in M[p_]}')
print('promoted q rank:', dict(collections.Counter(c['qrank'] for c in PR)), ' a&p both sanyaku:', sum(c['ap_san'] for c in PR))

print('\n promoted/count by 3-basho total')
hdr = '  tot   all      ' + '  '.join(f'{e:>8}' for e in ERAS)
print(hdr)
for T in list(range(28, 38)):
    row = [c for c in OH if c['tot'] == T]
    cells = [f'{sum(c["prom"] for c in row)}/{len(row)}']
    for e in range(4):
        rr = [c for c in row if c['era'] == e]; cells.append(f'{sum(c["prom"] for c in rr)}/{len(rr)}')
    print(f'  {T:3}  {cells[0]:>7}  ' + '  '.join(f'{x:>8}' for x in cells[1:]))
for lab, f in [('<28', lambda t: t < 28), ('>=38', lambda t: t >= 38), ('>=33', lambda t: t >= 33), ('<=32', lambda t: t <= 32)]:
    row = [c for c in OH if f(c['tot'])]
    cells = [f'{sum(c["prom"] for c in row)}/{len(row)}'] + [f'{sum(c["prom"] for c in row if c["era"]==e)}/{sum(c["era"]==e for c in row)}' for e in range(4)]
    print(f'  {lab:4} {cells[0]:>7}  ' + '  '.join(f'{x:>8}' for x in cells[1:]))
lo = [c for c in PR if c['tot'] <= 32]
print('\n promoted with tot<=32:', len(lo))
for c in sorted(lo, key=lambda c: c['n']):
    print(f'   n={c["n"]} q={c["qrank"]} wins a/p/q={c["wa"]}/{c["wp"]}/{c["wq"]} tot={c["tot"]} a&p sanyaku={c["ap_san"]} yusho in 3={c["nyu"]} ozeki on q={c["nozeki"]}')
hi = [c for c in OH if c['tot'] >= 33 and not c['prom']]
print(f'\n tot>=33 passed over: {len(hi)}; a or p not sanyaku: {sum(not c["ap_san"] for c in hi)}; q wins<=9: {sum(c["wq"] <= 9 for c in hi)};'
      f' any of 3 <=9: {sum(c["minw"] <= 9 for c in hi)}; none of these 3 conditions: {sum(c["ap_san"] and c["minw"] > 9 for c in hi)}')
for c in sorted(hi, key=lambda c: c['n']):
    if c['ap_san'] and c['minw'] > 9:
        print(f'   unexplained: n={c["n"]} q={c["qrank"]} {c["wa"]}/{c["wp"]}/{c["wq"]} tot={c["tot"]} ozeki on q={c["nozeki"]} yusho in 3={c["nyu"]}')
print('\n promoted tot by era (mean / min / n)')
for e in range(4):
    s = [c['tot'] for c in PR if c['era'] == e]
    print(f'   {ERAS[e]:8} mean={np.mean(s):.2f} min={min(s)} n={len(s)}')
s = [c['tot'] for c in PR]; print(f'   all      mean={np.mean(s):.2f} min={min(s)} n={len(s)}')

# logistic
print('\n logistic on candidates with tot>=28')
S = [c for c in OH if c['tot'] >= 28]
vn = ['tot-33', 'wq-11', 'ap_san', 'minw', 'nyu', 'nozeki', 'era80', 'era00', 'era12']
X = np.array([[1.0, c['tot'] - 33, c['wq'] - 11, float(c['ap_san']), c['minw'], c['nyu'], c['nozeki'],
               float(c['era'] == 1), float(c['era'] == 2), float(c['era'] == 3)] for c in S])
y = np.array([float(c['prom']) for c in S]); g = np.array([c['r'] for c in S])
print(f'  n={len(S)} events={int(y.sum())} rikishi={len(set(g))}')
fits = [('Firth', fit_firth), ('ridge lam=0.5', lambda X, y: fit_ridge_std(X, y, 0.5)),
        ('ridge lam=2', lambda X, y: fit_ridge_std(X, y, 2.0)), ('ridge lam=8', lambda X, y: fit_ridge_std(X, y, 8.0))]
rule_ok = sum((c['tot'] >= 33) == c['prom'] for c in S)
for lab, f in fits:
    b = f(X, y); bs, bad = boot(f, X, y, g)
    print(f'  [{lab}] boot B={len(bs)} drop={bad}')
    print(f'    {"const":8} {b[0]:+.3f}')
    for j, v in enumerate(vn):
        lo_, hi_ = np.percentile(bs[:, j + 1], [2.5, 97.5])
        print(f'    {v:8} {b[j+1]:+.3f}  boot95%=[{lo_:+.3f},{hi_:+.3f}]  P(>0)={np.mean(bs[:, j+1] > 0):.3f}')
    ph = 1 / (1 + np.exp(-X @ b))
    ok = np.sum((ph >= 0.5) == (y == 1))
    # leave-one-rikishi-out
    pl = np.zeros(len(y))
    for rr in set(g):
        m = g == rr
        bb = f(X[~m], y[~m]); pl[m] = 1 / (1 + np.exp(-X[m] @ bb))
    okcv = np.sum((pl >= 0.5) == (y == 1))
    print(f'    correct (in-sample, p>=.5): {ok}/{len(y)}   leave-one-rikishi-out: {okcv}/{len(y)}   rule tot>=33: {rule_ok}/{len(y)}')
    # log-loss / Brier
    print(f'    Brier in-sample {np.mean((ph - y)**2):.4f}  LORO {np.mean((pl - y)**2):.4f}')
print(f'  rule tot>=33: TP={sum(c["tot"]>=33 and c["prom"] for c in S)} FP={sum(c["tot"]>=33 and not c["prom"] for c in S)} FN={sum(c["tot"]<33 and c["prom"] for c in S)}')

# after promotion
print('\n after promotion (6 basho from n; out of makuuchi = 0 wins)')
def f6(c):
    i0 = idx[c['n']]; bs = basho[i0:i0 + 6]
    return sum(M[b][c['r']]['w'] if c['r'] in M[b] else 0 for b in bs) / len(bs), len(bs)
for c in OH: c['f6'], c['k6'] = f6(c)
print('  promoted with <6 basho window:', sum(c['k6'] < 6 for c in PR))
grp3 = [('>=34', lambda t: t >= 34), ('33', lambda t: t == 33), ('<=32', lambda t: t <= 32)]
gs = {lab: [c['f6'] for c in PR if f(c['tot'])] for lab, f in grp3}
for lab in gs: print(f'   {lab:5} n={len(gs[lab])} mean6={nm(gs[lab]):.3f}')
for a_, b_ in [('>=34', '33'), ('>=34', '<=32'), ('33', '<=32')]:
    print(f'   perm {a_} vs {b_}: p={perm(gs[a_], gs[b_]):.4f}')
print('  by era (mean6 among promotees; >=34/33/<=32 split)')
for e in range(4):
    s = [c for c in PR if c['era'] == e]
    print(f'   {ERAS[e]:8} n={len(s)} mean6={nm([c["f6"] for c in s]):.3f}  ' +
          '  '.join(f'{lab}: {nm([c["f6"] for c in s if f(c["tot"])]):.3f} (n={sum(f(c["tot"]) for c in s)})' for lab, f in grp3))
dem = 0; dem_any = 0; later_y = 0; dem_list = []
for c in PR:
    i0 = idx[c['n']]; win12 = basho[i0:i0 + 12]
    drop_mk = any(c['r'] in M[b] and rk(b, c['r']) not in ('Ozeki', 'Yokozuna') for b in win12)
    drop_any = any(rk(b, c['r']) not in ('Ozeki', 'Yokozuna') for b in win12)
    dem += drop_mk; dem_any += drop_any
    later_y += any(isYk(b, c['r']) for b in basho if b > c['n'])
print(f'  within 12 basho (n..n+11): fell to non-O/Y makuuchi rank: {dem};  incl. leaving makuuchi roster (retire etc): {dem_any};  later yokozuna: {later_y}')
dem13 = sum(any(c['r'] in M[b] and rk(b, c['r']) not in ('Ozeki', 'Yokozuna') for b in basho[idx[c['n']] + 1: idx[c['n']] + 13]) for c in PR)
print(f'  (alt window n+1..n+12, fell to non-O/Y makuuchi rank: {dem13})')
BD = [c for c in OH if 31 <= c['tot'] <= 33 and c['wq'] >= 10]
bp = [c for c in BD if c['prom']]; bn = [c for c in BD if not c['prom']]
print(f'  boundary (31-33, q>=10): promoted n={len(bp)} mean6={nm([c["f6"] for c in bp]):.3f}  passed n={len(bn)} mean6={nm([c["f6"] for c in bn]):.3f}  perm p={perm([c["f6"] for c in bp], [c["f6"] for c in bn]):.4f}')
def byr(L):
    d = collections.defaultdict(list)
    for c in L: d[c['r']].append(c['f6'])
    return [np.mean(v) for v in d.values()]
print(f'   rikishi-level: promoted n={len(byr(bp))} mean={nm(byr(bp)):.3f}  passed n={len(byr(bn))} mean={nm(byr(bn)):.3f}  perm p={perm(byr(bp), byr(bn)):.4f}'
      f'  overlap rikishi={len({c["r"] for c in bp} & {c["r"] for c in bn})}')
bn2 = [c for c in bn if c['r'] not in {x['r'] for x in bp}]
print(f'   passed excluding rikishi promoted in boundary: n={len(bn2)} mean6={nm([c["f6"] for c in bn2]):.3f}')
print('   boundary by tot: ' + '  '.join(f'{T}: {sum(c["prom"] for c in BD if c["tot"]==T)}/{sum(c["tot"]==T for c in BD)}' for T in (31, 32, 33)))
rho, pp = spear([c['tot'] for c in PR], [c['f6'] for c in PR])
print(f'  Spearman(promotee tot, mean6): rho={rho:+.3f} perm p={pp:.4f}  n={len(PR)}')

print('\n=== LOG ===')
for x in log: print(x)
