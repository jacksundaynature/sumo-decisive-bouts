"""C 補足: T=32 の差 − 同じ定義の大関取り場所の T≠32 の取組の差(場所単位ブートストラップ)。出力は v2_C_extra_out.txt。"""
import numpy as np, warnings
warnings.filterwarnings('ignore')
import v2_base, v2_C
S = v2_base.get(); K = S['K']; F = S['F']
d = v2_C.stats(F, K['finw'], detail=True)
sel, T = d['_sel'], d['_T']
r = F['win'] - F['pf']; bi = F['bi']
OUT = []
def dd(m1, m2, B=4000, seed=7):
    allm = m1 | m2
    ub, inv = np.unique(bi[allm], return_inverse=True)
    def sums(m):
        mm = m[allm]
        return np.bincount(inv[mm], weights=r[allm][mm], minlength=len(ub)), np.bincount(inv[mm], minlength=len(ub)).astype(float)
    s1, c1 = sums(m1); s2, c2 = sums(m2)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=B)
    x = (W @ s1) / np.maximum(W @ c1, 1) - (W @ s2) / np.maximum(W @ c2, 1)
    return r[m1].mean() - r[m2].mean(), np.percentile(x, 2.5), np.percentile(x, 97.5)
for t in (31, 32, 33):
    a = dd(sel & (T == t), sel & (T != t))
    OUT.append(f'T={t} − (大関取り場所の T≠{t} の取組) = {a[0]*100:+.1f}pt [{a[1]*100:+.1f},{a[2]*100:+.1f}]  n={int((sel&(T==t)).sum())} vs {int((sel&(T!=t)).sum())}')
a = dd(sel & (T == 32) & (F['day'] >= 12), sel & (T != 32))
OUT.append(f'T=32 かつ 13 日目以降 − T≠32 = {a[0]*100:+.1f}pt [{a[1]*100:+.1f},{a[2]*100:+.1f}]  n={int((sel&(T==32)&(F["day"]>=12)).sum())}')
print('\n'.join(OUT))
open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_C_extra_out.txt', 'w').write('\n'.join(OUT) + '\n')
