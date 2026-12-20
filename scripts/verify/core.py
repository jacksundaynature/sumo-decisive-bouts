"""取組配列の構築、星の再計算、Elo、ロジスティック回帰、集計・ブートストラップ。"""
import numpy as np, collections
import common

DIVCODE = {'Makuuchi': 0, 'Juryo': 1}


class Data:
    def __init__(self):
        rows, bb, iss, notes = common.load()
        self.issues, self.notes, self.bb = iss, notes, bb
        bashos = sorted(bb)
        self.bashos = np.array(bashos)
        bidx = {b: i for i, b in enumerate(bashos)}
        # (basho, wrestler) キー
        keys = {}
        kb, kw, kdiv, kpos = [], [], [], []
        for b in bashos:
            for rid, e in bb[b].items():
                keys[(b, rid)] = len(kb)
                kb.append(bidx[b]); kw.append(rid); kdiv.append(DIVCODE[e['div']]); kpos.append(e['pos'])
        self.kb, self.kw = np.array(kb), np.array(kw)
        self.kdiv, self.kpos = np.array(kdiv), np.array(kpos)
        self.nk = len(kb)
        # 同じ力士の直前の出場場所のキー
        last = {}
        prevk = np.full(self.nk, -1)
        for k in range(self.nk):
            w = kw[k]
            if w in last:
                prevk[k] = last[w]
            last[w] = k
        self.prevk = prevk
        # 取組
        self.b = np.array([bidx[r[0]] for r in rows])
        self.basho = np.array([r[0] for r in rows])
        self.day = np.array([r[1] for r in rows])
        self.ka = np.array([keys[(r[0], r[2])] for r in rows])
        self.kb_ = np.array([keys[(r[0], r[3])] for r in rows])
        self.wa = np.array([r[2] for r in rows])
        self.wb = np.array([r[3] for r in rows])
        self.y = np.array([r[4] for r in rows], dtype=float)  # a が勝ち
        self.n = len(rows)
        # 不戦・照合されない win/loss も星には数える(定義どおり record から)
        fk, fd, fwin = [], [], []
        matched = set()
        for r in rows:
            matched.add((r[0], r[1], r[2])); matched.add((r[0], r[1], r[3]))
        for b in bashos:
            for rid, e in bb[b].items():
                for d, x in enumerate(e['rec']):
                    res = x['result']
                    if res in common.WINLIKE or res in common.LOSSLIKE:
                        if res in ('win', 'loss') and (b, d, rid) in matched:
                            continue
                        fk.append(keys[(b, rid)]); fd.append(d); fwin.append(res in common.WINLIKE)
        self.fk, self.fd, self.fwin = np.array(fk), np.array(fd), np.array(fwin)
        self.era = np.array([common.era_of(x) or '' for x in self.basho])
        # 時系列順(場所, 日)
        order = np.lexsort((self.day, self.b))
        assert (order == np.arange(self.n)).all()

    def records(self, y):
        """y(a の勝ち 0/1)から各キーの日別累積(その日より前)の勝ち・負けを作る。"""
        W = np.zeros((self.nk, 16)); L = np.zeros((self.nk, 16))
        np.add.at(W, (self.ka, self.day + 1), y)
        np.add.at(L, (self.ka, self.day + 1), 1 - y)
        np.add.at(W, (self.kb_, self.day + 1), 1 - y)
        np.add.at(L, (self.kb_, self.day + 1), y)
        np.add.at(W, (self.fk, self.fd + 1), self.fwin.astype(float))
        np.add.at(L, (self.fk, self.fd + 1), (~self.fwin).astype(float))
        return np.cumsum(W, 1), np.cumsum(L, 1)  # [:, d] = 日 index d より前


def elo(D, y, K, freeze_late=False, init_mak=1650., init_jur=1500.):
    """事前確率 p(a 勝ち) を返す。freeze_late: 13〜15 日目(index 12..14)は更新しない。"""
    R = {}
    ka, kb_, wa, wb, day = D.ka, D.kb_, D.wa, D.wb, D.day
    kdiv = D.kdiv
    p = np.empty(D.n)
    ra_arr = np.empty(D.n); rb_arr = np.empty(D.n)
    for i in range(D.n):
        a = wa[i]; b = wb[i]
        ra = R.get(a)
        if ra is None:
            ra = init_mak if kdiv[ka[i]] == 0 else init_jur
        rb = R.get(b)
        if rb is None:
            rb = init_mak if kdiv[kb_[i]] == 0 else init_jur
        e = 1.0 / (1.0 + 10 ** ((rb - ra) / 400.0))
        p[i] = e; ra_arr[i] = ra; rb_arr[i] = rb
        if freeze_late and day[i] >= 12:
            R[a] = ra; R[b] = rb
            continue
        d = K * (y[i] - e)
        R[a] = ra + d; R[b] = rb - d
    return p, ra_arr, rb_arr


def logloss(p, y, mask):
    p = np.clip(p[mask], 1e-9, 1 - 1e-9); yy = y[mask]
    return -np.mean(yy * np.log(p) + (1 - yy) * np.log(1 - p))


def best_elo(D, y, freeze_late, grid=(8, 12, 16, 20, 24, 28, 32, 40, 48), mask=None):
    if mask is None:
        mask = D.basho >= 196001
    res = []
    for K in grid:
        p, _, _ = elo(D, y, K, freeze_late)
        res.append((logloss(p, y, mask), K, p))
    res.sort(key=lambda t: t[0])
    return res[0][1], res[0][2], [(K, ll) for ll, K, _ in sorted(res, key=lambda t: t[1])]


def features(D, y, Wc, Lc, extra=None):
    """a−b の差の特徴量。"""
    d12 = np.minimum(D.day, 12)
    def side(k):
        w = Wc[k, d12]; l = Lc[k, d12]
        cur = (w + 1) / (w + l + 2)
        pk = D.prevk[k]
        fw = np.where(pk >= 0, Wc[np.maximum(pk, 0), 15], 0)
        fl = np.where(pk >= 0, Lc[np.maximum(pk, 0), 15], 0)
        prev = (fw + 1) / (fw + fl + 2)
        return D.kpos[k] / 10.0, cur, prev
    pa, ca, va = side(D.ka); pb, cb, vb = side(D.kb_)
    X = [pb - pa, ca - cb, va - vb]
    if extra is not None:
        X.append(extra)
    return np.vstack(X).T


def fit_logit(X, y, iters=30):
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        z = (X * beta).sum(1)
        p = 1 / (1 + np.exp(-z))
        g = (X * (y - p)[:, None]).sum(0)
        H = np.einsum('ni,nj->ij', X * (p * (1 - p))[:, None], X)
        step = np.linalg.solve(H + 1e-9 * np.eye(len(beta)), g)
        beta += step
        if np.abs(step).max() < 1e-10:
            break
    return beta


def logit_model(D, y, Wc, Lc, extra=None):
    """懸かっていない取組(双方とも取組前 7 勝でも 7 敗でもない)で時代別に当てはめ、全取組に予測。"""
    X = features(D, y, Wc, Lc, extra)
    pwa, pla = Wc[D.ka, D.day], Lc[D.ka, D.day]
    pwb, plb = Wc[D.kb_, D.day], Lc[D.kb_, D.day]
    nostake = (pwa != 7) & (pla != 7) & (pwb != 7) & (plb != 7)
    p = np.full(D.n, np.nan)
    betas = {}
    for era in common.ERAS:
        m = D.era == era
        beta = fit_logit(X[m & nostake], y[m & nostake])
        betas[era] = beta
        p[m] = 1 / (1 + np.exp(-(X[m] * beta).sum(1)))
    return p, betas


# ---------- 焦点力士の視点 ----------
def focal_view(D, y, Wc, Lc):
    """各取組を 2 回(a 視点・b 視点)。戻り値は dict of arrays(長さ 2n)。"""
    idx = np.concatenate([np.arange(D.n), np.arange(D.n)])
    isa = np.concatenate([np.ones(D.n, bool), np.zeros(D.n, bool)])
    kf = np.where(isa, D.ka[idx], D.kb_[idx]); ko = np.where(isa, D.kb_[idx], D.ka[idx])
    day = D.day[idx]
    return dict(idx=idx, isa=isa, kf=kf, ko=ko, day=day,
                fw=Wc[kf, day], fl=Lc[kf, day], ow=Wc[ko, day], ol=Lc[ko, day],
                win=np.where(isa, y[idx], 1 - y[idx]),
                fdiv=D.kdiv[kf], era=D.era[idx], basho=D.basho[idx], bi=D.b[idx])


def p_focal(F, p):
    return np.where(F['isa'], p[F['idx']], 1 - p[F['idx']])


def boot(F, mask, pf, B=2000, seed=0):
    """実測−期待 と 場所単位ブートストラップ 95% CI。"""
    m = mask & ~np.isnan(pf)
    n = int(m.sum())
    if n == 0:
        return dict(n=0)
    r = F['win'][m] - pf[m]
    bi = F['bi'][m]
    ub, inv = np.unique(bi, return_inverse=True)
    s = np.bincount(inv, weights=r); c = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    nb = len(ub)
    W = rng.multinomial(nb, np.full(nb, 1 / nb), size=B)
    bs = (W @ s) / np.maximum(W @ c, 1)
    return dict(n=n, act=F['win'][m].mean(), exp=pf[m].mean(), diff=r.mean(),
                lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5))


def fmt(res):
    if res.get('n', 0) == 0:
        return 'n=0'
    return (f"n={res['n']:5d} 実測={res['act']:.3f} 期待={res['exp']:.3f} "
            f"差={res['diff']*100:+5.1f}pt [{res['lo']*100:+5.1f},{res['hi']*100:+5.1f}]")
