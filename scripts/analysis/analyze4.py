"""幕下の取組も Elo の更新に使い、十両下位の基準の偏りを点検したうえで、昇降の懸かりの傾きを出し直す。"""
import json, glob, math, collections, os, random
random.seed(1)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
def load(divs):
    B = collections.defaultdict(dict)
    for dv in divs:
        for f in sorted(glob.glob(f"{D}/*_{dv}.json")):
            j = json.load(open(f))
            for s in ("east", "west"):
                for r in j.get(s) or []:
                    rec = r.get("record") or []
                    if len(rec) == 15: B[j["bashoId"]][r["rikishiID"]] = (dv, r["rankValue"], r["rank"], [x["result"] for x in rec], [x["opponentID"] for x in rec])
    return B
INIT = {"Makuuchi": 1600.0, "Juryo": 1500.0, "Makushita": 1400.0}
def views(B, K=12):
    bashos = sorted(B); E = {}; V = []
    for bid in bashos:
        R = B[bid]; w = {i: 0 for i in R}; l = {i: 0 for i in R}
        for d in range(15):
            day = [(a, R[a][4][d], R[a][3][d] == "win") for a in R if R[a][3][d] in ("win", "loss") and R[a][4][d] in R and a < R[a][4][d] and R[R[a][4][d]][4][d] == a]
            for a, b, aw in day:
                for x in (a, b):
                    if x not in E: E[x] = INIT[R[x][0]]
                p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400))
                if int(bid) >= 196001:
                    V.append((bid, d + 1, a, b, aw, (w[a], l[a]), (w[b], l[b]), p)); V.append((bid, d + 1, b, a, not aw, (w[b], l[b]), (w[a], l[a]), 1 - p))
                E[a] += K * (aw - p); E[b] -= K * (aw - p)
            for a in R:
                if R[a][3][d] in ("win", "fusen win"): w[a] += 1
                elif R[a][3][d] in ("loss", "fusen loss"): l[a] += 1
    return V
def ci(rows, f=lambda r: r[4] - r[7], nb=1000):
    if not rows: return "n=0"
    g = collections.defaultdict(list)
    for r in rows: g[r[0]].append(f(r))
    ks = list(g); m = 100 * sum(map(sum, g.values())) / len(rows); bs = []
    for _ in range(nb):
        s = n = 0
        for k in random.choices(ks, k=len(ks)): s += sum(g[k]); n += len(g[k])
        bs.append(100 * s / n)
    bs.sort(); return f"n={len(rows):5d} 差 {m:+5.1f}pt [{bs[int(.025*nb)]:+.1f}, {bs[int(.975*nb)]:+.1f}]"
B3 = load(("Makuuchi", "Juryo", "Makushita")); B2 = load(("Makuuchi", "Juryo"))
V3 = views(B3); V2 = views(B2)
sek = lambda B, v: B[v[0]][v[2]][0] != "Makushita" and B[v[0]][v[3]][0] != "Makushita"
def positions(B):
    pb = {}; pt = {}
    for bid in B:
        for dv in ("Makuuchi", "Juryo", "Makushita"):
            ids = sorted((i for i in B[bid] if B[bid][i][0] == dv), key=lambda i: B[bid][i][1])
            for k, i in enumerate(ids): pt[(bid, i)] = k; pb[(bid, i)] = len(ids) - 1 - k
    return pb, pt
pb, pt = positions(B3)
print("== 基準の偏りの点検(1〜14 日目、双方とも 7 勝でも 7 敗でもない、関取どうし)==")
for lab, V, B in (("幕下なしの Elo", V2, B2), ("幕下込みの Elo", V3, B3)):
    base = [v for v in V if v[1] <= 14 and sek(B, v) and 7 not in v[5] and 7 not in v[6]]
    print(" ", lab)
    print("   十両の下から 4 半枚以内・8 敗以上  ", ci([v for v in base if B[v[0]][v[2]][0] == "Juryo" and pb[(v[0], v[2])] < 4 and v[5][1] >= 8]))
    print("   十両の下から 4 半枚以内・8 勝以上  ", ci([v for v in base if B[v[0]][v[2]][0] == "Juryo" and pb[(v[0], v[2])] < 4 and v[5][0] >= 8]))
    print("   十両の下から 4 半枚以内・全部      ", ci([v for v in base if B[v[0]][v[2]][0] == "Juryo" and pb[(v[0], v[2])] < 4]))
    print("   前頭の下から 4 半枚以内・8 敗以上  ", ci([v for v in base if B[v[0]][v[2]][2].startswith("Maegashira") and pb[(v[0], v[2])] < 4 and v[5][1] >= 8]))
    print("   十両の上から 4 半枚以内・8 勝以上  ", ci([v for v in base if B[v[0]][v[2]][0] == "Juryo" and pt[(v[0], v[2])] < 4 and v[5][0] >= 8]))
    print("   千秋楽 7-7 対 7-7 以外(参考)      ", ci([v for v in V if v[1] == 15 and sek(B, v) and v[5] == (7, 7) and v[6] != (7, 7)]))
# ---- 昇降の確率: 頻度表(位置は 1 枚単位、隣の位置を重み 0.5 で平滑化、自分の観測は除く)
B = B3; V = V3; bashos = sorted(B); nxt = dict(zip(bashos, bashos[1:]))
def WL(res): return sum(x in ("win", "fusen win") for x in res)
EV = {"a": ("Juryo", pb, lambda N: N is None or N[0] == "Makushita"),
      "b": ("Makuuchi", pb, lambda N: N is None or N[0] != "Makuuchi"),
      "c": ("Juryo", pt, lambda N: N is not None and N[0] == "Makuuchi")}
ERA = lambda bid: 0 if int(bid) <= 201101 else 1
TAB = {}; OWN = {}
for ev, (dv, pos, out) in EV.items():
    for bid in bashos:
        if bid not in nxt or int(bid) < 196001: continue
        for i, (d_, rv, rk, res, opp) in B[bid].items():
            if d_ != dv or (ev == "b" and not rk.startswith("Maegashira")): continue
            o = out(B[nxt[bid]].get(i)); key = (ev, ERA(bid), pos[(bid, i)] // 2, WL(res))
            c_ = TAB.setdefault(key, [0, 0]); c_[0] += 1; c_[1] += o; OWN[(ev, bid, i)] = (key, o)
def Pr(ev, bid, i, W, pooled=False):
    dv, pos, _ = EV[ev]; x = pos[(bid, i)] // 2; n = k = 0.0
    for e in ((0, 1) if pooled else (ERA(bid),)):
        for dx, wt in ((0, 1), (-1, .5), (1, .5)):
            a, b = TAB.get((ev, e, x + dx, W), (0, 0)); n += wt * a; k += wt * b
    own = OWN.get((ev, bid, i))
    if own and own[0][2] == x and own[0][3] == W: n -= 1; k -= own[1]
    return (k + 0.5) / (n + 1) if n > 0 else None
def stakes(bid, i, w, pooled=False):
    dv, rv, rk, _, _ = B[bid][i]; out = {}
    for ev in (("a", "c") if dv == "Juryo" else ("b",) if rk.startswith("Maegashira") else ()):
        p1, p0 = Pr(ev, bid, i, w + 1, pooled), Pr(ev, bid, i, w, pooled)
        if p1 is not None and p0 is not None: out[ev] = abs(p1 - p0)
    return out
def slope(rows, nb=1000):
    g = collections.defaultdict(list)
    for bid, s, y in rows: g[bid].append((s, y))
    def fit(ks):
        n = sx = sy = sxx = sxy = 0
        for k in ks:
            for s, y in g[k]: n += 1; sx += s; sy += y; sxx += s * s; sxy += s * y
        return 100 * (n * sxy - sx * sy) / (n * sxx - sx * sx)
    ks = list(g); m = fit(ks); bs = sorted(fit(random.choices(ks, k=len(ks))) for _ in range(nb))
    return f"n={len(rows):5d} 傾き {m:+5.1f}pt [{bs[int(.025*nb)]:+.1f}, {bs[int(.975*nb)]:+.1f}]"
for pooled in (False, True):
    print(f"\n== 千秋楽、焦点≠7-7、関取どうし、相手≠7-7、相手の懸かり<0.2。確率表は{'全期間で 1 つ' if pooled else '時代別'} ==")
    S = []
    for v in V:
        if v[1] != 15 or not sek(B, v) or v[5] == (7, 7) or v[6] == (7, 7) or v[0] not in nxt: continue
        so = stakes(v[0], v[3], v[6][0], pooled)
        if max(so.values(), default=0) >= .2: continue
        sf = stakes(v[0], v[2], v[5][0], pooled)
        if sf: S.append((v, sf))
    for ev, nm in (("a", "十両→幕下"), ("b", "幕内→十両"), ("c", "十両→幕内"), ("max", "3 事象の最大")):
        get = (lambda sf: max(sf.values())) if ev == "max" else (lambda sf: sf.get(ev))
        for lab, e in (("全期間", lambda b: True), ("〜2011/01", lambda b: int(b) <= 201101), ("2011/05〜", lambda b: int(b) > 201101)):
            rows = [(v, get(sf)) for v, sf in S if get(sf) is not None and e(v[0])]
            print(f" {nm} {lab}: ", slope([(v[0], s, v[4] - v[7]) for v, s in rows]),
                  "| 懸かり<0.05:", ci([v for v, s in rows if s < .05], nb=400), "| ≥0.4:", ci([v for v, s in rows if s >= .4], nb=400))
