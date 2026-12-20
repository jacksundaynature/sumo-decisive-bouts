"""横綱昇進の続き: (1) 境界の成績で昇進と見送りを分けた要因、(2) 在位全体の成績と昇進時の成績。力士名は出さない。"""
import json, glob, os, collections, random, math
import numpy as np
random.seed(11); H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
WIN = ("win", "fusen win"); LOS = ("loss", "fusen loss")
M = {}
for f in sorted(glob.glob(f"{H}/data/*_Makuuchi.json")):
    j = json.load(open(f)); b = int(os.path.basename(f)[:6]); M[b] = {}
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = r.get("record") or []
            M[b][r["rikishiID"]] = dict(rank=r["rank"].split()[0], w=sum(x["result"] in WIN for x in rec), l=sum(x["result"] in LOS for x in rec),
                                        ab=sum(x["result"] in ("absent", "fusen loss") for x in rec), rec=[(x["result"], x["opponentID"]) for x in rec])
bs = [b for b in sorted(M) if M[b]]; pos = {b: k for k, b in enumerate(bs)}
Y = {}
for f in glob.glob(f"{H}/data_basho/*.json"):
    j = json.load(open(f)); y = [x["rikishiId"] for x in (j.get("yusho") or []) if x["type"] == "Makuuchi"]
    if len(y) == 1: Y[int(os.path.basename(f)[:6])] = y[0]
def cat(b, i):
    best = max(v["w"] for v in M[b].values()); w = M[b][i]["w"]
    if Y.get(b) == i: return "Y"
    if w == best: return "D"
    return "J" if w == max(v["w"] for k, v in M[b].items() if k != Y.get(b)) else "X"
def vs_top(b, i):   # 横綱・大関との対戦(不戦を除く)の 勝ち, 番数
    w = n = 0
    for res, o in M[b][i]["rec"]:
        if res in ("win", "loss") and o in M[b] and M[b][o]["rank"] in ("Yokozuna", "Ozeki"): n += 1; w += res == "win"
    return w, n
C = []
for p, q, n in zip(bs, bs[1:], bs[2:]):
    if q < 196001 or p not in Y or q not in Y: continue
    for i, v in M[q].items():
        if v["rank"] == "Ozeki" and i in M[p] and M[p][i]["rank"] == "Ozeki" and i in M[n]:
            k = pos[q]; hist = [b for b in bs[:k + 1] if i in M[b] and M[b][i]["rank"] == "Ozeki"]
            tw, tn = vs_top(q, i); tw1, tn1 = vs_top(p, i)
            w0 = M[bs[k - 2]][i]["w"] if k >= 2 and i in M[bs[k - 2]] else None
            C.append(dict(q=q, n=n, i=i, w1=M[p][i]["w"], w2=v["w"], c1=cat(p, i), c2=cat(q, i), prom=int(M[n][i]["rank"] == "Yokozuna"),
                          nyok=sum(x["rank"] == "Yokozuna" for x in M[q].values()), nyok_active=sum(x["rank"] == "Yokozuna" and x["w"] + x["l"] >= 10 and x["ab"] == 0 for x in M[q].values()),
                          gap=max(x["w"] for x in M[q].values()) - v["w"], topw=tw + tw1, topn=tn + tn1, w0=w0, noz=len(hist),
                          pastY=sum(Y.get(b) == i for b in bs[:k - 1]), era=("前期" if n <= 198801 else "後期")))
band = [c for c in C if c["w1"] + c["w2"] >= 25 and c["c2"] in "YDJ" and c["c1"] + c["c2"] != "YY"]
print(f"== 1 境界の成績(2 場所計 25 以上、直前が優勝・同点・次点、連続優勝を除く): {len(band)} 件、昇進 {sum(c['prom'] for c in band)}")
def perm(a, b_, nrep=20000):
    d = np.mean(a) - np.mean(b_); z = list(a) + list(b_); c = 0
    for _ in range(nrep):
        random.shuffle(z); c += abs(np.mean(z[:len(a)]) - np.mean(z[len(a):])) >= abs(d) - 1e-12
    return c / nrep
feats = [("2 場所計", lambda c: c["w1"] + c["w2"]), ("直前場所の勝ち数", lambda c: c["w2"]), ("2 場所前の勝ち数", lambda c: c["w1"]), ("3 場所前の勝ち数", lambda c: c["w0"]),
         ("直前が優勝", lambda c: int(c["c2"] == "Y")), ("優勝の回数(2 場所)", lambda c: (c["c1"] == "Y") + (c["c2"] == "Y")), ("直前の優勝者との差", lambda c: c["gap"]),
         ("横綱・大関戦の勝率(2 場所)", lambda c: c["topw"] / c["topn"] if c["topn"] else None), ("在位中の横綱の数", lambda c: c["nyok"]), ("皆勤した横綱の数", lambda c: c["nyok_active"]),
         ("大関在位の場所数", lambda c: c["noz"]), ("それ以前の優勝回数", lambda c: c["pastY"])]
for era in ("全期間", "前期", "後期"):
    R = [c for c in band if era == "全期間" or c["era"] == era]
    print(f"-- {era}: 昇進 {sum(c['prom'] for c in R)} / {len(R)}。 項目: 昇進の平均 / 見送りの平均 (並べ替え p)")
    for nm, f in feats:
        a = [f(c) for c in R if c["prom"] and f(c) is not None]; b_ = [f(c) for c in R if not c["prom"] and f(c) is not None]
        if len(a) >= 2 and len(b_) >= 2: print(f"   {nm:22s} {np.mean(a):6.2f} / {np.mean(b_):6.2f}  (p={perm(a, b_):.3f})")
print("-- 在位中の横綱の数 別の 昇進/件数(境界の成績)")
for era in ("前期", "後期"):
    g = collections.defaultdict(lambda: [0, 0])
    for c in band:
        if c["era"] == era: g[min(c["nyok"], 3)][0] += 1; g[min(c["nyok"], 3)][1] += c["prom"]
    print("   " + era + ": " + "、".join(f"横綱 {k}{'人以上' if k == 3 else '人'} {g[k][1]}/{g[k][0]}" for k in sorted(g)))
print("-- 時代による候補の構成の違い(境界の成績の全件)")
for nm, f in feats:
    a = [f(c) for c in band if c["era"] == "前期" and f(c) is not None]; b_ = [f(c) for c in band if c["era"] == "後期" and f(c) is not None]
    print(f"   {nm:22s} 前期 {np.mean(a):6.2f} / 後期 {np.mean(b_):6.2f}  (p={perm(a, b_):.3f})")
# 後期の効果は構成の違いで説明できるか: リッジ回帰に 2 場所計・直前優勝・横綱の数を入れて後期の係数を見る
def fit(X, y, lam):
    X = np.c_[np.ones(len(y)), X]; b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * lam; P[0, 0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); b = b + np.linalg.solve((X.T * (p * (1 - p))) @ X + P, X.T @ (y - p) - P @ b)
    return b
y = np.array([c["prom"] for c in band], float); ids = collections.defaultdict(list)
for k, c in enumerate(band): ids[c["i"]].append(k)
for nm, cols in (("後期のみ", []), ("+ 2 場所計・直前優勝", [0, 1]), ("+ 優勝者との差・横綱大関戦の勝率", [0, 1, 2, 3]), ("+ 横綱の数", [0, 1, 2, 3, 4])):
    Xf = np.array([[c["w1"] + c["w2"] - 26, int(c["c2"] == "Y"), c["gap"], (c["topw"] / c["topn"] if c["topn"] else .5) - .5, c["nyok"] - 2] for c in band], float)
    X = np.c_[Xf[:, cols], [int(c["era"] == "後期") for c in band]] if cols else np.array([[int(c["era"] == "後期")] for c in band], float)
    b = fit(X, y, 0.5); bt = []
    for _ in range(600):
        kk = [k for i in random.choices(list(ids), k=len(ids)) for k in ids[i]]
        if 2 < y[kk].sum() < len(kk) - 2: bt.append(fit(X[kk], y[kk], 0.5)[-1])
    print(f"   後期の係数({nm}): {b[-1]:+.2f} [{np.percentile(bt, 2.5):+.2f}, {np.percentile(bt, 97.5):+.2f}]" + (f"  横綱の数の係数 {b[-2]:+.2f}" if len(cols) == 5 else ""))

# ---- 2 在位全体
print("\n== 2 横綱の在位全体(1960 年以降に昇進し、候補に入る 29 人)")
last = bs[-1]; T = []
for c in C:
    if not c["prom"]: continue
    i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
    act = yb[-1] == last
    w = sum(M[b][i]["w"] for b in yb); l = sum(M[b][i]["l"] for b in yb); ab = sum(M[b][i]["ab"] for b in yb)
    full = sum(M[b][i]["ab"] == 0 and M[b][i]["w"] + M[b][i]["l"] == 15 for b in yb)
    T.append(dict(c, ten=len(yb), act=act, yu=sum(Y.get(b) == i for b in yb), wr=w / max(1, w + l - sum(1 for b in yb for r, o in M[b][i]["rec"] if r == "fusen loss")), abr=ab / (15 * len(yb)), full=full / len(yb), tot=c["w1"] + c["w2"], yy=int(c["c1"] + c["c2"] == "YY")))
print(f"   現役(最終場所の番付に横綱として在位): {sum(t['act'] for t in T)} 人。以下、在位場所数と優勝回数は現役を含めた値と除いた値の両方")
def spear(x, y_):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y_))   # 同順位は簡略(並べ替え検定で p を出す)
    from itertools import groupby
    def rank(v):
        v = np.array(v, float); o = np.argsort(v); r = np.empty(len(v)); k = 0
        while k < len(v):
            j = k
            while j + 1 < len(v) and v[o[j + 1]] == v[o[k]]: j += 1
            r[o[k:j + 1]] = (k + j) / 2; k = j + 1
        return r
    rx, ry = rank(x), rank(y_); rho = np.corrcoef(rx, ry)[0, 1]; c = 0; ry2 = ry.copy()
    for _ in range(20000):
        np.random.shuffle(ry2); c += abs(np.corrcoef(rx, ry2)[0, 1]) >= abs(rho) - 1e-12
    return rho, c / 20000
np.random.seed(3)
outs = [("在位場所数", "ten"), ("横綱での優勝回数", "yu"), ("優勝回数/在位場所", None), ("横綱での勝率(出場した取組)", "wr"), ("休場率(日数)", "abr"), ("皆勤した場所の割合", "full")]
for label, R in (("全員", T), ("引退済みのみ", [t for t in T if not t["act"]])):
    print(f"-- {label}(n={len(R)})")
    for nm, k in outs:
        v = [t["yu"] / t["ten"] for t in R] if k is None else [t[k] for t in R]
        a = [x for x, t in zip(v, R) if t["yy"]]; b_ = [x for x, t in zip(v, R) if not t["yy"]]
        e1 = [x for x, t in zip(v, R) if t["era"] == "前期"]; e2 = [x for x, t in zip(v, R) if t["era"] == "後期"]
        rho, p = spear([t["tot"] for t in R], v)
        print(f"   {nm:22s} 平均 {np.mean(v):6.2f} 中央 {np.median(v):6.2f} | 連続優勝 {np.mean(a):6.2f} / 他 {np.mean(b_):6.2f} (p={perm(a, b_):.3f}) | 前期 {np.mean(e1):6.2f} / 後期 {np.mean(e2):6.2f} (p={perm(e1, e2):.3f}) | 2 場所計との順位相関 {rho:+.2f} (p={p:.3f})")
R = [t for t in T if not t["act"]]
print("-- 在位場所数の分布(引退済み): " + "、".join(f"{lo}〜{hi}: {sum(lo <= t['ten'] <= hi for t in R)} 人" for lo, hi in ((1, 11), (12, 23), (24, 35), (36, 59), (60, 999))))
print("-- 横綱での優勝 0 回: 連続優勝で昇進 %d/%d、他 %d/%d" % (sum(t["yu"] == 0 and t["yy"] for t in R), sum(t["yy"] for t in R), sum(t["yu"] == 0 and not t["yy"] for t in R), sum(not t["yy"] for t in R)))
print("-- 在位 12 場所(2 年)未満: 連続優勝で昇進 %d/%d、他 %d/%d" % (sum(t["ten"] < 12 and t["yy"] for t in R), sum(t["yy"] for t in R), sum(t["ten"] < 12 and not t["yy"] for t in R), sum(not t["yy"] for t in R)))
