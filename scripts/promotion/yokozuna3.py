"""横綱昇進(version 2): 同じ記録の組で結果が割れた数、時代別の昇進者の 2 場所計、昇進記録の組ごとのその後。力士名は出さない。
公開の規則: 少数の数は k<=2 なら「<=2」、n-k<=2 なら「>=n-2」と表示する(cnt)。中央値は .5 を丸めずに表示する。"""
import os, collections, numpy as np
def cnt(k, n): return f"<=2/{n}" if k <= 2 else f">={n-2}/{n}" if n - k <= 2 else f"{k}/{n}"
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yokozuna2.py")).read().split('band = [c for c in C')[0]
exec(src)
pat = lambda c: c["c1"] + c["c2"]
# 一貫性: 同じ (型, 2 場所計) で結果が割れたセル
for label, key in (("型×2場所計", lambda c: (pat(c), c["w1"] + c["w2"])), ("型×2場所計×時代", lambda c: (pat(c), c["w1"] + c["w2"], c["era"])), ("型×直前勝ち×2場所前勝ち×時代", lambda c: (pat(c), c["w1"], c["w2"], c["era"]))):
    g = collections.defaultdict(list)
    for c in C: g[key(c)].append(c["prom"])
    mixed = {k: v for k, v in g.items() if 0 < sum(v) < len(v)}
    pm = sum(sum(v) for v in mixed.values()); print(f"{label}: 結果が割れたセル {len(mixed)}、そこに入る昇進 {pm}/29、見送り {sum(len(v)-sum(v) for v in mixed.values())}")
# 時代ごとの昇進者の 2 場所計の最小・中央と、その最小以上で見送られた件数
P = [c for c in C if c["prom"]]
for era in ("前期", "後期"):
    Pe = [c for c in P if c["era"] == era]; mn = min(c["w1"] + c["w2"] for c in Pe)
    N = [c for c in C if c["era"] == era and not c["prom"]]
    print(f"{era}: 昇進 {len(Pe)}、昇進者の 2 場所計 最小 {mn}・中央 {np.median([c['w1']+c['w2'] for c in Pe])}。見送りのうち 計が最小以上 {sum(c['w1']+c['w2'] >= mn for c in N)}、計 26 以上 {sum(c['w1']+c['w2'] >= 26 for c in N)}、うち直前優勝 {sum(c['w1']+c['w2'] >= 26 and c['c2']=='Y' for c in N)}")
# 予後: 優勝回数別、計別
last = bs[-1]
def career(c):
    i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
    first6 = bs[pos[c["n"]]:pos[c["n"]] + 6]
    return dict(ten=len(yb), act=yb[-1] == last, yu=sum(Y.get(b) == i for b in yb), w6=np.mean([M[b][i]["w"] if i in M[b] else 0 for b in first6]), y6=sum(Y.get(b) == i for b in first6),
                ab=sum(M[b][i]["ab"] for b in yb) / (15 * len(yb)), w10=np.mean([M[b][i]["w"] >= 10 for b in yb]))
for label, sel in (("連続優勝", lambda c: pat(c) == "YY"), ("優勝 1 回", lambda c: pat(c) != "YY" and "Y" in pat(c)), ("優勝なし", lambda c: "Y" not in pat(c)), ("2 場所計 25 以下", lambda c: c["w1"] + c["w2"] <= 25), ("2 場所計 26-27", lambda c: 26 <= c["w1"] + c["w2"] <= 27), ("2 場所計 28 以上", lambda c: c["w1"] + c["w2"] >= 28)):
    R = [career(c) for c in P if sel(c)]; Rr = [r for r in R if not r["act"]]
    print(f"{label:12s} n={len(R):2d} 昇進後6場所 {np.mean([r['w6'] for r in R]):.1f}勝・優勝{np.mean([r['y6'] for r in R]):.1f}回 | 在位 平均{np.mean([r['ten'] for r in R]):.1f} 中央{np.median([r['ten'] for r in R]):.1f} | 横綱で優勝 平均{np.mean([r['yu'] for r in R]):.2f} 中央{np.median([r['yu'] for r in R]):.1f} | 引退者のうち在位12場所未満 {cnt(sum(r['ten']<12 for r in Rr), len(Rr))} | 10勝以上の場所 {np.mean([r['w10'] for r in R]):.2f} | 休場率 {np.mean([r['ab'] for r in R]):.2f}")
print(f"現役(最終場所に横綱): {sum(career(c)['act'] for c in P)} 人(組別の内訳は出さない)")
