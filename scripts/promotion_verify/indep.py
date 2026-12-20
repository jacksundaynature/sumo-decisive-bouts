#!/usr/bin/env python3
"""Independent re-implementation of yokozuna-promotion analysis (A-E).
Reads only data/ and data_basho/. Writes nothing except stdout (redirect to out.txt)."""
import json, glob, os, sys, math, random, collections
import numpy as np
np.seterr(all='ignore')
from scipy import stats

import os as _os; ROOT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')
rng = np.random.default_rng(20261220)
log = []

# ---------------- load ----------------
def load_div(bid, div):
    f = f'{ROOT}/data/{bid}_{div}.json'
    if not os.path.exists(f):
        return {}
    d = json.load(open(f))
    out = {}
    for s in ('east', 'west'):
        for e in d.get(s) or []:
            rid = e['rikishiID']
            rec = e.get('record')
            if rec is None:
                log.append(f'record missing: {bid} {div} {e["rank"]} id-hidden (wins field={e.get("wins")})')
                rec = []
            elif len(rec) != 15:
                log.append(f'record length {len(rec)}: {bid} {div} {e["rank"]}')
            w = sum(r['result'] in ('win', 'fusen win') for r in rec)
            l = sum(r['result'] in ('loss', 'fusen loss') for r in rec)
            ab = sum(r['result'] in ('absent', 'fusen loss') for r in rec)
            if rid in out:
                log.append(f'duplicate rikishi in {bid} {div}')
            out[rid] = dict(rank=e['rank'], w=w, l=l, ab=ab, rec=rec,
                            wfield=e.get('wins'))
    return out

all_ids = sorted({os.path.basename(f)[:6] for f in glob.glob(f'{ROOT}/data/*_Makuuchi.json')})
M, J, Y = {}, {}, {}
for b in all_ids:
    M[b] = load_div(b, 'Makuuchi')
    J[b] = load_div(b, 'Juryo')
    fb = f'{ROOT}/data_basho/{b}.json'
    Y[b] = None
    if os.path.exists(fb):
        bd = json.load(open(fb))
        ys = [x['rikishiId'] for x in (bd.get('yusho') or []) if x.get('type') == 'Makuuchi']
        if len(ys) == 1:
            Y[b] = ys[0]
        elif len(ys) > 1:
            log.append(f'multiple makuuchi yusho {b}')
basho = [b for b in all_ids if M[b]]
empty = [b for b in all_ids if not M[b]]
idx = {b: i for i, b in enumerate(basho)}
log.append(f'empty makuuchi rosters: {empty}')

# wins field vs record consistency (makuuchi)
mism = [(b) for b in basho for r, v in M[b].items() if v['wfield'] is not None and v['rec'] and v['wfield'] != v['w']]
log.append(f'makuuchi wins-field != record-derived wins: {len(mism)} entries, basho {sorted(set(mism))[:10]}')

# ---------------- classification ----------------
cls = {}
for b in basho:
    W = Y[b]
    if W is None:
        cls[b] = None
        continue
    if W not in M[b]:
        log.append(f'yusho winner not in makuuchi roster: {b}')
    mx = max(v['w'] for v in M[b].values())
    if W in M[b] and M[b][W]['w'] < mx:
        log.append(f'yusho winner not max wins: {b} (winner {M[b][W]["w"]}, max {mx})')
    nonw = [v['w'] for r, v in M[b].items() if r != W]
    mxn = max(nonw)
    c = {}
    for r, v in M[b].items():
        if r == W: c[r] = 'Y'
        elif v['w'] == mx: c[r] = 'D'
        elif v['w'] == mxn: c[r] = 'J'
        else: c[r] = 'X'
    cls[b] = c

def isO(b, r): return r in M[b] and M[b][r]['rank'].startswith('Ozeki')
def isY(b, r): return r in M[b] and M[b][r]['rank'].startswith('Yokozuna')

# ---------------- candidates ----------------
cands = []
anon = {}
def aid(r):
    if r not in anon: anon[r] = f'R{len(anon)+1:03d}'
    return anon[r]
for i in range(1, len(basho) - 1):
    q, p, n = basho[i], basho[i-1], basho[i+1]
    if q < '196001': continue
    for r in M[q]:
        if not (isO(q, r) and isO(p, r)): continue
        if r not in M[n]: continue
        if cls[p] is None or cls[q] is None: continue
        cands.append(dict(r=r, p=p, q=q, n=n, cp=cls[p][r], cq=cls[q][r],
                          tot=M[p][r]['w'] + M[q][r]['w'], prom=isY(n, r),
                          late=n > '198801'))
# raw O->Y transitions
raw_n = [(basho[i-1], basho[i]) for i in range(1, len(basho)) for r in M[basho[i]]
         if isY(basho[i], r) and isO(basho[i-1], r)]
print('=== A ===')
print('candidates', len(cands), 'promoted', sum(c['prom'] for c in cands))
print('raw Ozeki->Yokozuna transitions: n>=196001:', sum(n >= '196001' for p, n in raw_n),
      ' q(prev)>=196001:', sum(p >= '196001' for p, n in raw_n), ' all:', len(raw_n))
promset = {(c['q'], c['r']) for c in cands if c['prom']}
for i in range(1, len(basho)):
    for r in M[basho[i]]:
        if isY(basho[i], r) and isO(basho[i-1], r) and basho[i] >= '196001' and (basho[i-1], r) not in promset:
            log.append(f'O->Y not counted as candidate promotion: q={basho[i-1]} n={basho[i]} anon={aid(r)}')
types = [a + b for a in 'YDJX' for b in 'YDJX']
print('type  prom/count')
for t in types:
    s = [c for c in cands if c['cp'] + c['cq'] == t]
    print(f'{t}   {sum(c["prom"] for c in s)}/{len(s)}')
print('\nTotal-wins table (prom/count), columns tot=24..30')
tots = list(range(24, 31))
print('type ' + ' '.join(f'{t:>6}' for t in tots) + '   <24')
for t in types:
    s = [c for c in cands if c['cp'] + c['cq'] == t]
    if not s: continue
    row = []
    for T in tots:
        ss = [c for c in s if c['tot'] == T]
        row.append(f'{sum(c["prom"] for c in ss)}/{len(ss)}' if ss else '-')
    lo = [c for c in s if c['tot'] < 24]
    print(f'{t:4} ' + ' '.join(f'{x:>6}' for x in row) + f'   {sum(c["prom"] for c in lo)}/{len(lo)}')

print('\npromoted list (anon):')
for c in cands:
    if c['prom']:
        print(f'  {aid(c["r"])} q={c["q"]} n={c["n"]} type={c["cp"]}{c["cq"]} tot={c["tot"]}')
print('non-YY promotions / high-scoring non-promotions (tot>=25, cq in YDJ, not YY):')
for c in cands:
    if c['cp'] + c['cq'] != 'YY' and c['tot'] >= 25 and c['cq'] in 'YDJ':
        print(f'  {aid(c["r"])} q={c["q"]} type={c["cp"]}{c["cq"]} tot={c["tot"]} prom={int(c["prom"])}')

# ---------------- B ----------------
print('\n=== B ===')
def fisher(a1, n1, a2, n2):
    if n1 == 0 or n2 == 0: return float('nan')
    return stats.fisher_exact([[a1, n1 - a1], [a2, n2 - a2]])[1]
for late in (False, True):
    s = [c for c in cands if c['late'] == late]
    print(('late ' if late else 'early'), 'cands', len(s), 'prom', sum(c['prom'] for c in s),
          'non-YY prom', sum(c['prom'] and c['cp'] + c['cq'] != 'YY' for c in s))
bands = {
    '(1) cq=Y, not YY, tot>=25': lambda c: c['cq'] == 'Y' and c['cp'] != 'Y' and c['tot'] >= 25,
    '(2) cq in D/J, tot>=25': lambda c: c['cq'] in 'DJ' and c['tot'] >= 25,
    '(1)+(2)': lambda c: (c['cq'] in 'DJ' or (c['cq'] == 'Y' and c['cp'] != 'Y')) and c['tot'] >= 25,
}
for name, f in bands.items():
    e = [c for c in cands if f(c) and not c['late']]
    l = [c for c in cands if f(c) and c['late']]
    a1, a2 = sum(c['prom'] for c in e), sum(c['prom'] for c in l)
    print(f'{name}: early {a1}/{len(e)}  late {a2}/{len(l)}  Fisher two-sided p={fisher(a1,len(e),a2,len(l)):.4g}'
          f'  one-sided(early>late) p={stats.fisher_exact([[a1,len(e)-a1],[a2,len(l)-a2]],alternative="greater")[1]:.4g}')

# ---------------- C ----------------
print('\n=== C ===')
S = [c for c in cands if c['tot'] >= 22]
def feats(c):
    ny = (c['cp'] == 'Y') + (c['cq'] == 'Y')
    ndj = (c['cp'] in 'DJ') + (c['cq'] in 'DJ')
    return [1.0, c['tot'] - 26, ny, float(c['cq'] == 'Y'), ndj, float(c['late'])]
names = ['const', 'tot-26', 'nY', 'qY', 'nDJ', 'late']
X = np.array([feats(c) for c in S]); yv = np.array([float(c['prom']) for c in S])
groups = np.array([c['r'] for c in S])
print('n =', len(S), 'events =', int(yv.sum()))

def fit_ridge(X, y, lam, iters=200):
    b = np.zeros(X.shape[1]); P = lam * np.eye(X.shape[1]); P[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        g = X.T @ (y - p) - P @ b
        H = X.T @ (X * (p * (1 - p))[:, None]) + P
        step = np.linalg.solve(H, g)
        mx = np.max(np.abs(step))
        if mx > 5: step *= 5 / mx
        b += step
        if np.max(np.abs(step)) < 1e-10: break
    return b

def fit_firth(X, y, iters=500):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        Wd = p * (1 - p)
        I = X.T @ (X * Wd[:, None])
        Ii = np.linalg.inv(I)
        h = np.einsum('ij,jk,ik->i', X * np.sqrt(Wd)[:, None], Ii, X * np.sqrt(Wd)[:, None])
        U = X.T @ (y - p + h * (0.5 - p))
        step = Ii @ U
        mx = np.max(np.abs(step))
        if mx > 5: step *= 5 / mx
        b += step
        if np.max(np.abs(step)) < 1e-10: break
    return b

def boot(fitf, B=1000):
    ug = np.unique(groups); res = []
    gi = {g: np.where(groups == g)[0] for g in ug}
    for _ in range(B):
        sel = rng.choice(ug, len(ug), replace=True)
        ii = np.concatenate([gi[g] for g in sel])
        try:
            bb = fitf(X[ii], yv[ii])
            if np.all(np.isfinite(bb)) and np.max(np.abs(bb)) < 50: res.append(bb)
            else: boot.bad += 1
        except np.linalg.LinAlgError:
            boot.bad += 1
    return np.array(res)
boot.bad = 0

for lab, f in [('ridge lam=0.1', lambda X, y: fit_ridge(X, y, 0.1)),
               ('ridge lam=1', lambda X, y: fit_ridge(X, y, 1.0)),
               ('ridge lam=10', lambda X, y: fit_ridge(X, y, 10.0)),
               ('Firth', fit_firth)]:
    b = f(X, yv)
    bs = boot(f, 1000 if 'Firth' not in lab else 500)
    lo, hi = np.percentile(bs[:, 5], [2.5, 97.5])
    print(f'{lab:14} ' + ' '.join(f'{n}={v:+.3f}' for n, v in zip(names, b)))
    print(f'{"":14} late: boot(rikishi) SE={bs[:,5].std():.3f} 95%CI=[{lo:+.3f},{hi:+.3f}] P(late<0)={np.mean(bs[:,5]<0):.3f} (B={len(bs)}, dropped={boot.bad})'); boot.bad = 0

# ---------------- D ----------------
print('\n=== D ===')
def follow(c):
    i0 = idx[c['n']]; bs = basho[i0:i0 + 6]
    w = sum(M[b][c['r']]['w'] if c['r'] in M[b] else 0 for b in bs)
    ab = sum(M[b][c['r']]['ab'] if c['r'] in M[b] else 0 for b in bs)
    yu = sum(Y[b] == c['r'] for b in bs)
    k = len(bs)
    return w / k, ab / k, yu, k
def perm(a, b, B=20000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) == 0 or len(b) == 0: return float('nan')
    obs = a.mean() - b.mean(); allv = np.concatenate([a, b]); cnt = 0
    for _ in range(B):
        rng.shuffle(allv)
        if abs(allv[:len(a)].mean() - allv[len(a):].mean()) >= abs(obs) - 1e-12: cnt += 1
    return (cnt + 1) / (B + 1)
def report(g1, g2, l1, l2, byr=False):
    F1 = [(c['r'],) + follow(c) for c in g1]; F2 = [(c['r'],) + follow(c) for c in g2]
    if byr:
        def agg(F):
            d = collections.defaultdict(list)
            for x in F: d[x[0]].append(x)
            return [(r, np.mean([x[1] for x in v]), np.mean([x[2] for x in v]), np.mean([x[3] for x in v]), 6) for r, v in d.items()]
        F1, F2 = agg(F1), agg(F2)
    short = sum(x[4] < 6 for x in F1 + F2)
    print(f'  {l1}: n={len(F1)}  {l2}: n={len(F2)}  (windows<6 basho: {short})')
    for j, nm in [(1, 'wins/basho'), (2, 'absent days/basho'), (3, 'yusho in 6')]:
        a = [x[j] for x in F1]; b = [x[j] for x in F2]
        print(f'    {nm:18} {np.mean(a):6.3f} vs {np.mean(b):6.3f}  diff={np.mean(a)-np.mean(b):+.3f}  perm p={perm(a,b):.4f}')
P = [c for c in cands if c['prom']]
print('promoted: YY vs others')
report([c for c in P if c['cp'] + c['cq'] == 'YY'], [c for c in P if c['cp'] + c['cq'] != 'YY'], 'YY', 'non-YY')
G = [c for c in cands if c['tot'] >= 25 and c['cq'] in 'YDJ' and c['cp'] + c['cq'] != 'YY']
print('band (tot>=25, cq in YDJ, not YY): promoted vs passed over  [candidate-level]')
report([c for c in G if c['prom']], [c for c in G if not c['prom']], 'promoted', 'passed')
print('  same, rikishi-level (mean within rikishi per group)')
report([c for c in G if c['prom']], [c for c in G if not c['prom']], 'promoted', 'passed', byr=True)
pr = {c['r'] for c in G if c['prom']}; ps = {c['r'] for c in G if not c['prom']}
print(f'  rikishi in both groups: {len(pr & ps)}')
print('  passed-over excluding rikishi later promoted from this band:')
report([c for c in G if c['prom']], [c for c in G if not c['prom'] and c['r'] not in pr], 'promoted', 'passed(excl)')
print('  passed-over rikishi ever promoted (any route):', len([r for r in ps if any(cc['r'] == r and cc['prom'] for cc in cands)]), 'of', len(ps))

# ---------------- E: Elo ----------------
print('\n=== E ===')
R = {}
bouts = []  # (basho, day, a, b, ea, resa)  each bout once, a<b
nonmutual = 0
for b in basho:
    roster = {}
    for r, v in M[b].items(): roster[r] = ('M', v)
    for r, v in J[b].items():
        if r in roster: log.append(f'{b} rikishi in both divisions'); continue
        roster[r] = ('J', v)
    for r, (dv, v) in roster.items():
        if r not in R: R[r] = 1600.0 if dv == 'M' else 1500.0
    for d in range(15):
        day = []
        for a, (dv, v) in roster.items():
            if d >= len(v['rec']): continue
            x = v['rec'][d]
            if x['result'] not in ('win', 'loss'): continue
            o = x.get('opponentID')
            if o is None or o not in roster: nonmutual += 1; continue
            vo = roster[o][1]['rec']
            if d >= len(vo) or vo[d].get('opponentID') != a or vo[d]['result'] not in ('win', 'loss') or vo[d]['result'] == x['result']:
                nonmutual += 1; continue
            if a < o: day.append((a, o, 1.0 if x['result'] == 'win' else 0.0))
        upd = collections.defaultdict(float)
        for a, o, s in day:
            ea = 1 / (1 + 10 ** ((R[o] - R[a]) / 400))
            bouts.append((b, d, a, o, ea, s))
            upd[a] += 12 * (s - ea); upd[o] -= 12 * (s - ea)
        for k, v in upd.items(): R[k] += v   # simultaneous update within a day
log.append(f'one-sided/non-mutual win-loss entries skipped (counted per side): {nonmutual}')
print('total bouts', len(bouts), ' bouts in >=1960:', sum(b >= '196001' for b, *_ in bouts))

def losses_before(b, r, d):
    v = M[b][r]['rec']
    return sum(x['result'] in ('loss', 'fusen loss') for x in v[:d])
obs = collections.defaultdict(list)  # key -> list of (basho, s, e)
for b, d, a, o, ea, s in bouts:
    if b < '196001': continue
    i = idx[b]; p = basho[i - 1] if i > 0 else None
    for r, sr, er in ((a, s, ea), (o, 1 - s, 1 - ea)):
        if r not in M[b]: continue
        rk = M[b][r]['rank']
        cp = cls[p].get(r) if (p and cls[p] is not None and r in M[p]) else None
        prevO = p is not None and isO(p, r)
        lb3 = losses_before(b, r, d) >= 3
        if rk.startswith('Ozeki'):
            obs['all ozeki'].append((b, sr, er))
            if prevO and cp == 'Y':
                obs['ozeki, prev ozeki, prev Y'].append((b, sr, er))
                if lb3: obs['ozeki prev Y, >=3 losses before'].append((b, sr, er))
            if prevO and cp in ('D', 'J'):
                obs['ozeki, prev ozeki, prev D/J'].append((b, sr, er))
            if cp == 'Y':
                obs['ozeki, prev Y (any rank)'].append((b, sr, er))
        if rk.startswith('Yokozuna') and cp == 'Y':
            obs['yokozuna, prev Y'].append((b, sr, er))
            if lb3: obs['yokozuna prev Y, >=3 losses before'].append((b, sr, er))
def cboot(L, B=2000):
    byb = collections.defaultdict(lambda: [0.0, 0])
    for b, s, e in L: byb[b][0] += s - e; byb[b][1] += 1
    keys = list(byb); sums = np.array([byb[k][0] for k in keys]); ns = np.array([byb[k][1] for k in keys])
    est = sums.sum() / ns.sum(); res = []
    for _ in range(B):
        ii = rng.integers(0, len(keys), len(keys))
        res.append(sums[ii].sum() / ns[ii].sum())
    return est, np.percentile(res, [2.5, 97.5]), len(keys)
for k in ['ozeki, prev ozeki, prev Y', 'all ozeki', 'ozeki, prev ozeki, prev D/J', 'yokozuna, prev Y',
          'ozeki prev Y, >=3 losses before', 'yokozuna prev Y, >=3 losses before', 'ozeki, prev Y (any rank)']:
    L = obs[k]
    est, ci, nb = cboot(L)
    ws = np.mean([s for _, s, _ in L]); es = np.mean([e for _, _, e in L])
    print(f'{k:38} n={len(L):6} basho={nb:4} actual={ws:.4f} expected={es:.4f} diff={100*est:+.2f}pp  95%CI=[{100*ci[0]:+.2f},{100*ci[1]:+.2f}]')

print('\n=== LOG ===')
for x in log: print(x)
