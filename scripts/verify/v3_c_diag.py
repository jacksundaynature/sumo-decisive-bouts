"""2(c) 補: 模擬世界で a,b,c がゼロからずれる理由の切り分け。実データと模擬(N0, N2)で同じ統制を入れて比べる。"""
import numpy as np, pickle
import v3_lib as L
import v3_sim as V

S = L.get(); R = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_real.pkl', 'rb'))
m = R['m']
ka, kb = S['ka'][m], S['kbb'][m]
cl = S['basho'][m]; dn = S['day'][m] + 1
V2 = ['kk_both', 'kk_win', 'kk_loss', 'kk_far', 'a', 'b', 'c', 'kkdone', 'mkdone', 'form']
same = S['kdiv'][ka] == S['kdiv'][kb]
rn = S['rname']
# 番付上の位置の統制: 階級(幕内/十両)と、前頭・十両内の位置(半枚)の 1 次・2 次、三役以上ダミー
def ctrl(k):
    jur = (S['kdiv'][k] == 1).astype(float)
    mae = (rn[k] == 'Maegashira').astype(float)
    sanyaku = ((S['kdiv'][k] == 0) & (rn[k] != 'Maegashira')).astype(float)
    js = np.where(jur > 0, S['jtop'][k] / 28.0, 0); ms = np.where(mae > 0, S['mbot'][k] / 34.0, 0)
    return [jur, sanyaku, js, js ** 2, ms, ms ** 2]
CA, CB = ctrl(ka), ctrl(kb)
posc = [(f'pos{i}', CA[i] - CB[i]) for i in range(len(CA))]
# 前場所の成績(力士の上り下りの代理): 前場所の勝ち越し数
prevk = np.full(S['nk'], -1)
keyof = {(S['kb'][k], S['kw'][k]): k for k in range(S['nk'])}
for k in range(S['nk']):
    prevk[k] = keyof.get((S['kb'][k] - 1, S['kw'][k]), -1)


def runs(A, B, elo, y, Wc, Lc, label):
    def pw(k):
        pk = prevk[k]
        return np.where(pk >= 0, (Wc[np.maximum(pk, 0), 16] - Lc[np.maximum(pk, 0), 16]) / 15, 0)
    prevc = [('prev_wl', pw(ka) - pw(kb))]
    out = []
    for sn, mask, ex in (('基本', np.ones(len(y), bool), []),
                         ('同じ階級どうしのみ', same, []),
                         ('+番付位置の統制', np.ones(len(y), bool), posc),
                         ('+番付位置+前場所成績', np.ones(len(y), bool), posc + prevc)):
        X, nm = L.design(A, B, elo, V2, ex)
        b, se, ll, _ = L.fit(X[mask], y[mask], cl[mask])
        out.append(f'  {label} {sn:18s} n={mask.sum()} ' + ' '.join(f'{v}={b[nm.index(v)]:+.3f}({se[nm.index(v)]:.3f})' for v in ('a', 'b', 'c', 'kk_both', 'kk_far', 'mkdone')))
    return out


print('\n'.join(runs(R['A'], R['B'], R['elo'], S['y'][m], R['Wc'], R['Lc'], '実データ')))
for name, prm in (('N0', (1.3, 0, 0, 0)), ('N2', (1.6, 10, 40, 0))):
    for seed in (7, 8, 9):
        o = V.sim_once(seed, *prm, extra=True)
        print('\n'.join(runs(o['A'], o['B'], o['elo'], o['y'], o['Wc'], o['Lc'], f'{name}#{seed}')))
