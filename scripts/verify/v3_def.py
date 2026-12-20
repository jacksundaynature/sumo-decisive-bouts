"""2(d)(e)(f) と 3。実データ。モデル変種を関数にして、模擬世界でも同じものを当てられるようにする。"""
import numpy as np, pickle, sys
from scipy.special import expit
import v3_lib as L

S = L.get(); R = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'rb'))
m = R['m']
ka, kb = S['ka'][m], S['kbb'][m]
cl = S['basho'][m]; era = L.era_idx(cl); dn = S['day'][m] + 1
V1 = ['kk', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
V2 = ['kk_both', 'kk_win', 'kk_loss', 'kk_far', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
NOKK = ['a', 'b', 'c', 'kkdone', 'mkdone', 'form']
PER = [('全期間', np.ones(m.sum(), bool))] + [(L.ERAS[i], era == i) for i in range(4)]
rn = S['rname']


def posctrl():
    def ctrl(k):
        jur = (S['kdiv'][k] == 1).astype(float)
        mae = (rn[k] == 'Maegashira').astype(float)
        sanyaku = ((S['kdiv'][k] == 0) & (rn[k] != 'Maegashira')).astype(float)
        js = np.where(jur > 0, S['jtop'][k] / 28.0, 0); ms = np.where(mae > 0, S['mbot'][k] / 34.0, 0)
        return [jur, sanyaku, js, js ** 2, ms, ms ** 2]
    CA, CB = ctrl(ka), ctrl(kb)
    return [(f'pos{i}', CA[i] - CB[i]) for i in range(len(CA))]
POS = posctrl()


def qvals(ra_all, rb_all):
    """自分の平均勝率 q: この取組時点の自分の Elo と、この場所の全相手の場所初日 Elo から。"""
    nk = S['nk']
    start = np.full(nk, np.nan)
    for i in range(len(S['ka']) - 1, -1, -1):
        start[S['ka'][i]] = ra_all[i]; start[S['kbb'][i]] = rb_all[i]
    opp = [[] for _ in range(nk)]
    for i in range(len(S['ka'])):
        opp[S['ka'][i]].append(S['kbb'][i]); opp[S['kbb'][i]].append(S['ka'][i])
    OP = np.full((nk, 16), np.nan)
    for k in range(nk):
        o = opp[k][:16]
        if o:
            OP[k, :len(o)] = start[o]
    def q(k, r):
        P = expit((r[:, None] - OP[k]) * L.LN)
        return np.nanmean(P, 1)
    return q(ka, ra_all[m]), q(kb, rb_all[m])


def simple_ind(Z):
    w, l = Z['w'], Z['l']
    return dict(ind_both=((w == 7) & (l == 7)).astype(float), ind_win=((w == 7) & (l < 7)).astype(float),
                ind_loss=((l == 7) & (w < 7)).astype(float))


KKBINS = [(0, 0.05), (0.05, 0.15), (0.15, 0.25), (0.25, 0.35), (0.35, 0.45), (0.45, 0.55), (0.55, 0.95), (0.95, 1.01)]


def variants(A, B, elo, Aq=None, Bq=None, T_alt=None):
    """名前 -> (X, nm)。T_alt: {'era': (A,B), 'loo': (A,B)}"""
    out = {}
    out['第1版'] = L.design(A, B, elo, V1)
    out['第2版'] = L.design(A, B, elo, V2)
    out['第1版+番付位置'] = L.design(A, B, elo, V1, POS)
    out['第2版+番付位置'] = L.design(A, B, elo, V2, POS)
    if Aq is not None:
        out['第1版 kk=Elo勝率版'] = L.design(Aq, Bq, elo, V1)
        out['第2版 kk=Elo勝率版'] = L.design(Aq, Bq, elo, V2)
    sa, sb = simple_ind(A), simple_ind(B)
    ex = [(n, sa[n] - sb[n]) for n in ('ind_both', 'ind_win', 'ind_loss')]
    out['kk→確定指標'] = L.design(A, B, elo, NOKK, ex)
    out['kk+kk²'] = L.design(A, B, elo, V1, [('kk2', A['kk'] ** 2 - B['kk'] ** 2)])
    exb = [(f'bin{lo:.2f}-{hi:.2f}', ((A['kk'] >= lo) & (A['kk'] < hi)).astype(float) - ((B['kk'] >= lo) & (B['kk'] < hi)).astype(float))
           for lo, hi in KKBINS[1:]]
    out['kk 区分ダミー'] = L.design(A, B, elo, NOKK, exb)
    if T_alt:
        for k, (Ax, Bx) in T_alt.items():
            out[f'第1版 表={k}'] = L.design(Ax, Bx, elo, V1)
            out[f'第2版 表={k}'] = L.design(Ax, Bx, elo, V2)
    return out


if __name__ == '__main__':
    A, B, elo = R['A'], R['B'], R['elo']
    y = S['y'][m]
    qa, qb = qvals(R['ra'], R['rb'])
    print('q の分布(A 側): 平均', np.nanmean(qa).round(3), ' 5,50,95%', np.nanpercentile(qa, [5, 50, 95]).round(3), ' nan', np.isnan(qa).sum())
    qa = np.nan_to_num(qa, nan=0.5); qb = np.nan_to_num(qb, nan=0.5)
    Aq, Bq, _ = L.build_X(S, m, R['Wc'], R['Lc'], R['ra'], R['rb'], R['T']['all'], q=(qa, qb))
    print('kk(Elo勝率版)と kk(五分)の相関', np.corrcoef(Aq['kk'], A['kk'])[0, 1].round(3))
    T_alt = {}
    for md in ('era', 'loo'):
        Ax, Bx, _ = L.build_X(S, m, R['Wc'], R['Lc'], R['ra'], R['rb'], R['T'][md])
        T_alt[md] = (Ax, Bx)
        for e in 'abc':
            print(f'表={md} の {e} と 表=all の相関: {np.corrcoef(Ax[e], A[e])[0,1]:.3f}')
    VV = variants(A, B, elo, Aq, Bq, T_alt)
    res = {}
    for vn, (X, nm) in VV.items():
        print(f'\n##### {vn}')
        for pn, pm in PER:
            b, se, ll, Vc = L.fit(X[pm], y[pm], cl[pm])
            res[(vn, pn)] = (b, se, nm, Vc)
            show = [v for v in nm if not v.startswith('pos')]
            print(f'  [{pn} n={pm.sum()} ll={ll:.1f}] ' + ' '.join(f'{v}={b[nm.index(v)]:+.3f}({se[nm.index(v)]:.3f})' for v in show))
    pickle.dump(res, open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_def_res.pkl', 'wb'))

    # (f) 残差: kk なしモデルの焦点残差を kk 区分ごとに
    print('\n##### (f) kk なしモデル(form 線形)の焦点残差 vs kk 区分。予測 = 第 1 版の β_kk·(kk_f − kk_o) を確率差に換算した平均')
    X, nm = L.design(A, B, elo, NOKK)
    b0, _, _, _ = L.fit(X, y, cl)
    p0 = expit(X @ b0)
    X1, nm1 = VV['第1版']
    b1, _, _, _ = L.fit(X1, y, cl)
    p1 = expit(X1 @ b1)
    # 第 1 版から kk 項だけ抜いた予測との差 = kk による上乗せ
    X1z = X1.copy(); X1z[:, nm1.index('kk')] = 0
    p1z = expit(X1z @ b1)
    res0 = np.concatenate([y - p0, -(y - p0)])
    kkf = np.concatenate([A['kk'], B['kk']]); kko = np.concatenate([B['kk'], A['kk']])
    lin = np.concatenate([p1 - p1z, -(p1 - p1z)])
    clc = np.concatenate([cl, cl]); ec = np.concatenate([era, era])
    for pn, pmask in (('全期間', np.ones(len(ec), bool)), ('2011/05-', ec == 3)):
        print(f'  -- {pn}')
        for lo, hi in KKBINS:
            mm = pmask & (kkf >= lo) & (kkf < hi)
            r = res0[mm]
            u, inv = np.unique(clc[mm], return_inverse=True)
            s = np.bincount(inv, weights=r); c = np.bincount(inv)
            se_ = np.sqrt(np.sum((s - c * r.mean()) ** 2)) / mm.sum()
            print(f'    kk∈[{lo:.2f},{hi:.2f}) n={mm.sum():6d} 平均kk={kkf[mm].mean():.3f} 相手kk={kko[mm].mean():.3f} 実測−期待={100*r.mean():+5.1f}pt ±{196*se_:.1f}  線形 kk 項の予測={100*lin[mm].mean():+5.1f}pt')
