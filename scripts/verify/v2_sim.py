"""八百長も動機もない模擬世界。実際の組み合わせ(日・相手・不戦はそのまま)で、
勝敗を「真の強さ」から乱数で決める。真の強さ = 実データの Elo(K=12)の取組前レート
+ 力士×場所ごとの調子 N(0, sigma^2)(Elo 点)。分析者の期待値は、模擬結果から
同じ規則(K=12, 初期値同じ)で計算し直した Elo。"""
import numpy as np


def records(S, y):
    nk = S['nk']; ka, kb_, day = S['ka'], S['kb_'], S['day']
    W = np.zeros((nk, 16)); L = np.zeros((nk, 16))
    np.add.at(W, (ka, day + 1), y); np.add.at(L, (ka, day + 1), 1 - y)
    np.add.at(W, (kb_, day + 1), 1 - y); np.add.at(L, (kb_, day + 1), y)
    fw = S['fwin'].astype(float)
    np.add.at(W, (S['fk'], S['fd'] + 1), fw); np.add.at(L, (S['fk'], S['fd'] + 1), 1 - fw)
    return np.cumsum(W, 1), np.cumsum(L, 1)


def elo_from(S, y, K=12., init_mak=1650., init_jur=1500.):
    """core.elo と同じ規則を配列で。戻り値 p(a 勝ち), ra, rb。"""
    K_ = S['K']
    wid = K_['wid']
    ka, kb_ = S['ka'], S['kb_']
    wa = wid[ka]; wb = wid[kb_]
    uid, inv = np.unique(np.concatenate([wa, wb]), return_inverse=True)
    ia = inv[:len(wa)]; ib = inv[len(wa):]
    R = np.full(len(uid), np.nan)
    da = S['kdiv'][ka]; db = S['kdiv'][kb_]
    n = len(y)
    p = np.empty(n); ra_ = np.empty(n); rb_ = np.empty(n)
    for i in range(n):
        a = ia[i]; b = ib[i]
        ra = R[a]
        if ra != ra:
            ra = init_mak if da[i] == 0 else init_jur
        rb = R[b]
        if rb != rb:
            rb = init_mak if db[i] == 0 else init_jur
        e = 1.0 / (1.0 + 10 ** ((rb - ra) / 400.0))
        p[i] = e; ra_[i] = ra; rb_[i] = rb
        d = K * (y[i] - e)
        R[a] = ra + d; R[b] = rb - d
    return p, ra_, rb_


def simulate(S, sigma, seed, scale=1.0):
    """scale: 真の強さを 1500 を中心に scale 倍に広げる(実 Elo は真の差を縮めて見積もるため)。"""
    rng = np.random.default_rng(seed)
    form = rng.normal(0, sigma, S['nk']) if sigma > 0 else np.zeros(S['nk'])
    ta = 1500 + scale * (S['ra'] - 1500) + form[S['ka']]; tb = 1500 + scale * (S['rb'] - 1500) + form[S['kb_']]
    ptrue = 1 / (1 + 10 ** ((tb - ta) / 400))
    y = (rng.random(len(ptrue)) < ptrue).astype(float)
    p, ra, rb = elo_from(S, y)
    return y, p, ra, rb


def make_F(S, y, p, ra, rb):
    F0 = S['F']
    Wc, Lc = records(S, y)
    kf, ko, day, idx, isa = F0['kf'], F0['ko'], F0['day'], F0['idx'], F0['isa']
    F = dict(F0)
    F.update(fw=Wc[kf, day], fl=Lc[kf, day], ow=Wc[ko, day], ol=Lc[ko, day],
             win=np.where(isa, y[idx], 1 - y[idx]),
             pf=np.where(isa, p[idx], 1 - p[idx]),
             rf=np.where(isa, ra[idx], rb[idx]), ro=np.where(isa, rb[idx], ra[idx]))
    return F, Wc, Lc


if __name__ == '__main__':
    import v2_base, time
    S = v2_base.get()
    t = time.time()
    p, ra, rb = elo_from(S, S['y'])
    print('Elo 再計算の一致:', np.abs(p - S['p']).max(), time.time() - t)
