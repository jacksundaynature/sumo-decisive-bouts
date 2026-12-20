"""1. 第 1 版・第 2 版の当てはめ(期間別)。実データの中間物を v3_real.pkl に保存。"""
import numpy as np, pickle, time, sys
import v3_lib as L

t0 = time.time()
S = L.get()
y = S['y']
Wc, Lc = L.records(S, y)
ra, rb = L.elo(S, y)
m = L.analysis_mask(S)
print('全取組(幕下含む)', len(y), ' 分析対象', m.sum(), f'{time.time()-t0:.1f}s')
T = {md: L.tables(S, Wc, md) for md in ('all', 'era', 'loo')}
A, B, elo_lo = L.build_X(S, m, Wc, Lc, ra, rb, T['all'])
pickle.dump(dict(Wc=Wc, Lc=Lc, ra=ra, rb=rb, m=m, T=T, A=A, B=B, elo=elo_lo), open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'wb'))

# 健全性: kk の値
for (w, l, d) in [(7, 7, 14), (7, 6, 13), (0, 0, 0), (6, 6, 12)]:
    mm = (A['w'] == w) & (A['l'] == l) & (S['day'][m] == d)
    if mm.any():
        print(f'kk check w={w} l={l} day={d+1}: {np.unique(np.round(A["kk"][mm],4))[:3]}  n={mm.sum()}')

yy = y[m]; cl = S['basho'][m]; era = L.era_idx(S['basho'][m])
periods = [('全期間', np.ones(m.sum(), bool))] + [(L.ERAS[i], era == i) for i in range(4)]
V1 = ['kk', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
V2 = ['kk_both', 'kk_win', 'kk_loss', 'kk_far', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
res = {}
for vn, names in (('第1版', V1), ('第2版', V2)):
    X, nm = L.design(A, B, elo_lo, names)
    for pn, pm in periods:
        b, se, ll, V = L.fit(X[pm], yy[pm], cl[pm])
        res[(vn, pn)] = (b, se, nm)
        print(f'\n== {vn} {pn}  取組数={pm.sum()} 場所数={len(np.unique(cl[pm]))}')
        print(L.fmt_coef(nm, b, se))
pickle.dump(res, open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_main_res.pkl', 'wb'))
# 説明変数の分布
print('\n説明変数(A 側)の平均・非ゼロ率:')
for n in V2:
    v = A[n]
    print(f'  {n:8s} mean={v.mean():.4f} nonzero={np.mean(v!=0):.3f} max={v.max():.3f}')
print(f'{time.time()-t0:.1f}s')
