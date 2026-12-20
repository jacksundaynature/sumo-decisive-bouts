"""2(a) kk_far は動機か、form の関数形・取組編成の交絡か。"""
import numpy as np, pickle
from scipy.special import expit
import v3_lib as L

S = L.get(); R = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'rb'))
m = R['m']; A, B, elo = R['A'], R['B'], R['elo']
y = S['y'][m]; cl = S['basho'][m]; era = L.era_idx(S['basho'][m]); dn = S['day'][m] + 1
V2 = ['kk_both', 'kk_win', 'kk_loss', 'kk_far', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
NOKK = ['a', 'b', 'c', 'kkdone', 'mkdone', 'form']


def dif(f):
    return f(A) - f(B)


def dums(fun, levels):
    return [(f'{lv}', dif(lambda Z, lv=lv: (fun(Z) == lv).astype(float))) for lv in levels]


diffA = lambda Z: np.clip(Z['w'] - Z['l'], -7, 7)
dbk = np.select([dn <= 5, dn <= 10], [0, 1], 2)
specs = {}
specs['F0 form 線形'] = []
specs['F1 form 正負別'] = [('form+', dif(lambda Z: np.maximum(Z['form'], 0)))]
kn = [-0.5, -0.25, 0.25, 0.5]
specs['F2 form 折れ線(節点±.25,±.5)'] = [(f'hinge{k}', dif(lambda Z, k=k: np.maximum(Z['form'] - k, 0))) for k in kn]
specs['F3 (w−l) ダミー'] = dums(diffA, [v for v in range(-7, 8) if v != 0])
f4 = []
for bk in range(3):
    for v in range(-7, 8):
        if v == 0:
            continue
        f4.append((f'd{bk}_{v}', dif(lambda Z, v=v: (diffA(Z) == v).astype(float)) * (dbk == bk)))
specs['F4 (w−l)×日区分ダミー'] = f4
specs['F5 F4 + |form|×日'] = f4 + [('absform_dn', dif(lambda Z: np.abs(Z['form'])) * dn), ('form_dn', dif(lambda Z: Z['form']) * dn)]
# 勝率 w/(w+l) の区分 × 消化数 の区分
def wr(Z):
    n = Z['w'] + Z['l']
    return np.where(n > 0, np.digitize(Z['w'] / np.maximum(n, 1), [0.2, 0.35, 0.45, 0.55, 0.65, 0.8]), 3)
f6 = []
for bk in range(3):
    for v in range(7):
        if v == 3:
            continue
        f6.append((f'wr{bk}_{v}', dif(lambda Z, v=v: (wr(Z) == v).astype(float)) * (dbk == bk)))
specs['F6 勝率区分×日区分ダミー'] = f6

periods = [('全期間', np.ones(len(y), bool)), ('2011/05-', era == 3), ('2000-2011/01', era == 2)]
print('=== kk_far(と kk_both)の係数: form の関数形を変えたとき ===')
for pn, pm in periods:
    print(f'\n-- {pn} 取組数={pm.sum()}')
    for sn, ex in specs.items():
        X, nm = L.design(A, B, elo, V2, ex)
        b, se, ll, _ = L.fit(X[pm], y[pm], cl[pm])
        out = []
        for v in ('kk_both', 'kk_win', 'kk_loss', 'kk_far', 'form'):
            i = nm.index(v)
            out.append(f'{v}={b[i]:+.3f}({se[i]:.3f})')
        print(f'  {sn:28s} ' + ' '.join(out) + f'  ll={ll:.1f} 追加列={len(ex)}')

# kk_far の日区分別の係数(F4 の下で)
print('\n=== kk_far を日区分で分けた係数(form 線形 / F4) ===')
for lab, ex0 in (('form線形', []), ('F4', f4)):
    ex = ex0 + [(f'kkfar_bk{bk}', dif(lambda Z: Z['kk_far']) * (dbk == bk)) for bk in range(3)]
    names = [n for n in V2 if n != 'kk_far']
    X, nm = L.design(A, B, elo, names, ex)
    b, se, ll, _ = L.fit(X, y, cl)
    print(f'  {lab}: ' + ' '.join(f'{n}={b[nm.index(n)]:+.3f}({se[nm.index(n)]:.3f})' for n in ('kkfar_bk0', 'kkfar_bk1', 'kkfar_bk2')))

# 偽の変数: kk_far の代わりに −|form|, 星の偏り指標
print('\n=== 置き換え: kk_far の代わりに −|form|(星の偏りの小ささ)を入れる / 両方入れる(全期間) ===')
negabs = ('neg_absform', dif(lambda Z: -np.abs(Z['form']) * ((Z['w'] < 7) & (Z['l'] < 7))))
for lab, names, ex in (('−|form| のみ', [n for n in V2 if n != 'kk_far'], [negabs]),
                       ('kk_far と −|form|', V2, [negabs])):
    X, nm = L.design(A, B, elo, names, ex)
    b, se, ll, _ = L.fit(X, y, cl)
    print(f'  {lab}: ' + ' '.join(f'{n}={b[nm.index(n)]:+.3f}({se[nm.index(n)]:.3f})' for n in nm if n in ('kk_far', 'neg_absform', 'form')) + f' ll={ll:.1f}')

# 残差: kk 項なしのモデル(form 線形)で、焦点視点(各取組 2 行)の 日区分×(w−l) 別の 実測−期待
print('\n=== 残差(kk なし・form 線形のモデル): 焦点力士の 日区分 × (w−l) 別 実測−期待 [pt]、()内は相手の平均 (w−l)、焦点の平均 kk ===')
X, nm = L.design(A, B, elo, NOKK)
b, se, ll, _ = L.fit(X, y, cl)
p = expit(X @ b)
res = np.concatenate([y - p, -(y - p)])
fd = np.concatenate([diffA(A), diffA(B)]); od = np.concatenate([diffA(B), diffA(A)])
fkk = np.concatenate([A['kk'], B['kk']]); okk = np.concatenate([B['kk'], A['kk']])
bkk = np.concatenate([dbk, dbk]); clc = np.concatenate([cl, cl])
far = np.concatenate([(A['w'] < 7) & (A['l'] < 7), (B['w'] < 7) & (B['l'] < 7)])
for bk, lab in enumerate(('1-5日', '6-10日', '11-15日')):
    line = []
    for v in range(-6, 7):
        mm = (bkk == bk) & (fd == v) & far
        if mm.sum() < 300:
            continue
        r = res[mm]
        # 場所クラスタの SE
        u, inv = np.unique(clc[mm], return_inverse=True)
        s = np.bincount(inv, weights=r); c = np.bincount(inv)
        se_ = np.sqrt(np.sum((s - c * r.mean()) ** 2)) / mm.sum()
        line.append(f'{v:+d}:{100*r.mean():+.1f}±{196*se_:.1f}(相手{od[mm].mean():+.1f},kk{fkk[mm].mean():.2f},n={mm.sum()})')
    print(f'  {lab}: ' + '  '.join(line))

# 取組編成の確認: 星の差と相手の星の相関
print('\n=== 取組編成: 焦点の (w−l) と 相手の (w−l) の相関(日区分別)===')
for bk in range(3):
    mm = bkk == bk
    print(f'  日区分{bk}: corr={np.corrcoef(fd[mm], od[mm])[0,1]:.3f}  kk 差の sd={np.std((fkk-okk)[mm]):.3f}  kk_far 差と form 差の相関={np.corrcoef((fkk-okk)[mm & far], (np.concatenate([A["form"],B["form"]])-np.concatenate([B["form"],A["form"]]))[mm & far])[0,1]:.3f}')
