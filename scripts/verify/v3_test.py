"""3. 2011/05 以降の kk・a の検定と 2000-2011/01 との差。あわせて pt の換算と 千秋楽 7-7 の素朴な点検。"""
import numpy as np, pickle
from scipy.special import expit
from scipy.stats import norm
import v3_lib as L
import v3_def as D

real = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_def_res.pkl', 'rb'))
sim = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_sim2_res.pkl', 'rb'))
pm = {'2000-2011/01': 'e2', '2011/05-': 'e3', '全期間': 'all'}


def get(vn, pn, v):
    b, se, nm, _ = real[(vn, pn)]
    i = nm.index(v)
    return b[i], se[i]


def nullm(vn, pn, v):
    return {k: np.nanmean([o[(vn, pm[pn])][v] for o in sim[k]]) for k in sim}


print('=== 2011/05- の係数 = 0 の検定、帰無(模擬)平均との差の検定、2000-2011/01 との差 ===')
for vn, v in [('第1版', 'kk'), ('第1版', 'a'), ('第2版', 'kk_both'), ('第2版', 'kk_far'), ('第2版', 'a'),
              ('第1版+番付位置', 'kk'), ('第1版+番付位置', 'a'), ('第2版+番付位置', 'kk_both'), ('第2版+番付位置', 'a'),
              ('第1版 kk=Elo勝率版', 'kk'), ('第1版 kk=Elo勝率版', 'a'), ('第1版 表=era', 'a'), ('kk 区分ダミー', 'bin0.95-1.01'), ('kk 区分ダミー', 'a')]:
    b3, s3 = get(vn, '2011/05-', v); b2, s2 = get(vn, '2000-2011/01', v)
    n3 = nullm(vn, '2011/05-', v) if (vn, 'e3') in sim['N0'][0] else None
    n2 = nullm(vn, '2000-2011/01', v) if (vn, 'e2') in sim['N0'][0] else None
    z0 = b3 / s3
    d = b3 - b2; sd = np.hypot(s3, s2); zd = d / sd
    line = f'{vn:18s} {v:12s} 2011/05-: {b3:+.3f}(se {s3:.3f}) z={z0:+.2f} p={2*norm.sf(abs(z0)):.1e}'
    if n3:
        zs = [(b3 - n3[k]) / s3 for k in n3]
        line += f' | 帰無平均 ' + ','.join(f'{k}={n3[k]:+.3f}' for k in n3) + f' → z(実−帰無)={min(zs):+.2f}〜{max(zs):+.2f}'
    line += f' | 2000-11/01: {b2:+.3f}({s2:.3f}) 差={d:+.3f}(se {sd:.3f}) z={zd:+.2f} p={2*norm.sf(abs(zd)):.2f}'
    if n3 and n2:
        dd = [(d - (n3[k] - n2[k])) / sd for k in n3]
        line += f' 帰無の差で補正後 z={min(dd):+.2f}〜{max(dd):+.2f}'
    print(line)

# 典型的な説明変数の差で pt を換算
S = L.get(); R = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'rb'))
A, B = R['A'], R['B']
print('\n=== 説明変数の差 |x(A)−x(B)| の分布(非ゼロのみ) ===')
for v in ('kk', 'kk_far', 'a', 'b', 'c'):
    d = np.abs(A[v] - B[v]); d = d[d > 0]
    print(f'  {v:7s} 非ゼロ {len(d)} 取組: 中央値 {np.median(d):.3f}  90% {np.percentile(d,90):.3f}  99% {np.percentile(d,99):.3f}  最大 {d.max():.3f}')

# 千秋楽 7-7 の素朴な点検: kk なしモデル(form 線形・Elo)での実測−期待、相手の状態別
print('\n=== 千秋楽 7勝7敗 の力士: kk を含まないモデル(Elo+a,b,c+done+form)の期待との差、相手の状態別 ===')
m = R['m']; y = S['y'][m]; cl = S['basho'][m]; era = L.era_idx(cl); dn = S['day'][m] + 1
X, nm = L.design(A, B, R['elo'], D.NOKK)
pr = {}
for pn, msk in (('全期間', np.ones(len(y), bool)), ('2000-2011/01', era == 2), ('2011/05-', era == 3), ('1960-99', era <= 1)):
    b, _, _, _ = L.fit(X[msk], y[msk], cl[msk])
    p = expit(X @ b)
    for side, Z, O, yy, pp in (('A', A, B, y, p), ('B', B, A, 1 - y, 1 - p)):
        f = (Z['w'] == 7) & (Z['l'] == 7) & (dn == 15) & msk
        for st, om in (('相手 勝ち越し済', O['w'] >= 8), ('相手 負け越し済', O['l'] >= 8), ('相手も 7-7', (O['w'] == 7) & (O['l'] == 7))):
            pr.setdefault((pn, st), [[], [], []])
            mm = f & om
            pr[(pn, st)][0].append(yy[mm]); pr[(pn, st)][1].append(pp[mm]); pr[(pn, st)][2].append(cl[mm])
for (pn, st), (ys, ps, cs) in pr.items():
    yv = np.concatenate(ys); pv = np.concatenate(ps); cv = np.concatenate(cs)
    if len(yv) == 0:
        continue
    r = yv - pv
    u, inv = np.unique(cv, return_inverse=True)
    s = np.bincount(inv, weights=r); c = np.bincount(inv)
    se = np.sqrt(np.sum((s - c * r.mean()) ** 2)) / len(r)
    print(f'  {pn:12s} {st:10s} n={len(yv):4d} 実測勝率={yv.mean():.3f} 期待={pv.mean():.3f} 差={100*r.mean():+.1f}pt [{100*(r.mean()-1.96*se):+.1f},{100*(r.mean()+1.96*se):+.1f}]')
