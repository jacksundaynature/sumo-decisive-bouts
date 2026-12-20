"""昇降が懸かった一番(懸かりの大きさを過去の番付の動きから推定)と、カド番・大関取りの切り出し。"""
import json, glob, math, collections, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
B = collections.defaultdict(dict)
for f in sorted(glob.glob(D + "/*.json")):
    if "Makushita" in os.path.basename(f): continue   # this script uses Makuuchi and Juryo only
    j = json.load(open(f)); bid = j["bashoId"]; dv = j["division"]
    for s in ("east", "west"):
        for r in j.get(s) or []:
            rec = r.get("record") or []
            if len(rec) != 15: continue
            B[bid][r["rikishiID"]] = (dv, r["rankValue"], r["rank"], [x["result"] for x in rec], [x["opponentID"] for x in rec])
bashos = sorted(B); nxt = {a: b for a, b in zip(bashos, bashos[1:])}; prv = {b: a for a, b in nxt.items()}
def WL(res): return sum(x in ("win", "fusen win") for x in res), sum(x in ("loss", "fusen loss") for x in res)
# ---- 取組と Elo(K=12、analyze.py と同じ)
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
E = {}; V = []
for bid, d, a, b, aw, ra, rb in ALL:
    for x in (a, b):
        if x not in E: E[x] = 1500.0 if B[bid][x][0] == "Juryo" else 1600.0
    p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400))
    if int(bid) >= 196001:
        V.append((bid, d, a, b, aw, ra, rb, p)); V.append((bid, d, b, a, not aw, rb, ra, 1 - p))
    E[a] += 12 * (aw - p); E[b] -= 12 * (aw - p)
def stat(rows, label):
    n = len(rows)
    if n == 0: print(f"{label:46s} n=0"); return
    w = sum(r[4] for r in rows); e = sum(r[7] for r in rows); var = sum(r[7] * (1 - r[7]) for r in rows)
    print(f"{label:46s} n={n:5d}  実測 {w/n:.3f}  期待 {e/n:.3f}  差 {100*(w-e)/n:+5.1f}pt  z={(w-e)/math.sqrt(var):+.1f}")
# ---- 番付上の位置と翌場所の地位
pos_bot = {}; pos_top = {}
for bid in bashos:
    for dv in ("Makuuchi", "Juryo"):
        ids = sorted((i for i in B[bid] if B[bid][i][0] == dv), key=lambda i: B[bid][i][1])
        for k, i in enumerate(ids):
            pos_top[(bid, i)] = k / 2; pos_bot[(bid, i)] = (len(ids) - 1 - k) / 2
def logit_fit(X, y, it=30):
    k = len(X[0]); b = [0.0] * k
    for _ in range(it):
        g = [0.0] * k; H = [[1e-6 * (i == j) for j in range(k)] for i in range(k)]
        for x, t in zip(X, y):
            p = 1 / (1 + math.exp(-max(-30, min(30, sum(bi * xi for bi, xi in zip(b, x))))))
            for i in range(k):
                g[i] += (t - p) * x[i]
                for j in range(k): H[i][j] += p * (1 - p) * x[i] * x[j]
        # 解く H d = g
        M = [H[i] + [g[i]] for i in range(k)]
        for i in range(k):
            pv = M[i][i]; M[i] = [v / pv for v in M[i]]
            for j in range(k):
                if j != i: M[j] = [vj - M[j][i] * vi for vj, vi in zip(M[j], M[i])]
        b = [bi + M[i][k] for i, bi in enumerate(b)]
    return b
def sig(b, x): return 1 / (1 + math.exp(-max(-30, min(30, sum(bi * xi for bi, xi in zip(b, x))))))
models = {}; tables = {}
def build(name, dv, posf, outcome, cond=lambda bid, i: True):
    X = []; y = []
    for bid in bashos:
        if bid not in nxt or int(bid) < 196001: continue
        for i, (d_, rv, rk, res, opp) in B[bid].items():
            if d_ != dv or not cond(bid, i): continue
            W, L = WL(res); N = B[nxt[bid]].get(i)
            X.append([1.0, W, posf[(bid, i)], W * posf[(bid, i)] / 10]); y.append(outcome(N))
    b = logit_fit(X, y); models[name] = (b, posf)
    # 実測の頻度表(位置は 1 枚単位、上限 14)。ロジスティックの予測を重み 2 の事前分布にして平滑化
    T = collections.defaultdict(lambda: [0, 0])
    for x, t in zip(X, y):
        c_ = T[(min(int(x[2]), 14), int(x[1]))]; c_[0] += 1; c_[1] += t
    tables[name] = T
    X2 = X
    # 較正
    c = collections.defaultdict(lambda: [0, 0, 0.0])
    for x, t in zip(X, y):
        n_, k_ = T[(min(int(x[2]), 14), int(x[1]))]; p = (k_ + 2 * sig(b, x)) / (n_ + 2); k = min(int(p * 5), 4); c[k][0] += 1; c[k][1] += t; c[k][2] += p
    print(f"[{name}] n={len(y)} 発生率 {sum(y)/len(y):.3f}  較正:", " ".join(f"{c[k][1]/c[k][0]:.2f}/{c[k][2]/c[k][0]:.2f}(n={c[k][0]})" for k in sorted(c)))
build("十両→幕下(陥落)", "Juryo", pos_bot, lambda N: N is None)
build("幕内→十両(陥落)", "Makuuchi", pos_bot, lambda N: N is None or N[0] == "Juryo", lambda bid, i: B[bid][i][2].startswith("Maegashira"))
build("十両→幕内(昇進)", "Juryo", pos_top, lambda N: N is not None and N[0] == "Makuuchi")
def P(name, bid, i, W):
    b, posf = models[name]; x = posf[(bid, i)]; p0 = sig(b, [1.0, W, x, W * x / 10])
    n, k = tables[name].get((min(int(x), 14), int(W)), (0, 0))
    return (k + 2 * p0) / (n + 2)
def stake(bid, i, w, day):
    """day 日目の取組前に w 勝の力士について、この一番の勝敗で昇降の確率がどれだけ変わるか(残りは五分と仮定)"""
    dv, rv, rk, _, _ = B[bid][i]; out = {}
    names = ["十両→幕下(陥落)", "十両→幕内(昇進)"] if dv == "Juryo" else (["幕内→十両(陥落)"] if rk.startswith("Maegashira") else [])
    rem = 15 - day
    for nm in names:
        def EP(w0): return sum(math.comb(rem, k) / 2 ** rem * P(nm, bid, i, w0 + k) for k in range(rem + 1))
        out[nm] = abs(EP(w + 1) - EP(w))
    return out
BINS = [(0, .05), (.05, .2), (.2, .4), (.4, .6), (.6, 1.01)]
def by_stake(day, nm, focal_cond, title, eras=((196001, 202611),)):
    for lo_b, hi_b in eras:
        print(f"-- {title}  [{lo_b}〜{hi_b}]")
        g = collections.defaultdict(list)
        for v in V:
            if v[1] != day or not (lo_b <= int(v[0]) <= hi_b) or not focal_cond(v): continue
            s = stake(v[0], v[2], v[5][0], day).get(nm)
            if s is None: continue
            so = max(stake(v[0], v[3], v[6][0], day).values(), default=0)
            if so >= 0.2 or v[6][0] == 7 or v[6][1] == 7: continue   # 相手側に懸かりがある取組は除く
            for lo, hi in BINS:
                if lo <= s < hi: g[(lo, hi)].append(v)
        for lo, hi in BINS: stat(g[(lo, hi)], f"懸かり {lo:.2f}〜{min(hi,1):.2f}")
PRE, POST = (196001, 201101), (201105, 202611)
print("\n== A. 千秋楽、勝ち越し・負け越しが既に決まっている力士だけ(7-7 を除く)。昇降の懸かりの大きさ別 ==")
dec = lambda v: v[5] != (7, 7)
for nm in models: by_stake(15, nm, dec, nm, ((196001, 202611), PRE, POST))
print("\n== B. 千秋楽 7-7 の力士を、陥落の懸かりの大きさ別に ==")
for nm in ("十両→幕下(陥落)", "幕内→十両(陥落)"): by_stake(15, nm, lambda v: v[5] == (7, 7), nm, ((196001, 202611),))
print("\n== C. 14 日目(残り 1 番は五分と仮定)、取組前 7 勝でも 7 敗でもない力士 ==")
n77 = lambda v: v[5][0] != 7 and v[5][1] != 7
for nm in models: by_stake(14, nm, n77, nm)
# ---- カド番
print("\n== D. 大関(1969 年 7 月以降): カド番(前場所も大関で 8 勝未満)と、それ以外 ==")
def is_kadoban(bid, i):
    if int(bid) < 196907 or not B[bid][i][2].startswith("Ozeki") or bid not in prv: return None
    Pv = B[prv[bid]].get(i)
    if Pv is None or not Pv[2].startswith("Ozeki"): return False
    return WL(Pv[3])[0] < 8
for lab, kb in (("カド番", True), ("カド番でない大関", False)):
    rows = [v for v in V if is_kadoban(v[0], v[2]) is kb]
    stat(rows, f"{lab} 全取組")
    for lo, hi, t in ((0, 4, "取組前 0〜4 勝"), (5, 6, "取組前 5〜6 勝"), (7, 7, "取組前 7 勝(勝てば勝ち越し)"), (8, 15, "取組前 8 勝以上")):
        stat([v for v in rows if lo <= v[5][0] <= hi], f"  {lab} {t}")
    stat([v for v in rows if v[5][0] == 7 and v[1] >= 13], f"  {lab} 取組前 7 勝・13 日目以降")
    stat([v for v in rows if v[5] == (7, 7) and v[1] == 15], f"  {lab} 千秋楽 7-7")
    for e_lab, lo_b, hi_b in (("〜2011年1月", 196907, 201101), ("2011年5月〜", 201105, 202611)):
        stat([v for v in rows if v[5][0] == 7 and lo_b <= int(v[0]) <= hi_b], f"  {lab} 取組前 7 勝 {e_lab}")
c = collections.Counter(); tot = 0
for bid in bashos:
    for i in B[bid]:
        if is_kadoban(bid, i):
            W, L = WL(B[bid][i][3]); tot += 1
            c["皆勤" if W + L == 15 else "休場あり"] += 1
            if W + L == 15: c[W] += 1
print(f"カド番の場所 {tot} 件 {dict(c)}")
print("\n== E. 大関復帰(前場所大関→今場所関脇、10 勝で復帰)と大関取り(直前 2 場所+今場所で 33 勝)==")
def back(v):
    bid, i = v[0], v[2]
    return int(bid) >= 196907 and B[bid][i][2].startswith("Sekiwake") and bid in prv and B[prv[bid]].get(i, (0, 0, ""))[2].startswith("Ozeki")
stat([v for v in V if back(v) and v[5][0] == 9], "大関復帰 取組前 9 勝")
stat([v for v in V if back(v)], "大関復帰 全取組")
def tori(v, target=33):
    bid, i = v[0], v[2]
    if not B[bid][i][2].startswith(("Sekiwake", "Komusubi")) or bid not in prv or prv[bid] not in prv: return None
    p1 = B[prv[bid]].get(i); p2 = B[prv[prv[bid]]].get(i)
    if not p1 or not p2 or p1[0] != "Makuuchi" or p2[0] != "Makuuchi" or p1[2].startswith("Ozeki"): return None
    s = WL(p1[3])[0] + WL(p2[3])[0]
    return s + v[5][0] if s >= 20 and WL(p1[3])[0] >= 10 else None
for t in (30, 31, 32, 33, 34):
    stat([v for v in V if tori(v) == t], f"大関取り 通算 {t} 勝で迎えた一番")
stat([v for v in V if tori(v) is not None], "大関取りの場所 全取組")
