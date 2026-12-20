"""B: カド番大関。出力は v2_B_out.txt。
カド番 = 今場所 Ozeki、データ上の直前の場所も Ozeki、直前の場所の勝ち数(不戦勝含む)< 8。1969/07 以降。
(データ上の直前の場所: 中止の 2011/03・2020/05 はファイルが空なので飛ばして、その前の場所を直前とする)"""
import numpy as np, warnings, collections
warnings.filterwarnings('ignore')
import v2_base, v2_sim
SIMS = [(1.0, 0), (1.0, 40), (1.0, 75), (1.3, 0), (1.3, 40)]

S = v2_base.get(); K = S['K']
OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); OUT.append(s)


def kadoban_keys(finw):
    pk = K['prev']
    ok = (K['rankname'] == 'Ozeki') & (K['basho'] >= 196907) & (pk >= 0)
    pr = np.where(pk >= 0, K['rankname'][np.maximum(pk, 0)], '')
    kad = ok & (pr == 'Ozeki') & (finw[np.maximum(pk, 0)] < 8)
    ozk = (K['rankname'] == 'Ozeki') & (K['basho'] >= 196907)
    return kad, ozk


def groups(F, finw, rf_lo):
    kad, ozk = kadoban_keys(finw)
    kf = F['kf']
    base = F['basho'] >= 196907
    g = {}
    g['カド番大関'] = base & kad[kf]
    g['非カド番大関'] = base & ozk[kf] & ~kad[kf]
    rn = K['rankname'][kf]
    upper = (np.isin(rn, ['Sekiwake', 'Komusubi']) | ((rn == 'Maegashira') & (K['num'][kf] <= 4)))
    g['関脇・小結・前頭4枚目以内(Elo≥カド番大関の25%点)'] = base & upper & (F['rf'] >= rf_lo)
    return g


def bins(F):
    fw = F['fw']; d = F['day']
    return [('取組前 0-4 勝', fw <= 4), ('取組前 5-6 勝', (fw >= 5) & (fw <= 6)), ('取組前 7 勝', fw == 7),
            ('取組前 8 勝以上', fw >= 8), ('取組前 7 勝かつ 13 日目以降', (fw == 7) & (d >= 12)),
            ('千秋楽 7勝7敗', (d == 14) & (fw == 7) & (F['fl'] == 7)),
            ('取組前 8 勝以上・9〜15 日目', (fw >= 8) & (d >= 8)),
            ('取組前 8 勝以上・13〜15 日目', (fw >= 8) & (d >= 12)),
            ('取組前 0-7 勝(8 勝未満すべて)', fw <= 7)]


def stats(F, finw, rf_lo=None):
    out = {}
    if rf_lo is None:  # その世界のカド番大関の取組前 Elo の 25% 点
        kad, _ = kadoban_keys(finw)
        rf_lo = np.percentile(F['rf'][(F['basho'] >= 196907) & kad[F['kf']]], 25)
    for gn, gm in groups(F, finw, rf_lo).items():
        for bn, bm in bins(F):
            m = gm & bm
            out[(gn, bn)] = (int(m.sum()), (F['win'][m] - F['pf'][m]).mean() if m.sum() else np.nan)
    return out


if __name__ == '__main__':
    F = S['F']; finw = K['finw']
    kad, ozk = kadoban_keys(finw)
    # Elo の下限: カド番大関の取組前 Elo の 25 パーセンタイル
    rf_lo = np.percentile(F['rf'][(F['basho'] >= 196907) & kad[F['kf']]], 25)
    P(f'カド番の場所数(1969/07〜): {kad.sum()}  大関の場所数: {ozk.sum()}')
    ks = np.where(kad)[0]
    full = K['full'][ks]
    P(f'  うち皆勤(15 日すべて win/loss/fusen win): {full.sum()}  休場あり: {(~full).sum()}')
    c = collections.Counter(K['finw'][ks[full]].astype(int))
    P('  皆勤の最終勝ち数分布: ' + ' '.join(f'{w}勝:{c[w]}' for w in sorted(c)))
    P(f'  皆勤で 8 勝以上の割合: {(K["finw"][ks[full]] >= 8).mean():.3f}  ちょうど 8 勝: {(K["finw"][ks[full]] == 8).mean():.3f}')
    ks2 = np.where(ozk & ~kad & K['full'])[0]
    c2 = collections.Counter(K['finw'][ks2].astype(int))
    P('  参考: 非カド番大関の皆勤の最終勝ち数分布: ' + ' '.join(f'{w}勝:{c2[w]}' for w in sorted(c2)))
    for nm, m in (('〜2011/01', K['basho'][ks] <= 201101), ('2011/05〜', K['basho'][ks] >= 201105)):
        kk = ks[m & full]
        cc = collections.Counter(K['finw'][kk].astype(int))
        P(f'  {nm}: カド番 {m.sum()} 場所(皆勤 {len(kk)}) 皆勤の勝ち数: ' + ' '.join(f'{w}勝:{cc[w]}' for w in sorted(cc)))
    P(f'\n比較群の Elo 下限 = カド番大関の取組前 Elo の 25% 点 = {rf_lo:.1f}')
    P('\n=== 取組前の勝ち数別の差(実測−Elo 期待) [場所単位ブートストラップ 95%] ===')
    G = groups(F, finw, rf_lo)
    for gn, gm in G.items():
        P(f'-- {gn}')
        for bn, bm in bins(F):
            P(f'   {bn:28s} {v2_base.row(F, gm & bm)}')
    P('\n-- 取組前 7 勝 の時代別')
    for gn, gm in G.items():
        for en, em in (('〜2011/01', F['basho'] <= 201101), ('2011/05〜', F['basho'] >= 201105)):
            P(f'   {gn:28s} {en:9s} 取組前7勝 {v2_base.row(F, gm & em & (F["fw"] == 7))}')
            P(f'   {gn:28s} {en:9s} 取組前7勝・13日目以降 {v2_base.row(F, gm & em & (F["fw"] == 7) & (F["day"] >= 12))}')
    P('\n-- 取組前 7 勝で相手が 7 勝でも 7 敗でもない取組に限定')
    om = (F['ow'] != 7) & (F['ol'] != 7)
    for gn, gm in G.items():
        P(f'   {gn:28s} 取組前7勝 {v2_base.row(F, gm & om & (F["fw"] == 7))}')
    P('\n-- 取組前 8 勝以上の差を、相手の地位で分ける(終盤の上位戦の影響)')
    orank = K['rankname'][F['ko']]
    for gn, gm in G.items():
        for on, omask in (('相手 横綱・大関', np.isin(orank, ['Yokozuna', 'Ozeki'])), ('相手 それ以外', ~np.isin(orank, ['Yokozuna', 'Ozeki']))):
            P(f'   {gn:28s} {on:10s} {v2_base.row(F, gm & (F["fw"] >= 8) & omask)}')
    P('\n-- カド番 − 非カド番 の差の差(取組前 8 勝以上、場所単位ブートストラップ)')
    def dd(m1, m2, B=2000):
        r = F['win'] - F['pf']; bi = F['bi']
        ub, inv = np.unique(bi[m1 | m2], return_inverse=True)
        allb = bi[m1 | m2]
        def sums(m):
            mm = m[m1 | m2]
            return np.bincount(inv[mm], weights=r[m1 | m2][mm], minlength=len(ub)), np.bincount(inv[mm], minlength=len(ub)).astype(float)
        s1, c1 = sums(m1); s2, c2 = sums(m2)
        rng = np.random.default_rng(5)
        W = rng.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=B)
        d = (W @ s1) / np.maximum(W @ c1, 1) - (W @ s2) / np.maximum(W @ c2, 1)
        return r[m1].mean() - r[m2].mean(), np.percentile(d, 2.5), np.percentile(d, 97.5)
    gk = list(G)
    for bn, bm in bins(F):
        d = dd(G[gk[0]] & bm, G[gk[1]] & bm)
        d2 = dd(G[gk[0]] & bm, G[gk[2]] & bm)
        P(f'   {bn:28s} カド番−非カド番 = {d[0]*100:+.1f} [{d[1]*100:+.1f},{d[2]*100:+.1f}] | カド番−上位比較群 = {d2[0]*100:+.1f} [{d2[1]*100:+.1f},{d2[2]*100:+.1f}]')

    # ---- 模擬世界 ----
    real = stats(F, finw)
    P('\n=== 模擬世界(八百長・動機なし)での同じ集計: 各 (s=真の強さの尺度倍率, σ=調子) で 20 回の 差の平均 [2.5%,97.5%](カド番の判定も模擬の勝ち数で) ===')
    res = {}
    for sg in SIMS:
        reps = []
        for sd in range(20):
            y, p, ra, rb = v2_sim.simulate(S, sg[1], 2000 + sd, sg[0])
            Fs, Wc, Lc = v2_sim.make_F(S, y, p, ra, rb)
            reps.append(stats(Fs, Wc[:, 15]))
        res[sg] = reps
    for key in real:
        s = f'{key[0][:14]:14s} {key[1]:28s} 実 n={real[key][0]:5d} 差={real[key][1]*100:+6.1f}'
        for sg in SIMS:
            v = np.array([r[key][1] for r in res[sg]]) * 100
            nn = np.mean([r[key][0] for r in res[sg]])
            s += f' | s={sg[0]},σ={sg[1]}: n≈{nn:5.0f} {np.nanmean(v):+5.1f} [{np.nanpercentile(v,2.5):+5.1f},{np.nanpercentile(v,97.5):+5.1f}]'
        P(s)
    open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_B_out.txt', 'w').write('\n'.join(OUT) + '\n')
