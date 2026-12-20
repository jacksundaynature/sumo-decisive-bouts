"""Extra 4: a wider 'semi-home' definition. Home regional venue: Osaka for Osaka and the prefectures bordering it (Hyogo,
Kyoto, Nara, Wakayama); Nagoya (Aichi) for Aichi, Mie and Gifu and the prefectures named as 'semi-local' for the Nagoya
tournament in the press (Shizuoka, Nagano, Toyama, Ishikawa, Fukui); Fukuoka for Fukuoka and the prefectures bordering it
(Saga, Kumamoto, Oita). Tokyo is home for the Kanto prefectures as in the region definition (used only to exclude
opponents at home). Within-wrestler differences as in the paper (opponents not at home; minimum bout-sides per side)."""
import numpy as np
from extra_home_common import bout_sides, within, summary, fmt, pooled, is_home, ven, REGIONAL

rng = np.random.default_rng(20261233)
B, V = bout_sides()
print("== Extra 4: semi-home definition ==")
for comp in ("other", "tokyo"):
    for mn in (30, 20, 50):
        print(f"   home regional minus {comp:5s}, minimum {mn}: " + fmt(summary(within(V, "semi", comp, min_n=mn)[0], rng)))
s = pooled([v for v in V if ven(v[0]) in REGIONAL and is_home(v[2], ven(v[0]), "semi") and not is_home(v[3], ven(v[0]), "semi")])
print(f"   pooled, regional tournaments (secondary): bout-sides {s['n']}, wrestlers {s['wrestlers']}, mean residual {s['mean']:+.2f} pp (wrestler-cluster SE {s['se']:.2f})")
