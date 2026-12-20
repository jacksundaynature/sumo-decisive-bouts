"""Revision (ANS-305, item 2): Elo carry-over. The ratings are recomputed so that bouts at a regional tournament in which
either wrestler is at home (under the definition being analysed) do not update any rating; their expectations are still
computed. A home result can then not move the expectations of later bouts, at home or away. The within-wrestler contrasts
are recomputed with these expectations (same selection rules as the paper). Only aggregates are printed."""
import numpy as np
from extra_home_common import bout_sides, schedule, elo_run, sides_from, within, summary, fmt, is_home, ven, REGIONAL

rng = np.random.default_rng(20261237)
B, V = bout_sides()
S = schedule(B)
print("== Revision: Elo without updates from regional home bouts ==")
for defn in ("pref", "region"):
    skip = [ven(b) in REGIONAL and (is_home(a, ven(b), defn) or is_home(o, ven(b), defn)) for (b, d, a, o, aw, ia, ib) in S]
    P = elo_run(S, update=lambda k: not skip[k])
    W = sides_from(S, P)
    print(f"-- {defn}: bouts without update {sum(skip)} of {len(S)} (from 1958/01)")
    for comp in ("other", "tokyo"):
        print(f"   home regional minus {comp:5s}: " + fmt(summary(within(W, defn, comp)[0], rng)))
