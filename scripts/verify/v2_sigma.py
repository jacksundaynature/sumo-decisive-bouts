"""模擬世界の調子のばらつき sigma の較正: 皆勤力士の最終勝ち数の分散と、
同じ力士の連続場所の勝ち数の相関を実データと比べる。"""
import numpy as np, v2_base, v2_sim
S = v2_base.get(); K = S['K']
m = K['full'] & (K['basho'] >= 196001)
def stats(fw):
    pk = K['prev']
    mm = m & (pk >= 0)
    mm &= K['full'][np.maximum(pk, 0)]
    c = np.corrcoef(fw[mm], fw[pk[mm]])[0, 1]
    # 期待勝ち数(Elo)との差の分散
    return fw[m].var(), c
Wc, Lc = v2_sim.records(S, S['y'])
print('実データ  分散=%.3f 連続場所相関=%.3f' % stats(Wc[:, 15]))
for sg in (0, 50, 75, 100, 150):
    out = []
    for sd in range(3):
        y, p, ra, rb = v2_sim.simulate(S, sg, sd)
        W, L = v2_sim.records(S, y)
        out.append(stats(W[:, 15]))
    o = np.mean(out, 0)
    print(f'sigma={sg:3d} 分散={o[0]:.3f} 連続場所相関={o[1]:.3f}')
