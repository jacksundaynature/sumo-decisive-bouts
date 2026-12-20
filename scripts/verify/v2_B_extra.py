"""B 補足: 取組前 8 勝以上の取組を、相手の取組前の星(相手が 7 勝 = 勝てば勝ち越し / それ以外)で分ける。
あわせて、カド番大関が 8 勝に達した日の分布。出力は v2_B_extra_out.txt。"""
import numpy as np, warnings, collections
warnings.filterwarnings('ignore')
import v2_base, v2_B
S = v2_base.get(); K = S['K']; F = S['F']
G = v2_B.groups(F, K['finw'], np.percentile(F['rf'][(F['basho'] >= 196907) & v2_B.kadoban_keys(K['finw'])[0][F['kf']]], 25))
OUT = []
for gn, gm in G.items():
    for on, om in (('相手が取組前7勝(勝てば勝ち越し)', F['ow'] == 7), ('相手が取組前7敗(負ければ負け越し)・7勝でない', (F['ol'] == 7) & (F['ow'] != 7)),
                   ('相手がどちらでもない', (F['ow'] != 7) & (F['ol'] != 7))):
        OUT.append(f'{gn[:14]:14s} 取組前8勝以上 {on:30s} {v2_base.row(F, gm & (F["fw"] >= 8) & om)}')
    for en, em in (('〜2011/01', F['basho'] <= 201101), ('2011/05〜', F['basho'] >= 201105)):
        OUT.append(f'{gn[:14]:14s} 取組前8勝以上 {en:30s} {v2_base.row(F, gm & (F["fw"] >= 8) & em)}')
# 8 勝目の日
kad, _ = v2_B.kadoban_keys(K['finw'])
m8 = (F['basho'] >= 196907) & kad[F['kf']] & (F['fw'] == 7) & (F['win'] == 1)
c = collections.Counter(F['day'][m8] + 1)
OUT.append('カド番大関が 8 勝目を挙げた日(取組で、不戦勝は含まない): ' + ' '.join(f'{d}日目:{c[d]}' for d in sorted(c)))
print('\n'.join(OUT))
open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_B_extra_out.txt', 'w').write('\n'.join(OUT) + '\n')
