"""2(c) 八百長も動機もない模擬世界。実際の組み合わせ(幕下も含む全取組、日・相手・不戦はそのまま)で、
勝敗を真の強さから乱数で決め、同じ分析(Elo 再計算・星・説明変数・ロジット)を当てる。
真の強さ(力士×場所×日) = 1500 + s·(実データ Elo の場所初日時点 − 1500)
                          + 持続的な上り下り(力士ごとの酔歩、場所ごとに N(0, tau^2))
                          + 場所内の調子(力士×場所ごと N(0, sigma^2))
                          + 場所内の日々の揺れ(日ごとの酔歩 N(0, omega^2))
a,b,c の確率表は実データのもの(状態 → 値の関数として固定)。"""
import numpy as np, pickle, sys, time
from scipy.special import expit
import v3_lib as L

S = L.get(); R = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'rb'))
m = R['m']; T = R['T']['all']
ka, kbb, day = S['ka'], S['kbb'], S['day']
# 場所初日時点の実 Elo(キーごと)
base = np.full(S['nk'], np.nan)
for i in range(len(ka) - 1, -1, -1):
    base[ka[i]] = R['ra'][i]; base[kbb[i]] = R['rb'][i]
base = np.where(np.isnan(base), 1400, base)
# 力士ごとの場所の並び
kw = S['kw']; kb = S['kb']
order = np.lexsort((kb, kw))
V1 = ['kk', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
V2 = ['kk_both', 'kk_win', 'kk_loss', 'kk_far', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
era = L.era_idx(S['basho'][m]); cl = S['basho'][m]
PER = [('all', np.ones(m.sum(), bool)), ('e2', era == 2), ('e3', era == 3)]


def strength(rng, s, tau, sigma, omega):
    st = 1500 + s * (base - 1500)
    if tau > 0:
        steps = rng.normal(0, tau, S['nk'])
        sw = steps[order]; ww = kw[order]
        cs = np.cumsum(sw)
        # 力士ごとにリセット
        newk = np.r_[True, ww[1:] != ww[:-1]]
        grp_start = np.maximum.accumulate(np.where(newk, np.arange(len(ww)), 0))
        offs = cs - cs[grp_start] + sw[grp_start]
        drift = np.empty(S['nk']); drift[order] = offs
        st = st + drift
    if sigma > 0:
        st = st + rng.normal(0, sigma, S['nk'])
    return st


def sim_once(seed, s=1.0, tau=0., sigma=0., omega=0., extra=False):
    rng = np.random.default_rng(seed)
    st = strength(rng, s, tau, sigma, omega)
    ta = st[ka].copy(); tb = st[kbb].copy()
    if omega > 0:
        Wd = np.cumsum(rng.normal(0, omega, (S['nk'], 17)), 1)
        ta += Wd[ka, day]; tb += Wd[kbb, day]
    y = (rng.random(len(ka)) < expit((ta - tb) * L.LN)).astype(float)
    Wc, Lc = L.records(S, y)
    ra, rb = L.elo(S, y)
    A, B, elo = L.build_X(S, m, Wc, Lc, ra, rb, T)
    yy = y[m]
    out = {}
    for vn, names in (('v1', V1), ('v2', V2)):
        X, nm = L.design(A, B, elo, names)
        for pn, pm in PER:
            b, se, ll, _ = L.fit(X[pm], yy[pm], cl[pm])
            out[(vn, pn)] = dict(zip(nm, b))
            out[(vn, pn, 'se')] = dict(zip(nm, se))
    if extra:
        out['A'] = A; out['B'] = B; out['elo'] = elo; out['y'] = yy; out['Wc'] = Wc; out['Lc'] = Lc; out['ra'] = ra; out['rb'] = rb
    # 校正用: 関取キーの最終勝ち数の分散(15 番すべて取った者)
    sek = (S['kdiv'] <= 1) & (S['bashos'][S['kb']] >= 196001)
    full = (Wc[:, 16] + Lc[:, 16] == 15) & sek
    out['var_w'] = Wc[full, 16].var()
    return out


def real_ref():
    Wc = R['Wc']; Lc = R['Lc']
    sek = (S['kdiv'] <= 1) & (S['bashos'][S['kb']] >= 196001)
    full = (Wc[:, 16] + Lc[:, 16] == 15) & sek
    return Wc[full, 16].var()


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'calib':
        print('実データ 最終勝ち数の分散', round(real_ref(), 3))
        for s, tau, sigma, omega in [(1, 0, 0, 0), (1.3, 0, 0, 0), (1, 0, 80, 0), (1.3, 0, 80, 0), (1.3, 30, 80, 0), (1.5, 0, 60, 0),
                                     (1.3, 0, 60, 15), (1.3, 30, 100, 0), (1.6, 30, 80, 0)]:
            t = time.time()
            o = sim_once(1, s, tau, sigma, omega)
            v = o[('v1', 'all')]
            print(f's={s} tau={tau} sigma={sigma} omega={omega}: var_w={o["var_w"]:.3f}  θ={v["elo"]:.3f} form={v["form"]:+.3f} '
                  f'kk={v["kk"]:+.3f} a={v["a"]:+.3f} kd={v["kkdone"]:+.3f} md={v["mkdone"]:+.3f}  ({time.time()-t:.1f}s)')
    else:
        settings = {'N0 実力一定 s=1.3': (1.3, 0, 0, 0),
                    'N1 調子 σ=50, s=1.6': (1.6, 0, 50, 0),
                    'N2 調子+上り下り τ=10, σ=40, s=1.6': (1.6, 10, 40, 0),
                    'N3 調子+上り下り τ=10, σ=70, s=1.6(form 係数を実データ並みに)': (1.6, 10, 70, 0),
                    'N4 調子+日々の揺れ σ=40, ω=8, s=1.7': (1.7, 0, 40, 8)}
        nrep = int(sys.argv[2])
        allres = {}
        for name, prm in settings.items():
            rs = [sim_once(1000 + r, *prm) for r in range(nrep)]
            allres[name] = rs
            print(f'\n=== {name}  反復 {nrep} 回  var_w 平均 {np.mean([o["var_w"] for o in rs]):.3f}')
            for key in [('v1', 'all'), ('v2', 'all'), ('v1', 'e3'), ('v2', 'e3'), ('v1', 'e2')]:
                nm = list(rs[0][key].keys())
                M = np.array([[o[key][x] for x in nm] for o in rs])
                SE = np.array([[o[key + ('se',)][x] for x in nm] for o in rs])
                print(f'  {key}: ' + '  '.join(f'{x}={M[:, j].mean():+.3f}±{M[:, j].std(ddof=1):.3f}(se≈{SE[:, j].mean():.3f})' for j, x in enumerate(nm)))
        pickle.dump({k: [{kk: vv for kk, vv in o.items()} for o in v] for k, v in allres.items()},
                    open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_sim_res.pkl', 'wb'))
