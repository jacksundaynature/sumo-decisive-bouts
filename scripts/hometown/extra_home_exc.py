"""Extra 3: tournaments whose venue or crowd was not the usual one. 2020/03 was held in Osaka without spectators;
2020/07 (normally Nagoya), 2020/11 (normally Fukuoka) and 2021/03 (normally Osaka) were held in Tokyo. For each, the
wrestlers whose home is the usual venue ('nominal home') are compared with the Elo expectation in bouts against
opponents not at home under the same definition. Cells with fewer than 3 wrestlers are not shown. The numbers are small;
nothing is claimed from them. No 'regular tournaments' reference is printed: together with the published regional totals
it would reveal a suppressed cell by subtraction (the regional totals are in result_hometown.txt). Under the prefecture
definition every single tournament has fewer than 3 wrestlers, so no cell is printed for that definition, including the
combined cell of the three relocated tournaments (with 'each fewer than 3' it would narrow down the group sizes)."""
from extra_home_common import bout_sides, pooled, is_home, nominal, ven, REGIONAL

B, V = bout_sides()
CASES = [("2020/03 Osaka, no spectators", ["202003"]), ("2020/07 held in Tokyo (usually Nagoya)", ["202007"]),
         ("2020/11 held in Tokyo (usually Fukuoka)", ["202011"]), ("2021/03 held in Tokyo (usually Osaka)", ["202103"]),
         ("the three relocated tournaments together", ["202007", "202011", "202103"])]


def cell(rows):
    if not rows: return "no bouts"
    s = pooled(rows)
    if s["wrestlers"] < 3: return f"fewer than 3 wrestlers: not shown"
    return f"bout-sides {s['n']:4d}, wrestlers {s['wrestlers']:2d}, mean residual {s['mean']:+.2f} pp (wrestler-cluster SE {s['se']:.2f})"


print("== Extra 3: tournaments with an unusual venue or crowd (nominal home = home at the usual venue) ==")
for defn in ("pref", "region"):
    print(f"-- definition {defn}")
    if defn == "pref":
        print("   no cell shown: each tournament has fewer than 3 wrestlers; the combined cell is also withheld")
        continue
    for lab, bids in CASES:
        rows = [v for v in V if str(v[0]) in bids and is_home(v[2], nominal(v[0]), defn) and not is_home(v[3], nominal(v[0]), defn)]
        print(f"   {lab:42s} {cell(rows)}")
