"""地元場所の効果: 出身地と開催地が一致する力士の、Elo の期待勝率との差(幕内・十両、1960〜2026)。集計値だけを出す。
出身地は rikishi_info.json(scripts/promotion/fetch_rikishi.py で根に作る。公開しない)の shusshin。"""
import json, os, collections, random, math
H0 = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H0, "..", "analysis", "analyze4.py")).read().split('B3 = load(')[0])   # load(), views()
D = os.path.join(H0, "..", "..", "data")   # data/ at the repository root, whatever path analyze4.py computes for itself
random.seed(7)
I = {int(k): v for k, v in json.load(open(os.path.join(H0, "..", "..", "rikishi_info.json"))).items()}
pref = lambda i: (I.get(i, {}).get("shusshin") or "?").split(",")[0].replace("-ken", "").replace("-fu", "").replace("-to", "").strip()
REG = {"Kyushu": "Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima".split(),
       "Kinki": "Osaka Hyogo Kyoto Nara Wakayama Shiga".split(),
       "Tokai": "Aichi Gifu Mie Shizuoka".split(),
       "Kanto": "Tokyo Kanagawa Saitama Chiba Ibaraki Tochigi Gunma".split()}
P2R = {p: r for r, ps in REG.items() for p in ps}
VEN = {"01": "Tokyo", "05": "Tokyo", "09": "Tokyo", "03": "Osaka", "07": "Aichi", "11": "Fukuoka"}
EXC = {"202007": "Tokyo", "202011": "Tokyo", "202103": "Tokyo"}   # 開催地の例外(東京開催)
ven = lambda bid: EXC.get(str(bid), VEN[str(bid)[4:6]])
B = load(("Makuuchi", "Juryo")); V = views(B)
print("取組(力士視点の行)", len(V), " 場所", len({v[0] for v in V}))
prefs = collections.Counter(pref(i) for i in {v[2] for v in V}); print("出身地なし", prefs.get("?", 0), " 都道府県・国の数", len(prefs))
def home(i, bid, level):
    v = ven(bid); p = pref(i)
    return p == v if level == "pref" else (P2R.get(p) is not None and P2R.get(p) == P2R.get(v))
def ci2(rows, nb=2000):
    """場所単位と力士単位の再標本化の両方の区間を返す"""
    if not rows: return "n=0"
    m = 100 * sum(r[4] - r[7] for r in rows) / len(rows); out = f"n={len(rows):6d} 力士 {len({r[2] for r in rows}):3d} 差 {m:+5.2f}pt"
    for key, lab in ((0, "場所"), (2, "力士")):
        g = collections.defaultdict(lambda: [0.0, 0])
        for r in rows: g[r[key]][0] += r[4] - r[7]; g[r[key]][1] += 1
        ks = list(g); bs = []
        for _ in range(nb):
            s = n = 0
            for k in random.choices(ks, k=len(ks)): s += g[k][0]; n += g[k][1]
            bs.append(100 * s / n)
        bs.sort(); out += f" {lab}[{bs[int(.025*nb)]:+.2f}, {bs[int(.975*nb)]:+.2f}]"
    return out
REGIONAL = lambda v: ven(v[0]) != "Tokyo"
for level, lab in (("pref", "都道府県が一致"), ("region", "地方が一致")):
    print(f"\n== {lab} ==")
    hv = [(v, home(v[2], v[0], level), home(v[3], v[0], level)) for v in V]
    print(" 全場所  地元 対 地元でない相手   ", ci2([v for v, a, b in hv if a and not b]))
    print(" 地方場所 地元 対 地元でない相手  ", ci2([v for v, a, b in hv if a and not b and REGIONAL(v)]))
    print(" 東京場所 地元 対 地元でない相手  ", ci2([v for v, a, b in hv if a and not b and not REGIONAL(v)]))
    print(" 参考: 双方とも地元でない(地方)  ", ci2([v for v, a, b in hv if not a and not b and REGIONAL(v)]))
    for city in ("Osaka", "Aichi", "Fukuoka"):
        print(f"   {city:8s}                      ", ci2([v for v, a, b in hv if a and not b and ven(v[0]) == city]))
    for lo, hi in ((1960, 1979), (1980, 1999), (2000, 2011), (2012, 2026)):
        print(f"   {lo}-{hi} (地方)             ", ci2([v for v, a, b in hv if a and not b and REGIONAL(v) and lo <= int(v[0]) // 100 <= hi]))
    for dv in ("Makuuchi", "Juryo"):
        print(f"   {dv:8s} (地方)             ", ci2([v for v, a, b in hv if a and not b and REGIONAL(v) and B[v[0]][v[2]][0] == dv]))
    for d0, d1 in ((1, 5), (6, 10), (11, 15)):
        print(f"   {d0}-{d1} 日目 (地方)            ", ci2([v for v, a, b in hv if a and not b and REGIONAL(v) and d0 <= v[1] <= d1]))
    # 同じ力士の、地元の地方場所と、他の地方場所(対照)
    print(" 対照: 地方場所に地元を持つ力士が、他の地方場所で(相手も地元でない)")
    hasreg = lambda i: (pref(i) in ("Osaka", "Aichi", "Fukuoka")) if level == "pref" else (P2R.get(pref(i)) in ("Kyushu", "Kinki", "Tokai"))
    away = [v for v, a, b in hv if hasreg(v[2]) and not a and not b and REGIONAL(v)]
    print("   他の地方場所                   ", ci2(away))
    tok = [v for v, a, b in hv if hasreg(v[2]) and not b and not REGIONAL(v) and not home(v[3], v[0], level)]
    print("   東京場所                       ", ci2(tok))
    # 力士内の差: 地元の地方場所の平均残差 − 他の地方場所の平均残差(両方に 30 番以上)
    per = collections.defaultdict(lambda: [[0.0, 0], [0.0, 0]])
    for v, a, b in hv:
        if hasreg(v[2]) and REGIONAL(v) and not b: x = per[v[2]][0 if a else 1]; x[0] += v[4] - v[7]; x[1] += 1
    d = [100 * (x[0][0] / x[0][1] - x[1][0] / x[1][1]) for x in per.values() if x[0][1] >= 30 and x[1][1] >= 30]
    md = sum(d) / len(d); sd = (sum((y - md) ** 2 for y in d) / (len(d) - 1)) ** .5
    print(f"   力士内の差(地元 − 他の地方): 力士 {len(d)} 人 平均 {md:+.2f}pt 標準誤差 {sd/len(d)**.5:.2f} 正の人 {sum(y > 0 for y in d)}")
# 偽の地元(場所をずらす): 地元の地方場所の「次の地方場所」を地元とみなす
print("\n== 偽の対応(都道府県): 大阪出身を名古屋、愛知出身を福岡、福岡出身を大阪に対応させる ==")
FAKE = {"Osaka": "Aichi", "Aichi": "Fukuoka", "Fukuoka": "Osaka"}
fh = lambda i, bid: FAKE.get(pref(i)) == ven(bid)
print(" 偽の地元 対 そうでない相手        ", ci2([v for v in V if fh(v[2], v[0]) and not fh(v[3], v[0]) and not home(v[3], v[0], "pref")]))
# 休場: 地元の場所での全休・途中休場の割合
print("\n== 出場(地方に地元を持つ力士、地方場所): 15 日のうち取組のなかった日の割合 ==")
for level in ("pref", "region"):
    c = {True: [0, 0], False: [0, 0]}
    hasreg = lambda i: (pref(i) in ("Osaka", "Aichi", "Fukuoka")) if level == "pref" else (P2R.get(pref(i)) in ("Kyushu", "Kinki", "Tokai"))
    for bid in B:
        if int(bid) < 196001 or ven(bid) == "Tokyo": continue
        for i, r in B[bid].items():
            if hasreg(i): x = c[home(i, bid, level)]; x[0] += sum(z not in ("win", "loss") for z in r[3]); x[1] += 15
    print(f" {level}: 地元 {c[True][0]/c[True][1]:.4f} (力士場所 {c[True][1]//15}) / 他の地方 {c[False][0]/c[False][1]:.4f} ({c[False][1]//15})")
