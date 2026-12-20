"""Extra 5: overlap with bouts that decide a winning record. The within-wrestler comparisons of the paper are recomputed
using only bout-sides in which neither wrestler entered the bout with exactly 7 wins or exactly 7 losses (pre-bout records
as in the first paper of this series), so that the excess at the 7-win and 7-loss marks cannot enter."""
import numpy as np
from extra_home_common import bout_sides, within, summary, fmt

rng = np.random.default_rng(20261234)
B, V = bout_sides()
calm = lambda v: 7 not in v[5] and 7 not in v[6]
print("== Extra 5: excluding bouts in which either wrestler had exactly 7 wins or 7 losses ==")
print(f"   bout-sides kept: {sum(map(calm, V))} of {len(V)}")
for defn in ("pref", "region"):
    for comp in ("other", "tokyo"):
        print(f"   {defn:6s} home regional minus {comp:5s}: " + fmt(summary(within(V, defn, comp, keep=calm)[0], rng)))
