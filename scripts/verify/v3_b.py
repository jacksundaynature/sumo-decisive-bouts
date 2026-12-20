"""2(b) kkdone・mkdone: form の有無・関数形、怪我の除外。"""
import numpy as np, pickle
import v3_lib as L

S = L.get(); R = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'rb'))
m = R['m']; A, B, elo = R['A'], R['B'], R['elo']
y = S['y'][m]; cl = S['basho'][m]; era = L.era_idx(S['basho'][m]); dn = S['day'][m] + 1
ka, kb = S['ka'][m], S['kbb'][m]
V2 = ['kk_both', 'kk_win', 'kk_loss', 'kk_far', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']


def dif(f):
    return f(A) - f(B)

# 怪我の印
fa = S['firstabs']; nxk = S['nxtk']
inj_this = fa < 99                                  # その場所に休場・不戦敗・空欄の日がある
inj_later = lambda k: fa[k] > S['day'][m]           # (この取組より後に休場) 用
later = (fa[ka] > S['day'][m]) & (fa[ka] < 99) | (fa[kb] > S['day'][m]) & (fa[kb] < 99)
nxt_abs = np.zeros(S['nk'], bool)
ok = nxk >= 0
nxt_abs[ok] = fa[nxk[ok]] < 99
nxt_gone = S['nxt'] == 3
print('関取キーのうち 場所内に休場等あり:', inj_this[S['kdiv'] <= 1].mean().round(3), ' 翌場所に休場等あり:', nxt_abs[S['kdiv'] <= 1].mean().round(3))
# '' の内訳(関取)
print('excl. sets (取組単位, 双方いずれか):')
ex = {
    '除外なし': np.zeros(len(y), bool),
    'この場所の後半(この取組より後)に休場': later,
    'この場所に休場がある力士を全部': inj_this[ka] | inj_this[kb],
    '翌場所に休場': nxt_abs[ka] | nxt_abs[kb],
    '上の 2 つ + 翌場所に番付なし': inj_this[ka] | inj_this[kb] | nxt_abs[ka] | nxt_abs[kb] | nxt_gone[ka] | nxt_gone[kb],
}
for k, v in ex.items():
    print(f'  {k}: 除外 {v.sum()} 取組')

kn = [-0.5, -0.25, 0.25, 0.5]
diffA = lambda Z: np.clip(Z['w'] - Z['l'], -7, 7)
dbk = np.select([dn <= 5, dn <= 10], [0, 1], 2)
f3 = [(f'{v}', dif(lambda Z, v=v: (diffA(Z) == v).astype(float))) for v in range(-7, 8) if v != 0]
f4 = [(f'd{bk}_{v}', dif(lambda Z, v=v: (diffA(Z) == v).astype(float)) * (dbk == bk)) for bk in range(3) for v in range(-7, 8) if v != 0]
specs = [
    ('form なし', [n for n in V2 if n != 'form'], []),
    ('form 線形', V2, []),
    ('form 正負別', V2, [('form+', dif(lambda Z: np.maximum(Z['form'], 0)))]),
    ('form 折れ線', V2, [(f'h{k}', dif(lambda Z, k=k: np.maximum(Z['form'] - k, 0))) for k in kn]),
    ('(w−l) ダミー', V2, f3),
    ('(w−l)×日区分', V2, f4),
    ('前場所までの Elo のみ+form線形(Elo 場所内凍結)', None, None),
]
# 場所内で Elo を凍結した版: 各キーの場所初日時点の Elo を使う
ra, rb = R['ra'], R['rb']
first = {}
start = np.empty(len(S['y']))
startb = np.empty(len(S['y']))
order_k = {}
for i in range(len(S['y'])):
    k1, k2 = S['ka'][i], S['kbb'][i]
    if k1 not in order_k: order_k[k1] = ra[i]
    if k2 not in order_k: order_k[k2] = rb[i]
    start[i] = order_k[k1]; startb[i] = order_k[k2]
elo_frozen = (start[m] - startb[m]) * L.LN

periods = [('全期間', np.ones(len(y), bool)), ('1980-99', era == 1), ('2000-2011/01', era == 2), ('2011/05-', era == 3)]
for pn, pm in periods:
    print(f'\n===== {pn} =====')
    for exn, exm in ex.items():
        mm = pm & ~exm
        line = []
        for sn, names, extra in specs:
            if names is None:
                X, nm = L.design(A, B, elo_frozen, V2)
            else:
                X, nm = L.design(A, B, elo, names, extra)
            b, se, ll, _ = L.fit(X[mm], y[mm], cl[mm])
            i1, i2 = nm.index('kkdone'), nm.index('mkdone')
            line.append(f'{sn}: kd={b[i1]:+.3f}({se[i1]:.3f}) md={b[i2]:+.3f}({se[i2]:.3f})')
        print(f' [{exn}] n={mm.sum()}')
        for s in line:
            print('    ' + s)
