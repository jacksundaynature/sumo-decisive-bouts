"""大関昇進の目安(三役で 3 場所 33 勝): 関脇・小結の直前 3 場所の成績と昇進、時代差、昇進後の成績。力士名は出さない。"""
import json, glob, os, collections, random
import numpy as np
random.seed(13); np.random.seed(13); H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
WIN = ("win", "fusen win"); LOS = ("loss", "fusen loss")
M = {}
for f in sorted(glob.glob(f"{H}/data/*_Makuuchi.json")):
    j = json.load(open(f)); b = int(os.path.basename(f)[:6]); M[b] = {}
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = r.get("record") or []
            M[b][r["rikishiID"]] = dict(rank=r["rank"].split()[0], w=sum(x["result"] in WIN for x in rec), l=sum(x["result"] in LOS for x in rec), ab=sum(x["result"] in ("absent", "fusen loss") for x in rec))
bs = [b for b in sorted(M) if M[b]]; pos = {b: k for k, b in enumerate(bs)}
Y = {}
for f in glob.glob(f"{H}/data_basho/*.json"):
    j = json.load(open(f)); y = [x["rikishiId"] for x in (j.get("yusho") or []) if x["type"] == "Makuuchi"]
    if len(y) == 1: Y[int(os.path.basename(f)[:6])] = y[0]
SAN = ("Sekiwake", "Komusubi")
C = []; ret = 0
for k in range(2, len(bs) - 1):
    a, p, q, n = bs[k - 2], bs[k - 1], bs[k], bs[k + 1]
    if q < 196001: continue
    for i, v in M[q].items():
        if v["rank"] not in SAN or i not in M[n] or i not in M[p] or i not in M[a]: continue
        was_oz = any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs[:k])
        if was_oz: ret += int(M[n][i]["rank"] == "Ozeki"); continue      # 大関経験者(特例の復帰を含む)は別扱い
        C.append(dict(q=q, n=n, i=i, w=(M[a][i]["w"], M[p][i]["w"], v["w"]), tot=M[a][i]["w"] + M[p][i]["w"] + v["w"], rk=(M[a][i]["rank"], M[p][i]["rank"], v["rank"]),
                      prom=int(M[n][i]["rank"] == "Ozeki"), noz=sum(x["rank"] == "Ozeki" for x in M[q].values()), yq=int(Y.get(q) == i),
                      ny=sum(Y.get(b) == i for b in (a, p, q)), san3=int(M[a][i]["rank"] in SAN and M[p][i]["rank"] in SAN), minw=min(M[a][i]["w"], M[p][i]["w"], v["w"])))
allp = sum(1 for q, n in zip(bs, bs[1:]) if q >= 196001 for i, v in M[n].items() if v["rank"] == "Ozeki" and i in M[q] and M[q][i]["rank"] not in ("Ozeki", "Yokozuna"))
print(f"== 1 候補(関脇・小結、直前 3 場所とも幕内、大関経験なし、翌場所在籍): {len(C)} 件、昇進 {sum(c['prom'] for c in C)}。大関経験者の再昇進 {ret}。1960 年以降に大関・横綱以外から大関になった総数 {allp}")
print("   昇進した候補の直前場所の地位:", dict(collections.Counter(c["rk"][2] for c in C if c["prom"])), " 3 場所とも三役:", sum(c["san3"] for c in C if c["prom"]))
def era(c): return "1960-79" if c["n"] < 198001 else "1980-99" if c["n"] < 200001 else "2000-11" if c["n"] < 201201 else "2012-"
print("-- 3 場所計 別の 昇進/件数(全期間 | 時代別)")
E = ["1960-79", "1980-99", "2000-11", "2012-"]
for t in range(28, 40):
    R = [c for c in C if c["tot"] == t]
    if R: print(f"   計 {t}: {sum(c['prom'] for c in R):2d}/{len(R):3d} | " + "  ".join(f"{e} {sum(c['prom'] for c in R if era(c)==e)}/{sum(1 for c in R if era(c)==e)}" for e in E))
hi = [c for c in C if c["tot"] >= 33]; lo = [c for c in C if c["tot"] <= 32]
print(f"-- 33 勝以上: {sum(c['prom'] for c in hi)}/{len(hi)} 昇進。32 勝以下での昇進 {sum(c['prom'] for c in lo)} 件(内訳 計: {dict(collections.Counter(c['tot'] for c in lo if c['prom']))})")
print("-- 33 勝以上で見送り の内訳: 3 場所とも三役でない %d、直前場所 1 桁勝ち %d、3 場所のどれかが 1 桁 %d、全 %d" % (sum(1 for c in hi if not c["prom"] and not c["san3"]), sum(1 for c in hi if not c["prom"] and c["w"][2] < 10), sum(1 for c in hi if not c["prom"] and c["minw"] < 10), sum(1 for c in hi if not c["prom"])))
for e in E:
    R = [c for c in C if era(c) == e]; P = [c for c in R if c["prom"]]
    print(f"   {e}: 昇進 {len(P)}、昇進者の 3 場所計 平均 {np.mean([c['tot'] for c in P]):.1f} 最小 {min(c['tot'] for c in P)}、32 以下の昇進 {sum(c['tot']<=32 for c in P)}、33 以上の見送り {sum(1 for c in R if c['tot']>=33 and not c['prom'])}/{sum(1 for c in R if c['tot']>=33)}")
# ---- 回帰
def fit(X, y, lam=0.5):
    X = np.c_[np.ones(len(y)), X]; b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * lam; P[0, 0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); b = b + np.linalg.solve((X.T * (p * (1 - p))) @ X + P, X.T @ (y - p) - P @ b)
    return b
R = [c for c in C if c["tot"] >= 28]
names = ["3 場所計(33 からの差)", "直前場所の勝ち数(11 からの差)", "3 場所とも三役", "3 場所の最少勝ち(8 からの差)", "3 場所内の優勝回数", "大関の人数(3 からの差)", "1980-99", "2000-11", "2012-"]
X = np.array([[c["tot"] - 33, c["w"][2] - 11, c["san3"], c["minw"] - 8, c["ny"], c["noz"] - 3, era(c) == "1980-99", era(c) == "2000-11", era(c) == "2012-"] for c in R], float)
y = np.array([c["prom"] for c in R], float); b = fit(X, y); ids = collections.defaultdict(list)
for k, c in enumerate(R): ids[c["i"]].append(k)
bt = np.array([fit(X[kk], y[kk]) for kk in ([k for i in random.choices(list(ids), k=len(ids)) for k in ids[i]] for _ in range(600))])
print(f"\n== 2 ロジスティック回帰(3 場所計 28 以上の {len(R)} 件、昇進 {int(y.sum())}。リッジ 0.5、区間は力士単位の再標本化)")
for nm, v, col in zip(["切片"] + names, b, bt.T): print(f"   {nm:26s} {v:+.2f} [{np.percentile(col, 2.5):+.2f}, {np.percentile(col, 97.5):+.2f}]")
pr = 1 / (1 + np.exp(-(np.c_[np.ones(len(y)), X] @ b)))
print(f"   予測 0.5 を境にした当てはめ: 正 {int(((pr >= .5) == (y == 1)).sum())}/{len(y)}、昇進の見逃し {int(((pr < .5) & (y == 1)).sum())}、見送りの誤り {int(((pr >= .5) & (y == 0)).sum())}")
print(f"   「33 勝以上なら昇進」という規則だけの当てはめ: 正 {sum((c['tot'] >= 33) == bool(c['prom']) for c in R)}/{len(R)}")
print("-- 大関の人数 別(3 場所計 31〜33): " + "、".join(f"{k}{'人以上' if k == 4 else '人以下' if k == 1 else '人'} {sum(c['prom'] for c in C if 31 <= c['tot'] <= 33 and min(max(c['noz'],1),4) == k)}/{sum(1 for c in C if 31 <= c['tot'] <= 33 and min(max(c['noz'],1),4) == k)}" for k in (1, 2, 3, 4)))
# ---- 昇進後
def perm(a, b_, nrep=20000):
    d = np.mean(a) - np.mean(b_); z = list(a) + list(b_); c = 0
    for _ in range(nrep):
        random.shuffle(z); c += abs(np.mean(z[:len(a)]) - np.mean(z[len(a):])) >= abs(d) - 1e-12
    return c / nrep
def after(c, k=6):
    j0 = pos[c["n"]]; B = bs[j0:j0 + k]
    if len(B) < k: return None
    return [M[b][c["i"]]["w"] if c["i"] in M[b] else 0 for b in B]
print("\n== 3 昇進後 6 場所(昇進場所から)。幕内にいない場所は 0 勝")
P = [c for c in C if c["prom"] and after(c)]
def desc(R, label):
    W = [np.mean(after(c)) for c in R]; mk = np.mean([sum(x < 8 for x in after(c)) for c in R])
    # 大関としての帰結
    kad = []; yk = 0; dem = 0
    for c in R:
        j0 = pos[c["n"]]; fut = [M[b][c["i"]]["rank"] for b in bs[j0:] if c["i"] in M[b]]
        yk += "Yokozuna" in fut; dem += any(r not in ("Ozeki", "Yokozuna") for r in fut[:12])
    print(f"   {label:26s} n={len(R):3d} 平均勝ち数 {np.mean(W):5.2f}、負け越し/休場の場所 {mk:.2f}/6、2 年以内に陥落 {dem}/{len(R)}、のちに横綱 {yk}/{len(R)}")
    return W
desc(P, "昇進(全)"); a = desc([c for c in P if c["tot"] >= 34], "昇進: 3 場所計 34 以上"); b_ = desc([c for c in P if c["tot"] == 33], "昇進: 計 33"); c_ = desc([c for c in P if c["tot"] <= 32], "昇進: 計 32 以下")
print(f"   34 以上 − 32 以下: {np.mean(a) - np.mean(c_):+.2f} (p={perm(a, c_):.3f})、 33 以上 − 32 以下: {np.mean(a + b_) - np.mean(c_):+.2f} (p={perm(a + b_, c_):.3f})")
for e in E: desc([c for c in P if era(c) == e], "昇進: " + e)
nb = [c for c in C if 31 <= c["tot"] <= 33 and c["w"][2] >= 10 and after(c)]
wp = desc([c for c in nb if c["prom"]], "境界(計31-33・直前10+): 昇進"); wn = desc([c for c in nb if not c["prom"]], "境界: 見送り")
print(f"   境界の 昇進 − 見送り: {np.mean(wp) - np.mean(wn):+.2f} (p={perm(wp, wn):.3f})。見送りのうち、のちに大関になった力士の割合は上の表の外で: {sum(1 for c in nb if not c['prom'] and any(c['i'] in M[b] and M[b][c['i']]['rank'] in ('Ozeki','Yokozuna') for b in bs[pos[c['n']]:]))}/{sum(1 for c in nb if not c['prom'])}")
tot = [c["tot"] for c in P]; W = [np.mean(after(c)) for c in P]
def rank(v):
    v = np.array(v, float); o = np.argsort(v); r = np.empty(len(v)); k = 0
    while k < len(v):
        j = k
        while j + 1 < len(v) and v[o[j + 1]] == v[o[k]]: j += 1
        r[o[k:j + 1]] = (k + j) / 2; k = j + 1
    return r
rx, ry = rank(tot), rank(W); rho = np.corrcoef(rx, ry)[0, 1]; cnt = 0; r2 = ry.copy()
for _ in range(20000): np.random.shuffle(r2); cnt += abs(np.corrcoef(rx, r2)[0, 1]) >= abs(rho) - 1e-12
print(f"   昇進者: 3 場所計 と 昇進後 6 場所の平均勝ち数 の順位相関 {rho:+.2f} (p={cnt/20000:.3f})、直前 3 場所の平均からの落差 {np.mean(W) - np.mean(tot)/3:+.2f}")
