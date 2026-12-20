"""横綱の在位の区間別の成績(version 2)。各セル = 区間内の勝ち数の合計 / 区間内の力士・場所の数(場所で重み付け)。人数は区間に 1 場所以上いる力士の数。
19 場所目以降は 1 区間にまとめる(3 人未満のセルを作らないため)。力士名は出さない。"""
import os, numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yokozuna2.py")).read().split('band = [c for c in C')[0])
pat = lambda c: c["c1"] + c["c2"]; P = [c for c in C if c["prom"]]
G = (("連続優勝", lambda c: pat(c) == "YY"), ("優勝 1 回", lambda c: pat(c) != "YY" and "Y" in pat(c)), ("優勝なし", lambda c: "Y" not in pat(c)))
print("在位の区間別(その時点でまだ横綱の力士だけ): 人数 / 1 場所あたりの勝ち数(休場は 0 勝、力士・場所で合算) / 出場した取組の勝率 / 優勝の割合")
for label, sel in G:
    out = []
    for lo, hi in ((0, 6), (6, 12), (12, 18), (18, 999)):
        W = []; wr_w = wr_n = 0; yu = n = 0; who = set()
        for c in P:
            if not sel(c): continue
            i = c["i"]; yb = [b for b in bs[pos[c["n"]]:] if i in M[b] and M[b][i]["rank"] == "Yokozuna"]
            for b in yb[lo:hi]:
                who.add(i); W.append(M[b][i]["w"]); n += 1; yu += Y.get(b) == i
                for r, o in M[b][i]["rec"]:
                    if r in ("win", "loss"): wr_n += 1; wr_w += r == "win"
        out.append(f"{len(who)}人 {np.mean(W):.1f}勝 {wr_w/max(1,wr_n):.3f} {yu/max(1,n):.2f}" if len(who) >= 3 else "(3 人未満)")
    print(f"  {label:8s} 1-6場所目: {out[0]} | 7-12: {out[1]} | 13-18: {out[2]} | 19場所目以降: {out[3]}")
