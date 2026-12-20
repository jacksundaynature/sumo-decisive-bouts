"""統合モデル: 勝つ確率 = 実力差 + 双方の「懸かり」の差。全取組(関取どうし、1960〜)に 1 本のロジスティック回帰を当てる。
   懸かりの定義(残りの取組は五分と仮定した期待値の差):
     kk  : この一番の勝敗で「勝ち越す確率」がどれだけ変わるか(千秋楽 7-7 なら 1、14 日目 7-6 なら 0.5、13 日目 6-6 なら 0.5 …)
     a,b,c: 十両→幕下の陥落、幕内→十両の陥落、十両→幕内の昇進の確率がどれだけ変わるか
     kkdone / mkdone: 既に勝ち越し/負け越しが決まっている
"""
import json, glob, math, collections, os, functools
import numpy as np, warnings; warnings.filterwarnings('ignore')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analyze4.py")).read().split('B3 = load(')[0])
B = load(("Makuuchi", "Juryo", "Makushita")); V = views(B); bashos = sorted(B); nxt = dict(zip(bashos, bashos[1:]))
pb = {}; pt = {}
for bid in B:
    for dv in ("Makuuchi", "Juryo", "Makushita"):
        ids = sorted((i for i in B[bid] if B[bid][i][0] == dv), key=lambda i: B[bid][i][1])
        for k, i in enumerate(ids): pt[(bid, i)] = k; pb[(bid, i)] = len(ids) - 1 - k
def WLr(res): return sum(x in ("win", "fusen win") for x in res)
EV = {"a": ("Juryo", pb, lambda N: N is None or N[0] == "Makushita"), "b": ("Makuuchi", pb, lambda N: N is None or N[0] != "Makuuchi"), "c": ("Juryo", pt, lambda N: N is not None and N[0] == "Makuuchi")}
ERA = lambda bid: 0 if int(bid) <= 201101 else 1
TAB = {}
for ev, (dv, pos, out) in EV.items():
    for bid in bashos:
        if bid not in nxt or int(bid) < 196001: continue
        for i, (d_, rv, rk, res, opp) in B[bid].items():
            if d_ != dv or (ev == "b" and not rk.startswith("Maegashira")): continue
            c_ = TAB.setdefault((ev, ERA(bid), pos[(bid, i)] // 2, WLr(res)), [0, 0]); c_[0] += 1; c_[1] += out(B[nxt[bid]].get(i))
@functools.lru_cache(None)
def Pr(ev, e, x, W):
    n = k = 0.0
    for dx, wt in ((0, 1), (-1, .5), (1, .5)):
        a, b = TAB.get((ev, e, x + dx, W), (0, 0)); n += wt * a; k += wt * b
    if n < 1:   # 観測のない組み合わせは、勝ち数の端として 0 か 1 に寄せる
        return None
    return (k + 0.5) / (n + 1)
def EP(ev, e, x, w0, rem):
    s = 0.0
    for k in range(rem + 1):
        p = Pr(ev, e, x, w0 + k)
        if p is None: return None
        s += math.comb(rem, k) / 2 ** rem * p
    return s
def feats(bid, i, rec, day):
    w, l = rec; rem = 15 - day; dv, rv, rk, _, _ = B[bid][i]
    pk = lambda w0: sum(math.comb(rem, k) for k in range(rem + 1) if w0 + k >= 8) / 2 ** rem
    f = {"kk": pk(w + 1) - pk(w), "kkdone": float(w >= 8), "mkdone": float(l >= 8), "a": 0.0, "b": 0.0, "c": 0.0}
    # 勝ち越し側と負け越し側の分解: 勝てば確定(w=7)か、負ければ確定(l=7)か
    f["form"] = (w - l) / (w + l + 4)   # 場所内の調子(縮小した勝ち越し率)
    f["kk_win"] = f["kk"] if w == 7 and l < 7 else 0.0; f["kk_loss"] = f["kk"] if l == 7 and w < 7 else 0.0
    f["kk_both"] = f["kk"] if (w, l) == (7, 7) else 0.0; f["kk_far"] = f["kk"] if w < 7 and l < 7 else 0.0
    if bid in nxt or True:
        for ev in (("a", "c") if dv == "Juryo" else ("b",) if rk.startswith("Maegashira") else ()):
            x = EV[ev][1][(bid, i)] // 2; e = ERA(bid)
            p1, p0 = EP(ev, e, x, w + 1, rem), EP(ev, e, x, w, rem)
            if p1 is not None and p0 is not None: f[ev] = abs(p1 - p0)
    return f
rows = []
for v in V[::2]:   # 取組 1 つにつき 1 行(ID の小さい側が焦点)
    bid, d, a, b, aw, ra, rb, p = v
    if B[bid][a][0] == "Makushita" or B[bid][b][0] == "Makushita": continue
    fa, fb = feats(bid, a, ra, d), feats(bid, b, rb, d)
    rows.append((bid, d, aw, math.log(p / (1 - p)), {k: fa[k] - fb[k] for k in fa}, fa, fb))
print("取組数", len(rows))
def fit(R, names):
    X = np.array([[r[3]] + [r[4][n] for n in names] for r in R]); y = np.array([float(r[2]) for r in R]); b = np.zeros(X.shape[1])
    for _ in range(25):
        p = 1 / (1 + np.exp(-X @ b)); H = (X * (p * (1 - p))[:, None]).T @ X; b = b + np.linalg.solve(H + 1e-9 * np.eye(len(b)), X.T @ (y - p))
    p = 1 / (1 + np.exp(-X @ b))
    # 場所でクラスタした頑健な標準誤差
    g = collections.defaultdict(lambda: np.zeros(len(b)))
    for r, xi, ri in zip(R, X, y - p): g[r[0]] += xi * ri
    M = sum(np.outer(u, u) for u in g.values()); Hi = np.linalg.inv(H); se = np.sqrt(np.diag(Hi @ M @ Hi))
    ll = float(np.sum(np.log(np.where(y == 1, p, 1 - p))))
    return b, se, ll
def show(R, names, title):
    b, se, ll = fit(R, names); print(f"\n-- {title}  n={len(R)}  対数尤度 {ll:.1f}")
    print(f"   {'実力差(Elo の対数オッズ)':28s} 係数 {b[0]:.3f} ± {se[0]:.3f}")
    for n, bi, si in zip(names, b[1:], se[1:]):
        print(f"   {n:10s} 係数 {bi:+.3f} ± {si:.3f}  z={bi/si:+5.1f}  五分の取組での上乗せ {100*(1/(1+math.exp(-bi))-.5):+5.1f}pt  Elo 換算 {bi/b[0]*400/math.log(10):+5.0f}")
    return ll
N1 = ["kk", "a", "b", "c", "kkdone", "mkdone", "form"]; N2 = ["kk_both", "kk_win", "kk_loss", "kk_far", "a", "b", "c", "kkdone", "mkdone", "form"]
PER = [("全期間", lambda b: True), ("1960-79", lambda b: b < "198001"), ("1980-99", lambda b: "198001" <= b < "200001"), ("2000〜2011/01", lambda b: "200001" <= b <= "201101"), ("2011/05〜", lambda b: b > "201101")]
print("\n==== モデル 1: 懸かりを 1 つの量 kk で表す ====")
for lab, e in PER: show([r for r in rows if e(r[0])], N1, lab)
print("\n==== モデル 2: kk を「7-7」「勝てば確定(7 勝)」「負ければ確定(7 敗)」「まだ遠い」に分ける ====")
for lab, e in PER: show([r for r in rows if e(r[0])], N2, lab)
print("\n==== 比例するか: kk の大きさ別の実測 − 期待(相手側の kk が 0.1 未満の取組、焦点視点)====")
def resid(sel, lab):
    w = e_ = n = 0
    for r in rows:
        for sgn, f, g in ((1, r[5], r[6]), (-1, r[6], r[5])):
            if sel(r, f, g):
                p = 1 / (1 + math.exp(-sgn * r[3])); n += 1; w += (r[2] if sgn == 1 else not r[2]); e_ += p
    print(f"   {lab:34s} n={n:6d} 差 {100*(w-e_)/n:+5.1f}pt" if n else f"   {lab} n=0")
for lab, e in (("〜2011/01", lambda b: b <= "201101"), ("2011/05〜", lambda b: b > "201101")):
    print(" ", lab)
    for lo, hi in ((0, .01), (.01, .1), (.1, .2), (.2, .3), (.3, .45), (.45, .55), (.55, 1.01)):
        resid(lambda r, f, g: e(r[0]) and lo <= f["kk"] < hi and g["kk"] < .1 and not f["kkdone"] and not f["mkdone"], f"kk {lo:.2f}〜{min(hi,1):.2f}(未決着)")
    resid(lambda r, f, g: e(r[0]) and f["kkdone"] and g["kk"] < .1, "勝ち越し済み")
    resid(lambda r, f, g: e(r[0]) and f["mkdone"] and g["kk"] < .1, "負け越し済み")
