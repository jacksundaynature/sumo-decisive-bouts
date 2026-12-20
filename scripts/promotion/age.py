"""昇進時の年齢(version 2): 同じ記録の候補で年齢と昇進の関係、昇進時の年齢とその後。力士名は出さない。
公開の規則: 年齢は 5 人以上の組の平均(小数 1 桁)だけを出す。中央値・最小・最大・個人の値は出さない。どちらかの組が 5 件未満の比較では平均を出さない。
年齢と時代・3 場所計の細かいクロス表、引退者だけの年齢帯別の在位、年齢帯別の少数の事象数は出さない。"""
import os, json, collections, random
import numpy as np
random.seed(21); np.random.seed(21)
H0 = os.path.dirname(os.path.abspath(__file__))
I = {int(k): v for k, v in json.load(open(os.path.join(H0, "..", "..", "rikishi_info.json"))).items()}
def age(i, b):   # 場所 b の月の 15 日時点の満年齢(小数)
    d = I.get(i, {}).get("birthDate")
    if not d: return None
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:10])
    return (b // 100 - y) + (b % 100 - m) / 12 + (15 - dd) / 365.25
def fit(X, y, lam=0.5):
    X = np.c_[np.ones(len(y)), X]; b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * lam; P[0, 0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(np.einsum('ij,j->i', X, b), -30, 30))); b = b + np.linalg.solve(np.einsum('ji,j,jk->ik', X, p * (1 - p), X) + P, np.einsum('ji,j->i', X, y - p) - P @ b)
    return b
def boot(X, y, ids, col, nb=800):
    g = collections.defaultdict(list)
    for k, i in enumerate(ids): g[i].append(k)
    ks = list(g); out = []
    for _ in range(nb):
        kk = [k for i in random.choices(ks, k=len(ks)) for k in g[i]]
        if 2 < y[kk].sum() < len(kk) - 2: out.append(fit(X[kk], y[kk])[col])
    return np.percentile(out, 2.5), np.percentile(out, 97.5), np.mean(np.array(out) < 0)
def perm(a, b_, nrep=20000):
    d = np.mean(a) - np.mean(b_); z = list(a) + list(b_); c = 0
    for _ in range(nrep):
        random.shuffle(z); c += abs(np.mean(z[:len(a)]) - np.mean(z[len(a):])) >= abs(d) - 1e-12
    return c / nrep
# ================= 横綱
exec(open(os.path.join(H0, "yokozuna2.py")).read().split('band = [c for c in C')[0])
random.seed(21)
for c in C: c["age"] = age(c["i"], c["q"])
pat = lambda c: c["c1"] + c["c2"]
P = [c for c in C if c["prom"]]
print("== 横綱")
print(f"昇進 {len(P)} 人の昇進決定時の年齢: 平均 {np.mean([c['age'] for c in P]):.1f}")
for e in ("前期", "後期"): print(f"   {e}: 平均 {np.mean([c['age'] for c in P if c['era']==e]):.1f}(n={sum(c['era']==e for c in P)})")
for lab, sel in (("連続優勝", lambda c: pat(c) == "YY"), ("優勝 1 回", lambda c: pat(c) != "YY" and "Y" in pat(c)), ("優勝なし", lambda c: "Y" not in pat(c))):
    print(f"   {lab}: 平均 {np.mean([c['age'] for c in P if sel(c)]):.1f}(n={sum(sel(c) for c in P)})")
band = [c for c in C if c["w1"] + c["w2"] >= 25 and c["c2"] in "YDJ" and pat(c) != "YY"]
for e in ("全期間", "前期", "後期"):
    R = [c for c in band if e == "全期間" or c["era"] == e]; a = [c["age"] for c in R if c["prom"]]; b_ = [c["age"] for c in R if not c["prom"]]
    pp = perm(a, b_)
    if min(len(a), len(b_)) >= 5: print(f"境界の成績({e}): 昇進 {len(a)} 件の平均年齢 {np.mean(a):.1f} / 見送り {len(b_)} 件 {np.mean(b_):.1f}(並べ替え p={pp:.3f})")
    else: print(f"境界の成績({e}): 昇進 {len(a)} 件 / 見送り {len(b_)} 件(5 件未満の組があるため平均は出さない。並べ替え p={pp:.3f})")
print("   境界の成績・年齢層別の 昇進/件数: " + "、".join(f"{lab} {sum(c['prom'] for c in band if lo <= c['age'] < hi)}/{sum(1 for c in band if lo <= c['age'] < hi)}" for lab, lo, hi in (("25歳未満", 0, 25), ("25-27", 25, 28), ("28-29", 28, 30), ("30歳以上", 30, 99))))
R = [c for c in C if c["w1"] + c["w2"] >= 22]
X = np.array([[c["w1"] + c["w2"] - 26, (c["c1"] == "Y") + (c["c2"] == "Y"), int(c["c2"] == "Y"), (c["c1"] in "DJ") + (c["c2"] in "DJ"), int(c["era"] == "後期"), c["age"] - 27] for c in R], float); y = np.array([c["prom"] for c in R], float)
b = fit(X, y); lo, hi, pn = boot(X, y, [c["i"] for c in R], 6)
print(f"回帰(2 場所計 22 以上の {len(R)} 件、成績・時代を入れたうえでの年齢 1 歳あたり): {b[6]:+.3f} [{lo:+.3f}, {hi:+.3f}](負になる割合 {pn:.2f})")
X2 = np.c_[X, (X[:, 5]) * X[:, 4]]; b2 = fit(X2, y); lo, hi, pn = boot(X2, y, [c["i"] for c in R], 7)
print(f"   年齢×後期 の交互作用: {b2[7]:+.3f} [{lo:+.3f}, {hi:+.3f}]")
Xb = np.array([[c["w1"] + c["w2"] - 26, int(c["c2"] == "Y"), int(c["era"] == "後期"), c["age"] - 27] for c in band], float); yb_ = np.array([c["prom"] for c in band], float)
bb = fit(Xb, yb_); lo, hi, pn = boot(Xb, yb_, [c["i"] for c in band], 4)
print(f"   境界の 47 件だけの回帰での年齢: {bb[4]:+.3f} [{lo:+.3f}, {hi:+.3f}]")
# 候補になるまでの大関在位場所数(version 1 の表 5.1 と同じ量)
print(f"   境界の成績: 大関在位場所数 昇進 {np.mean([c['noz'] for c in band if c['prom']]):.1f} / 見送り {np.mean([c['noz'] for c in band if not c['prom']]):.1f}")
# 予後と年齢
last = bs[-1]; T = []
for c in P:
    i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
    T.append((c["age"], len(yb), sum(Y.get(b) == i for b in yb), yb[-1] == last, age(i, yb[-1])))
print("昇進時の年齢帯別の人数(全 29 人): " + "、".join(f"{lab} {sum(1 for t in T if lo <= t[0] < hi)}" for lab, lo, hi in (("25歳未満", 0, 25), ("25-27", 25, 28), ("28歳以上", 28, 99))) + "(引退者だけの内訳と、年齢帯別の在位・優勝は出さない)")
# ================= 大関
exec(open(os.path.join(H0, "ozeki.py")).read().split('allp = sum(')[0])
random.seed(22)
def era(c): return "1960-79" if c["n"] < 198001 else "1980-99" if c["n"] < 200001 else "2000-11" if c["n"] < 201201 else "2012-"
for c in C: c["age"] = age(c["i"], c["q"])
miss = sum(c["age"] is None for c in C if c["tot"] >= 28); C = [c for c in C if c["age"] is not None]
P = [c for c in C if c["prom"]]
print(f"\n== 大関(3 場所計 28 以上の候補で生年月日の無い件数 {miss})")
print(f"昇進 {len(P)} 人の年齢: 平均 {np.mean([c['age'] for c in P]):.1f}")
for e in ("1960-79", "1980-99", "2000-11", "2012-"): print(f"   {e}: 平均 {np.mean([c['age'] for c in P if era(c)==e]):.1f}(n={sum(era(c)==e for c in P)})")
for lab, sel in (("32 以下", lambda c: c["tot"] <= 32), ("33", lambda c: c["tot"] == 33), ("34 以上", lambda c: c["tot"] >= 34)): print(f"   昇進時 3 場所計 {lab}: 平均年齢 {np.mean([c['age'] for c in P if sel(c)]):.1f}(n={sum(sel(c) for c in P)})")
bd = [c for c in C if 30 <= c["tot"] <= 33 and c["san3"]]
a = [c["age"] for c in bd if c["prom"]]; b_ = [c["age"] for c in bd if not c["prom"]]
print(f"境界(3 場所計 30-33・三役 3 場所): 昇進 {len(a)} 件の平均年齢 {np.mean(a):.1f} / 見送り {len(b_)} 件 {np.mean(b_):.1f}(並べ替え p={perm(a, b_):.3f})")
AG = (("23歳未満", 0, 23), ("23-24", 23, 25), ("25-26", 25, 27), ("27-28", 27, 29), ("29歳以上", 29, 99))
print("   年齢層別の 昇進/件数: " + "、".join(f"{lab} {sum(c['prom'] for c in bd if lo <= c['age'] < hi)}/{sum(1 for c in bd if lo <= c['age'] < hi)}" for lab, lo, hi in AG))
R = [c for c in C if c["tot"] >= 28]
# 縮約した仕様: 3 場所計、直前の勝ち数、三役 3 場所、大関の人数、時代、年齢(§8.3 の最小勝ち数と優勝回数は入れない)
X = np.array([[c["tot"] - 33, c["w"][2] - 11, c["san3"], c["noz"] - 3, era(c) == "1980-99", era(c) == "2000-11", era(c) == "2012-", c["age"] - 25] for c in R], float); y = np.array([c["prom"] for c in R], float)
b = fit(X, y); lo, hi, pn = boot(X, y, [c["i"] for c in R], 8)
print(f"回帰(3 場所計 28 以上の {len(R)} 件、成績・三役・大関の人数・時代を入れたうえでの年齢 1 歳あたり): {b[8]:+.3f} [{lo:+.3f}, {hi:+.3f}](負になる割合 {pn:.2f})")
for lam in (0.1, 2.0): print(f"   罰則 {lam}: {fit(X, y, lam)[8]:+.3f}")
Xq = np.c_[X, (X[:, 7]) ** 2]; print(f"   年齢の 2 乗の項: {fit(Xq, y)[9]:+.3f}")
# それ以前に 3 場所計 28 以上の候補になった回数(5 で打ち切り)
cnt = collections.Counter(); 
for c in sorted(R, key=lambda c: c["q"]): cnt[c["i"]] += 1; c["nth"] = cnt[c["i"]]
X3 = np.c_[X, [min(c["nth"], 6) - 1 for c in R]]; b3 = fit(X3, y); lo, hi, pn = boot(X3, y, [c["i"] for c in R], 9)
print(f"   「3 場所計 28 以上の候補になった回数」を足すと: 年齢 {b3[8]:+.3f}、回数 {b3[9]:+.3f} [{lo:+.3f}, {hi:+.3f}]")
T = []
for c in P:
    i = c["i"]; fut = [b for b in bs[pos[c["n"]]:] if i in M[b]]; ob = []
    for b in fut:
        if M[b][i]["rank"] == "Ozeki": ob.append(b)
        else: break
    T.append((c["age"], len(ob), any(M[b][i]["rank"] == "Yokozuna" for b in fut), np.mean([M[b][i]["w"] for b in ob]), any(i in M[b] and M[b][i]["rank"] not in ("Ozeki", "Yokozuna") for b in bs[pos[c["n"]]:pos[c["n"]] + 12])))
print("昇進時の年齢帯別のその後: " + "、".join(f"{lab}: {sum(1 for t in T if lo <= t[0] < hi)}人 横綱へ {sum(t[2] for t in T if lo <= t[0] < hi)}" for lab, lo, hi in (("23歳未満", 0, 23), ("23-24", 23, 25), ("25-26", 25, 27), ("27歳以上", 27, 99))) + "(年齢帯別の勝ち数・在位・陥落数は出さない)")
