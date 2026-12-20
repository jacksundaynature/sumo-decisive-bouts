"""E の補足: D(再戦での反動)の手順を模擬データ(八百長なし)に適用し、見かけの差が出るかを見る。"""
import numpy as np, pickle, sys, collections
import core
D = core.Data()
real = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/real_models.pkl', 'rb'))
_, RA, RB = core.elo(D, D.y, real['K1'], False)
pairidx = collections.defaultdict(list)
for i in range(D.n):
    pairidx[(min(D.wa[i], D.wb[i]), max(D.wa[i], D.wb[i]))].append(i)
def dstat(y, Wc, Lc, p):
    F = core.focal_view(D, y, Wc, Lc)
    trig = (F['basho'] >= 196001) & (F['day'] == 14) & (F['fw'] == 7) & (F['fl'] == 7) & (F['ow'] >= 8)
    pwa, pla = Wc[D.ka, D.day], Lc[D.ka, D.day]; pwb, plb = Wc[D.kb_, D.day], Lc[D.kb_, D.day]
    nost = (pwa != 7) & (pla != 7) & (pwb != 7) & (plb != 7)
    out = {}
    for j in np.nonzero(trig)[0]:
        i = F['idx'][j]; fwr = D.wa[i] if F['isa'][j] else D.wb[i]
        pr = (min(D.wa[i], D.wb[i]), max(D.wa[i], D.wb[i]))
        t = next((t for t in pairidx[pr] if t > i and nost[t]), None)
        if t is None: continue
        won = y[t] if D.wa[t] == fwr else 1 - y[t]
        pe = p[t] if D.wa[t] == fwr else 1 - p[t]
        key = (int(F['win'][j]), 'pre' if F['basho'][j] <= 201101 else 'post')
        out.setdefault(key, []).append(won - pe)
    return {k: (np.mean(v), len(v)) for k, v in out.items()}
ntrial = int(sys.argv[1]) if len(sys.argv) > 1 else 10
for sigma in (0, 100):
    acc = collections.defaultdict(list); nn = collections.defaultdict(list)
    for t in range(ntrial):
        rng = np.random.default_rng(5000 + t + sigma)
        noise = rng.normal(0, sigma, D.nk) if sigma else np.zeros(D.nk)
        pt = 1 / (1 + 10 ** (((RB + noise[D.kb_]) - (RA + noise[D.ka])) / 400))
        y = (rng.random(D.n) < pt).astype(float)
        Wc, Lc = D.records(y)
        K1, p1, _ = core.best_elo(D, y, False, (8, 12, 16, 24))
        for k, (m, n) in dstat(y, Wc, Lc, p1).items():
            acc[k].append(m * 100); nn[k].append(n)
    print(f'sigma={sigma}, {ntrial} 試行, 基準 Elo1(K 再選択)')
    for k in sorted(acc):
        print(f'  7-7側 {"勝" if k[0] else "負"} {k[1]}: 差 平均 {np.mean(acc[k]):+.2f}pt ± {np.std(acc[k], ddof=1):.2f} (n 平均 {np.mean(nn[k]):.0f})')
