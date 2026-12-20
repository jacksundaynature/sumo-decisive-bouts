"""第 3 弾検算の基盤(幕下を含めて読み込み、Elo は全取組で更新)。
- 1 取組 1 行。分析対象は双方が幕内・十両ファイルの力士、1960/01 以降、不戦を除く(照合できた win/loss のみ)。
- 星(取組前の勝ち・負け)は record から(不戦勝・不戦敗も数える)。
- Elo: K=12、初出時の地位で 1600/1500/1400。
"""
import numpy as np, re, os, pickle, math
from scipy.special import expit
from scipy.stats import binom
import common, warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)
np.seterr(all='ignore')

DIVC = {'Makuuchi': 0, 'Juryo': 1, 'Makushita': 2}
RX = re.compile(r'^(\w+) (\d+)(?: (East|West|TD))?$')
CACHE = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v3_base.pkl'
LN = math.log(10) / 400
ABSENT = ('absent', 'fusen loss', '')


def build():
    rows, bb, iss, notes = common.load(divisions=('Makuuchi', 'Juryo', 'Makushita'))
    bashos = sorted(bb); bidx = {b: i for i, b in enumerate(bashos)}
    keys = {}
    kb, kw, kdiv, rname, num, west, firstabs, anyabs, nrec = [], [], [], [], [], [], [], [], []
    for b in bashos:
        for rid, e in bb[b].items():
            keys[(b, rid)] = len(kb)
            kb.append(bidx[b]); kw.append(rid); kdiv.append(DIVC[e['div']])
            m = RX.match(e['rank'])
            rname.append(m.group(1) if m else '?'); num.append(int(m.group(2)) if m else 0)
            west.append(1 if (m and m.group(3) == 'West') else 0)
            fa = 99
            for d, x in enumerate(e['rec']):
                if x['result'] in ABSENT and fa == 99:
                    fa = d
            firstabs.append(fa); nrec.append(len(e['rec']))
    nk = len(kb)
    kb = np.array(kb); kw = np.array(kw); kdiv = np.array(kdiv); rname = np.array(rname)
    num = np.array(num); west = np.array(west); firstabs = np.array(firstabs); nrec = np.array(nrec)
    slot = (num - 1) * 2 + west
    nb = len(bashos)
    jtop = np.full(nk, -1); jbot = np.full(nk, -1); mbot = np.full(nk, -1)
    for bi in range(nb):
        ks = np.where(kb == bi)[0]
        jk = ks[rname[ks] == 'Juryo']; mk = ks[rname[ks] == 'Maegashira']
        if len(jk):
            jtop[jk] = slot[jk]; jbot[jk] = slot[jk].max() - slot[jk]
        if len(mk):
            mbot[mk] = slot[mk].max() - slot[mk]
    keyof = {(kb[k], kw[k]): k for k in range(nk)}
    nxt = np.full(nk, -1)  # 0 幕内 1 十両 2 幕下 3 データなし; -1 翌場所なし
    nxtk = np.full(nk, -1)
    for k in range(nk):
        if kb[k] + 1 < nb:
            k2 = keyof.get((kb[k] + 1, kw[k]))
            nxt[k] = 3 if k2 is None else kdiv[k2]
            nxtk[k] = -1 if k2 is None else k2
    # 取組
    rb_ = np.array([bidx[r[0]] for r in rows]); day = np.array([r[1] for r in rows])
    ka = np.array([keys[(r[0], r[2])] for r in rows]); kbb = np.array([keys[(r[0], r[3])] for r in rows])
    y = np.array([r[4] for r in rows], float)
    basho = np.array([r[0] for r in rows])
    matched = set()
    for r in rows:
        matched.add((r[0], r[1], r[2])); matched.add((r[0], r[1], r[3]))
    fk, fd, fwin = [], [], []
    for b in bashos:
        for rid, e in bb[b].items():
            for d, x in enumerate(e['rec']):
                res = x['result']
                if res in common.WINLIKE or res in common.LOSSLIKE:
                    if res in ('win', 'loss') and (b, d, rid) in matched:
                        continue
                    fk.append(keys[(b, rid)]); fd.append(d); fwin.append(res in common.WINLIKE)
    S = dict(bashos=np.array(bashos), nk=nk, kb=kb, kw=kw, kdiv=kdiv, rname=rname, num=num, west=west,
             slot=slot, jtop=jtop, jbot=jbot, mbot=mbot, nxt=nxt, nxtk=nxtk, firstabs=firstabs, nrec=nrec,
             b=rb_, day=day, ka=ka, kbb=kbb, y=y, basho=basho,
             fk=np.array(fk), fd=np.array(fd), fwin=np.array(fwin, bool), issues=dict(iss))
    pickle.dump(S, open(CACHE, 'wb'))
    return S


def get():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    return build()


def records(S, y):
    nk = S['nk']; ka, kbb, day = S['ka'], S['kbb'], S['day']
    W = np.zeros((nk, 17)); L = np.zeros((nk, 17))
    np.add.at(W, (ka, day + 1), y); np.add.at(L, (ka, day + 1), 1 - y)
    np.add.at(W, (kbb, day + 1), 1 - y); np.add.at(L, (kbb, day + 1), y)
    fw = S['fwin'].astype(float)
    np.add.at(W, (S['fk'], S['fd'] + 1), fw); np.add.at(L, (S['fk'], S['fd'] + 1), 1 - fw)
    return np.cumsum(W, 1), np.cumsum(L, 1)


def elo(S, y, K=12., init=(1600., 1500., 1400.)):
    ka, kbb = S['ka'], S['kbb']; kw = S['kw']; kdiv = S['kdiv']
    wa = kw[ka]; wb = kw[kbb]
    uid, inv = np.unique(np.concatenate([wa, wb]), return_inverse=True)
    ia = inv[:len(wa)].tolist(); ib = inv[len(wa):].tolist()
    R = [None] * len(uid)
    da = kdiv[ka].tolist(); db = kdiv[kbb].tolist(); yl = y.tolist()
    n = len(yl)
    ra_ = np.empty(n); rb_ = np.empty(n)
    for i in range(n):
        a = ia[i]; b = ib[i]
        ra = R[a]
        if ra is None:
            ra = init[da[i]]
        rb = R[b]
        if rb is None:
            rb = init[db[i]]
        e = 1.0 / (1.0 + 10 ** ((rb - ra) / 400.0))
        ra_[i] = ra; rb_[i] = rb
        d = K * (yl[i] - e)
        R[a] = ra + d; R[b] = rb - d
    return ra_, rb_


def era_idx(basho):
    return np.select([basho <= 197912, basho <= 199912, basho <= 201101], [0, 1, 2], 3)


ERAS = ['1960-79', '1980-99', '2000-2011/01', '2011/05-']
PMAX = 40
KER = {0: 1.0, 1: 0.5, -1: 0.5, 2: 0.25, -2: 0.25}


def event_def(S, e):
    rn, nxt = S['rname'], S['nxt']
    if e == 'a':
        return rn == 'Juryo', S['jbot'], np.isin(nxt, (2, 3))
    if e == 'b':
        return rn == 'Maegashira', S['mbot'], nxt != 0
    if e == 'c':
        return rn == 'Juryo', S['jtop'], nxt == 0


def tables(S, Wc, mode='all'):
    """戻り値: dict e -> T (nk, 16) 各キーについて 最終勝ち数 f の事象確率(該当外は 0)。
    mode: 'all' 全期間 / 'era' 4 時代別 / 'loo' 当該場所を除く全期間。
    最終勝ち数は実データ(Wc は実データの星)で固定する。"""
    out = {}
    nb = len(S['bashos']); kbi = S['kb']
    basho_k = S['bashos'][kbi]
    fin = np.clip(Wc[:, 16], 0, 15).astype(int)
    for e in 'abc':
        pop, pos, ev = event_def(S, e)
        pos = np.clip(pos, 0, PMAX)
        lab = pop & (S['nxt'] >= 0) & (basho_k >= 196001)
        if mode == 'era':
            g = era_idx(basho_k); G = 4
        elif mode == 'loo':
            g = kbi; G = nb
        else:
            g = np.zeros(S['nk'], int); G = 1
        N = np.zeros((G, PMAX + 1, 16)); E = np.zeros((G, PMAX + 1, 16))
        np.add.at(N, (g[lab], pos[lab], fin[lab]), 1); np.add.at(E, (g[lab], pos[lab], fin[lab]), ev[lab])
        if mode == 'loo':
            Nt = N.sum(0)[None] - N; Et = E.sum(0)[None] - E
        else:
            Nt, Et = N, E
        # 位置方向の核で平滑化
        Ns = np.zeros_like(Nt); Es = np.zeros_like(Et)
        for d, w in KER.items():
            lo, hi = max(0, -d), min(PMAX + 1, PMAX + 1 - d)
            Ns[:, lo:hi] += w * Nt[:, lo + d:hi + d]; Es[:, lo:hi] += w * Et[:, lo + d:hi + d]
        prior = (Et.sum(1) + 0.5) / (Nt.sum(1) + 1)  # (G,16)
        P = (Es + prior[:, None, :]) / (Ns + 1)
        T = np.zeros((S['nk'], 16))
        T[pop] = P[g[pop], pos[pop]]
        out[e] = T
    return out


_PMF = {}


def pmf_mat(q=None):
    """(r=0..15, j=0..15) の二項確率(q=None なら 1/2)。"""
    if q is None:
        if 'h' not in _PMF:
            M = np.zeros((16, 16))
            for r in range(16):
                M[r, :r + 1] = binom.pmf(np.arange(r + 1), r, 0.5)
            _PMF['h'] = M
        return _PMF['h']


def pmf_rows(r, q):
    """各行ごとの Bin(r_i, q_i) の確率(n,16)。"""
    j = np.arange(16)[None, :]
    P = binom.pmf(j, r[:, None], q[:, None])
    P[j > r[:, None]] = 0
    return P


def side_feats(S, k, d, Wc, Lc, T, q=None):
    """キー k の、日 index d の取組の直前の状態からの説明変数。"""
    w = Wc[k, d]; l = Lc[k, d]
    r = np.clip(15 - (d + 1), 0, 15).astype(int)
    wi = np.clip(w, 0, 15).astype(int)
    if q is None:
        P = pmf_mat()[r]
    else:
        P = pmf_rows(r, q)
    j = np.arange(16)
    # kk = P(残り j で 7-w ちょうど)
    t = 7 - wi
    kk = np.where((t >= 0) & (t <= r), P[np.arange(len(k)), np.clip(t, 0, 15)], 0.0)
    out = dict(w=w, l=l, kk=kk)
    idx = wi[:, None] + j[None, :]
    for e in 'abc':
        Tk = T[e][k]  # (n,16)
        Dk = np.zeros((len(k), 17)); Dk[:, :15] = Tk[:, 1:] - Tk[:, :15]
        val = (P * np.take_along_axis(Dk, np.clip(idx, 0, 16), 1) * (idx <= 15)).sum(1)
        out[e] = np.abs(val)
    out['kkdone'] = (w >= 8).astype(float); out['mkdone'] = (l >= 8).astype(float)
    out['form'] = (w - l) / (w + l + 4)
    b7w = (w == 7) & (l == 7); kw7 = (w == 7) & (l < 7); kl7 = (l == 7) & (w < 7)
    out['kk_both'] = kk * b7w; out['kk_win'] = kk * kw7; out['kk_loss'] = kk * kl7
    out['kk_far'] = kk * ~(b7w | kw7 | kl7)
    return out


def analysis_mask(S):
    return (S['kdiv'][S['ka']] <= 1) & (S['kdiv'][S['kbb']] <= 1) & (S['basho'] >= 196001) & (S['day'] <= 14)


def build_X(S, m, Wc, Lc, ra, rb, T, q=None):
    """m: 分析取組のマスク。戻り値 dict 名前 -> (A 側, B 側) と elo 対数オッズ。"""
    d = S['day'][m]
    A = side_feats(S, S['ka'][m], d, Wc, Lc, T, None if q is None else q[0])
    B = side_feats(S, S['kbb'][m], d, Wc, Lc, T, None if q is None else q[1])
    return A, B, (ra[m] - rb[m]) * LN


def fit(X, y, cl, iters=50):
    """ロジット(切片なし)。cl: クラスタ(場所)。戻り値 beta, se(クラスタ頑健), ll。全ゼロ列は nan。"""
    keep = np.abs(X).sum(0) > 0
    if not keep.all():
        b0, s0, ll0, V0 = fit(X[:, keep], y, cl, iters)
        b = np.full(X.shape[1], np.nan); s = b.copy(); b[keep] = b0; s[keep] = s0
        return b, s, ll0, V0
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = expit(X @ beta)
        g = X.T @ (y - p)
        H = (X * (p * (1 - p))[:, None]).T @ X
        st = np.linalg.solve(H + 1e-10 * np.eye(len(beta)), g)
        beta += st
        if np.abs(st).max() < 1e-9:
            break
    p = expit(X @ beta)
    H = (X * (p * (1 - p))[:, None]).T @ X
    Hi = np.linalg.inv(H)
    sc = X * (y - p)[:, None]
    u, inv = np.unique(cl, return_inverse=True)
    Sg = np.zeros((len(u), X.shape[1]))
    np.add.at(Sg, inv, sc)
    G = len(u)
    V = Hi @ (Sg.T @ Sg) @ Hi * G / (G - 1)
    ll = np.sum(y * np.log(p + 1e-300) + (1 - y) * np.log(1 - p + 1e-300))
    return beta, np.sqrt(np.diag(V)), ll, V


def design(A, B, elo_lo, names, extra=None):
    cols = [elo_lo] + [A[n] - B[n] for n in names]
    nm = ['elo'] + list(names)
    if extra:
        for n, v in extra:
            cols.append(v); nm.append(n)
    return np.vstack(cols).T, nm


def pt(b):
    return 100 * (expit(b) - 0.5)


def fmt_coef(nm, b, se, n=None):
    s = []
    for i, x in enumerate(nm):
        lo, hi = b[i] - 1.96 * se[i], b[i] + 1.96 * se[i]
        if x == 'elo':
            s.append(f'  {x:10s} θ={b[i]:+.3f} (se {se[i]:.3f})')
        else:
            s.append(f'  {x:10s} β={b[i]:+.3f} (se {se[i]:.3f}, z={b[i]/se[i]:+.1f})  pt={pt(b[i]):+.1f} [{pt(lo):+.1f},{pt(hi):+.1f}]')
    return '\n'.join(s)
