"""Multiplicity: reads the permutation p-values printed by the first implementation (outputs/promotion/result_*.txt)
and applies Bonferroni and Holm within each family. The p-values themselves are Monte Carlo estimates (20,000
permutations, p = count/20000); this script does not recompute them. Deterministic."""
import re
from extra2_common import find_output   # outputs/promotion/ in the repository layout, the project root in the working layout
r2 = open(find_output("result_yokozuna2.txt")).read().splitlines()
r1 = open(find_output("result_yokozuna.txt")).read().splitlines()
ro = open(find_output("result_ozeki.txt")).read().splitlines()

def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda k: ps[k]); adj = [0] * m; run = 0
    for r, k in enumerate(order):
        run = max(run, min(1, (m - r) * ps[k])); adj[k] = run
    return adj

def report(name, items):
    ps = [p for _, p in items]; m = len(ps); h = holm(ps)
    nom = [(l, p) for l, p in items if p < 0.05]
    print(f"\n== {name}: {m} tests; nominal p < 0.05: {len(nom)}; Bonferroni threshold {0.05/m:.5f}; "
          f"surviving Bonferroni: {sum(p * m < 0.05 for p in ps)}; surviving Holm: {sum(x < 0.05 for x in h)}")
    for (l, p), a in zip(items, h):
        if p < 0.10: print(f"   {l:70s} p={p:.3f}  Bonferroni {min(1, p*m):.3f}  Holm {a:.3f}")

# family 1: boundary items, 12 items x 3 periods (result_yokozuna2.txt, part 1)
fam = []; period = None
for ln in r2:
    m = re.match(r"-- (全期間|前期|後期): 昇進", ln)
    if m: period = m.group(1); continue
    if ln.startswith("-- 在位中の横綱の数"): period = None
    m = re.match(r"\s+(\S.*?)\s+([\d.]+) /\s+([\d.]+)\s+\(p=([\d.]+)\)", ln)
    if period and m: fam.append((f"boundary [{ {'全期間':'all','前期':'early','後期':'late'}[period] }] {m.group(1)}", float(m.group(4))))
report("Yokozuna boundary: 12 items x 3 periods (promoted vs passed over)", fam)

# family 2: composition early vs late (12 items)
fam = []; on = False
for ln in r2:
    if ln.startswith("-- 時代による候補の構成"): on = True; continue
    if on and ln.strip().startswith("後期の係数"): break
    m = re.match(r"\s+(\S.*?)\s+前期\s+([\d.]+) / 後期\s+([\d.]+)\s+\(p=([\d.]+)\)", ln)
    if on and m: fam.append((f"composition {m.group(1)}", float(m.group(4))))
report("Yokozuna boundary: composition early vs late (12 items)", fam)

# family 3: careers, 6 measures x 3 comparisons, for all 29 and for the 27 retired
for which in ("全員", "引退済みのみ"):
    fam = []; on = False
    for ln in r2:
        if ln.startswith("-- " + which): on = True; continue
        if on and ln.startswith("--"): break
        if on:
            nm = ln.split("平均")[0].strip()
            ps = re.findall(r"\(p=([\d.]+)\)", ln)
            for lab, p in zip(("YY vs other", "early vs late", "rank correlation with 2-tournament total"), ps):
                fam.append((f"career {nm}: {lab}", float(p)))
    report(f"Yokozuna careers ({'all 29' if which == '全員' else 'retired 27'}): 6 measures x 3 comparisons", fam)

# family 4: era comparison of promotion rates in the two bands (result_yokozuna.txt, part 2)
fam = []
for ln in r1:
    m = re.match(r"\s+(直前.*?): 前期 .*並べ替え検定 p=([\d.]+)", ln)
    if m: fam.append((f"era band {m.group(1)}", float(m.group(2))))
report("Yokozuna: early vs late promotion rate in two bands", fam)

# family 5: post-promotion comparisons (yokozuna and ozeki)
fam = []
for ln in r1:
    m = re.match(r"\s+(連続優勝 − それ以外|境界の 昇進 − 見送り).*p=([\d.]+)", ln)
    if m: fam.append((f"yokozuna 6 tournaments: {m.group(1)}", float(m.group(2))))
for ln in ro:
    m = re.match(r"\s+34 以上 − 32 以下: [+\-\d.]+ \(p=([\d.]+)\)、 33 以上 − 32 以下: [+\-\d.]+ \(p=([\d.]+)\)", ln)
    if m: fam += [("ozeki 6 tournaments: >=34 vs <=32", float(m.group(1))), ("ozeki 6 tournaments: >=33 vs <=32", float(m.group(2)))]
    m = re.match(r"\s+境界の 昇進 − 見送り: [+\-\d.]+ \(p=([\d.]+)\)", ln)
    if m: fam.append(("ozeki 6 tournaments: boundary promoted vs passed", float(m.group(1))))
    m = re.match(r"\s+昇進者: 3 場所計 と .*順位相関 [+\-\d.]+ \(p=([\d.]+)\)", ln)
    if m: fam.append(("ozeki: rank correlation total vs 6-tournament wins", float(m.group(1))))
report("Post-promotion comparisons (yokozuna 2, ozeki 4)", fam)
