# Number check for `paper.md` (AMR-2026-017, version 1, revised after ANS-305 and ANS-306)

Paths are those of the public repository. "F" = first implementation (`outputs/hometown/result_hometown.txt`), "I" = independent implementation (`outputs/hometown_verify/out_home.txt`), "X" = extra computations (`outputs/hometown/extra_home_*.txt`, which use F's bouts and Elo). Line numbers refer to the published outputs, which are byte-identical to a rerun in the repository layout.

Status codes:

- **=**: the same value at the displayed precision, with the same definition (eligible for [verified] / †).
- **MC**: differs by random draws (bootstrap or permutation).
- **DEF**: differs because the definition or the selection differs (stated).
- **F-only / I-only / X-only**: computed in one place only.
- **arith**: arithmetic from other rows.

| # | Number in the paper | F | I | X | Status |
|---|---|---|---|---|---|
| 1 | 378,898 bout-sides; 400 tournaments; 189,449 bouts | l.1 | l.6 (bout-sides and bouts; the 400 tournaments are F only) | `extra_home_comp.txt` (n=378898) | = |
| 2 | empty rosters 1958/01, 2011/03, 2020/05 | — | l.3 | — | I-only |
| 3 | mean residual 0 by construction | — | l.6 (0.0000) | `extra_home_comp.txt` (+0.00) | = |
| 4a | 862 wrestlers with bouts from 1960, 780 with a Japanese prefecture | — | l.7 | — | I-only |
| 4b | no wrestler without a birthplace entry | l.2 ("出身地なし 0") | — | — | F-only |
| 4c | rows with a record length other than 15: 84 (Makuuchi 20, Juryo 64); Makushita 20,996 of 52,952 | — | l.4 (84) | `extra_home_makushita.txt` l.2–4 | = (84) / X-only (by division, Makushita) |
| 5 | Table 3, prefecture, other regional: 54, +0.54, SE 1.07, 29 positive | l.24 | l.74 | `extra_home_mde.txt`, `extra_home_multi.txt` | = |
| 6 | Table 3, region, other regional: 176, +0.07, SE 0.54, 94 positive | l.46 | l.76 | same | = |
| 7 | Table 3, Tokyo comparison: 54, +0.39, 0.84, 25; 176, +0.26, 0.51, 86 | — | l.75, l.77 | `extra_home_mde.txt` | I and X agree (X uses F's bouts); not labelled † |
| 8 | bout-sides 5,706/11,318; 5,706/17,177; 16,918/33,939; 16,918/47,882 | — | l.74–77 | `extra_home_mde.txt` | = (I and X) |
| 9 | 95% intervals −1.55 to +2.63, −1.26 to +2.04, −0.99 to +1.14, −0.73 to +1.26 | — | l.87–90 | `extra_home_mde.txt` | = (arith from mean and SE) |
| 10 | permutation p 0.61, 0.65, 0.89, 0.60; weighted means +0.26, +0.31, −0.05, −0.24 | — | l.74–77 | X p 0.618, 0.646, 0.893, 0.603 | I-only (X differs by MC) |
| 11 | post hoc symmetric margins containing the nominal 90% interval: 0.97 and 2.29 (unrounded 0.9687, 2.2917) | — | — | `extra_home_mde.txt` | X-only |
| 12 | homers' pooled controls: −0.40/−0.20 (pref), −0.57/−0.38 (region) | l.22–23, l.44–45 | — | — | F-only |
| 13 | Table 4 counts and means, all/regional/Tokyo/venues | l.5–11, l.27–33 | l.13–18, l.36–41 | `extra_home_multi.txt` (means) | = |
| 14 | Table 4 regional periods | l.12–15, l.34–37 | l.29–32, l.52–55 | `extra_home_multi.txt` | = |
| 15 | Table 4 regional Makuuchi/Juryo, days | l.16–20, l.38–42 | — (I prints division and days over all venues, l.24–28, l.47–51) | `extra_home_multi.txt` | F-only (DEF in I) |
| 16 | Table 4 intervals (wrestler bootstrap, F) | as above | I intervals differ by up to 0.58 (pref 2012–26); paper: "up to 0.6 pp" | — | MC |
| 17 | residual by tournaments since first: +2.38, +2.69, +1.09, −0.78, −3.03 | — | — | `extra_home_comp.txt` | X-only |
| 18 | Japanese −0.16 / others +1.28 | — | l.128 (−0.157 / +1.275) | `extra_home_comp.txt` | = |
| 19 | same wrestlers away from home −0.27 (region), −0.13 (pref); at home −0.64, −0.10 | F l.5, l.27 (home) | l.125–126 | `extra_home_comp.txt` | = |
| 20 | non-home residual per venue: within 0.05 pp (pref); region Tokyo +0.115, Fukuoka +0.119 | — | l.121–124 (pref only) | `extra_home_comp.txt` (pref values equal I; region X-only) | = (pref) / X-only (region) |
| 21 | expected win probability: pref 49.86% vs 49.69%; region 49.17% vs 49.78% | — | l.119–120 | — | I-only |
| 22 | frozen Elo within: +0.53 (SE 1.15), +0.01 (0.58); pooled change ≤ 0.04 | — | l.79–80, l.108–116 | — | I-only |
| 23 | min 20: +1.81 (62, SE 1.18, p 0.14); min 50: +0.44 (48, SE 1.17) | — | l.81–82 (positive counts and sign p withheld) | X +1.81, +0.44 | I; X agrees in the means |
| 24 | region min 20 +0.24, min 50 −0.02 | — | — | `extra_home_multi.txt` | X-only |
| 25 | win counts: +0.069 (382, 73, SE 0.164), adj +0.037, +0.25 pp (0.93); region −0.073, −0.33 pp (0.46) | — | l.96–97 | — | I-only |
| 26 | stake exclusion: 306,920 kept; +0.18 (1.19; 53), +0.31 (0.91; 54), −0.16 (0.62; 166), −0.02 (0.57; 167) | — | — | `extra_home_stake.txt` | X-only |
| 27 | semi-home +0.03 (157, 0.57), +0.29 (0.54); range −0.02 to +0.58 | — | — | `extra_home_semi.txt` | X-only |
| 28 | fake mapping −0.17 (5,993, 80) vs −0.38 (6,214); real +0.01 | l.49, l.6 | l.62, l.70 | `extra_home_multi.txt` (−0.17) | DEF (opponent exclusion) |
| 29 | days without a bout 3.72%/3.05% (448/894), 3.65%/3.45% (1,455/2,904) | l.52–53 | l.100–101 | — | = |
| 30 | within-wrestler absence differences +1.74 (1.52, 78), +0.79 (0.71, 245) | — | l.100–101 | — | I-only |
| 31 | Makushita: −0.04 (53, 1.21), +0.74 (132, 0.90); 14-bout minimum −0.11, −0.49 | — | — | `extra_home_makushita.txt` | X-only |
| 32 | Table 6 (all cells) | — | — | `extra_home_hetero.txt` | X-only (permutation p MC) |
| 33 | exception tournaments (§7), region cells; prefecture: no cell shown | — | — | `extra_home_exc.txt` | X-only |
| 34 | multiplicity: 4 primary, none < 0.05; selected family of 41; 4 nominal; smallest Holm 0.35 | — | — | `extra_home_multi.txt` | X-only |
| 35 | detectable differences 2.98, 2.36, 1.52, 1.42; power for 1 pp 15.5%, 22.1%, 45.1%, 50.4% | — | l.87–90 (detectable only) | `extra_home_mde.txt` | = (I and X) / X-only (power) |
| 36 | Abstract: +2.4 pp (first six), −3.0 pp (tournaments 49–96) | — | — | `extra_home_comp.txt` (+2.38, −3.03 for 49–96) | X-only (rounded) |
| 37 | home–home bouts: 393 (pref), 4,712 (region) | — | l.117–118 | — | I-only |
| 38 | calendar imbalance: −2.559, −2.239, −0.878, −0.770 months; month of year −0.223, +1.824, +1.287, +2.804 | — | — | `extra_home_rev_calendar.txt` l.3–6 | X-only (equal to the reviewer's values) |
| 39 | calendar-matched: +1.50 (52, SE 1.11, −0.68 to +3.68, p 0.19), +0.96 (163, SE 0.57, −0.16 to +2.09, p 0.094); tournament-weighted unmatched +0.40, +0.19 | — | — | `extra_home_rev_calendar.txt` l.8–9, l.12–13 | X-only (p MC); reviewer reproduced |
| 39b | matched home tournaments 364 / 1,178; unequally spaced 34 / 95; remaining linear-time coefficient +0.179 / +0.009 months | — | — | `extra_home_rev_calendar.txt` l.16–17 | X-only (equal to the reviewer's values) |
| 40 | Elo without home-bout updates: +0.40 (1.07), +0.31 (0.85); −0.04 (0.55), +0.14 (0.52) | — | — | `extra_home_rev_carry.txt` | X-only |
| 41 | threshold decomposition: pref +8 wrestlers at +10.37, −6 at +1.32; region +27 at +1.36, −29 at +0.56 | — | — | `extra_home_rev_threshold.txt` | X-only (pref values equal the reviewer's) |
| 42 | simulation (Table 5.3): offsets, SD/SE, recovery, coverage | — | — | `extra_home_rev_sim.txt` | X-only [simulated] |
| 43 | offset-corrected responses (m(2)−m(0))/2 = 1.00, 1.05, 0.93, 1.01; Monte Carlo SE 0.03–0.05 | — | — | `extra_home_rev_sim.txt` (e.g. (1.873+0.131)/2) | arith |
| 43b | reviewer's paired responses 0.976, 1.000, 0.978, 1.051 | — | — | `reviews/ANS-306.md` | cited, not recomputed |
| 44 | Makushita roster rows: 52,952 = 31,956 kept + 20,996 discarded; 40% | — | — | `extra_home_makushita.txt` l.4 | arith |
| 45 | primary cohort 176 of 250 (region), 54 of 79 (prefecture) | l.24, l.46; l.6, l.28 | l.74, l.76; l.14, l.37 | — | = |
| 46 | prefecture pooled point estimates −1.47 to +1.29; every interval contains 0 (Table 4) | l.5–20 | — | — | F (arith) |
| 47 | §7 detectable differences 2.80 × SE: 6.61, 10.22, 11.03, 15.65, 18.20 (SE 2.36, 3.65, 3.94, 5.59, 6.50) | — | — | `extra_home_exc.txt` | arith ("about 6.6–18 pp") |
| 48 | primary detectable differences 1.42–2.98 ("1.4–3.0") | — | l.87–90 | `extra_home_mde.txt` | arith |
| 49 | mean tournaments since first (comp): pref 26.5 / 30.0; region 28.6 / 30.0 (not cited in the paper) | — | — | `extra_home_comp.txt` | X-only |

*Differences between the two implementations.* No count or point estimate disagrees where both use the same definition and selection.

- The fake-mapping value differs because the opponents excluded differ (row 28).
- The pooled breakdowns by division and day cover different venue selections (row 15). The independent implementation's all-venue period breakdowns are at lines 20–23 and 43–46; its regional period breakdowns are at lines 29–32 and 52–55, which match the first implementation.
- Bootstrap intervals differ by random draws (row 16).
- The permutation $p$-values of X and I differ by random draws (row 10).

*Disclosure check (revision after ANS-306).* See `reviews/response_to_ANS-306.md` for the method. In short:

- within-wrestler contrasts with the same definition and comparison at different minimums (pref other 54/62/48; region other 176/203/147; semi 157/182/132; Makushita 53/121, 52/121, 132/305, 134/304): all count differences are at least 6 wrestlers. Where the positive counts of nested cohorts would split an added or removed group into a part of fewer than three, the positive count and binomial sign $p$ are withheld (I, minimum-20 and minimum-50 rows); the semi-home and Makushita splits are all at least 11;
- pooled cells and their complements (all = regional + Tokyo; regional = three venues = four periods = three day groups = two divisions; all-venue periods and days of I against regional ones of F): every residual-mean complement has at least 3 wrestlers. The wrestler counts of I's all-venue days 11–15 rows and of two fake-mapping venue rows are withheld;
- unusual tournaments: the former regular-regional reference, combined with the published regional total, exposed a suppressed exceptional-tournament cell. That reference and the numerical reconstruction are omitted from the public materials. Under the prefecture definition no cell is shown, including the combined cell of the three relocated tournaments;
- career-stage bins of `extra_home_comp.txt`: the smallest (97+) has 15 wrestlers.
