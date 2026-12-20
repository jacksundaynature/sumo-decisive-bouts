"""A-1: 昇降の 3 事象の確率モデル(番付位置 × 最終勝ち数)。
 事象 a: 十両 → 翌場所 幕内にも十両にもいない(位置=十両の下から何枚目, 半枚単位)
 事象 b: 前頭 → 翌場所 幕内にいない(位置=前頭の下から, 半枚単位)
 事象 c: 十両 → 翌場所 幕内(位置=十両の上から, 半枚単位)
推定法:
 M2(主): 平滑化した頻度表。セル(位置, 勝ち数)に、位置 ±1 を重み 0.5、±2 を 0.25 で足し、
         勝ち数ごとの全体率を擬似度数 1 で混ぜる。当該力士・当該場所の観測は除く(自己参照なし)。
         時代別(〜2011/01, 2011/05〜)と全期間の 2 通り。
 M1(比較): ロジスティック(勝ち数・位置の 2 次まで+交差項 3 次)、場所単位 10 分割の交差当てはめ、時代別。
"""
import numpy as np, v2_base

EV = {'a': ('Juryo', 'jbot', lambda nx: nx == 2),
      'b': ('Maegashira', 'mbot', lambda nx: nx != 0),
      'c': ('Juryo', 'jtop', lambda nx: nx == 0)}
EVNAME = {'a': '十両→幕下以下/引退', 'b': '前頭→十両以下', 'c': '十両→幕内'}
PMAX = 40
KER = {0: 1.0, 1: 0.5, -1: 0.5, 2: 0.25, -2: 0.25}


def era2(basho):
    return np.where(basho <= 201101, 0, 1)


def population(S, e):
    K = S['K']; rk, poskey, f = EV[e]
    m = (K['rankname'] == rk) & (K['basho'] >= 196001)
    pos = np.clip(K[poskey], 0, PMAX)
    lab = m & (K['nxt'] >= 0)
    yv = f(K['nxt']).astype(float)
    return m, lab, pos, K['finw'].astype(int), yv


class FreqModel:
    def __init__(self, S, e, by_era=True):
        m, lab, pos, w, yv = population(S, e)
        self.by_era = by_era
        g = era2(S['K']['basho']) if by_era else np.zeros(S['nk'], int)
        self.N = np.zeros((2, PMAX + 1, 16)); self.E = np.zeros((2, PMAX + 1, 16))
        np.add.at(self.N, (g[lab], pos[lab], w[lab]), 1)
        np.add.at(self.E, (g[lab], pos[lab], w[lab]), yv[lab])
        self.prior = (self.E.sum(1) + 0.5) / (self.N.sum(1) + 1)  # [g, w]
        self.lab, self.pos, self.w, self.y, self.g = lab, pos, w, yv, g

    def prob(self, keys, wq, loo=True):
        """keys: キー配列, wq: 評価する最終勝ち数。loo: そのキー自身の観測を除く。"""
        g = self.g[keys]; pos = self.pos[keys]; wq = np.clip(wq, 0, 15).astype(int)
        n = np.zeros(len(keys)); s = np.zeros(len(keys))
        for d, kw in KER.items():
            pp = pos + d
            ok = (pp >= 0) & (pp <= PMAX)
            ppc = np.clip(pp, 0, PMAX)
            n += ok * kw * self.N[g, ppc, wq]; s += ok * kw * self.E[g, ppc, wq]
        if loo:
            own = self.lab[keys] & (self.w[keys] == wq)
            n -= own * KER[0]; s -= own * KER[0] * self.y[keys]
        a = 1.0
        return (s + a * self.prior[g, wq]) / (n + a)


def _feat(pos, w):
    x = (w - 7.5) / 4; z = (pos - 10) / 10
    return np.vstack([np.ones_like(x), x, z, x * z, x * x, z * z, x * x * z, x * z * z, x ** 3]).T


def _fit(X, y, lam=1e-2):
    b = np.zeros(X.shape[1])
    P = lam * np.eye(X.shape[1]); P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        g = X.T @ (y - p) - P @ b
        H = (X * (p * (1 - p))[:, None]).T @ X + P
        st = np.linalg.solve(H, g); b += st
        if np.abs(st).max() < 1e-9:
            break
    return b


class LogitModel:
    def __init__(self, S, e, folds=10):
        m, lab, pos, w, yv = population(S, e)
        self.g = era2(S['K']['basho']); self.pos = pos
        fold = (S['K']['bi'] * 7919) % folds
        self.fold = fold
        self.B = {}
        for gg in (0, 1):
            for f in range(folds):
                tr = lab & (self.g == gg) & (fold != f)
                self.B[(gg, f)] = _fit(_feat(pos[tr], w[tr]), yv[tr])

    def prob(self, keys, wq, loo=True):
        out = np.empty(len(keys))
        X = _feat(self.pos[keys], np.clip(wq, 0, 15).astype(float))
        for (gg, f), b in self.B.items():
            mm = (self.g[keys] == gg) & (self.fold[keys] == f)
            out[mm] = 1 / (1 + np.exp(-X[mm] @ b))
        return out


def calibration(S, e, model, label):
    m, lab, pos, w, yv = population(S, e)
    keys = np.where(lab)[0]
    p = model.prob(keys, w[keys], loo=True)
    yy = yv[keys]
    lines = [f'[{EVNAME[e]} / {label}] n={len(keys)} 実測率={yy.mean():.4f} 予測平均={p.mean():.4f} '
             f'Brier={np.mean((p-yy)**2):.4f} logloss={-np.mean(yy*np.log(np.clip(p,1e-6,1))+(1-yy)*np.log(np.clip(1-p,1e-6,1))):.4f}']
    edges = [0, .01, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .99, 1.0001]
    for lo, hi in zip(edges[:-1], edges[1:]):
        mm = (p >= lo) & (p < hi)
        if mm.sum():
            lines.append(f'   予測 [{lo:.2f},{min(hi,1):.2f}) n={mm.sum():6d} 予測平均={p[mm].mean():.3f} 実測={yy[mm].mean():.3f}')
    # 時代別
    for gg, nm in ((0, '〜2011/01'), (1, '2011/05〜')):
        mm = era2(S['K']['basho'][keys]) == gg
        lines.append(f'   {nm}: n={mm.sum()} 予測平均={p[mm].mean():.4f} 実測={yy[mm].mean():.4f}')
    return '\n'.join(lines)


def models(S):
    return {e: dict(M2era=FreqModel(S, e, True), M2all=FreqModel(S, e, False), M1=LogitModel(S, e)) for e in EV}


def kakari(S, Mset, keys, w):
    """keys の力士が取組前 w 勝のときの懸かり |P(w+1)-P(w)|(事象ごと)。対象外の事象は 0。"""
    K = S['K']
    out = {}
    for e, (rk, _, _) in EV.items():
        elig = K['rankname'][keys] == rk
        out[e] = {}
        for mn, M in Mset[e].items():
            k = np.zeros(len(keys))
            if elig.any():
                kk = keys[elig]; ww = w[elig]
                k[elig] = np.abs(M.prob(kk, ww + 1) - M.prob(kk, ww))
            out[e][mn] = k
    return out
