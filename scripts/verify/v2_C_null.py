"""C の「正味」(T=t の取組 − 同じ力士・場所の他取組)が、八百長なしの模擬世界でどれだけ負に偏るかを
100 回の模擬で精密に見積もる(取組数で重み付けしてプール)。出力は v2_C_null_out.txt。"""
import numpy as np, warnings
warnings.filterwarnings('ignore')
import v2_base, v2_sim, v2_C
S = v2_base.get(); K = S['K']
OUT = []
def P(s):
    print(s); OUT.append(s)
real = v2_C.stats(S['F'], K['finw'], detail=True)
for sg in ((1.0, 40), (1.3, 40), (1.3, 0)):
    acc = {t: [] for t in (31, 32, 33)}; raw = {t: [] for t in (31, 32, 33)}
    for sd in range(100):
        y, p, ra, rb = v2_sim.simulate(S, sg[1], 5000 + sd, sg[0])
        Fs, Wc, Lc = v2_sim.make_F(S, y, p, ra, rb)
        d = v2_C.stats(Fs, Wc[:, 15])
        for t in acc:
            acc[t].append(d[f'T={t} 正味']); raw[t].append(d[f'T={t}'])
    for t in acc:
        n = np.array([a[0] for a in acc[t]]); v = np.array([a[1] for a in acc[t]])
        ok = n > 0
        pooled = np.sum(n[ok] * v[ok]) / n[ok].sum()
        # 模擬 1 回あたりの取組数が実データより少ないので、プール平均の標準誤差は回ごとの値のばらつきから
        se = np.sqrt(np.sum((n[ok] * (v[ok] - pooled)) ** 2)) / n[ok].sum()
        nr = np.array([a[0] for a in raw[t]]); vr = np.array([a[1] for a in raw[t]]); okr = nr > 0
        pr = np.sum(nr[okr] * vr[okr]) / nr[okr].sum()
        rn = real[f'T={t} 正味']
        P(f's={sg[0]},σ={sg[1]} T={t}: 模擬の 正味 プール平均={pooled*100:+.1f}pt (SE {se*100:.1f}, 取組 計{n.sum()}) | 模擬の T={t} の差 プール={pr*100:+.1f}pt '
          f'| 実データ 正味={rn[1]*100:+.1f}pt (n={rn[0]}) → 実 − 模擬 = {(rn[1]-pooled)*100:+.1f}pt')
open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_C_null_out.txt', 'w').write('\n'.join(OUT) + '\n')
