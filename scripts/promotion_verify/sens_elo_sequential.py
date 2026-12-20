# Sensitivity: Elo updated bout-by-bout within a day (roster order) instead of simultaneously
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
            R[a] += 12 * (s - ea); R[o] -= 12 * (s - ea)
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

import sys; sys.exit()
for x in log: print(x)
