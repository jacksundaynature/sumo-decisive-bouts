"""実データでの A〜D。出力は verify/out_real.txt。"""
import numpy as np, pickle, sys, collections
import common, core

D = core.Data()
y = D.y
Wc, Lc = D.records(y)
# 検算: record から直接作った星と一致するか
bad = 0
for i in range(0, D.n, 997):
    b = D.basho[i]; e = D.bb[b][D.wa[i]]
    if (e['prew'][D.day[i]], e['prel'][D.day[i]]) != (Wc[D.ka[i], D.day[i]], Lc[D.ka[i], D.day[i]]):
        bad += 1
print('星の再計算の不一致(抜き取り):', bad)

out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)

P('取組数(照合済み・重複なし) 全体', D.n, ' 1960/01 以降', int((D.basho >= 196001).sum()))

# ---- モデル ----
K1, p1, g1 = core.best_elo(D, y, False)
K2, p2, g2 = core.best_elo(D, y, True)
P('Elo1 (全取組で更新) K 選択 logloss:', ' '.join(f'K={k}:{ll:.5f}' for k, ll in g1), '→ K=', K1)
P('Elo2 (13-15 日目は更新しない) logloss:', ' '.join(f'K={k}:{ll:.5f}' for k, ll in g2), '→ K=', K2)
p3, b3 = core.logit_model(D, y, Wc, Lc)
P('ロジット(番付差/10, 12日目までの勝率差, 前場所勝率差) 係数:', {k: np.round(v, 3).tolist() for k, v in b3.items()})
# Elo2 の差(スケール 400 log10 → logit)を加えたもの
_, ra, rb = core.elo(D, y, K2, True)
elod = (ra - rb) * np.log(10) / 400
p4, b4 = core.logit_model(D, y, Wc, Lc, extra=elod)
P('ロジット+Elo2差 係数:', {k: np.round(v, 3).tolist() for k, v in b4.items()})
m60 = D.basho >= 196001
for nm, p in [('Elo1', p1), ('Elo2', p2), ('Logit', p3), ('Logit+Elo2', p4)]:
    P(f'  {nm} logloss(1960以降全取組) = {core.logloss(p, y, m60):.5f}')
models = [('Elo1', p1), ('Elo2', p2), ('Logit', p3), ('Logit+Elo2', p4)]

F = core.focal_view(D, y, Wc, Lc)
base = (F['basho'] >= 196001)
d15_77 = base & (F['day'] == 14) & (F['fw'] == 7) & (F['fl'] == 7) & ~((F['ow'] == 7) & (F['ol'] == 7))

def groups(mask):
    yield '全期間・全体', mask
    for dv, dn in [(0, '幕内'), (1, '十両')]:
        yield f'全期間・{dn}', mask & (F['fdiv'] == dv)
    for era in common.ERAS:
        yield f'{era}・全体', mask & (F['era'] == era)
        for dv, dn in [(0, '幕内'), (1, '十両')]:
            yield f'{era}・{dn}', mask & (F['era'] == era) & (F['fdiv'] == dv)

P('\n=== A. 15日目 7勝7敗 vs 7-7 でない相手: 生の勝率 ===')
for nm, m in groups(d15_77):
    n = int(m.sum())
    P(f'{nm:22s} n={n:5d} 勝率={F["win"][m].mean():.3f}')
P('相手の星別:')
for ow, ol in [(8, 6), (9, 5), (10, 4), (6, 8), (5, 9), (4, 10)]:
    mm = d15_77 & (F['ow'] == ow) & (F['ol'] == ol)
    s = f'  相手{ow}-{ol}: 全期間 n={int(mm.sum())} 勝率={F["win"][mm].mean():.3f}'
    for era in common.ERAS:
        me = mm & (F['era'] == era)
        s += f' | {era} n={int(me.sum())} {F["win"][me].mean():.3f}'
    P(s)

P('\n=== B. 15日目 7-7: 実測−期待 [場所単位ブートストラップ 95%CI, B=2000] ===')
for mn, p in models:
    pf = core.p_focal(F, p)
    P(f'--- 基準 {mn}')
    for nm, m in groups(d15_77):
        P(f'  {nm:22s} {core.fmt(core.boot(F, m, pf))}')
    for ow, ol in [(8, 6), (9, 5), (6, 8), (5, 9)]:
        mm = d15_77 & (F['ow'] == ow) & (F['ol'] == ol)
        P(f'  相手{ow}-{ol} 全期間       {core.fmt(core.boot(F, mm, pf))}')
        for half, hm in [('〜2011/01', F['basho'] <= 201101), ('2011/05〜', F['basho'] >= 201105)]:
            P(f'  相手{ow}-{ol} {half:10s} {core.fmt(core.boot(F, mm & hm, pf))}')

P('\n=== C. 13・14日目 (相手は7勝でも7敗でもない) ===')
oknot = (F['ow'] != 7) & (F['ol'] != 7)
for dy in (13, 12):
    for typ, cond in [('7勝・7敗未満(勝てば勝ち越し)', (F['fw'] == 7) & (F['fl'] < 7)),
                      ('7敗・7勝未満(負ければ負け越し)', (F['fl'] == 7) & (F['fw'] < 7))]:
        m0 = base & (F['day'] == dy) & cond & oknot
        P(f'-- {dy+1}日目 {typ}')
        for mn, p in models:
            pf = core.p_focal(F, p)
            P(f'   基準 {mn}')
            for nm, m in groups(m0):
                if '・全体' in nm or nm.startswith('全期間'):
                    P(f'     {nm:22s} {core.fmt(core.boot(F, m, pf))}')

# ---- D ----
P('\n=== D. 15日目7-7 で 8勝以上の相手と当たった後の、同じ組の次の「懸かっていない」取組 ===')
trig = d15_77 & (F['ow'] >= 8)
# 取組をペアで索引
pairidx = collections.defaultdict(list)
for i in range(D.n):
    pairidx[(min(D.wa[i], D.wb[i]), max(D.wa[i], D.wb[i]))].append(i)
pwa, pla = Wc[D.ka, D.day], Lc[D.ka, D.day]
pwb, plb = Wc[D.kb_, D.day], Lc[D.kb_, D.day]
nostake = (pwa != 7) & (pla != 7) & (pwb != 7) & (plb != 7)
recs = []
for j in np.nonzero(trig)[0]:
    i = F['idx'][j]
    fwr = D.wa[i] if F['isa'][j] else D.wb[i]
    pr = (min(D.wa[i], D.wb[i]), max(D.wa[i], D.wb[i]))
    later = [t for t in pairidx[pr] if t > i]
    first_q = next((t for t in later if nostake[t]), None)       # 最初の懸かっていない再戦
    first_any = later[0] if later else None                       # 直後の再戦(懸かっていれば除外)
    recs.append((F['win'][j], F['basho'][j], fwr, first_q, first_any if (first_any is not None and nostake[first_any]) else None))
def rematch_stats(sel, which, p):
    r = []; bs = []
    for (w, b, fwr, fq, fa) in sel:
        t = fq if which == 'q' else fa
        if t is None:
            continue
        won = D.y[t] if D.wa[t] == fwr else 1 - D.y[t]
        pe = p[t] if D.wa[t] == fwr else 1 - p[t]
        r.append(won - pe); bs.append(D.b[t])
    r = np.array(r); bs = np.array(bs)
    if len(r) == 0:
        return 'n=0'
    ub, inv = np.unique(bs, return_inverse=True)
    s = np.bincount(inv, weights=r); c = np.bincount(inv).astype(float)
    rng = np.random.default_rng(1)
    Wm = rng.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=2000)
    bb = (Wm @ s) / np.maximum(Wm @ c, 1)
    return f'n={len(r):4d} 差={r.mean()*100:+5.1f}pt [{np.percentile(bb,2.5)*100:+5.1f},{np.percentile(bb,97.5)*100:+5.1f}]'
for res_nm, wv in [('7-7 側が勝った', 1), ('7-7 側が負けた', 0)]:
    for half, f in [('〜2011/01', lambda b: b <= 201101), ('2011/05〜', lambda b: b >= 201105)]:
        sel = [r for r in recs if r[0] == wv and f(r[1])]
        P(f'-- {res_nm} {half} (起点 {len(sel)} 件) ※差は 7-7 だった側の再戦での 実測−期待')
        for mn, p in models:
            P(f'   {mn:10s} 最初の懸かっていない再戦: {rematch_stats(sel, "q", p)} | 直後の再戦が懸かっていない場合のみ: {rematch_stats(sel, "a", p)}')

open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/out_real.txt', 'w').write('\n'.join(out) + '\n')
pickle.dump(dict(K1=K1, K2=K2, p1=p1), open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/real_models.pkl', 'wb'))
