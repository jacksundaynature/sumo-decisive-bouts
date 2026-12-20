"""A の主要集計を模擬世界(八百長も動機もない)で繰り返し、選択・Elo の遅れによる見かけの差を測る。
出力は v2_A_sim_out.txt。"""
import numpy as np, warnings
warnings.filterwarnings('ignore')
import v2_base, v2_sim, v2_A_models as AM
SIMS = [(1.0, 0), (1.0, 40), (1.0, 75), (1.3, 0), (1.3, 40)]

S = v2_base.get(); K = S['K']
MS = {e: {'M2era': AM.FreqModel(S, e, True)} for e in AM.EV}
BINS = [(0, .05), (.05, .2), (.2, .4), (.4, .6), (.6, 1.01)]


def stats(F):
    d15 = (F['day'] == 14) & (F['basho'] >= 196001)
    i = np.where(d15)[0]
    kf, ko = F['kf'][i], F['ko'][i]
    fw, fl, ow, ol = (F[k][i].astype(int) for k in ('fw', 'fl', 'ow', 'ol'))
    r = (F['win'] - F['pf'])[i]
    KF = AM.kakari(S, MS, kf, fw); KO = AM.kakari(S, MS, ko, ow)
    om = np.maximum.reduce([KO[e]['M2era'] for e in AM.EV])
    base3 = ~((fw == 7) & (fl == 7)) & ~((ow == 7) & (ol == 7)) & (om < .2)
    out = {}
    era_late = F['basho'][i] >= 201105
    for e in AM.EV:
        elig = K['rankname'][kf] == AM.EV[e][0]
        for lo, hi in BINS:
            m = base3 & elig & (KF[e]['M2era'] >= lo) & (KF[e]['M2era'] < hi)
            out[f'A3 事象{e} 懸かり[{lo:.2f},{hi:.2f})'] = (m.sum(), r[m].mean() if m.sum() else np.nan)
        # 同じ力士・場所の他取組を差し引いた正味
    rr = F['win'] - F['pf']
    early = F['day'] <= 13
    s_ = np.bincount(F['kf'][early], weights=rr[early], minlength=S['nk'])
    c_ = np.bincount(F['kf'][early], minlength=S['nk']).astype(float)
    mo = s_ / np.maximum(c_, 1)
    for e in AM.EV:
        elig = K['rankname'][kf] == AM.EV[e][0]
        for lo, hi in ((0, .05), (.05, .4), (.4, 1.01)):
            m = base3 & elig & (KF[e]['M2era'] >= lo) & (KF[e]['M2era'] < hi) & (c_[kf] >= 8)
            out[f'(iii)正味 事象{e} 懸かり[{lo:.2f},{hi:.2f})'] = (m.sum(), (r[m] - mo[kf][m]).mean() if m.sum() else np.nan)
    is77 = (fw == 7) & (fl == 7) & ~((ow == 7) & (ol == 7))
    dem = np.where(K['rankname'][kf] == 'Juryo', KF['a']['M2era'], np.where(K['rankname'][kf] == 'Maegashira', KF['b']['M2era'], np.nan))
    for nm, m in (('A4 7-7 陥落懸かり<0.2', is77 & (dem < .2)), ('A4 7-7 陥落懸かり≥0.2', is77 & (dem >= .2)),
                  ('7-7 全体(相手≠7-7)', is77)):
        out[nm] = (m.sum(), r[m].mean() if m.sum() else np.nan)
    return out


if __name__ == '__main__':
    OUT = []
    def P(s):
        print(s); OUT.append(s)
    real = stats(S['F'])
    res = {}
    for sg in SIMS:
        reps = []
        for sd in range(20):
            y, p, ra, rb = v2_sim.simulate(S, sg[1], 1000 + sd, sg[0])
            F, _, _ = v2_sim.make_F(S, y, p, ra, rb)
            reps.append(stats(F))
        res[sg] = reps
    P('模擬世界(実際の組み合わせ・真の強さ=実データ Elo + 調子 N(0,σ²)・期待値=模擬結果から再計算した Elo)、(s, σ) の各組で 20 回。s = 真の強さの尺度倍率(1500 中心)')
    P('列: 実データの n と差 | 各 (s,σ) 20 回の 差の平均 [2.5%, 97.5%]')
    for key in real:
        s = f'{key:34s} 実 n={real[key][0]:5d} 差={real[key][1]*100:+6.1f}'
        for sg in SIMS:
            v = np.array([r[key][1] for r in res[sg]]) * 100
            nn = np.mean([r[key][0] for r in res[sg]])
            s += f' | s={sg[0]},σ={sg[1]}: n≈{nn:5.0f} {np.nanmean(v):+5.1f} [{np.nanpercentile(v,2.5):+5.1f},{np.nanpercentile(v,97.5):+5.1f}]'
        P(s)
    open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_A_sim_out.txt', 'w').write('\n'.join(OUT) + '\n')
