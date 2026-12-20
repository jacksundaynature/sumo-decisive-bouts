"""相撲の「懸かった一番」の勝率を、平常時の実力(Elo)から期待される勝率と比べる。"""
import json, glob, math, collections, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
# ---- 読み込み: basho -> rikishi -> (division, rankValue, rank, [result x15], [opp x15])
B = collections.defaultdict(dict)
for f in sorted(glob.glob(D + "/*.json")):
    if "Makushita" in os.path.basename(f): continue   # this script uses Makuuchi and Juryo only
    j = json.load(open(f)); bid = j["bashoId"]; div = j["division"]
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = r.get("record") or []
            if len(rec) != 15: continue
            B[bid][r["rikishiID"]] = (div, r["rankValue"], r["rank"],
                                      [x["result"] for x in rec], [x["opponentID"] for x in rec])
bashos = sorted(B)
# ---- 取組の列(日付順)。各取組は ID の小さい側から 1 回だけ数える
def bouts():
    for bid in bashos:
        R = B[bid]
        w = {i: 0 for i in R}; l = {i: 0 for i in R}
        for d in range(15):
            day = []
            for a, (div, rv, rk, res, opp) in R.items():
                b = opp[d]
                if res[d] not in ("win", "loss") or b not in R or a > b: continue
                if R[b][4][d] != a: continue
                day.append((a, b, res[d] == "win"))
            for a, b, aw in day:
                yield bid, d + 1, a, b, aw, (w[a], l[a]), (w[b], l[b])
            # 不戦勝敗も星には数える
            for a, (div, rv, rk, res, opp) in R.items():
                if res[d] in ("win", "fusen win"): w[a] += 1
                elif res[d] in ("loss", "fusen loss"): l[a] += 1
ALL = list(bouts())
# ---- Elo。K は全取組の対数損失で選ぶ
def run_elo(K, out=None):
    E = {}; ll = 0.0; n = 0; last = {}
    for bid, d, a, b, aw, ra, rb in ALL:
        for x in (a, b):
            if x not in E: E[x] = 1500.0 if B[bid][x][0] == "Juryo" else 1600.0
        p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400))
        if int(bid) >= 196001:
            ll -= math.log(p if aw else 1 - p); n += 1
        if out is not None: out.append(p)
        E[a] += K * (aw - p); E[b] -= K * (aw - p)
    return ll / n
best = min((run_elo(K), K) for K in (8, 12, 16, 20, 24, 28, 32))
K = best[1]; P = []; run_elo(K, P)
print(f"取組数 {len(ALL)}  場所数 {len(bashos)} ({bashos[0]}〜{bashos[-1]})  Elo K={K} 対数損失 {best[0]:.4f}")
# Elo の較正
cal = collections.defaultdict(lambda: [0, 0, 0.0])
for (bid, d, a, b, aw, ra, rb), p in zip(ALL, P):
    for q, w_ in ((p, aw), (1 - p, not aw)):
        k = min(int(q * 10), 9); cal[k][0] += 1; cal[k][1] += w_; cal[k][2] += q
print("較正(予測の区間: 実測 / 予測):", "  ".join(f"{k/10:.1f}:{cal[k][1]/cal[k][0]:.3f}/{cal[k][2]/cal[k][0]:.3f}" for k in sorted(cal)))
# ---- 焦点力士の視点に直す: (bid, day, focal, opp, win, rec_f, rec_o, p)
V = []
for (bid, d, a, b, aw, ra, rb), p in zip(ALL, P):
    V.append((bid, d, a, b, aw, ra, rb, p)); V.append((bid, d, b, a, not aw, rb, ra, 1 - p))
def stat(rows, label):
    n = len(rows)
    if n == 0: print(f"{label:42s} n=0"); return
    w = sum(r[4] for r in rows); e = sum(r[7] for r in rows)
    var = sum(r[7] * (1 - r[7]) for r in rows)
    z = (w - e) / math.sqrt(var) if var > 0 else 0
    print(f"{label:42s} n={n:5d}  実測 {w/n:.3f}  期待 {e/n:.3f}  差 {100*(w-e)/n:+5.1f}pt  z={z:+.1f}")
    return n, w / n, e / n, z
def era(bid):
    y = int(bid[:4])
    return "1960-79" if y < 1980 else "1980-99" if y < 2000 else "2000-10" if int(bid) <= 201101 else "2011-26"
ERAS = ["1960-79", "1980-99", "2000-10", "2011-26"]
V = [v for v in V if int(v[0]) >= 196001]
div = lambda v: B[v[0]][v[2]][0]
print("\n== 1. 千秋楽 7勝7敗 の力士(相手の星別)==")
for o in [(8, 6), (9, 5), (6, 8), (5, 9), (10, 4), (4, 10)]:
    stat([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] == o], f"7-7 対 {o[0]}-{o[1]}")
stat([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7)], "7-7 対 7-7以外 全体")
stat([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6][0] >= 8], "7-7 対 勝ち越し済み")
stat([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6][1] >= 8], "7-7 対 負け越し済み")
print("\n== 2. 同じ条件を時代別(7-7 対 7-7以外)==")
for e in ERAS:
    for dv in ("Makuuchi", "Juryo"):
        stat([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7) and era(v[0]) == e and div(v) == dv], f"{e} {dv}")
print("\n== 3. 年別に細かく(2005 以降、5 場所... 2 年ごと)==")
for y in range(2001, 2027, 2):
    stat([v for v in V if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7) and y <= int(v[0][:4]) < y + 2 and not (y == 2011 and v[0] == "201101")], f"{y}-{y+1}")
print("\n== 4. 千秋楽以外: 勝てば勝ち越し(7勝)/ 負ければ負け越し(7敗)の一番 ==")
for d in range(10, 16):
    stat([v for v in V if v[1] == d and v[5][0] == 7 and v[5][1] < 7 and v[6][0] != 7 and v[6][1] != 7], f"{d}日目 7勝(負けても後がある) 相手は無関係")
for d in range(10, 16):
    stat([v for v in V if v[1] == d and v[5][1] == 7 and v[5][0] < 7 and v[6][0] != 7 and v[6][1] != 7], f"{d}日目 7敗(勝っても後が要る) 相手は無関係")
print("\n== 5. 対照: 千秋楽の 8-6(勝ち越し済み)と 6-8(負け越し済み)、相手も決着済み ==")
dec = lambda r: r[0] >= 8 or r[1] >= 8
stat([v for v in V if v[1] == 15 and v[5] == (8, 6) and dec(v[6])], "8-6 対 決着済み")
stat([v for v in V if v[1] == 15 and v[5] == (6, 8) and dec(v[6])], "6-8 対 決着済み")
print("\n== 6. 地位別: 千秋楽 7-7 対 7-7以外 ==")
def rk(v):
    d_, rv, name, _, _ = B[v[0]][v[2]]
    if d_ == "Juryo":
        n = int(name.split()[1]); return "十両 1-4" if n <= 4 else "十両 5-9" if n <= 9 else "十両 10以下(幕下落ち圏)"
    t = name.split()[0]
    if t in ("Yokozuna",): return "横綱"
    if t == "Ozeki": return "大関"
    if t in ("Sekiwake", "Komusubi"): return "関脇・小結"
    n = int(name.split()[1]); return "前頭 1-5" if n <= 5 else "前頭 6-11" if n <= 11 else "前頭 12以下(十両落ち圏)"
for e in (None, "pre", "post"):
    print(" --", {None: "全期間", "pre": "〜2011年1月", "post": "2011年5月〜"}[e])
    g = collections.defaultdict(list)
    for v in V:
        if v[1] == 15 and v[5] == (7, 7) and v[6] != (7, 7):
            if e == "pre" and int(v[0]) > 201101: continue
            if e == "post" and int(v[0]) <= 201101: continue
            g[rk(v)].append(v)
    for k in ["大関", "関脇・小結", "前頭 1-5", "前頭 6-11", "前頭 12以下(十両落ち圏)", "十両 1-4", "十両 5-9", "十両 10以下(幕下落ち圏)"]:
        stat(g[k], k)
print("\n== 7. 借りを返すか: 千秋楽 7-7 で勝った力士が、同じ相手との次の対戦(どちらも懸かっていない一番)==")
idx = collections.defaultdict(list)
for i, v in enumerate(V): idx[(v[2], v[3])].append(i)
def crit(v): return v[5][0] == 7 or v[5][1] == 7 or v[6][0] == 7 or v[6][1] == 7
for e, lab in ((lambda b: True, "全期間"), (lambda b: int(b) <= 201101, "〜2011年1月"), (lambda b: int(b) > 201101, "2011年5月〜")):
    nxt_w, nxt_l, nxt2 = [], [], []
    for i, v in enumerate(V):
        if v[1] == 15 and v[5] == (7, 7) and v[6][0] >= 8 and e(v[0]):
            later = [V[k] for k in idx[(v[2], v[3])] if k > i and not crit(V[k])]
            if later: (nxt_w if v[4] else nxt_l).append(later[0])
            if len(later) > 1 and v[4]: nxt2.append(later[1])
    stat(nxt_w, f"{lab} 勝った後の次戦")
    stat(nxt_l, f"{lab} 負けた後の次戦")
    stat(nxt2, f"{lab} 勝った後の次々戦")
print("\n== 8. 最終成績の分布(15 日皆勤、幕内+十両)==")
for lab, cond in (("〜2011年1月", lambda b: 196001 <= int(b) <= 201101), ("2011年5月〜", lambda b: int(b) > 201101)):
    c = collections.Counter()
    for bid in bashos:
        if not cond(bid): continue
        for i, (dv, rv, name, res, opp) in B[bid].items():
            if all(x in ("win", "loss") for x in res): c[res.count("win")] += 1
    tot = sum(c.values())
    print(lab, "n=%d" % tot, " ".join(f"{k}勝:{100*c[k]/tot:.1f}%" for k in range(4, 12)), f" 8勝/7勝 = {c[8]/c[7]:.2f}")
