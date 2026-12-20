"""幕下を加えた分析: 十両の対幕下戦、十両・幕下の入れ替えが懸かった一番、幕下の 3勝3敗。"""
import json, glob, math, collections, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
B = collections.defaultdict(dict)
for f in sorted(glob.glob(D + "/*.json")):
    j = json.load(open(f)); bid = j["bashoId"]; dv = j["division"]
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = r.get("record") or []
            if len(rec) != 15: continue
            B[bid][r["rikishiID"]] = (dv, r["rankValue"], r["rank"], [x["result"] for x in rec], [x["opponentID"] for x in rec])
bashos = sorted(B); nxt = {a: b for a, b in zip(bashos, bashos[1:])}
def WL(res): return sum(x in ("win", "fusen win") for x in res), sum(x in ("loss", "fusen loss") for x in res)
ALL = []
for bid in bashos:
    R = B[bid]; w = {i: 0 for i in R}; l = {i: 0 for i in R}
    for d in range(15):
        for a, (dv, rv, rk, res, opp) in R.items():
            b = opp[d]
            if res[d] in ("win", "loss") and b in R and a < b and R[b][4][d] == a:
                ALL.append((bid, d + 1, a, b, res[d] == "win", (w[a], l[a]), (w[b], l[b])))
        for a, (dv, rv, rk, res, opp) in R.items():
            if res[d] in ("win", "fusen win"): w[a] += 1
            elif res[d] in ("loss", "fusen loss"): l[a] += 1
INIT = {"Makuuchi": 1600.0, "Juryo": 1500.0, "Makushita": 1400.0}
def elo(K):
    E = {}; out = []; ll = 0; n = 0
    for bid, d, a, b, aw, ra, rb in ALL:
        for x in (a, b):
            if x not in E: E[x] = INIT[B[bid][x][0]]
        p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400)); out.append(p)
        if int(bid) >= 196001: ll -= math.log(p if aw else 1 - p); n += 1
        E[a] += K * (aw - p); E[b] -= K * (aw - p)
    return ll / n, out
best = min((elo(K)[0], K) for K in (8, 12, 16, 20, 24)); K = best[1]; P_ = elo(K)[1]
print(f"取組数 {len(ALL)}(幕下込み) Elo K={K} 対数損失 {best[0]:.4f}")
V = []
for (bid, d, a, b, aw, ra, rb), p in zip(ALL, P_):
    if int(bid) >= 196001:
        V.append((bid, d, a, b, aw, ra, rb, p)); V.append((bid, d, b, a, not aw, rb, ra, 1 - p))
def stat(rows, label):
    n = len(rows)
    if n == 0: print(f"{label:50s} n=0"); return
    w = sum(r[4] for r in rows); e = sum(r[7] for r in rows); var = sum(r[7] * (1 - r[7]) for r in rows)
    print(f"{label:50s} n={n:5d}  実測 {w/n:.3f}  期待 {e/n:.3f}  差 {100*(w-e)/n:+5.1f}pt  z={(w-e)/math.sqrt(var):+.1f}")
dvf = lambda v: B[v[0]][v[2]][0]; dvo = lambda v: B[v[0]][v[3]][0]
PRE = lambda v: int(v[0]) <= 201101; POST = lambda v: int(v[0]) > 201101; ANY = lambda v: True
print("\n== 1. 千秋楽 7-7 の十両力士(相手は 7-7 以外。幕下の相手を含む)==")
for lab, e in (("全期間", ANY), ("〜2011年1月", PRE), ("2011年5月〜", POST)):
    base = [v for v in V if v[1] == 15 and v[5] == (7, 7) and dvf(v) == "Juryo" and e(v)]
    stat([v for v in base if dvo(v) != "Makushita" and v[6] != (7, 7)], f"{lab} 相手が関取")
    stat([v for v in base if dvo(v) == "Makushita"], f"{lab} 相手が幕下")
    stat([v for v in base if dvo(v) == "Makushita" and v[6][0] >= 4], f"{lab}   うち相手が勝ち越し済み(4 勝以上)")
    stat([v for v in base if dvo(v) == "Makushita" and v[6] == (3, 3)], f"{lab}   うち相手が 3-3")
    stat([v for v in base if dvo(v) == "Makushita" and v[6][1] >= 4], f"{lab}   うち相手が負け越し済み")
print("\n== 2. 幕下: 3勝3敗で迎えた 7 番目(相手の星別)と対照 ==")
ms = [v for v in V if dvf(v) == "Makushita"]
for lab, e in (("全期間", ANY), ("〜2011年1月", PRE), ("2011年5月〜", POST)):
    stat([v for v in ms if v[5] == (3, 3) and e(v)], f"{lab} 3-3 の全取組(参考: 相手も 3-3 が大半)")
    stat([v for v in ms if v[5] == (3, 3) and dvo(v) == "Makushita" and v[6] != (3, 3) and e(v)], f"{lab} 3-3 対 幕下の 3-3 以外")
    stat([v for v in ms if v[5] == (3, 3) and dvo(v) == "Juryo" and e(v)], f"{lab} 3-3 対 十両")
c = collections.Counter((v[6] if dvo(v) == "Makushita" else "十両") for v in ms if v[5] == (3, 3)); print("3-3 の幕下力士の相手の星:", c.most_common(8))
# ---- 昇降の確率(頻度表+ロジスティック事前)
pos_bot = {}; pos_top = {}
for bid in bashos:
    for dv in ("Makuuchi", "Juryo", "Makushita"):
        ids = sorted((i for i in B[bid] if B[bid][i][0] == dv), key=lambda i: B[bid][i][1])
        for k, i in enumerate(ids): pos_top[(bid, i)] = k / 2; pos_bot[(bid, i)] = (len(ids) - 1 - k) / 2
T = {}
def build(name, dv, posf, outcome, cap):
    t = collections.defaultdict(lambda: [0, 0]); n = k = 0
    for bid in bashos:
        if bid not in nxt or int(bid) < 196001: continue
        for i, (d_, rv, rk, res, opp) in B[bid].items():
            if d_ != dv or posf[(bid, i)] > cap: continue
            W, L = WL(res); o = outcome(B[nxt[bid]].get(i)); c_ = t[(int(posf[(bid, i)]), W)]; c_[0] += 1; c_[1] += o; n += 1; k += o
    T[name] = (t, posf, cap); print(f"[{name}] n={n} 発生率 {k/n:.3f}")
build("十両→幕下", "Juryo", pos_bot, lambda N: N is None or N[0] == "Makushita", 99)
build("幕下→十両", "Makushita", pos_top, lambda N: N is not None and N[0] in ("Juryo", "Makuuchi"), 15)
def P(name, bid, i, W):
    t, posf, cap = T[name]; x = posf[(bid, i)]
    if x > cap: return 0.0
    n, k = t.get((int(x), W), (0, 0))
    # 近傍(勝ち数 ±1)を弱い事前分布にする
    n2 = k2 = 0
    for dw in (-1, 1):
        a, b = t.get((int(x), W + dw), (0, 0)); n2 += a; k2 += b
    prior = k2 / n2 if n2 else 0.5
    return (k + 1 * prior) / (n + 1)
def stake(v_bid, i, rec, day):
    dv = B[v_bid][i][0]; w, l = rec
    if dv == "Juryo": nm = "十両→幕下"; rem = 15 - day
    elif dv == "Makushita": nm = "幕下→十両"; rem = max(0, 7 - (w + l) - 1)
    else: return 0.0
    EP = lambda w0: sum(math.comb(rem, k) / 2 ** rem * P(nm, v_bid, i, w0 + k) for k in range(rem + 1))
    return abs(EP(w + 1) - EP(w))
BINS = [(0, .05), (.05, .2), (.2, .4), (.4, .6), (.6, 1.01)]
print("\n== 3. 十両と幕下の直接対決(13〜15 日目)。十両側から見た勝率 ==")
cross = [(v, stake(v[0], v[2], v[5], v[1]), stake(v[0], v[3], v[6], v[1])) for v in V if v[1] >= 13 and dvf(v) == "Juryo" and dvo(v) == "Makushita"]
stat([c[0] for c in cross], "直接対決 全体")
for lab, e in (("全期間", ANY), ("〜2011年1月", PRE), ("2011年5月〜", POST)):
    print(" --", lab)
    stat([v for v, sj, sm in cross if e(v) and sj >= .4 and sm < .2], "十両側だけ懸かり大(陥落 0.4 以上、幕下側 0.2 未満)")
    stat([v for v, sj, sm in cross if e(v) and sj < .2 and sm >= .4], "幕下側だけ懸かり大(昇進 0.4 以上、十両側 0.2 未満)")
    stat([v for v, sj, sm in cross if e(v) and sj >= .4 and sm >= .4], "双方とも懸かり大")
    stat([v for v, sj, sm in cross if e(v) and sj < .2 and sm < .2], "双方とも懸かり小")
print("\n== 4. 千秋楽、7-7 でない十両力士。陥落の懸かり別(相手は関取で 7-7 でなく懸かり 0.2 未満、または幕下で懸かり 0.2 未満)==")
for lab, e in (("全期間", ANY), ("〜2011年1月", PRE), ("2011年5月〜", POST)):
    print(" --", lab); g = collections.defaultdict(list)
    for v in V:
        if v[1] != 15 or dvf(v) != "Juryo" or v[5] == (7, 7) or not e(v): continue
        if v[6] == (7, 7) and dvo(v) != "Makushita": continue
        if dvo(v) == "Makushita" and v[6] == (3, 3): continue
        if stake(v[0], v[3], v[6], 15) >= .2: continue
        s = stake(v[0], v[2], v[5], 15)
        for lo, hi in BINS:
            if lo <= s < hi: g[lo].append(v)
    for lo, hi in BINS: stat(g[lo], f"懸かり {lo:.2f}〜{min(hi,1):.2f}")
print("\n== 5. 幕下上位(15 枚目以内)、十両昇進の懸かり別。3-3 を除く。相手は幕下で懸かり 0.2 未満 ==")
g = collections.defaultdict(list)
for v in ms:
    if v[5] == (3, 3) or dvo(v) != "Makushita" or v[6] == (3, 3) or pos_top[(v[0], v[2])] > 15: continue
    if stake(v[0], v[3], v[6], v[1]) >= .2: continue
    s = stake(v[0], v[2], v[5], v[1])
    for lo, hi in BINS:
        if lo <= s < hi: g[lo].append(v)
for lo, hi in BINS: stat(g[lo], f"懸かり {lo:.2f}〜{min(hi,1):.2f}")
