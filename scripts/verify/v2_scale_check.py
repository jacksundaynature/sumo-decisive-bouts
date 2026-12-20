"""模擬世界の真の強さの尺度の点検: 実 Elo と模擬 Elo の分布、および真の強さを s 倍に広げたときの勝ち数分散。"""
import numpy as np, v2_base, v2_sim
S = v2_base.get(); K = S['K']
m = K['full'] & (K['basho'] >= 196001)
print('実 Elo(取組前, a 側) 標準偏差 %.1f  99%%点 %.0f' % (S['ra'].std(), np.percentile(S['ra'], 99)))
Wc, _ = v2_sim.records(S, S['y']); print('実 勝ち数分散 %.3f' % Wc[m, 15].var())
for s in (1.0, 1.15, 1.3):
    rng = np.random.default_rng(0)
    mu = 1500
    ta = mu + s * (S['ra'] - mu); tb = mu + s * (S['rb'] - mu)
    pt = 1 / (1 + 10 ** ((tb - ta) / 400)); y = (rng.random(len(pt)) < pt).astype(float)
    p, ra, rb = v2_sim.elo_from(S, y)
    W, _ = v2_sim.records(S, y)
    print(f's={s}: 模擬 Elo SD {ra.std():.1f} 99%点 {np.percentile(ra,99):.0f} 勝ち数分散 {W[m,15].var():.3f}')
