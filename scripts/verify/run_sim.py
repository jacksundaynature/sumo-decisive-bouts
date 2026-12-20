"""E. 選択の偏りの検査: 実際の組み合わせのまま、勝敗を「真の実力」から乱数生成し、B と同じ手順を適用。
真の実力 = 実データ全期間の Elo1(K は実データで選んだ値)の取組前レーティング
         + 力士×場所ごとの雑音 N(0, sigma^2)(場所内の調子。モデルからは見えない)。
"""
import numpy as np, pickle, sys, time
import common, core

D = core.Data()
real = pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/real_models.pkl', 'rb'))
_, RA, RB = core.elo(D, D.y, real['K1'], False)
sigmas = [float(s) for s in sys.argv[1].split(',')] if len(sys.argv) > 1 else [0, 50, 100]
ntrial = int(sys.argv[2]) if len(sys.argv) > 2 else 20
grid = (8, 12, 16, 24)
lines = []
def P(s):
    print(s, flush=True); lines.append(s)

P(f'真の実力: 実データ Elo1 (K={real["K1"]}) の取組前レーティング + 力士×場所の雑音 sigma。試行 {ntrial} 回ずつ。Elo の K は模擬データごとに {grid} から対数損失で選び直す')
for sigma in sigmas:
    res = {m: [] for m in ['Elo1', 'Elo2', 'Logit', 'Logit+Elo2', '真の確率']}
    res_era = {m: {e: [] for e in common.ERAS} for m in ['Elo1', 'Logit']}
    res_c = {m: [] for m in ['Elo1']}
    ns = []
    for t in range(ntrial):
        rng = np.random.default_rng(1000 + t + int(sigma) * 7919)
        noise = rng.normal(0, sigma, D.nk) if sigma > 0 else np.zeros(D.nk)
        ptrue = 1 / (1 + 10 ** (((RB + noise[D.kb_]) - (RA + noise[D.ka])) / 400))
        y = (rng.random(D.n) < ptrue).astype(float)
        Wc, Lc = D.records(y)
        K1, p1, _ = core.best_elo(D, y, False, grid)
        K2, p2, _ = core.best_elo(D, y, True, grid)
        p3, _ = core.logit_model(D, y, Wc, Lc)
        _, ra, rb = core.elo(D, y, K2, True)
        p4, _ = core.logit_model(D, y, Wc, Lc, extra=(ra - rb) * np.log(10) / 400)
        F = core.focal_view(D, y, Wc, Lc)
        m = (F['basho'] >= 196001) & (F['day'] == 14) & (F['fw'] == 7) & (F['fl'] == 7) & ~((F['ow'] == 7) & (F['ol'] == 7))
        ns.append(int(m.sum()))
        for nm, p in [('Elo1', p1), ('Elo2', p2), ('Logit', p3), ('Logit+Elo2', p4), ('真の確率', ptrue)]:
            pf = core.p_focal(F, p)
            d = (F['win'][m] - pf[m]).mean()
            res[nm].append(d)
            if nm in res_era:
                for e in common.ERAS:
                    me = m & (F['era'] == e)
                    res_era[nm][e].append((F['win'][me] - pf[me]).mean())
        # 14日目 7勝(勝てば勝ち越し)
        mc = (F['basho'] >= 196001) & (F['day'] == 13) & (F['fw'] == 7) & (F['fl'] < 7) & (F['ow'] != 7) & (F['ol'] != 7)
        pf = core.p_focal(F, p1)
        res_c['Elo1'].append((F['win'][mc] - pf[mc]).mean())
        print(f'  sigma={sigma} trial {t}: K1={K1} K2={K2} n={ns[-1]} Elo1 差={res["Elo1"][-1]*100:+.2f}pt Logit={res["Logit"][-1]*100:+.2f}pt 真={res["真の確率"][-1]*100:+.2f}pt', flush=True)
    P(f'\n--- sigma = {sigma}: 15日目 7-7 の 実測−期待(pt), {ntrial} 試行の 平均 ± 標準偏差 [最小, 最大], 1 試行あたり n 平均 {np.mean(ns):.0f}')
    for nm, v in res.items():
        v = np.array(v) * 100
        P(f'  {nm:10s} {v.mean():+.2f} ± {v.std(ddof=1):.2f}  [{v.min():+.2f}, {v.max():+.2f}]')
    for nm in res_era:
        P(f'  {nm} 時代別: ' + ' | '.join(f'{e} {np.mean(res_era[nm][e])*100:+.2f}±{np.std(res_era[nm][e], ddof=1)*100:.2f}' for e in common.ERAS))
    v = np.array(res_c['Elo1']) * 100
    P(f'  (参考) 14日目 7勝・7敗未満, Elo1: {v.mean():+.2f} ± {v.std(ddof=1):.2f}')
tag = '_'.join(str(int(s)) for s in sigmas)
open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + f'/out_sim_{tag}.txt', 'w').write('\n'.join(lines) + '\n')
