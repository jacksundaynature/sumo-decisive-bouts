"""2(c) 続き: 模擬世界に、実データで使ったモデル変種をすべて当て、ゼロからのずれ(帰無の分布)を得る。"""
import numpy as np, pickle, sys, time
from scipy.special import expit
import v3_lib as L
import v3_sim as V
import v3_def as D

S = L.get(); m = D.m; cl = D.cl; era = D.era; dn = D.dn
PER = [('all', np.ones(m.sum(), bool)), ('e2', era == 2), ('e3', era == 3)]


def extra_variants(A, B, elo):
    dif = lambda f: f(A) - f(B)
    diffA = lambda Z: np.clip(Z['w'] - Z['l'], -7, 7)
    dbk = np.select([dn <= 5, dn <= 10], [0, 1], 2)
    f4 = [(f'd{bk}_{v}', dif(lambda Z, v=v: (diffA(Z) == v).astype(float)) * (dbk == bk)) for bk in range(3) for v in range(-7, 8) if v != 0]
    return {'第2版 form なし': L.design(A, B, elo, [n for n in D.V2 if n != 'form']),
            '第2版 (w−l)×日区分': L.design(A, B, elo, D.V2, f4)}


def run(seed, prm):
    o = V.sim_once(seed, *prm, extra=True)
    A, B, elo, y = o['A'], o['B'], o['elo'], o['y']
    # q 版
    rng = np.random.default_rng(seed)
    ysim = None
    out = {}
    qa, qb = D.qvals(o['ra'], o['rb'])
    qa = np.nan_to_num(qa, nan=0.5); qb = np.nan_to_num(qb, nan=0.5)
    Aq, Bq, _ = L.build_X(S, m, o['Wc'], o['Lc'], o['ra'], o['rb'], V.T, q=(qa, qb))
    VV = D.variants(A, B, elo, Aq, Bq)
    VV.update(extra_variants(A, B, elo))
    for vn, (X, nm) in VV.items():
        for pn, pm in PER:
            b, se, ll, _ = L.fit(X[pm], y[pm], cl[pm])
            out[(vn, pn)] = {n: b[i] for i, n in enumerate(nm) if not n.startswith(('pos', 'd0_', 'd1_', 'd2_'))}
    return out


if __name__ == '__main__':
    nrep = int(sys.argv[1])
    settings = {'N0': (1.3, 0, 0, 0), 'N2': (1.6, 10, 40, 0), 'N3': (1.6, 10, 70, 0)}
    allr = {}
    for nm_, prm in settings.items():
        t = time.time()
        allr[nm_] = [run(2000 + r, prm) for r in range(nrep)]
        print(nm_, f'{time.time()-t:.0f}s', flush=True)
    pickle.dump(allr, open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_sim2_res.pkl', 'wb'))
    real = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_def_res.pkl', 'rb'))
    pmap = {'all': '全期間', 'e2': '2000-2011/01', 'e3': '2011/05-'}
    keys = list(allr['N0'][0].keys())
    for key in keys:
        vn, pn = key
        print(f'\n## {vn} [{pn}]  (模擬: 平均±sd, {nrep} 回)')
        rr = real.get((vn, pmap[pn]))
        for v in allr['N0'][0][key]:
            s = f'   {v:14s}'
            if rr is not None and v in rr[2]:
                i = rr[2].index(v); s += f' 実={rr[0][i]:+.3f}({rr[1][i]:.3f}) |'
            for nm_ in settings:
                arr = np.array([o[key][v] for o in allr[nm_]])
                s += f' {nm_}={np.nanmean(arr):+.3f}±{np.nanstd(arr, ddof=1):.3f}'
            print(s)
