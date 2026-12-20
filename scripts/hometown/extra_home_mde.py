"""Extra 6: detectable differences and what an equivalence claim would need. For each primary within-wrestler comparison:
the standard error SE of the unweighted mean of the differences, the 95% interval, the difference detectable with 80%
power at two-sided 5% (2.80 SE, assuming a normal estimator with this SE and the same effect for every wrestler), and the
smallest symmetric margin that contains the nominal 90% interval (|mean| + 1.645 SE), and the approximate power for a
1-pp contrast under the same normal working model. The margin is computed after the fact and is descriptive: an
equivalence claim needs a margin fixed in advance. None of these is a power calculation for the sign-flip procedure or for
a causal home effect."""
from math import erf, sqrt
Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
import numpy as np
from extra_home_common import bout_sides, within

B, V = bout_sides()
print("== Extra 6: detectable differences (pp) ==")
for defn in ("pref", "region"):
    for comp in ("other", "tokyo"):
        d, nh, nc = within(V, defn, comp)
        m = d.mean(); se = d.std(ddof=1) / np.sqrt(len(d))
        print(f"   {defn:6s} minus {comp:5s}: wrestlers {len(d)}, bout-sides {nh.sum()} / {nc.sum()}; mean {m:+.2f}; SE {se:.2f}; "
              f"95% [{m-1.96*se:+.2f}, {m+1.96*se:+.2f}]; detectable (80%, 5%) {2.80*se:.2f}; symmetric margin containing the 90% interval {abs(m)+1.645*se:.4f}; "
              f"power for 1 pp {100*(Phi(1/se-1.96)+Phi(-1/se-1.96)):.1f}%")
print("   reference: a Bernoulli bout with winning probability 0.5 has SD 50 pp; with independent bouts, a wrestler with 100 bout-sides on each side has a sampling SD of about 7 pp for d_i")
