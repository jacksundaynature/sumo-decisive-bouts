"""第 2 弾検算の共通基盤: 読み込み(幕下ファイルは除外)、星、Elo(K=12, 全取組で更新)、
焦点視点、場所・力士ごとの付帯情報、翌場所の地位。結果は v2_base.pkl にキャッシュ。"""
import glob as _glob, os, pickle, re
import numpy as np

_orig_glob = _glob.glob
def _filtered(p, *a, **k):
    return [f for f in _orig_glob(p, *a, **k) if 'Makushita' not in os.path.basename(f)]
_glob.glob = _filtered

import common, core  # noqa: E402

CACHE = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/v2_base.pkl'
RX = re.compile(r'^(\w+) (\d+) (East|West)$')


def build():
    D = core.Data()
    y = D.y
    Wc, Lc = D.records(y)
    p, ra, rb = core.elo(D, y, 12, False)
    F = core.focal_view(D, y, Wc, Lc)
    F['pf'] = core.p_focal(F, p)
    F['rf'] = np.where(F['isa'], ra[F['idx']], rb[F['idx']])  # 焦点力士の取組前 Elo
    F['ro'] = np.where(F['isa'], rb[F['idx']], ra[F['idx']])
    # キーごとの情報
    nk = D.nk
    rankname = np.empty(nk, dtype=object); num = np.zeros(nk, int); west = np.zeros(nk, int)
    keyof = {}
    for k in range(nk):
        b = D.bashos[D.kb[k]]; e = D.bb[b][D.kw[k]]
        m = RX.match(e['rank']); rankname[k] = m.group(1); num[k] = int(m.group(2)); west[k] = m.group(3) == 'West'
        keyof[(D.kb[k], D.kw[k])] = k
    slot = (num - 1) * 2 + west
    # 階級内の位置
    jtop = np.full(nk, -1); jbot = np.full(nk, -1); mbot = np.full(nk, -1)
    for bi in range(len(D.bashos)):
        ks = np.where(D.kb == bi)[0]
        jk = ks[rankname[ks] == 'Juryo']; mk = ks[rankname[ks] == 'Maegashira']
        if len(jk):
            jtop[jk] = slot[jk]; jbot[jk] = slot[jk].max() - slot[jk]
        if len(mk):
            mbot[mk] = slot[mk].max() - slot[mk]
    # 翌場所の地位: 0=幕内 1=十両 2=どちらにもいない, -1=翌場所データなし
    nb = len(D.bashos)
    nxt = np.full(nk, -1)
    prev = np.full(nk, -1)   # 前の場所(暦上で直前)のキー(いなければ -1)
    prev2 = np.full(nk, -1)
    for k in range(nk):
        bi, w = D.kb[k], D.kw[k]
        if bi + 1 < nb:
            k2 = keyof.get((bi + 1, w))
            nxt[k] = 2 if k2 is None else D.kdiv[k2]
        if bi >= 1:
            prev[k] = keyof.get((bi - 1, w), -1)
        if bi >= 2:
            prev2[k] = keyof.get((bi - 2, w), -1)
    finw = Wc[:, 15].copy(); finl = Lc[:, 15].copy()
    full = np.zeros(nk, bool)
    for k in range(nk):
        e = D.bb[D.bashos[D.kb[k]]][D.kw[k]]
        full[k] = len(e['rec']) == 15 and all(x['result'] in ('win', 'loss', 'fusen win') for x in e['rec'])
    K = dict(rankname=rankname, num=num, west=west, slot=slot, jtop=jtop, jbot=jbot, mbot=mbot,
             nxt=nxt, prev=prev, prev2=prev2, finw=finw, finl=finl, full=full,
             basho=D.bashos[D.kb], bi=D.kb.copy(), wid=D.kw.copy(), div=D.kdiv.copy())
    S = dict(F=F, K=K, bashos=D.bashos, n=D.n, y=y, p=p, ra=ra, rb=rb,
             ka=D.ka, kb_=D.kb_, day=D.day, b=D.b, basho=D.basho, kdiv=D.kdiv, nk=nk,
             fk=D.fk, fd=D.fd, fwin=D.fwin, prevk=D.prevk,
             missing=D.notes['missing_files'], issues=dict(D.issues))
    pickle.dump(S, open(CACHE, 'wb'))
    return S


def get():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    return build()


def boot_diff(bi, r, B=2000, seed=0):
    """残差 r の平均と場所単位ブートストラップ 95%CI。"""
    n = len(r)
    if n == 0:
        return (0, np.nan, np.nan, np.nan)
    ub, inv = np.unique(bi, return_inverse=True)
    s = np.bincount(inv, weights=r); c = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=B)
    bs = (W @ s) / np.maximum(W @ c, 1)
    return (n, r.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5))


def fmtd(t, act=None, exp=None):
    n, d, lo, hi = t
    if n == 0:
        return 'n=0'
    s = f'n={n:5d} '
    if act is not None:
        s += f'実測={act:.3f} 期待={exp:.3f} '
    return s + f'差={d*100:+6.1f}pt [{lo*100:+6.1f},{hi*100:+6.1f}]'


def row(F, m, B=2000):
    r = F['win'][m] - F['pf'][m]
    t = boot_diff(F['bi'][m], r, B)
    if t[0] == 0:
        return 'n=0'
    return fmtd(t, F['win'][m].mean(), F['pf'][m].mean())


if __name__ == '__main__':
    S = build()
    print('取組数', S['n'], '欠損ファイル', S['missing'][:20], len(S['missing']))
    print('issues', S['issues'])
