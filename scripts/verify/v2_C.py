"""C: 大関取り。出力は v2_C_out.txt。
大関取りの場所 = 今場所 Sekiwake/Komusubi、データ上の直前 2 場所とも幕内、直前の場所は大関でない、
直前の場所の勝ち数 ≥ a(既定 10)、直前 2 場所の合計 ≥ s(既定 20)。1960/01 以降。
T = 直前 2 場所の合計 + 今場所の取組前の勝ち数。"""
import numpy as np, warnings
warnings.filterwarnings('ignore')
import v2_base, v2_sim

S = v2_base.get(); K = S['K']
SIMS = [(1.0, 0), (1.0, 40), (1.0, 75), (1.3, 0), (1.3, 40)]
OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); OUT.append(s)


def otori_keys(finw, a=10, s=20, ranks=('Sekiwake', 'Komusubi')):
    p1, p2 = K['prev'], K['prev2']
    ok = np.isin(K['rankname'], ranks) & (p1 >= 0) & (p2 >= 0) & (K['basho'] >= 196001)
    q1, q2 = np.maximum(p1, 0), np.maximum(p2, 0)
    ok &= (K['div'][q1] == 0) & (K['div'][q2] == 0) & (K['rankname'][q1] != 'Ozeki')
    ok &= (finw[q1] >= a) & (finw[q1] + finw[q2] >= s)
    T0 = np.where(ok, finw[q1] + finw[q2], -99)
    return ok, T0


def stats(F, finw, a=10, s=20, ranks=('Sekiwake', 'Komusubi'), era=None, detail=False):
    ok, T0 = otori_keys(finw, a, s, ranks)
    kf = F['kf']
    sel = ok[kf]
    if era is not None:
        sel &= era
    T = T0[kf] + F['fw']
    r = F['win'] - F['pf']
    out = {'場所数': (int(ok.sum() if era is None else np.unique(kf[sel]).size), np.nan)}
    out['全取組'] = (int(sel.sum()), r[sel].mean())
    for t in (30, 31, 32, 33, 34):
        m = sel & (T == t)
        out[f'T={t}'] = (int(m.sum()), r[m].mean() if m.sum() else np.nan)
    # 正味: T=32 の取組の残差 − 同じ力士・同じ場所の他の取組の残差平均
    sm = np.bincount(kf[sel], weights=r[sel], minlength=S['nk'])
    cn = np.bincount(kf[sel], minlength=S['nk']).astype(float)
    for t in (31, 32, 33):
        m = sel & (T == t) & (cn[kf] >= 2)
        other = (sm[kf] - r) / np.maximum(cn[kf] - 1, 1)
        out[f'T={t} 正味'] = (int(m.sum()), (r[m] - other[m]).mean() if m.sum() else np.nan)
        if detail:
            out[f'_T{t}'] = (m, r - other)
    if detail:
        out['_sel'] = sel; out['_T'] = T
    return out


if __name__ == '__main__':
    F = S['F']; finw = K['finw']
    ok, T0 = otori_keys(finw)
    P(f'大関取りの場所(既定 a=10, s=20): {ok.sum()} 場所')
    ks = np.where(ok)[0]
    nxt_ozeki = []
    # 翌場所 大関になった割合(参考)
    keyof = {(K['bi'][k], K['wid'][k]): k for k in range(S['nk'])}
    for k in ks:
        k2 = keyof.get((K['bi'][k] + 1, K['wid'][k]))
        nxt_ozeki.append(k2 is not None and K['rankname'][k2] == 'Ozeki')
    nxt_ozeki = np.array(nxt_ozeki)
    tot = T0[ks] + finw[ks]
    P(f'  3 場所合計の分布(場所数): ' + ' '.join(f'{t}:{(tot==t).sum()}' for t in range(int(tot.min()), int(tot.max()) + 1)))
    P(f'  翌場所大関(データ上)になった割合: {nxt_ozeki.mean():.3f}  (3場所合計≥33: {nxt_ozeki[tot>=33].mean():.3f}, <33: {nxt_ozeki[tot<33].mean():.3f})')
    d = stats(F, finw, detail=True)
    sel, T = d['_sel'], d['_T']
    P('\n=== 既定定義(a=10, s=20, 関脇・小結)、差 = 実測 − Elo 期待 [場所単位ブートストラップ 95%] ===')
    P(f'  全取組        {v2_base.row(F, sel)}')
    for t in (30, 31, 32, 33, 34):
        P(f'  T={t}         {v2_base.row(F, sel & (T == t))}  (場所数 {np.unique(F["kf"][sel & (T == t)]).size})')
    for t in (31, 32, 33):
        m, net = d[f'_T{t}']
        tt = v2_base.boot_diff(F['bi'][m], net[m])
        P(f'  T={t} 正味(同じ力士・場所の他取組との差) n={tt[0]} 正味={tt[1]*100:+.1f}pt [{tt[2]*100:+.1f},{tt[3]*100:+.1f}]')
    P('\n-- T=32 の内訳: 取組の日、相手の星')
    m32 = sel & (T == 32)
    for nm, mm in (('12 日目まで', F['day'] <= 11), ('13 日目以降', F['day'] >= 12)):
        P(f'  T=32 {nm:10s} {v2_base.row(F, m32 & mm)}')
    for nm, mm in (('相手 7勝または7敗', (F['ow'] == 7) | (F['ol'] == 7)), ('相手 それ以外', (F['ow'] != 7) & (F['ol'] != 7))):
        P(f'  T=32 {nm:10s} {v2_base.row(F, m32 & mm)}')
    orank = K['rankname'][F['ko']]
    for nm, mm in (('相手 横綱・大関', np.isin(orank, ['Yokozuna', 'Ozeki'])), ('相手 それ以外', ~np.isin(orank, ['Yokozuna', 'Ozeki']))):
        P(f'  T=32 {nm:10s} {v2_base.row(F, m32 & mm)}')
    P('\n-- 時代別')
    for en, em in (('〜2011/01', F['basho'] <= 201101), ('2011/05〜', F['basho'] >= 201105)):
        P(f'  {en} 全取組 {v2_base.row(F, sel & em)}')
        for t in (31, 32, 33):
            P(f'  {en} T={t}  {v2_base.row(F, sel & em & (T == t))}')
        m, net = d['_T32']
        tt = v2_base.boot_diff(F['bi'][m & em], net[m & em])
        P(f'  {en} T=32 正味 n={tt[0]} {tt[1]*100:+.1f}pt [{tt[2]*100:+.1f},{tt[3]*100:+.1f}]')
    P('\n=== 定義の頑健性(全期間) ===')
    for a, s_, rk in ((10, 20, ('Sekiwake', 'Komusubi')), (9, 20, ('Sekiwake', 'Komusubi')), (11, 20, ('Sekiwake', 'Komusubi')),
                      (10, 21, ('Sekiwake', 'Komusubi')), (10, 22, ('Sekiwake', 'Komusubi')), (9, 19, ('Sekiwake', 'Komusubi')),
                      (10, 20, ('Sekiwake',)), (8, 18, ('Sekiwake', 'Komusubi'))):
        dd = stats(F, finw, a, s_, rk, detail=True)
        sl, TT = dd['_sel'], dd['_T']
        m, net = dd['_T32']
        tt = v2_base.boot_diff(F['bi'][m], net[m])
        P(f'  直前≥{a} 2場所計≥{s_} {"/".join(rk)}: 場所数={dd["場所数"][0]}')
        P(f'     全取組 {v2_base.row(F, sl)}')
        for t in (31, 32, 33):
            P(f'     T={t}  {v2_base.row(F, sl & (TT == t))}')
        P(f'     T=32 正味 n={tt[0]} {tt[1]*100:+.1f}pt [{tt[2]*100:+.1f},{tt[3]*100:+.1f}]')
    # 模擬世界
    P('\n=== 模擬世界(八百長・動機なし。大関取りの判定も模擬の勝ち数で)各 (s,σ) 20 回: 差の平均 [2.5%,97.5%] ===')
    real = stats(F, finw)
    res = {}
    for sg in SIMS:
        reps = []
        for sd in range(20):
            y, p, ra, rb = v2_sim.simulate(S, sg[1], 3000 + sd, sg[0])
            Fs, Wc, Lc = v2_sim.make_F(S, y, p, ra, rb)
            reps.append(stats(Fs, Wc[:, 15]))
        res[sg] = reps
    for key in real:
        if key == '場所数':
            P(f'  場所数: 実 {real[key][0]} | ' + ' | '.join(f's={sg[0]},σ={sg[1]}: {np.mean([r[key][0] for r in res[sg]]):.0f}' for sg in SIMS))
            continue
        s = f'  {key:10s} 実 n={real[key][0]:5d} 差={real[key][1]*100:+6.1f}'
        for sg in SIMS:
            v = np.array([r[key][1] for r in res[sg]]) * 100
            nn = np.mean([r[key][0] for r in res[sg]])
            s += f' | s={sg[0]},σ={sg[1]}: n≈{nn:4.0f} {np.nanmean(v):+5.1f} [{np.nanpercentile(v,2.5):+5.1f},{np.nanpercentile(v,97.5):+5.1f}]'
        P(s)
    open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_C_out.txt', 'w').write('\n'.join(OUT) + '\n')
