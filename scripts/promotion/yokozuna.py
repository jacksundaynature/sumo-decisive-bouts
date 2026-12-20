"""横綱昇進の基準: 大関の直前 2 場所の成績と昇進の有無、時代差、昇進後・見送り後の成績、綱取りの場所の勝率。
力士名は出さない。データ: data/(番付と星取)、data_basho/(場所ごとの優勝者)。"""
import json, glob, math, collections, os, random
import numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis", "analyze4.py")).read().split('B3 = load(')[0])
random.seed(7)
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
WIN = ("win", "fusen win"); LOS = ("loss", "fusen loss")
# ---- 幕内の場所別成績
M = {}
for f in sorted(glob.glob(f"{H}/data/*_Makuuchi.json")):
    j = json.load(open(f)); b = int(os.path.basename(f)[:6]); M[b] = {}
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = r.get("record") or []
            w = sum(x["result"] in WIN for x in rec); l = sum(x["result"] in LOS for x in rec)
            ab = sum(x["result"] in ("absent", "fusen loss") for x in rec)
            M[b][r["rikishiID"]] = dict(rank=r["rank"].split()[0], w=w, l=l, ab=ab)
bs = [b for b in sorted(M) if M[b]]
Y = {}
for f in glob.glob(f"{H}/data_basho/*.json"):
    j = json.load(open(f)); y = [x["rikishiId"] for x in (j.get("yusho") or []) if x["type"] == "Makuuchi"]
    if len(y) == 1: Y[int(os.path.basename(f)[:6])] = y[0]
print(f"場所 {len(bs)}、優勝者の分かる場所 {sum(b in Y for b in bs)}(無い場所: {[b for b in bs if b not in Y]})")
bad = [b for b in bs if b in Y and (Y[b] not in M[b] or M[b][Y[b]]['w'] != max(v['w'] for v in M[b].values()))]
print("優勝者が最多勝でない/番付にいない場所:", bad)

def cat(b, i):
    """Y 優勝 / D 優勝同点(最多勝だが優勝でない) / J 次点(優勝者と 1 差、または優勝者以外で最多) / X その他"""
    best = max(v["w"] for v in M[b].values()); w = M[b][i]["w"]
    if Y.get(b) == i: return "Y"
    if w == best: return "D"
    others = sorted((v["w"] for k, v in M[b].items() if k != Y.get(b)), reverse=True)
    if w == others[0]: return "J"
    return "X"

# ---- 候補: 場所 q で大関、その前の場所 p も大関、次の場所 n の番付に載っている
C = []
for p, q, n in zip(bs, bs[1:], bs[2:]):
    if q < 196001 or p not in Y or q not in Y: continue
    for i, v in M[q].items():
        if v["rank"] == "Ozeki" and i in M[p] and M[p][i]["rank"] == "Ozeki" and i in M[n]:
            C.append(dict(q=q, n=n, i=i, w1=M[p][i]["w"], w2=v["w"], c1=cat(p, i), c2=cat(q, i), prom=int(M[n][i]["rank"] == "Yokozuna")))
allprom = sum(1 for q, n in zip(bs, bs[1:]) if q >= 196001 for i, v in M[n].items() if v["rank"] == "Yokozuna" and i in M[q] and M[q][i]["rank"] == "Ozeki")
print(f"\n== 1 候補(大関 2 場所連続・翌場所の番付に在籍): {len(C)} 件、うち昇進 {sum(c['prom'] for c in C)}(1960 年以降の昇進は全部で {allprom})")

def tab(rows, key, title, minrow=None):
    print(title); g = collections.defaultdict(lambda: [0, 0])
    for c in rows: g[key(c)][0] += 1; g[key(c)][1] += c["prom"]
    for k in sorted(g):
        if minrow is None or minrow(k): print(f"   {str(k):28s} {g[k][1]:3d} / {g[k][0]:4d}")
pat = lambda c: c["c1"] + c["c2"]
tab(C, pat, "-- 型(2 場所前・直前。Y 優勝 D 同点 J 次点 X 他)別の 昇進 / 件数")
tab([c for c in C if c["w1"] + c["w2"] >= 24], lambda c: (pat(c), c["w1"] + c["w2"]), "-- 型 × 2 場所計(24 勝以上)")
print("-- 「2 場所連続優勝」(YY):", sum(c["prom"] for c in C if pat(c) == "YY"), "/", sum(1 for c in C if pat(c) == "YY"))
print("-- 昇進した候補の型:", dict(collections.Counter(pat(c) for c in C if c["prom"])))

# ---- 2 時代差(1987 年 11 月場所後の昇進までを前期、以後を後期)
ERA = lambda c: "〜1987" if c["n"] <= 198801 else "1988〜"
print("\n== 2 時代差")
for e in ("〜1987", "1988〜"):
    R = [c for c in C if ERA(c) == e]
    print(f" {e}: 候補 {len(R)}、昇進 {sum(c['prom'] for c in R)}、うち YY 以外の昇進 {sum(c['prom'] for c in R if pat(c) != 'YY')}")
    tab(R, lambda c: ("YY" if pat(c) == "YY" else "直前優勝(YY 以外)" if c["c2"] == "Y" else "直前 同点/次点" if c["c2"] in "DJ" else "直前 その他", "計26+" if c["w1"] + c["w2"] >= 26 else "計24-25" if c["w1"] + c["w2"] >= 24 else "計23-"), "", lambda k: k[1] != "計23-")
# 同じ成績帯(直前優勝で YY 以外、2 場所計 25 以上)での昇進率の差と並べ替え検定
def band(c): return c["c2"] == "Y" and pat(c) != "YY" and c["w1"] + c["w2"] >= 25
for name, bd in (("直前優勝・YY 以外・計25以上", band), ("直前が同点/次点・計25以上", lambda c: c["c2"] in "DJ" and c["w1"] + c["w2"] >= 25)):
    A = [c["prom"] for c in C if bd(c) and ERA(c) == "〜1987"]; Bq = [c["prom"] for c in C if bd(c) and ERA(c) == "1988〜"]
    if A and Bq:
        d = sum(A) / len(A) - sum(Bq) / len(Bq); allv = A + Bq; cnt = 0
        for _ in range(20000):
            random.shuffle(allv); cnt += abs(sum(allv[:len(A)]) / len(A) - sum(allv[len(A):]) / len(Bq)) >= abs(d) - 1e-12
        print(f" {name}: 前期 {sum(A)}/{len(A)}、後期 {sum(Bq)}/{len(Bq)}、差 {100*d:+.0f}pt、並べ替え検定 p={cnt/20000:.3f}")

# ---- ロジスティック回帰(リッジ罰則 0.5、切片は罰則なし): 計・優勝回数・直前優勝・後期
def fit(X, y, lam=0.5):
    X = np.c_[np.ones(len(y)), X]; b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * lam; P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b)); g = X.T @ (y - p) - P @ b; Hh = (X.T * (p * (1 - p))) @ X + P; b = b + np.linalg.solve(Hh, g)
    return b
R = [c for c in C if c["w1"] + c["w2"] >= 22]
F = lambda c: [c["w1"] + c["w2"] - 26, (c["c1"] == "Y") + (c["c2"] == "Y"), int(c["c2"] == "Y"), (c["c1"] in "DJ") + (c["c2"] in "DJ"), int(ERA(c) == "1988〜")]
X = np.array([F(c) for c in R], float); y = np.array([c["prom"] for c in R], float); b = fit(X, y)
qs = sorted(set(c["q"] for c in R)); idx = collections.defaultdict(list)
for k, c in enumerate(R): idx[c["i"]].append(k)   # 力士単位で再標本化
ids = list(idx); bsb = []
for _ in range(600):
    kk = [k for i in random.choices(ids, k=len(ids)) for k in idx[i]]
    if y[kk].sum() < 5: continue
    bsb.append(fit(X[kk], y[kk]))
bsb = np.array(bsb)
print(f"\n== 3 ロジスティック回帰(2 場所計 22 以上の {len(R)} 件、昇進 {int(y.sum())}。リッジ 0.5、区間は力士単位の再標本化)")
for nm, v, col in zip(["切片", "2 場所計(26 からの差、1 勝あたり)", "優勝回数", "直前場所が優勝", "同点・次点の回数", "後期(1988〜)"], b, bsb.T):
    print(f"   {nm:24s} {v:+.2f}  [{np.percentile(col,2.5):+.2f}, {np.percentile(col,97.5):+.2f}]")
pr = 1 / (1 + np.exp(-(np.c_[np.ones(len(y)), X] @ b)))
print(f"   当てはめ: 予測 0.5 以上で昇進と読むと 正 {int(((pr>=.5)==(y==1)).sum())}/{len(y)}、昇進の見逃し {int(((pr<.5)&(y==1)).sum())}、非昇進の誤り {int(((pr>=.5)&(y==0)).sum())}")
for e in (0, 1):
    print("   予測確率の例(" + ("後期" if e else "前期") + "): " + "、".join(f"{lab} {1/(1+math.exp(-(b @ np.array([1]+v+[e])))):.2f}" for lab, v in (("優勝14+優勝14", [2, 2, 1, 0]), ("次点13+優勝14", [1, 1, 1, 1]), ("優勝13+次点13", [0, 1, 0, 1]), ("次点12+優勝13", [-1, 1, 1, 1]), ("次点13+次点13", [0, 0, 0, 2]), ("他11+優勝13", [-2, 1, 1, 0]))))

# ---- 4 昇進後 / 見送り後の 6 場所
def after(i, n, k=6):
    j0 = bs.index(n); out = []
    for b in bs[j0:j0 + k]:
        if i in M[b]: out.append((M[b][i]["w"], M[b][i]["ab"], M[b][i]["l"]))
        else: out.append(None)   # 引退など
    return out
def summ(rows, label):
    W = []; A = []; ret = 0; k10 = 0; n = 0; yy = 0
    for c in rows:
        a = after(c["i"], c["n"]); pres = [x for x in a if x is not None]
        if len(a) < 6: continue
        n += 1; ret += len(pres) < 6
        W.append(sum(x[0] for x in pres) / 6); A.append(sum(x[1] for x in pres) / max(1, len(pres)))
        k10 += sum(x[0] >= 10 for x in pres)
        j0 = bs.index(c["n"]); yy += sum(Y.get(b) == c["i"] for b in bs[j0:j0 + 6])
    if n: print(f"   {label:34s} n={n:3d} 6 場所の平均勝ち数 {np.mean(W):5.2f}(sd {np.std(W):.2f})、休場日/場所 {np.mean(A):.2f}、10 勝以上 {k10/(6*n):.2f}、優勝 {yy/(6*n):.2f}/場所、6 場所内に番付から消えた {ret}")
    return W
print("\n== 4 その後の 6 場所(昇進場所/見送り後の最初の場所から)。番付にいない場所は 0 勝として平均")
P = [c for c in C if c["prom"]]
summ(P, "昇進(全)"); w_yy = summ([c for c in P if pat(c) == "YY"], "昇進: 2 場所連続優勝"); w_ny = summ([c for c in P if pat(c) != "YY"], "昇進: それ以外")
summ([c for c in P if ERA(c) == "〜1987"], "昇進: 前期"); summ([c for c in P if ERA(c) == "1988〜"], "昇進: 後期")
near = lambda c: c["w1"] + c["w2"] >= 25 and (c["c2"] in "YDJ")
w_p = summ([c for c in C if near(c) and c["prom"] and pat(c) != "YY"], "境界(計25+・直前 Y/D/J・YY 以外): 昇進"); w_n = summ([c for c in C if near(c) and not c["prom"]], "境界: 見送り")
def perm(a, b_, nrep=20000):
    d = np.mean(a) - np.mean(b_); z = list(a) + list(b_); c = 0
    for _ in range(nrep):
        random.shuffle(z); c += abs(np.mean(z[:len(a)]) - np.mean(z[len(a):])) >= abs(d) - 1e-12
    return d, c / nrep
if w_yy and w_ny: print("   連続優勝 − それ以外(平均勝ち数): %+.2f、並べ替え p=%.3f" % perm(w_yy, w_ny))
if w_p and w_n: print("   境界の 昇進 − 見送り(平均勝ち数): %+.2f、並べ替え p=%.3f" % perm(w_p, w_n))
# 昇進前 2 場所の平均との落差(平均への回帰の大きさ)
d_ = [np.mean([x[0] for x in after(c["i"], c["n"]) if x is not None] or [0]) - (c["w1"] + c["w2"]) / 2 for c in P if len(after(c["i"], c["n"])) == 6]
d2 = [np.mean([x[0] for x in after(c["i"], c["n"]) if x is not None] or [0]) - (c["w1"] + c["w2"]) / 2 for c in C if near(c) and not c["prom"] and len(after(c["i"], c["n"])) == 6]
print(f"   直前 2 場所の平均からの落差(出場した場所の平均勝ち数): 昇進 {np.mean(d_):+.2f}、境界の見送り {np.mean(d2):+.2f}")

# ---- 5 綱取りの場所の勝率(Elo 基準)
B2 = load(("Makuuchi", "Juryo")); V = views(B2)
rk = {(int(b), i): v[2].split()[0] for b, R_ in B2.items() for i, v in R_.items()}
prevb = dict(zip(bs[1:], bs))
def tsuna(b, i):   # 今場所大関・前場所も大関で、前場所が優勝/同点/次点
    p = prevb.get(b)
    if p is None or p not in Y or rk.get((b, i)) != "Ozeki" or i not in M[p] or M[p][i]["rank"] != "Ozeki": return None
    return cat(p, i)
G = collections.defaultdict(list)
for r in V:
    b = int(r[0])
    if rk.get((b, r[2])) != "Ozeki": continue
    t = tsuna(b, r[2]); G["大関の全取組"].append(r)
    if t == "Y": G["前場所優勝の大関(綱取りの場所)"].append(r)
    elif t in ("D", "J"): G["前場所 同点/次点の大関"].append(r)
    elif t == "X": G["前場所その他の大関"].append(r)
    if t == "Y":
        G["  綱取り: 前半(1〜8 日目)" if r[1] <= 8 else "  綱取り: 後半(9〜15 日目)"].append(r)
        G["  綱取り: 〜1987" if b <= 198711 else "  綱取り: 1988〜"].append(r)
        if r[5][1] <= 2 and r[1] >= 10: G["  綱取り: 10 日目以降で 2 敗以内"].append(r)
        if r[5][1] >= 3: G["  綱取り: 3 敗以上になった後"].append(r)
print("\n== 5 綱取りの場所の勝率(実測 − Elo 期待、場所単位の再標本化)")
for k, v in G.items(): print(f"   {k:34s} {ci(v)}  実測 {100*sum(r[4] for r in v)/len(v):.1f}%")
# 前場所優勝の力士は Elo が追いつかず過小評価になりやすい: 大関以外で前場所優勝だった力士の翌場所を対照に
ctrl = [r for r in V if prevb.get(int(r[0])) in Y and Y[prevb[int(r[0])]] == r[2] and rk.get((int(r[0]), r[2])) == "Yokozuna"]
print(f"   {'対照: 前場所優勝の横綱':34s} {ci(ctrl)}")
# 3 敗以上になった後の落ち込みは「場所内の不調を選んでいる」だけかもしれない: 同じ条件の対照
c3 = [r for r in ctrl if r[5][1] >= 3]
oz3 = [r for r in V if rk.get((int(r[0]), r[2])) == "Ozeki" and tsuna(int(r[0]), r[2]) in ("D", "J") and r[5][1] >= 3]
ozx = [r for r in V if rk.get((int(r[0]), r[2])) == "Ozeki" and tsuna(int(r[0]), r[2]) == "X" and r[5][1] >= 3 and r[5][0] >= 2 * r[5][1]]
print(f"   {'対照: 前場所優勝の横綱、3 敗以上の後':34s} {ci(c3)}")
print(f"   {'対照: 前場所 同点/次点の大関、3 敗以上の後':34s} {ci(oz3)}")
G2 = [r for r in V if rk.get((int(r[0]), r[2])) == "Ozeki" and tsuna(int(r[0]), r[2]) == "Y" and r[5][1] >= 3]
print(f"   綱取り 3 敗以上の後: 取組前の星の中央値 {sorted(r[5] for r in G2)[len(G2)//2]}、対照(横綱) {sorted(r[5] for r in c3)[len(c3)//2]}")
