"""Shared loaders for the extra_*.py scripts.

The functions `load` and `views` are copied from ../analyze4.py (same logic, same
initial ratings, K = 12) so that the numbers here use exactly the Elo baseline
of analyze4.py's `views` built on Makuuchi + Juryo bouts only.
Data are read from ../../data relative to this file.
"""
import json, glob, math, collections, os, random

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")


def load(divs):
    """basho -> rikishi -> (division, rankValue, rank, [result x15], [opponentID x15], [kimarite x15])"""
    B = collections.defaultdict(dict)
    for dv in divs:
        for f in sorted(glob.glob(f"{D}/*_{dv}.json")):
            j = json.load(open(f))
            for s in ("east", "west"):
                for r in j.get(s) or []:
                    rec = r.get("record") or []
                    if len(rec) == 15:
                        B[j["bashoId"]][r["rikishiID"]] = (dv, r["rankValue"], r["rank"],
                                                          [x["result"] for x in rec],
                                                          [x["opponentID"] for x in rec],
                                                          [x.get("kimarite") for x in rec])
    return B


INIT = {"Makuuchi": 1600.0, "Juryo": 1500.0, "Makushita": 1400.0}


def views(B, K=12):
    """Same as analyze4.views: one row per (bout, side), bouts from 1960/01 on.
    Row = (basho, day, focal, opponent, focal_won, focal_record_before, opp_record_before, p_focal)."""
    bashos = sorted(B); E = {}; V = []
    for bid in bashos:
        R = B[bid]; w = {i: 0 for i in R}; l = {i: 0 for i in R}
        for d in range(15):
            day = [(a, R[a][4][d], R[a][3][d] == "win") for a in R
                   if R[a][3][d] in ("win", "loss") and R[a][4][d] in R
                   and a < R[a][4][d] and R[R[a][4][d]][4][d] == a]
            for a, b, aw in day:
                for x in (a, b):
                    if x not in E: E[x] = INIT[R[x][0]]
                p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400))
                if int(bid) >= 196001:
                    V.append((bid, d + 1, a, b, aw, (w[a], l[a]), (w[b], l[b]), p))
                    V.append((bid, d + 1, b, a, not aw, (w[b], l[b]), (w[a], l[a]), 1 - p))
                E[a] += K * (aw - p); E[b] -= K * (aw - p)
            for a in R:
                if R[a][3][d] in ("win", "fusen win"): w[a] += 1
                elif R[a][3][d] in ("loss", "fusen loss"): l[a] += 1
    return V


def boot(rows, nb=2000, seed=20261220):
    """Basho-level bootstrap 95% interval for 100*(observed - expected)/n."""
    rng = random.Random(seed)
    if not rows: return None
    g = collections.defaultdict(lambda: [0.0, 0])
    for r in rows:
        g[r[0]][0] += r[4] - r[7]; g[r[0]][1] += 1
    ks = list(g); bs = []
    for _ in range(nb):
        s = n = 0
        for k in rng.choices(ks, k=len(ks)): s += g[k][0]; n += g[k][1]
        bs.append(100 * s / n)
    bs.sort()
    return bs[int(.025 * nb)], bs[int(.975 * nb) - 1]


def pre_records(R):
    """For one basho dict R: rikishi -> list of (wins, losses) before each day (index 0..14).
    Fusen wins/losses count as wins/losses (as on the official record); absences do not."""
    out = {}
    for i, rec in R.items():
        w = l = 0; seq = []
        for d in range(15):
            seq.append((w, l))
            x = rec[3][d]
            if x in ("win", "fusen win"): w += 1
            elif x in ("loss", "fusen loss"): l += 1
        out[i] = seq
    return out
