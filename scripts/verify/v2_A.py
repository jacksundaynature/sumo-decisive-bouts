"""A: 千秋楽の昇降が懸かった一番。出力は v2_A_out.txt。
期待勝率 = Elo(K=12, 全取組で更新), 差 = 実測 − 期待, 区間は場所単位ブートストラップ 95%(B=2000)。"""
import numpy as np, sys, pickle
import v2_base, v2_A_models as AM

S = v2_base.get(); K = S['K']
OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); OUT.append(s)

MS = AM.models(S)

P('=== A-1 較正(自己観測を除いた予測 vs 実測) ===')
for e in AM.EV:
    for mn in ('M2era', 'M2all', 'M1'):
        P(AM.calibration(S, e, MS[e][mn], mn))
# 代表的なセルの確率表(M2era、自己除外なし)
P('\n--- 参考: M2era の確率表(位置=半枚単位, 0 が端) 勝ち数 4..10 ---')
for e in AM.EV:
    M = MS[e]['M2era']
    for gg, nm in ((0, '〜2011/01'), (1, '2011/05〜')):
        P(f'[{AM.EVNAME[e]} {nm}]')
        for pos in range(0, 16, 2):
            vals = []
            for w in range(4, 11):
                n = sum(kw * M.N[gg, pos + d, w] for d, kw in AM.KER.items() if 0 <= pos + d <= AM.PMAX)
                s = sum(kw * M.E[gg, pos + d, w] for d, kw in AM.KER.items() if 0 <= pos + d <= AM.PMAX)
                vals.append(f'{(s + M.prior[gg, w]) / (n + 1):.2f}')
            P(f'  位置{pos:2d}: ' + ' '.join(vals))

F = S['F']
d15 = (F['day'] == 14) & (F['basho'] >= 196001)
idx15 = np.where(d15)[0]
kf = F['kf'][idx15]; ko = F['ko'][idx15]
fw = F['fw'][idx15].astype(int); fl = F['fl'][idx15].astype(int)
ow = F['ow'][idx15].astype(int); ol = F['ol'][idx15].astype(int)
KF = AM.kakari(S, MS, kf, fw)
KO = AM.kakari(S, MS, ko, ow)
def omax(mn):
    return np.maximum.reduce([KO[e][mn] for e in AM.EV])
def fmax(mn):
    return np.maximum.reduce([KF[e][mn] for e in AM.EV])

sub = lambda m: {k: (v[idx15][m] if hasattr(v, '__len__') and len(v) == len(F['day']) else v) for k, v in F.items()}
r_all = (F['win'] - F['pf'])[idx15]
bi15 = F['bi'][idx15]; basho15 = F['basho'][idx15]
ERA = [('全期間', np.ones(len(idx15), bool)), ('〜2011/01', basho15 <= 201101), ('2011/05〜', basho15 >= 201105)]
BINS = [(0, .05), (.05, .2), (.2, .4), (.4, .6), (.6, 1.01)]

def line(m):
    t = v2_base.boot_diff(bi15[m], r_all[m])
    if t[0] == 0:
        return 'n=0'
    return v2_base.fmtd(t, F['win'][idx15][m].mean(), F['pf'][idx15][m].mean())

def diffboot(m1, m2, B=2000, seed=1):
    """平均残差の差 (m2 − m1) の場所単位ブートストラップ。"""
    ub, inv = np.unique(bi15, return_inverse=True)
    def sums(m):
        return np.bincount(inv[m], weights=r_all[m], minlength=len(ub)), np.bincount(inv[m], minlength=len(ub)).astype(float)
    s1, c1 = sums(m1); s2, c2 = sums(m2)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=B)
    d = (W @ s2) / np.maximum(W @ c2, 1) - (W @ s1) / np.maximum(W @ c1, 1)
    return r_all[m2].mean() - r_all[m1].mean(), np.percentile(d, 2.5), np.percentile(d, 97.5)

not77f = ~((fw == 7) & (fl == 7)); not77o = ~((ow == 7) & (ol == 7))
for mn in ('M2era', 'M2all', 'M1'):
    base3 = not77f & not77o & (omax(mn) < 0.2)
    P(f'\n=== A-3 千秋楽、焦点≠7-7、相手≠7-7 かつ相手の懸かり<0.2 (懸かりモデル {mn}) ===')
    for e in AM.EV:
        P(f'-- 事象 {e}: {AM.EVNAME[e]}(焦点が対象地位の力士のみ)')
        elig = K['rankname'][kf] == AM.EV[e][0]
        for en, em in ERA:
            for lo, hi in BINS:
                m = base3 & elig & em & (KF[e][mn] >= lo) & (KF[e][mn] < hi)
                P(f'   {en:9s} 懸かり[{lo:.2f},{hi:.2f}) {line(m)}')
            if mn == 'M2era':
                d = diffboot(base3 & elig & em & (KF[e][mn] < .05), base3 & elig & em & (KF[e][mn] >= .4))
                P(f'   {en:9s} (≥0.4) − (<0.05) の差 = {d[0]*100:+.1f}pt [{d[1]*100:+.1f},{d[2]*100:+.1f}]')
    if mn == 'M2era':
        P('-- 焦点の懸かり = 3 事象の最大(十両・前頭の力士すべて)')
        eligx = np.isin(K['rankname'][kf], ['Juryo', 'Maegashira'])
        for en, em in ERA:
            for lo, hi in BINS:
                m = base3 & eligx & em & (fmax(mn) >= lo) & (fmax(mn) < hi)
                P(f'   {en:9s} 懸かり[{lo:.2f},{hi:.2f}) {line(m)}')

# ---- A-4 千秋楽 7-7 ----
P('\n=== A-4 千秋楽 7勝7敗(相手≠7-7)、陥落の懸かり(十両=事象a, 前頭=事象b)で層別 (M2era) ===')
is77 = (fw == 7) & (fl == 7)
dem = np.where(K['rankname'][kf] == 'Juryo', KF['a']['M2era'], np.where(K['rankname'][kf] == 'Maegashira', KF['b']['M2era'], np.nan))
for oppcond, on in ((not77o, '相手≠7-7'), (not77o & (omax('M2era') < 0.2), '相手≠7-7 かつ相手懸かり<0.2')):
    P(f'-- {on}')
    for rk in ('Juryo', 'Maegashira'):
        for en, em in ERA:
            base4 = is77 & oppcond & em & (K['rankname'][kf] == rk)
            for lo, hi in [(0, .05), (.05, .2), (.2, .4), (.4, 1.01)]:
                P(f'   {rk:10s} {en:9s} 陥落懸かり[{lo:.2f},{hi:.2f}) {line(base4 & (dem >= lo) & (dem < hi))}')
            d = diffboot(base4 & (dem < .2), base4 & (dem >= .2))
            P(f'   {rk:10s} {en:9s} (≥0.2) − (<0.2) = {d[0]*100:+.1f}pt [{d[1]*100:+.1f},{d[2]*100:+.1f}]')
    for en, em in ERA:
        base4 = is77 & oppcond & em & ~np.isnan(dem)
        d = diffboot(base4 & (dem < .2), base4 & (dem >= .2))
        P(f'   十両+前頭   {en:9s} 小(<0.2) {line(base4 & (dem < .2))}')
        P(f'   十両+前頭   {en:9s} 大(≥0.2) {line(base4 & (dem >= .2))}')
        P(f'   十両+前頭   {en:9s} 大−小 = {d[0]*100:+.1f}pt [{d[1]*100:+.1f},{d[2]*100:+.1f}]')

# ---- A-5 回帰(用量反応) ----
def slope_boot(m, x, ctrl=None, B=1000, seed=2):
    yv = r_all[m]; xv = x[m]
    cols = [np.ones(m.sum()), xv]
    if ctrl is not None:
        for c in ctrl:
            cols.append(c[m])
    X = np.vstack(cols).T
    beta = np.linalg.lstsq(X, yv, rcond=None)[0]
    ub, inv = np.unique(bi15[m], return_inverse=True)
    rng = np.random.default_rng(seed); bs = []
    for _ in range(B):
        cnt = np.bincount(rng.integers(0, len(ub), len(ub)), minlength=len(ub)).astype(float)
        wt = cnt[inv]
        Xw = X * np.sqrt(wt)[:, None]; yw = yv * np.sqrt(wt)
        bs.append(np.linalg.lstsq(Xw, yw, rcond=None)[0][1])
    return m.sum(), beta[1], np.percentile(bs, 2.5), np.percentile(bs, 97.5)

def dummies(v, levels):
    return [(v == L).astype(float) for L in levels[1:]]

P('\n=== A-5 残差(勝ち−期待)を懸かり(連続量)に回帰した傾き [pt / 懸かり 1.0]、場所単位ブートストラップ B=1000 ===')
base3 = not77f & not77o & (omax('M2era') < 0.2)
for e in AM.EV:
    elig = K['rankname'][kf] == AM.EV[e][0]
    posb = np.clip(K[AM.EV[e][1]][kf], 0, 40) // 4
    for en, em in ERA:
        m = base3 & elig & em
        n, b, lo, hi = slope_boot(m, KF[e]['M2era'])
        ctrl = dummies(fw, list(range(0, 15))) + dummies(posb, list(range(0, 11)))
        n2, b2, lo2, hi2 = slope_boot(m, KF[e]['M2era'], ctrl)
        P(f'  事象{e} {en:9s} n={n:5d} 単回帰 傾き={b*100:+6.1f} [{lo*100:+6.1f},{hi*100:+6.1f}] | '
          f'取組前勝ち数・位置(4半枚刻み)固定効果つき 傾き={b2*100:+6.1f} [{lo2*100:+6.1f},{hi2*100:+6.1f}]')
eligx = np.isin(K['rankname'][kf], ['Juryo', 'Maegashira'])
for en, em in ERA:
    m = base3 & eligx & em
    n, b, lo, hi = slope_boot(m, fmax('M2era'))
    P(f'  3事象最大 {en:9s} n={n:5d} 傾き={b*100:+6.1f} [{lo*100:+6.1f},{hi*100:+6.1f}]')

# ---- A-6 交絡 ----
P('\n=== A-6 交絡の点検 ===')
P('(i) Elo は番付下位で負けが込んだ力士を過大/過小評価するか: 1〜14 日目、双方とも取組前 7 勝でも 7 敗でもない取組の残差')
Fd = F
mm0 = (Fd['basho'] >= 196001) & (Fd['day'] <= 13) & (Fd['fw'] != 7) & (Fd['fl'] != 7) & (Fd['ow'] != 7) & (Fd['ol'] != 7)
rk_f = K['rankname'][Fd['kf']]
for rk, pk in (('Juryo', 'jbot'), ('Maegashira', 'mbot')):
    posv = K[pk][Fd['kf']]
    for pl, ph in ((0, 4), (4, 10), (10, 99)):
        for cond, cn in ((Fd['fl'] >= 8, '取組前8敗以上'), ((Fd['fl'] - Fd['fw']) >= 3, '負け越し気味(敗−勝≥3, 8敗未満含む)'), (Fd['fw'] >= 8, '取組前8勝以上')):
            m = mm0 & (rk_f == rk) & (posv >= pl) & (posv < ph) & cond
            P(f'   {rk:10s} 下から位置[{pl},{ph}) {cn:28s} {v2_base.row(Fd, m)}')
P('   参考: 千秋楽で懸かり<0.05 の焦点力士(A-3 母集団)の残差、位置・取組前勝ち数別')
for e in ('a', 'b'):
    elig = K['rankname'][kf] == AM.EV[e][0]
    posv = K[AM.EV[e][1]][kf]
    for pl, ph in ((0, 4), (4, 10), (10, 99)):
        for wl, wh in ((0, 6), (6, 8), (8, 16)):
            m = base3 & elig & (KF[e]['M2era'] < .05) & (posv >= pl) & (posv < ph) & (fw >= wl) & (fw < wh)
            P(f'   事象{e} 位置[{pl},{ph}) 取組前{wl}-{wh-1}勝 {line(m)}')

P('\n(ii) 照合対照: 懸かり≥0.4 の焦点ごとに、同じ事象・位置±2(半枚)・懸かり<0.05 の千秋楽取組(A-3 母集団)を対照にし、'
  '位置ごとに対照の平均残差を割り当てて差をとる')
for e in AM.EV:
    elig = K['rankname'][kf] == AM.EV[e][0]
    posv = np.clip(K[AM.EV[e][1]][kf], 0, 40)
    for en, em in ERA:
        tr = base3 & elig & em & (KF[e]['M2era'] >= .4)
        for side, sc in (('対照=全部', np.ones(len(fw), bool)), ('対照=勝ち数が少ない側(確定的に悪い)', None), ('対照=勝ち数が多い側(確定的に安全)', None)):
            ti = np.where(tr)[0]
            if len(ti) == 0:
                continue
            ctrl_all = base3 & elig & em & (KF[e]['M2era'] < .05)
            diffs = []; ok = []
            for i in ti:
                c = ctrl_all & (np.abs(posv - posv[i]) <= 2)
                if side.startswith('対照=勝ち数が少ない'):
                    c &= fw < fw[i]
                elif side.startswith('対照=勝ち数が多い'):
                    c &= fw > fw[i]
                if c.sum() >= 5:
                    diffs.append((i, r_all[c].mean())); ok.append(i)
            if not ok:
                P(f'  事象{e} {en} {side}: 対照なし'); continue
            ok = np.array(ok); cm = np.array([d for _, d in diffs])
            net = r_all[ok] - cm
            t = v2_base.boot_diff(bi15[ok], net)
            P(f'  事象{e} {en:9s} {side:32s} 対象 n={len(ok)}/{len(ti)} 対象の差={r_all[ok].mean()*100:+.1f}pt 対照平均={cm.mean()*100:+.1f}pt '
              f'正味={t[1]*100:+.1f}pt [{t[2]*100:+.1f},{t[3]*100:+.1f}](対照の不確かさは含まない)')

P('\n(iii) 同じ力士・同じ場所の 1〜14 日目の残差平均を差し引いた正味(千秋楽の残差 − その力士の場所内他取組の残差平均)')
# 力士×場所ごとの 1-14 日目残差平均
rr = F['win'] - F['pf']
early = (F['day'] <= 13)
sumr = np.bincount(F['kf'][early], weights=rr[early], minlength=S['nk'])
cntr = np.bincount(F['kf'][early], minlength=S['nk']).astype(float)
mean_other = sumr / np.maximum(cntr, 1)
net15 = r_all - mean_other[kf]
for e in AM.EV:
    elig = K['rankname'][kf] == AM.EV[e][0]
    for en, em in ERA:
        for lo, hi in ((0, .05), (.05, .4), (.4, 1.01)):
            m = base3 & elig & em & (KF[e]['M2era'] >= lo) & (KF[e]['M2era'] < hi) & (cntr[kf] >= 8)
            t = v2_base.boot_diff(bi15[m], net15[m])
            P(f'  事象{e} {en:9s} 懸かり[{lo:.2f},{hi:.2f}) n={t[0]} 千秋楽の差={r_all[m].mean()*100:+.1f} 他取組の差={mean_other[kf][m].mean()*100:+.1f} 正味={t[1]*100:+.1f} [{t[2]*100:+.1f},{t[3]*100:+.1f}]')

pickle.dump(dict(KF=KF, KO=KO, idx15=idx15), open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_A_kakari.pkl', 'wb'))
open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_A_out.txt', 'w').write('\n'.join(OUT) + '\n')
