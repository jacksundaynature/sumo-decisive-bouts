"""大関昇進(version 2): 同じ記録の組で結果が割れた数、時代別の昇進者の 3 場所計、昇進時の 3 場所計の組ごとのその後。力士名は出さない。
公開の規則: 少数の数は k<=2 なら「<=2」、n-k<=2 なら「>=n-2」と表示する(cnt)。少数のセルは合算する。中央値は .5 を丸めずに表示する。"""
import os, collections, numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ozeki.py")).read().split('allp = sum(')[0])
last = bs[-1]
def era(c): return "1960-79" if c["n"] < 198001 else "1980-99" if c["n"] < 200001 else "2000-11" if c["n"] < 201201 else "2012-"
E = ["1960-79", "1980-99", "2000-11", "2012-"]
def cnt(k, n): return f"<=2/{n}" if k <= 2 else f">={n-2}/{n}" if n - k <= 2 else f"{k}/{n}"
print(f"候補 {len(C)}、昇進 {sum(c['prom'] for c in C)}")
print("== 1 一貫性")
for label, key in (("3 場所計", lambda c: (c["tot"],)), ("3 場所計×三役3場所", lambda c: (c["tot"], c["san3"])), ("3 場所計×三役3場所×時代", lambda c: (c["tot"], c["san3"], era(c))), ("3 場所それぞれの勝ち数×三役3場所×時代", lambda c: (c["w"], c["san3"], era(c)))):
    g = collections.defaultdict(list)
    for c in C: g[key(c)].append(c["prom"])
    mixed = {k: v for k, v in g.items() if 0 < sum(v) < len(v)}
    print(f"   {label}: 結果が割れた組 {len(mixed)}、そこに入る昇進 {sum(sum(v) for v in mixed.values())}/67、見送り {sum(len(v)-sum(v) for v in mixed.values())}")
for e in E:
    Pe = [c for c in C if c["prom"] and era(c) == e]; N = [c for c in C if not c["prom"] and era(c) == e]; mn = min(c["tot"] for c in Pe)
    print(f"   {e}: 昇進 {len(Pe)}、3 場所計 最小 {mn}・中央 {np.median([c['tot'] for c in Pe]):.1f}。見送りのうち 計が最小以上 {sum(c['tot']>=mn for c in N)}")
print(f"   33 以上・三役 3 場所で見送り: 全期間で {sum(c['tot']>=33 and c['san3'] and not c['prom'] for c in C)} 件(時代別は出さない)")
s3 = [c for c in C if c["san3"]]
print("   三役 3 場所の候補に限った 3 場所計別の 昇進/件数: " + "、".join(f"{t}: {sum(c['prom'] for c in s3 if c['tot']==t)}/{sum(1 for c in s3 if c['tot']==t)}" for t in range(28, 34)) + f"、34 以上: {sum(c['prom'] for c in s3 if c['tot']>=34)}/{sum(1 for c in s3 if c['tot']>=34)}")
n3 = [c for c in C if not c["san3"]]
print(f"   三役 3 場所でない候補: 33 以上 {sum(c['prom'] for c in n3 if c['tot']>=33)}/{sum(1 for c in n3 if c['tot']>=33)}、32 以下の昇進 {sum(c['prom'] for c in n3 if c['tot']<=32)}")
print("\n== 2 昇進時の 3 場所計 別のその後")
P = [c for c in C if c["prom"]]
def career(c):
    i = c["i"]; fut = [b for b in bs[pos[c["n"]]:] if i in M[b]]
    ob = []                                   # 最初の大関在位(横綱昇進か陥落まで)
    for b in fut:
        if M[b][i]["rank"] == "Ozeki": ob.append(b)
        else: break
    end = M[fut[len(ob)]][i]["rank"] if len(ob) < len(fut) else ("現役" if ob and ob[-1] == last else "引退")
    f6 = bs[pos[c["n"]]:pos[c["n"]] + 6]
    kad = sum(1 for a, b in zip(ob, ob[1:]) if M[a][i]["w"] < 8)
    ww = sum(1 for b in ob for r in [M[b][i]] for _ in range(r["w"])); 
    return dict(ten=len(ob), yok=any(M[b][i]["rank"] == "Yokozuna" for b in fut), end=end, w6=np.mean([M[b][i]["w"] if i in M[b] else 0 for b in f6]),
                yu=sum(Y.get(b) == i for b in ob), mk=np.mean([M[b][i]["w"] < 8 for b in ob]), w10=np.mean([M[b][i]["w"] >= 10 for b in ob]), kad=kad,
                dem12=any(i in M[b] and M[b][i]["rank"] not in ("Ozeki", "Yokozuna") for b in bs[pos[c["n"]]:pos[c["n"]] + 12]), act=(end == "現役"), mw=np.mean([M[b][i]["w"] for b in ob]))
groups = (("31 以下", lambda c: c["tot"] <= 31), ("32", lambda c: c["tot"] == 32), ("33", lambda c: c["tot"] == 33), ("34", lambda c: c["tot"] == 34), ("35 以上", lambda c: c["tot"] >= 35))
for label, sel in groups:
    R = [career(c) for c in P if sel(c)]
    print(f"   {label:6s} n={len(R):2d} 昇進後6場所 {np.mean([r['w6'] for r in R]):.1f}勝 | 最初の大関在位 中央{np.median([r['ten'] for r in R]):.1f} 平均{np.mean([r['ten'] for r in R]):.1f} | 最初の在位での平均 {np.mean([r['mw'] for r in R]):.2f}勝、10勝以上の場所 {np.mean([r['w10'] for r in R]):.2f}、負け越し/休場の場所 {np.mean([r['mk'] for r in R]):.2f} | 最初の在位での優勝 平均{np.mean([r['yu'] for r in R]):.2f} | 横綱へ {cnt(sum(r['yok'] for r in R), len(R))} | n..n+11 に陥落 {cnt(sum(r['dem12'] for r in R), len(R))}")
print(f"   最初の大関在位が最終場所でも続いている: 全体で {sum(career(c)['act'] for c in P)} 人(組別の内訳は出さない)")
print("   (3 場所計と時代の組み合わせ)")
for label, sel in (("32 以下", lambda c: c["tot"] <= 32), ("33 以上", lambda c: c["tot"] >= 33)):
    for e2, es in (("1960-79", ("1960-79",)), ("1980-", ("1980-99", "2000-11", "2012-"))):
        R = [career(c) for c in P if sel(c) and era(c) in es]
        if R: print(f"   {label} {e2}: n={len(R):2d} 6場所 {np.mean([r['w6'] for r in R]):.1f}勝、最初の在位での平均 {np.mean([r['mw'] for r in R]):.2f}勝、横綱へ {cnt(sum(r['yok'] for r in R), len(R))}、n..n+11 に陥落 {cnt(sum(r['dem12'] for r in R), len(R))}")
print("\n== 3 最初の大関在位の区間別(その時点でまだ大関の力士だけ。勝ち数は力士・場所で合算): 人数 / 1 場所あたりの勝ち数 / 優勝の割合 / 負け越し・休場の割合")
for label, sel in (("32 以下", lambda c: c["tot"] <= 32), ("33", lambda c: c["tot"] == 33), ("34 以上", lambda c: c["tot"] >= 34)):
    out = []
    for lo, hi in ((0, 6), (6, 12), (12, 18), (18, 999)):
        W = []; yu = 0; who = set()
        for c in P:
            if not sel(c): continue
            i = c["i"]; ob = []
            for b in [b for b in bs[pos[c["n"]]:] if i in M[b]]:
                if M[b][i]["rank"] == "Ozeki": ob.append(b)
                else: break
            for b in ob[lo:hi]: who.add(i); W.append(M[b][i]["w"]); yu += Y.get(b) == i
        out.append(f"{len(who)}人 {np.mean(W):.1f}勝 優勝{yu/len(W):.2f} 負越{np.mean([w < 8 for w in W]):.2f}" if len(who) >= 3 else "(3 人未満)")
    print(f"   {label:6s} 1-6場所目: {out[0]} | 7-12: {out[1]} | 13-18: {out[2]} | 19場所目以降: {out[3]}")
print("\n== 4 同じ成績で見送られた力士のその後")
for label, sel in (("3 場所計 30-32・三役3場所・直前10勝以上", lambda c: 30 <= c["tot"] <= 32 and c["san3"] and c["w"][2] >= 10), ("3 場所計 33 以上", lambda c: c["tot"] >= 33)):
    N = [c for c in C if sel(c) and not c["prom"]]; ids = set(c["i"] for c in N)
    later = set(i for i in ids if any(i in M[b] and M[b][i]["rank"] in ("Ozeki", "Yokozuna") for b in bs))
    print(f"   {label}: 見送り {len(N)} 件・{len(ids)} 人、うち後に大関 {cnt(len(later), len(ids))} 人。同じ条件での昇進 {sum(c['prom'] for c in C if sel(c))} 件")
