"""Extra 8 (separate from the main analysis): Makushita. Roster rows are kept only if their record array has exactly 15
entries (as for Makuuchi and Juryo); this filter is applied before bouts and ratings are built, and the number of
discarded rows per division is printed. Makushita results describe the retained records, not the whole division. The Elo rating is recomputed with Makushita bouts included
(analyze4.py, initial rating 1400 for a first appearance in Makushita), and the within-wrestler comparison is repeated for
bout-sides of wrestlers ranked in Makushita in that tournament (seven bouts per tournament). Opponents not at home; the
minimum number of bout-sides per side is 30 and, as a sensitivity, 14 (two tournaments)."""
import glob, json, os
import numpy as np
from extra_home_common import ROOT
from extra_home_common import bout_sides, within, summary, fmt, pooled, is_home, ven, REGIONAL

rng = np.random.default_rng(20261235)
B, V = bout_sides(("Makuuchi", "Juryo", "Makushita"))
ms = lambda v: B[v[0]][v[2]][0] == "Makushita"
print("== Extra 8: Makushita (Elo including Makushita bouts) ==")
for dv in ("Makuuchi", "Juryo", "Makushita"):
    kept = drop = 0
    for f in glob.glob(os.path.join(ROOT, "data", f"*_{dv}.json")):
        j = json.load(open(f))
        for s_ in ("east", "west"):
            for r in j.get(s_) or []:
                if len(r.get("record") or []) == 15: kept += 1
                else: drop += 1
    print(f"   roster rows 1958/01-2026/11, {dv}: kept {kept}, discarded (record length not 15) {drop}")
print(f"   bout-sides of Makushita wrestlers from 1960: {sum(map(ms, V))}")
for defn in ("pref", "region"):
    for comp in ("other", "tokyo"):
        for mn in (30, 14):
            print(f"   {defn:6s} home regional minus {comp:5s}, minimum {mn}: " + fmt(summary(within(V, defn, comp, min_n=mn, keep=ms)[0], rng)))
    s = pooled([v for v in V if ms(v) and ven(v[0]) in REGIONAL and is_home(v[2], ven(v[0]), defn) and not is_home(v[3], ven(v[0]), defn)])
    print(f"   {defn:6s} pooled, regional tournaments (secondary): bout-sides {s['n']}, wrestlers {s['wrestlers']}, mean residual {s['mean']:+.2f} pp (SE {s['se']:.2f})")
