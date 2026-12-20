# Number check for `paper.md` (AMR-2026-016, version 2, revised after ANS-304)

Paths are those of the public repository: `outputs/promotion/` (first implementation and `extra2_*`), `outputs/promotion_verify/` (independent implementation). Line numbers refer to the published output files as they stand on 2026-12-20 (for `result_ozeki.txt`, the published file, which lacks the 12 leading warning lines of the working copy). Rows V1–V64 at the end cover the numbers added in version 2, revised after the review ANS-304 (line numbers refer to the final public outputs); the rows of version 1 are unchanged. Rows 1–127 are the checks of the draft, updated where the revision changed a number or its wording; rows R1–R45 cover numbers added in the revision and give, in the column "Reviewer", the value of the reviewer's independent recomputation in `reviews/ANS-303.md` where one exists. "I" = independent implementation. Status codes:

- **=** same value at the displayed precision, same definition (eligible for [verified] / †)
- **R** differs only by rounding of the printed value
- **MC** differs by random draws (permutation or bootstrap; not eligible for [verified])
- **DEF** differs because the definition or estimator differs (stated)
- **F-only** / **X-only** only in the first implementation / only in an `extra2_*` script (not independently recomputed)
- **I-only** only in the independent implementation

## §2 Data and definitions

| # | Number in the paper | Source | Independent value | Status |
|---|---|---|---|---|
| 1 | 411 tournaments, 1958/03–2026/11 | `result_yokozuna.txt` l.1 | `out_fgh_record.txt` log "n=411" | = |
| 2 | winner known for 401; missing 1958/03–1959/09 (10) | `result_yokozuna.txt` l.1 | `out_fgh_record.txt` log (same 10) | = |
| 3 | empty rosters 1958/01, 2011/03, 2020/05 | — | `out.txt` l.257 | I-only |
| 4 | winner always on roster with most wins | `result_yokozuna.txt` l.2 | `indep.py` logs no violation (`out.txt` log has no "not max" line) | = |
| 5 | 61 entries, 8 tournaments where record wins ≠ aggregate field | — | `out.txt` l.258 | I-only |
| 6 | three yokozuna-tournaments without a daily record | — | `out.txt` log (1974/07, 1988/01, 1992/05 Yokozuna lines); `out_fgh_record.txt` G "empty-record basho 3" | I-only |
| 7 | field sensitivity: JJ 1/25→1/24, XX 859→860 | — | `out_sens_winsfield.txt` A | I-only |
| 8 | field sensitivity: total 28 2/119→2/121; regression change ≤ 0.002 | — | `out_fgh_field.txt` vs `out_fgh_record.txt` (diff: largest change 0.002 in ridge 2/8 coefficients; Firth unchanged) | I-only (slopes ≤ 0.002; intercept of ridge 8 −3.686→−3.690; Firth unchanged) |
| 9 | 1,235 candidates, 29 promotions | `result_yokozuna.txt` l.4 | `out.txt` A l.2 | = |
| 10 | 69 wrestlers among yokozuna candidates | `extra2_drop.txt` l.16 | — | X-only |
| 11 | 29 of 29 transitions captured; 1 transition before 1960 | `result_yokozuna.txt` l.4; `extra2_prior.txt` l.15 | `out.txt` A l.3 ("n>=196001: 29 … all: 30") | = |
| 12 | 1,666 ozeki candidates, 67 promotions | `result_ozeki.txt` l.1 | `out_fgh_record.txt` H l.186 | = |
| 13 | 236 wrestlers among ozeki candidates | `extra2_drop.txt` l.16 | — | X-only |
| 14 | all 67 sekiwake in q; 60 with a, p san'yaku | `result_ozeki.txt` l.2 | `out_fgh_record.txt` l.190 | = |
| 15 | 78 transitions, 11 returns | `result_ozeki.txt` l.1 | `out_fgh_record.txt` l.187 | = |

## §3 Types

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 16 | all 16 type cells of Table 3 | `result_yokozuna.txt` l.6–21 | `out.txt` l.5–20 | = (every cell) |
| 17 | YY totals 25–30 | `result_yokozuna.txt` l.61–65 | `out.txt` l.24 | = |
| 18 | XY: 22 with totals 24–26 (14+6+2) | `result_yokozuna.txt` l.49–51 | `out.txt` l.36 | = |
| 19 | YX promoted one with total 27 | `result_yokozuna.txt` l.60 | `out.txt` l.27 | = |
| 20 | XD promotions total 23 | `result_yokozuna.txt` l.46 (XD 24: 0/2, so both promotions below 24) | `out.txt` l.37 ("<24: 2/14"), list R002, R006 tot=23 | = |
| 21 | 19 promotions with Y in q, 16 with Y in p, 6 with no Y, all early | computed from Table 3 and `out.txt` l.42–70 | — | = (both tables) |

## §4 Era

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 22 | early 517 / 16 / 13; late 718 / 13 / 4 | `result_yokozuna.txt` l.70, l.80 | `out.txt` l.121–122 | = |
| 23 | YY 3/3 early, 9/9 late | `result_yokozuna.txt` l.72–73, l.82 | `extra2_era.txt` l.15 | = (X) |
| 24 | band 1: 4/8 vs 3/14; band 2: 6/12 vs 1/13 | `result_yokozuna.txt` l.89–90 | `out.txt` l.123–124 | = |
| 25 | boundary set 10/20 vs 4/27 | `result_yokozuna2.txt` l.15, l.28; `extra2_era.txt` l.14 | `out.txt` l.125 | = |
| 26 | Fisher p 0.34 / 0.030 / 0.012 | `extra2_era.txt` l.12–14 | `out.txt` l.123–125 (0.3426, 0.03021, 0.0123) | = (deterministic; X and I) |
| 27 | permutation p 0.341, 0.031 | `result_yokozuna.txt` l.89–90 | — (I uses Fisher) | DEF (test) |
| 28 | band differences −29, −42, −35 pt | computed from #24–25 (first impl. prints +29pt, +42pt) | — | = |
| 29 | Holm 0.062 for band 2 (printed permutation p); 0.060 with full-precision Fisher p | `extra2_multi.txt` l.17; `extra2_rev_multi.txt` part E (0.060412) | reviewer 0.060412 | X-only; reviewer = |
| 30 | regression n=264, events 29 | `result_yokozuna.txt` l.92 | `out.txt` l.128 | = |
| 31 | late −1.50 [−2.36, −0.70] (ridge 0.5) | `result_yokozuna.txt` l.98 | — | F-only (interval MC) |
| 32 | I: ridge 0.1 −1.81 [−3.32, −1.06]; ridge 1 −1.28 [−1.90, −0.64]; ridge 10 −0.38 [−0.56, −0.16]; Firth −1.76 [−3.36, −0.90] | — | `out.txt` l.129–136 | I-only (DEF: different penalties) |
| 33 | signs of total, championships, Y in q, D/J count positive in all fits | `result_yokozuna.txt` l.94–97 | `out.txt` l.129, 131, 133, 135 | sign agreement (sensitivity) |
| 34 | Y-in-q interval includes 0 (F) | `result_yokozuna.txt` l.96 [−0.38, +1.46] | — | F-only |
| 35 | 254/264 correct | `result_yokozuna.txt` l.99 | — | F-only |
| 36 | composition 25.90 / 25.70; yokozuna 2.25 / 1.96 | `result_yokozuna2.txt` l.45, l.53 | `out_fgh_record.txt` l.55, l.63 (25.900/25.704; 2.250/1.963) | R |
| 37 | composition smallest p 0.20 (earlier championships) | `result_yokozuna2.txt` l.56 (0.203) | `out_fgh_record.txt` l.64 (0.2050) | MC |
| 38 | Table 4.3 cells | `result_yokozuna2.txt` l.42–43 | `out_fgh_record.txt` l.51–52 | = |
| 39 | boundary regression −1.41, −1.47, −1.40, −1.40; yokozuna count +0.01 | `result_yokozuna2.txt` l.57–60 | — | F-only |
| 40 | I: Firth −1.50 to −1.73, ridge −1.55 to −1.65; Firth M4 interval −3.40 to +0.05 (164 replicates excluded, by the magnitude rule, not fitting failures; see R16–R19); ridge M4 −2.91 to −0.26; yokozuna count −0.04 | — | `out_fgh_record.txt` l.68–77 | I-only (DEF) |
| 41 | Table 4.4 (boundaries 1986/01, 1990/01) | `extra2_era.txt` l.2–24 | — | X-only (the 1988/01 rows reproduce I: #22–26) |
| 42 | eight candidates 1986/03–1990/01, 3 promoted / 5 not (dates no longer printed) | `extra2_era.txt` l.26–28 | consistent with `out.txt` l.88–95 list | = |

## §5 Boundary items

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 43 | 47 candidates, 31 wrestlers, 14 promoted | `result_yokozuna2.txt` l.1 | `out_fgh_record.txt` l.5 | = (wrestlers: I-only) |
| 44 | Table 5.1 means (11 items × 3 periods) | `result_yokozuna2.txt` l.3–40 | `out_fgh_record.txt` l.10–47 | R (I prints 3 decimals; every mean rounds to the first impl.'s value) |
| 45 | item "yokozuna with full attendance" | `result_yokozuna2.txt` l.12, 25, 38 | not in I | F-only |
| 46 | Table 5.1 p-values | `result_yokozuna2.txt` | `out_fgh_record.txt` (differences ≤ 0.02, e.g. 0.007 vs 0.0067) | MC |
| 47 | 3 nominal p < 0.05 among 36; Holm 0.25; Bonferroni threshold 0.0014 | `extra2_multi.txt` l.2–6 | — | X-only (applied to first-impl. p) |

## §6 After promotion

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 48 | promoted all: 10.49, 1.41, 0.78, 0.29 | `result_yokozuna.txt` l.104 | — | F-only |
| 49 | YY 10.86, other 10.23 | `result_yokozuna.txt` l.105–106 | `out.txt` l.141 (10.861 / 10.225) | R |
| 50 | absence days YY 1.18, other 1.57 | same | `out.txt` l.142 (1.181 / 1.569) | R |
| 51 | championships per tournament YY 0.35, other 0.25 | same | `out.txt` l.143 (2.083/6 = 0.347; 1.471/6 = 0.245) | R |
| 52 | early 10.98 / 0.85 / 0.82 / 0.29; late 9.88 / 2.09 / 0.73 / 0.28 | `result_yokozuna.txt` l.107–108 | — | F-only |
| 53 | boundary promoted 10.12, 1.75, 0.26 | `result_yokozuna.txt` l.109 | `out.txt` l.146–148 (10.119, 1.750, 1.571/6 = 0.262) | R |
| 54 | boundary passed 10.01, 0.19 | `result_yokozuna.txt` l.110 | `out.txt` l.146, 148 (10.010; 1.152/6 = 0.192) | R |
| 55 | boundary passed absence days 1.31 (I 1.21) | `result_yokozuna.txt` l.110 | `out.txt` l.147 (1.207) | DEF (F averages over tournaments on the roster; I divides by 6; one candidate left the roster) |
| 56 | YY − other +0.64, p 0.43 | `result_yokozuna.txt` l.111 (0.425) | `out.txt` l.141 (+0.636, 0.4257) | = for the difference; p MC |
| 57 | boundary +0.11, p 0.90 | `result_yokozuna.txt` l.112 (0.901) | `out.txt` l.146 (+0.109, 0.8990) | = / MC |
| 58 | wrestler-level +0.625 (p 0.49), 14 vs 23 | — | `out.txt` l.150–151 | I-only |
| 59 | excluding later promoted +0.05 (p 0.95), 14 vs 26 | — | `out.txt` l.156–157 | I-only |
| 60 | 6 wrestlers in both groups | — | `out.txt` l.154 | I-only |
| 61 | 15 of 23 passed-over wrestlers promoted later | `extra2_drop.txt` l.7 | `out.txt` l.160 | = (X and I) |
| 62 | Table 6.2 detectable differences | `extra2_power.txt` l.3–11 | — | X-only (simulated, seed 20261221) |
| 63 | two still yokozuna in 2026/11 | `result_yokozuna2.txt` l.63 | `out_fgh_record.txt` l.81 ("active 2") | = |
| 64 | Table 6.3 means and group means | `result_yokozuna2.txt` l.65–70 | `out_fgh_record.txt` l.116–136 | R (every mean rounds to the first impl.'s value; absence rate = I's "ab0") |
| 65 | Table 6.3 medians | `result_yokozuna2.txt` l.65–70 | — | F-only |
| 66 | Table 6.3 rank correlations +0.18, +0.22, +0.15, +0.04, −0.03, +0.12 | `result_yokozuna2.txt` l.65–70 | `out_fgh_record.txt` l.138–145 (+0.178, +0.218, +0.150, +0.043, ab0 −0.028, +0.121) | R |
| 67 | Table 6.3 p-values | `result_yokozuna2.txt` | `out_fgh_record.txt` | MC |
| 68 | absence early/late 0.210 vs 0.313, p 0.035 (I 0.037); ab15 0.226 vs 0.313, p 0.071 | `result_yokozuna2.txt` l.69 (0.21/0.31, 0.035) | `out_fgh_record.txt` l.133–134 (ab15 p 0.0708, ab0 p 0.0365) | = for means; p MC; ab15 I-only |
| 69 | 3 empty-record tournaments, 5 missing days | — | `out_fgh_record.txt` l.81 | I-only |
| 70 | multiplicity: 1 of 18 nominal (0.035; Holm 0.63); retired 0.032, Holm 0.58 | `extra2_multi.txt` l.10–14 | — | X-only |
| 71 | tenure distribution 6/6/5/8/2 | `result_yokozuna2.txt` l.78 | — | F-only |
| 72 | <12 tournaments 3/11, 3/16; 0 championships 1/11, 1/16 (retired) | `result_yokozuna2.txt` l.79–80 | `out_fgh_record.txt` l.182–183 | = |
| 73 | all 29: <12: 4 and 4; 0 championships 1 and 2 | — | `out_fgh_record.txt` l.147–148 | I-only |
| 74 | Table 6.4 | `extra2_drop.txt` l.2–6 | — | X-only; −2.79 and −2.76 also in `result_yokozuna.txt` l.113 (=, F) |

## §7 Elo

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 75 | all ozeki 18,108, 63.4%, −0.3 | `result_yokozuna.txt` l.116 | `out.txt` l.165 (18108, 0.6338, −0.33) | = (points); intervals MC |
| 76 | previous X 13,954, −0.6 | l.117 | — | F-only |
| 77 | D/J 2,095, 70.5%, +1.0 | l.123 | `out.txt` l.166 | = |
| 78 | run tournament 1,015, 69.7%, −0.7; 72 tournaments | l.118 | `out.txt` l.164 | = (72: I-only) |
| 79 | run subgroups (days 1–8, 9–15, era, ≥ day 10 ≤ 2 losses) | l.119–125 | — | F-only |
| 80 | after third loss 249, 51.0%, −8.4 | l.122 | `out.txt` l.168 | = |
| 81 | yokozuna previous Y 3,444, −0.8 (81.9% I) | l.126 | `out.txt` l.167 | = (points); actual rate I-only |
| 82 | yokozuna after third loss 287, −10.9 (57.5% I) | l.127 | `out.txt` l.169 | = |
| 83 | D/J after third loss 576, +0.9 | l.128 | — | F-only |
| 84 | medians 7–6 and 9–3 | l.129 | — | F-only |
| 85 | intervals F vs I (e.g. −4.6/+2.8 vs −4.20/+2.82) | l.116–128 | `out.txt` l.164–169 | MC (1,000 vs 2,000 replicates; different filters do not change points) |
| 86 | sequential updates: same points | — | `out_sens_elo_sequential.txt` | I-only (sensitivity) |

## §8 Ozeki promotion

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 87 | Table 8.1 every cell | `result_ozeki.txt` l.4–13 | `out_fgh_record.txt` l.194–207 | = |
| 88 | ≥ 33: 48/63; ≤ 32: 19/1,603 (era splits) | `result_ozeki.txt` l.14 | `out_fgh_record.txt` l.206–207 | = |
| 89 | ≤ 27 row 0/1,257 etc. | — | `out_fgh_record.txt` l.204 | I-only (F's table starts at 28; consistent with 1,666 − 409 = 1,257) |
| 90 | 15 not promoted with ≥ 33: 13 not san'yaku, 6 with a ≤ 9 tournament, 4 both. All 15 had at least one of the two recorded features; the reasons for the decisions are unknown | `result_ozeki.txt` l.15 | `out_fgh_record.txt` l.230 | = (13, 6); "all 15" I-only |
| 91 | all 19 low promotions with a, p san'yaku | — | `out_fgh_record.txt` l.210–228 | I-only |
| 92 | era means 32.1, 33.9, 34.5, 33.3; minima 28, 31, 33, 32 | `result_ozeki.txt` l.16–19 | `out_fgh_record.txt` l.233–236 | R |
| 93 | last ≤ 31 promotion in 1985 (year only in the paper and in the output) | `extra2_prior.txt` l.54 | `out_fgh_record.txt` l.223 (n=198509, tot=31) | = |
| 94 | Table 8.2 (number of ozeki) | `result_ozeki.txt` l.34 | — | F-only |
| 95 | regression n 409, events 67, 117 wrestlers | `result_ozeki.txt` l.21 | `out_fgh_record.txt` l.240 | = (wrestlers I-only) |
| 96 | signs of the ozeki regression (5 fits) | `result_ozeki.txt` l.22–31 | `out_fgh_record.txt` l.241–292 | sign agreement (DEF: estimators) |
| 97 | rule ≥ 33 correct 375/409 | `result_ozeki.txt` l.33 | `out_fgh_record.txt` l.252 etc. | = |
| 98 | F regression 391/409; I 390–392; LORO 385–389 | `result_ozeki.txt` l.32 | `out_fgh_record.txt` l.252, 265, 278, 291 | DEF |
| 99 | first impl. matmul warnings: identical coefficients without BLAS | check run (not in outputs) | — | F-only check |

## §9 Ozeki after promotion

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 100 | all 9.24, 1.03; later yokozuna 29/67 | `result_ozeki.txt` l.37 | `out_fgh_record.txt` l.308 (later yokozuna 29) | 29/67 =; 9.24 F-only |
| 101 | ≥ 34 9.19, 33 9.61, ≤ 32 8.98 | `result_ozeki.txt` l.38–40 | `out_fgh_record.txt` l.297–299 | R |
| 102 | later yokozuna 11/31, 8/17, 10/19; eras 11/21, 10/20, 3/11, 5/15; boundary 14/30 | `result_ozeki.txt` l.38–46 | — | F-only |
| 103 | era means 9.37, 9.97, 9.05, 8.22 | `result_ozeki.txt` l.42–45 | `out_fgh_record.txt` l.304–307 | R |
| 104 | boundary 9.27 vs 8.94 (30 vs 46) | `result_ozeki.txt` l.46–47 | `out_fgh_record.txt` l.310 | R |
| 105 | < 8-win tournaments 1.03, 1.19, 0.71, 1.05, 0.86, 0.70, 0.91, 1.80, 0.83, 1.46 | `result_ozeki.txt` l.37–47 | — | F-only |
| 106 | changes −1.86, −2.45, −1.33, −1.54, −1.61 | `extra2_drop.txt` l.10–14 (−1.86 also `result_ozeki.txt` l.49) | — | X-only (−1.86 =, F) |
| 107 | p 0.67 (I 0.66), 0.45, 0.45 (I 0.45), wrestler-level 0.55 | `result_ozeki.txt` l.41, 48 | `out_fgh_record.txt` l.301, 310–311 | MC |
| 108 | rank correlation +0.07, p 0.57 | `result_ozeki.txt` l.49 | `out_fgh_record.txt` l.314 (+0.071, 0.5629) | = (rho); p MC |
| 109 | 12/67 demoted within 12 observed tournaments (index window, not two calendar years) | `result_ozeki.txt` l.37 | `out_fgh_record.txt` l.308 | DEF (windows differ; same count) |
| 110 | 40 of 46 passed boundary tournaments; 32 of 36 wrestlers | `result_ozeki.txt` l.48; `extra2_drop.txt` l.15 | `out_fgh_record.txt` l.311 (36 wrestlers) | 40: = (F and X); 32: X-only |
| 111 | detectable differences 1.2–1.4 | `extra2_power.txt` l.12–14 | — | X-only |
| 112 | none of 6 post-promotion p < 0.05 | `extra2_multi.txt` l.19 | — | X-only |

## §10, §11

| # | Number | Source | Independent | Status |
|---|---|---|---|---|
| 113 | total ≥ 35: 17/19 | sum of `result_ozeki.txt` l.11–13 | `out_fgh_record.txt` l.201–203 | = |
| 114 | 30/76 ozeki boundary | `result_ozeki.txt` l.46–47 | `out_fgh_record.txt` l.310 | = |
| 115 | tachiai: runs 63/14, 38/8 (8 with second yusho), 25/6 early | `extra2_prior.txt` l.6–8 | — | X-only |
| 116 | promotions to 1988/11: 16, YY 3, 9 without Y in q (6 D, 2 J, 1 X) | `extra2_prior.txt` l.12 | consistent with `out.txt` l.42–57 | = |
| 117 | to 2020/11: 26 promotions, 14 via runs, 12 not | `extra2_prior.txt` l.11 | — | X-only |
| 118 | 1989–2020/11: 10, all with Y in q | `extra2_prior.txt` l.13 | consistent with `out.txt` l.58–67 | = |
| 119 | BY sekiwake 633/118, 0.077, 0.079, 39/49, 11/584, +0.777, +0.795, +0.721 | `extra2_prior.txt` l.41–43 | — | X-only |
| 120 | BY ozeki 675/32, 0.065, 11 (0.016), 10/44, 1/631, 415/260, 0/9 2/24 8/11 | `extra2_prior.txt` l.44–47 | — | X-only |
| 121 | tachiai ozeki 10/11, 13/19, 3/12, 0/16; 19/17/31; 5 of 19 | `extra2_prior.txt` l.51–58 | — | X-only (19/17/31 also follows from Table 8.1 promotions) |
| 122 | OA: mean 33.30, median 33 | `extra2_prior.txt` l.51 | `out_fgh_record.txt` l.237 (mean 33.30) | = (median X-only) |
| 123 | OA: p categories 16/11/2, q categories 19/9/1 | Table 3 | `out.txt` A | = |
| 124 | OA: promotions 1988/03–2024/01 all ≥ 26; two in 1987 with 25 | `out.txt` l.56–68 | — | I list (F has the same types and totals) |
| 125 | OA combinations 183; 11/11, 3/8, 6/16 | `extra2_prior.txt` l.19–25 | — | X-only |
| 126 | Sumomasen comparison 37.3, 26.8, 13.68; 33.5, 22.5, 10.32; −3.8 | `extra2_prior.txt` l.36 | — | X-only |
| 127 | nippon.com comparison 33 / 10; 34 / min 32 | `extra2_prior.txt` l.52–53 | — | X-only |

## Revision after ANS-303 (new numbers)

| # | Number in the paper | Source | Reviewer (ANS-303) | Status |
|---|---|---|---|---|
| R1 | §4.2 unpenalised late coefficient −1.95 (−1.947084); max score < 1e-14; LP: no separating direction | `extra2_rev_sep.txt` l.1–9 | −1.947084; score < 3e-8; exact certificate | = (reviewer) |
| R2 | model with YY indicator: quasi-complete separation (12 of 264 strictly separated) | `extra2_rev_sep.txt` l.11–14 | quasi-complete separation | = (reviewer) |
| R3 | boundary set 47 records / 31 wrestlers; early 20/16, late 27/15; no wrestler in both periods | `extra2_rev_cluster.txt` part A | 47/31; 20/16; 27/15 | = (reviewer; 'both periods' X-only) |
| R4 | wrestler-period units 10/16 vs 4/15, Fisher p 0.073 | `extra2_rev_cluster.txt` part A | — | X-only |
| R5 | CR1 difference −0.35, p 0.004 (30 df); cluster bootstrap −0.56 to −0.13 (2,000, none excluded) | `extra2_rev_cluster.txt` part A | — | X-only (MC for the interval) |
| R6 | composition early vs late, CR1: smallest p 0.31 | `extra2_rev_cluster.txt` part C | candidate-level: all > 0.05 | X-only |
| R7 | boundary items, CR1: 5 of 36 nominal, none Holm (min 0.13); total +0.81, CR1 p 0.012, bootstrap +0.21 to +1.43 | `extra2_rev_cluster.txt` part B | — | X-only |
| R8 | late 'championships in p and q' CR1 p 0.004 vs permutation 0.28 | `extra2_rev_cluster.txt` part B; `result_yokozuna2.txt` l.37 | — | X-only |
| R9 | full attendance item: ≥ 10 and 15 definitions give identical values (0 records differ) | `extra2_rev_cluster.txt` part B | means agree under both definitions | = (reviewer) |
| R10 | yokozuna boundary post-6: 14 records/14 wrestlers vs 33/23; 6 in both; cluster bootstrap −1.46 to +1.68; CR1 p 0.89 | `extra2_rev_cluster.txt` part D | 6 in both; [−1.40, +1.72] (2,000) | = (6); MC (interval) |
| R11 | ozeki boundary post-6: 30/30 vs 46/36; 12 in both; cluster bootstrap −0.48 to +1.12; CR1 p 0.44 | `extra2_rev_cluster.txt` part D | 12 in both; [−0.48, +1.19] (2,000) | = (12); MC (interval) |
| R12 | passed-over group of 33 records = 23 wrestlers | `extra2_rev_cluster.txt` part E | 23 wrestlers, 33 records | = (reviewer) |
| R13 | dependence-aware benchmark 2.80 × SE(CR1): 2.25 (yokozuna), 1.17 (ozeki) | `extra2_rev_cluster.txt` part E | — | X-only |
| R14 | §4.2 bootstrap: all fits retain 1,000/1,000 in the re-run (no exclusions); original I runs dropped 0 | `extra2_rev_boot.txt` §4.2; `out.txt` l.130–136 | — | X-only |
| R15 | §4.3 I runs dropped Firth 0/71/138/164, ridge 0/16/17/27 (M1–M4) | `out_fgh_record.txt` l.68–77 | ridge M4 drops 27 (reviewer) | = (reviewer for 27) |
| R16 | re-run classification: no one-class/singular/nonfinite; nonconverged ≤ 2 (Firth M4); all other exclusions by |coef| ≥ 50 through the intercept | `extra2_rev_boot.txt` §4.3 | rule can reject finite fits (reviewer) | X-only (MC counts) |
| R17 | without the magnitude rule: Firth M4 −5.69 to +0.35, M3 −4.62 to −0.18; ridge std changes < 0.04 | `extra2_rev_boot.txt` §4.3 | — | X-only (MC) |
| R18 | F ridge 0.5 boundary models: all replicates retained | `extra2_rev_boot.txt` §4.3 | — | X-only |
| R19 | two yokozuna active (observed 9 and 11 tournaments) | `extra2_rev_censor.txt` part 1 | two of 29 active | = (reviewer for 2) |
| R20 | KM median tenure 27 (quartiles 15, 47); YY 31 vs other 23, log-rank p 0.35; early 23 vs late 31, p 0.55 | `extra2_rev_censor.txt` part 1 | — | X-only |
| R21 | one new ozeki with < 12 tournaments of follow-up (6), demotion already observed; count 12 unchanged | `extra2_rev_censor.txt` part 2 | one with < 12; count 12 unchanged | = (reviewer) |
| R22 | 3 of the 38 new ozeki not promoted to yokozuna still ozeki in 2026/11 | `extra2_rev_censor.txt` part 3 | — | X-only |
| R23 | 17 eligible yokozuna records excluded by next-roster absence; none in boundary set; max total 13; 3 records with q = 2026/11 | `extra2_rev_excl.txt` part 1 | 17; none in boundary set | = (reviewer) |
| R24 | ozeki: 0 records excluded by next-roster condition | `extra2_rev_excl.txt` part 2 | — | X-only |
| R25 | 188 not promoted with totals 22–24; 187 with six complete tournaments | `extra2_rev_excl.txt` part 3 | 188 / 187 | = (reviewer) |
| R26 | no incomplete windows among promoted/boundary (yokozuna and ozeki) | `extra2_rev_excl.txt` part 3 | none among promoted or boundary | = (reviewer) |
| R27 | 12 of 33 passed-over yokozuna records include yokozuna rank within n..n+5 | `extra2_rev_excl.txt` part 4 | 12 of 33 | = (reviewer) |
| R28 | 31 of 46 passed-over ozeki records include ozeki or yokozuna rank within n..n+5 | `extra2_rev_excl.txt` part 4 | 31 of 46 | = (reviewer) |
| R29 | 84 of 401 tournaments with a tie on the maximum; winner always among them | `extra2_rev_excl.txt` part 5 | every champion has the maximum | = (reviewer for the second part) |
| R30 | career entries: 3 empty records, 5 omitted, 10 blank | `extra2_rev_excl.txt` part 6 | 3 / 5 / 10 | = (reviewer) |
| R31 | absence rate early/late: 0.209691/0.312750 (ab0); 0.225663/0.313375 (ab15); 0.227128/0.313375 (all missing as absences) | `extra2_rev_excl.txt` part 6 | 0.209691/0.312750; 0.225663/0.313375; 0.227128/0.313375 | = (reviewer) |
| R32 | aggregate field: boundary counts 10/20, 4/27 unchanged; JJ 1/24, XX 0/860 | `extra2_rev_excl.txt` part 7 | JJ 1/24, XX 0/860 | = (reviewer) |
| R33 | ozeki ≥ 33 promoted: 7 not san'yaku, 15 with a tournament < 10, 2 both | `extra2_rev_lit.txt` part 10 | 7 and 15 | = (reviewer for 7, 15) |
| R34 | ozeki ≥ 33 not promoted: 13, 6, 4 both, 15 at least one | `extra2_rev_lit.txt` part 10 | 13, 6, 4, 15 | = (reviewer) |
| R35 | ≥ 33 with three san'yaku tournaments: 41/43 (vs 48/63) | `extra2_rev_lit.txt` part 10 | 41/43; 48/63 | = (reviewer) |
| R36 | run tournaments 72, distinct wrestlers 43; no entry with > 15 day results | `extra2_rev_lit.txt` part 11 | 72 tournaments, 43 wrestlers; no wrestler twice a day | = (reviewer) |
| R37 | B&Y date split: sekiwake 481/152, ozeki 415/260 | `extra2_rev_lit.txt` part 12 | ozeki 415/260 | = (reviewer for ozeki) |
| R38 | B&Y cohort split (footnote 15): ozeki 315/360 (16/16 wrestlers), sekiwake 460/173 | `extra2_rev_lit.txt` part 12 | 315/360; 460/173 | = (reviewer) |
| R39 | B&Y cohort-split raw sekiwake differences +0.794 / +0.725 | `extra2_rev_lit.txt` part 12 | — | X-only |
| R40 | B&Y Table 3: 0.769 domestic reference group; 0.815 foreign (M+M*F) | Brunello and Yamamura (2023), Table 3 | 0.769 domestic; 0.815 foreign | = (reviewer; [known]) |
| R41 | full-precision Holm: boundary items min 0.241 (36 tests, 3 nominal) | `extra2_rev_multi.txt` part A | 3 nominal, none Holm (10,000 perms) | MC; conclusion = reviewer |
| R42 | full-precision Holm: careers all 29 min 0.696; retired 0.547 | `extra2_rev_multi.txt` parts C–D | 0.630 / 0.576 (from printed p) | MC (different permutations); conclusion = |
| R43 | composition early vs late: 0 of 12 nominal | `extra2_rev_multi.txt` part B | all > 0.05 | = (reviewer) |
| R44 | input manifest: 1,242 files (414 + 414 + 414); combined digest | `extra2_rev_manifest.txt` | — | X-only |
| R45 | software: Python 3.9.6, NumPy 2.0.2, SciPy 1.13.1 | `extra2_rev_manifest.txt` l.1 | — | X-only |

Status "= (reviewer)" means that the reviewer's independent recomputation (written from the definitions without importing our scripts) gives the same value; such numbers are still not labelled [verified] in the paper, where that label is reserved for agreement with the independent implementation. All values above match the reviewer's numbers where the reviewer gave one, except the bootstrap intervals and the permutation-based Holm values, which differ by Monte Carlo variation (different seeds and replicate counts).

## Version 2 (new numbers; revised after ANS-304)

"F" = first implementation (`yokozuna3.py`, `yokozuna4.py`, `ozeki2.py`, `age.py`); "I" = `indep_ijk.py` (`outputs/promotion_verify/out_ijk.txt`); "X3" = `extra3_*.py`, including `extra3_rev_field.py` and `extra3_rev_disclosure.py`. All line numbers refer to the final public outputs (byte-identical to a rerun in the public layout). The column "Reviewer" gives the value of the independent recomputation in `reviews/ANS-304.md` where one exists ("—" = not recomputed or not given).

| # | Number in the paper | Source (F / X3) | Independent value | Reviewer | Status |
|---|---|---|---|---|---|
| V1 | 574 Makuuchi wrestlers, all with birth date; no entry < 17 or > 42 (16,312 entries); candidates 18–40 | `extra3_age.txt` part 1 | `out_ijk.txt` log l.256–258 | 574; 16,312 | = |
| V2 | time-stamp issue affects no candidate record | `extra3_age.txt` part 1 (count 0) | — | — | X-only |
| V3 | age formulas differ ≤ 0.007 years over 2,901 records; no band change | `extra3_age.txt` part 2 | — | 0.006645; 0 changes | X-only, = (reviewer) |
| V4 | yokozuna mixed groups 6/8/19, 4/4/7, 1/1/2 | `result_yokozuna3.txt` l.1–3; `extra3_mixed.txt` | `out_ijk.txt` l.6–8 | same | = |
| V5 | group counts 126, 191, 423 | `extra3_mixed.txt` | `out_ijk.txt` l.6–8 | same | = |
| V6 | four-period rows 272/4/5/5 and 562/2/2/2 | — | `out_ijk.txt` l.9–10 | same | I-only, = (reviewer) |
| V7 | 21 of 29 promotions and 1,187 of 1,206 non-promotions in pure groups | from V4 | — | same | = (arithmetic) |
| V8 | exact reference yokozuna: 4 vs 5.51 (0.151); 7 vs 9.98 (0.103); 1 vs 3.04 (0.069); 1 vs 1.50 (0.500) | `extra3_mixed.txt` (exact; simulation 5.50/0.152, 9.95/0.102, 3.03/0.066, 1.51/0.486) | — | 5.511905/15.0794%; 9.976190/10.3175%; 3.035714/6.8783%; 1.5/50% | X-only, = (reviewer, 6 decimals) |
| V9 | early 16 promoted, min 23, median 26; late 13, 25, 27; passed ≥ 26: 4 (0 Y in q) / 14 (3) | `result_yokozuna3.txt` l.4–5 | `out_ijk.txt` l.11–12 | same | = |
| V10 | passed at or above the lowest promoted total: 62 / 34 | `result_yokozuna3.txt` l.4–5 | — | — | F-only |
| V11 | Table 6.5a means (six-tournament, tenure, championships), n; retired tenure < 12: 3/11, ≤ 2/10, 3/6, ≤ 2/5, 3/14, ≤ 2/8 | `result_yokozuna3.txt` l.6–11 | `out_ijk.txt` l.35–41 | same (exact counts) | = |
| V12 | Table 6.5a medians 29.0, 21.0, 16.5, 26.5, 19.0, 41.5; championships 7.0, 5.0, 2.5, 4.0, 3.0, 8.5 | `result_yokozuna3.txt` l.6–11 (now printed to 1 decimal) | `out_ijk.txt` l.35–41 | same | = |
| V13 | permutation p (three groups) 0.65, 0.46, 0.20, 0.21, 0.29, 0.36; per tournament 0.27, 0.62; log-rank 0.17, 0.51 | `extra3_groups.txt` (b printed) | — | .6474, .4608, .1977, .2116, .2895, .3605; .2626, .6261; .174946, .513415 | X-only (MC; log-rank =) |
| V14 | championships per tournament 0.27/0.19/0.15; 0.20/0.20/0.26 | `extra3_groups.txt` | — | 0.271314, 0.194282, 0.147621; 0.204764, 0.195699, 0.264316 | X-only, = (reviewer) |
| V15 | one-vs-rest benchmarks 1.9–2.3 wins; 21–26 tournaments; 7–15 championships; no-Y championships 6.93 vs observed difference 7.58 | `extra3_groups.txt` | — | 6.93 vs 7.58 | X-only, = (reviewer) |
| V16 | no-Y condition: 4 promoted (all early); 13 records (4 early, 9 late), 10 wrestlers, ≥ 8/10 later yokozuna | — | `out_ijk.txt` l.66–67 | 8 of 10 | I-only, = (reviewer) |
| V17 | six no-Y promotions all early | Table 3 / `extra3_groups.txt` | `out_ijk.txt` l.65 | — | = |
| V18 | Table 6.5b (bins 1–6, 7–12, 13–18, 19+) | `result_yokozuna4.txt` l.2–4; `extra3_groups.txt` | `out_ijk.txt` l.44–58 | first three bins same as the draft's | = |
| V18a | YY second interval: pooled 9.76, equal wrestler weight 9.04 | `extra3_groups.txt` interval table | `out_ijk.txt` l.46 (9.758) | 9.7581 / 9.0389 | X-only, = (reviewer) |
| V19 | ozeki mixed groups 8/63/247, 8/40/119, 11/24/34, 4/5/4 | `result_ozeki2.txt` l.3–6; `extra3_mixed.txt` | `out_ijk.txt` l.19–22 | same | = |
| V20 | group counts 27, 50, 164, 1,135 | `extra3_mixed.txt` | `out_ijk.txt` l.19–22 | same | = |
| V21 | 27 of 67 ozeki promotions in pure groups | from V19 | — | same | = (arithmetic) |
| V22 | exact reference ozeki: 11 vs 14.36 (0.028); 34 vs 65.61 (0.0006); 24 vs 26.05 (0.308); 4 vs 4.53 (0.485) | `extra3_mixed.txt` (exact) | — | 14.359580/2.7919%; 65.612122/0.0555%; 26.045595/30.7732%; 4.533333/48.4698% | X-only, = (reviewer) |
| V23 | Table 8.4b (28–33 and ≥ 34 pooled: 25/25) | `result_ozeki2.txt` l.12 | `out_ijk.txt` l.24 | same (per cell) | = |
| V24 | non-san'yaku: 7/20 at ≥ 33, none at ≤ 32 | `result_ozeki2.txt` l.13 | `out_ijk.txt` l.26 (0/180, 7/20) | same (per cell) | = |
| V25 | Table 8.4c promotions, lowest, median | `result_ozeki2.txt` l.7–10 | `out_ijk.txt` l.27–30 | same | = |
| V26 | Table 8.4c passed at or above the lowest (93, 24, 3, 10); two exceptions over all periods | `result_ozeki2.txt` l.7–11 | — | same | F-only, = (reviewer) |
| V27 | Table 9.2a means, later yokozuna, demotions (≤ 2 shown), mean wins, championships | `result_ozeki2.txt` l.16–26 | `out_ijk.txt` l.71–80 | same | = |
| V28 | Table 9.2a tenure means and medians (18.5, 13.0, 17.0, 7.0, 15.0; 17.0, 15.5, 17.5, 13.0) | `result_ozeki2.txt` l.16–26 (1 decimal) | `out_ijk.txt` l.71–80 | same | = |
| V29 | one first tenure ongoing (in total) | `result_ozeki2.txt` l.21 | `out_ijk.txt` l.70 | — | = |
| V30 | p: 0.37, 0.21, 0.038 (log-rank), 0.27, 0.68, 0.46, 0.071; 0.66, 0.68, 0.68, 0.87, 0.13, 0.14, 1.00 | `extra3_groups.txt` | — | .3746, .2167, .038095, .2700, .6899, .4748, .07085; .6715, .6762, .684362, .8613, .1340, .1338, 1.0000 | X-only (MC; log-rank =) |
| V31 | one-vs-rest benchmarks ozeki 1.2–2.0 wins; 0.35–0.52; 8–20 tournaments | `extra3_groups.txt` | — | 0.3477–0.5247 | X-only, = (reviewer) |
| V32 | Table 9.2b (bins pooled from 19) | `result_ozeki2.txt` l.29–31; `extra3_groups.txt` | `out_ijk.txt` l.82–96 | first three bins same | = |
| V33 | passed 30–32 san'yaku ≥ 10 in q: 40 records, 33 wrestlers, 24 later ozeki, 17 promoted; ≥ 33: 15, 13, ≥ 11/13 | `result_ozeki2.txt` l.34–35 | `out_ijk.txt` l.103–104 | same (13/13) | = |
| V34 | yokozuna age mean 26.1; early 25.9, late 26.4; YY 25.9, one 26.8, none 25.5 | `result_age.txt` l.2–7 | `out_ijk.txt` l.107–108 | 26.1 (mean) | R (different age formulas, same at 1 decimal) |
| V35 | yokozuna age bands 11/9/9 | `result_age.txt` l.16; `extra3_age.txt` part 2 | — | 11/9/9 | X-only, = (reviewer) |
| V36 | ozeki age mean 25.2; periods 24.9, 24.7, 25.3, 26.1; totals 25.4, 25.9, 24.7 | `result_age.txt` l.19–26 | `out_ijk.txt` l.181–183 | 25.2 | R |
| V37 | ozeki age bands 19/14/14/20 | `extra3_age.txt` part 2 | `out_ijk.txt` l.237–240 | same | = |
| V38 | Table 10.2a means 26.6/25.8, 25.9/26.1, (late not shown), 25.7/25.6 | `result_age.txt` l.8–10, 27 | `out_ijk.txt` l.110–112, 184 | 26.6/25.8; 25.9/26.1; 25.7/25.6 | R |
| V39 | candidate-level p 0.42, 0.84, 0.12, 0.85 (F 0.416, 0.835, 0.120, 0.846; I 0.419, 0.839, 0.118, 0.845) | `result_age.txt` | `out_ijk.txt` | .41838, .83861, .11884, .84596 | MC |
| V40 | wrestler level 31 (14), 16 (10), 15 (4), 57 (33); p 0.53, 0.92, 0.25, 0.76 (b printed); benchmarks 2.9, 3.7, 3.8, 2.2 | `extra3_age.txt` part 3 | — | .54257, .92240, .24764, .75276 | X-only (MC) |
| V41 | age bands at the boundaries (4/17, 5/17, 2/7, 3/6; 7/19, 7/18, 7/19, 9/20, 3/10) | `result_age.txt` l.11, 28 | `out_ijk.txt` l.110, 185 | same | = |
| V42 | age coefficient yokozuna F +0.043 [−0.158, +0.237]; boundary +0.102 | `result_age.txt` l.12, 14 | — | +0.043405 [−0.171, +0.237] | F-only (interval MC), = (reviewer, point) |
| V43 | I: Firth +0.079 [−0.119, +0.338]; ridge 1 +0.048 [−0.128, +0.205] | — | `out_ijk.txt` l.122, 129 | — | I-only (DEF) |
| V44 | ozeki age F +0.014 [−0.145, +0.202] (reduced model); I Firth −0.001 [−0.204, +0.241]; ridge +0.004, +0.008, +0.005 | `result_age.txt` l.29 | `out_ijk.txt` l.197–203 | +0.014419 | = (reviewer, point) |
| V44a | ozeki age with full §8.3 covariates: +0.016 (+0.015635) | `extra3_rev_field.txt` part c | — | +0.015635 | X-only, = (reviewer) |
| V45 | interaction F +0.415 [+0.058, +0.942] | `result_age.txt` l.13 | — | +0.414779 | F-only, = (reviewer, point) |
| V46 | interaction I: Firth +0.32 [−0.003, +0.92]; MLE +0.38 [+0.0002, +0.96] (61 replicates excluded by the magnitude rule); ridge 0.25/1/4/16 +0.35/+0.28/+0.17/+0.07, lower ends +0.05/+0.005/−0.003/−0.03 | — | `out_ijk.txt` l.131–154 | — | I-only |
| V47 | three of seven interaction intervals cross zero | V45–V46 | — | — | = (count) |
| V48 | exact rank-sum two-sided 0.11 (17,550 subsets); wrestler level 0.23 and 0.49 | — | `out_ijk.txt` l.165–167 | 0.110883191; 0.225641026; 0.489377289 | I-only, = (reviewer) |
| V49 | nth (both implementations: earlier candidacies, capped at 5): F +0.461 [+0.199, +0.885], age −0.052; I Firth +0.47, ridge 2 +0.33; joint Firth intervals of nth and san_ten include 0 | `result_age.txt` l.33 | `out_ijk.txt` l.206–233 (joint l.224–228) | +0.461291; −0.051707 | = (reviewer, F point) |
| V50 | correlations of age with nth, san_ten, mk_ten +0.25, +0.46, +0.73 | — | `out_ijk.txt` l.205 | — | I-only |
| V51 | Table 10.2b correlations (16 values; −0.52 and +0.07 rounded from full precision) | `extra3_age.txt` part 4 | `out_ijk.txt` l.171–178, 241–248 | all 16 same; −0.524836, +0.074660 | = (rho); p MC |
| V51a | exceedances: retired tenure b = 1 (p 0.0001); ozeki mean wins b = 1; later yokozuna b = 2 (simulated 0.00015), exact 0.000446318; all-29 tenure b = 12 (0.00065) | `extra3_age.txt` part 4 | — | b = 1, 1, 2, 12; exact 0.000446318245 | X-only, = (reviewer) |
| V52 | (removed: retired age-band career medians and last ages) | — | — | — | — |
| V53 | SD of age at the last tournament 2.69 vs at promotion 3.29; slopes 0.30 and −0.70 (printed 0.2967 / −0.7033) | `extra3_age.txt` part 5 | — | 2.69/3.29; 0.2966 / −0.7034 | X-only; slopes differ in the 4th decimal (R) |
| V54 | ozeki by age band: later yokozuna 11/19, 11/14, 4/14, 3/20 (mean wins by band removed) | `result_age.txt` l.34 | `out_ijk.txt` l.237–240 | same | = |
| V55 | Firth later yokozuna: age −0.39 [−0.66, −0.20]; total −0.19 [−0.51, +0.03] | — | `out_ijk.txt` l.250–252 | — | I-only |
| V56 | B&Y: mean ages in Tables 2 and 5; age only in the second-stage regression of estimated fixed effects; Table 7 +0.022 (0.012); Table A4 +0.025; ozeki Table 4 −0.005 to −0.009 | Brunello and Yamamura (2023) | — | supports second-stage description | known |
| V57 | selected family of 51 (24 + 27); 7 nominal; 4 Holm-surviving: 0.0051, 0.0051, 0.022 (exact), 0.031 | `extra3_multi.txt` | — | 51-family: same four; Holm 0.00499975, 0.00719964 (laterY simulated), 0.02142 (exact, 50-family), 0.03054847 (50-family) | X-only (adjusted values differ by family size: 51 vs 50) |
| V58 | interaction bootstrap sign proportion 0.052, not in the family | `extra3_multi.txt` | `out_ijk.txt` l.134 (P(>0)=0.974) | MC SE ≈ 0.010 | = (derived from I) |
| V59 | within part B none survives; within part C four; draft family of 50 gives the same 7 / 4 | `extra3_multi.txt` | — | same | X-only |
| V60 | Table 10 new rows (mean ages 26.1 / 25.2) | §4.5, §8.4, §10.2 | as above | as above | as above |
| V61 | aggregate field: 264 → 265, 191 → 190, 423 → 422, 409 → 411, 1,135 → 1,132; mixed outcome counts unchanged | `extra3_rev_field.txt` part a | — | same | X-only, = (reviewer) |
| V62 | 264-record regression has 57 wrestlers | `extra3_rev_field.txt` part a | `out_ijk.txt` l.116 | 57 | = |
| V63 | disclosure check: 29 / 67 / 47 / 73 records each shown to have another compatible band; none not moved | `extra3_rev_disclosure.txt` | — | draft: 37,700 partitions, 8 forced rows (different, earlier outputs) | X-only |
| V64 | rikishi_info.json SHA-256 (manifest) | `extra3_age.txt` part 1 | — | — | X-only |

*Discrepancies in version 2.* No point estimate disagrees between F and I beyond rounding. Ages agree at the displayed precision under different age formulas (V34, V36, V38). Permutation p-values differ by random draws (V39, V13, V30, V40). The regression coefficients differ by estimator and penalty scale (V42–V49). Against the reviewer's recomputation, every deterministic value agrees; the Holm-adjusted values of V57 differ because the family now has 51 members (the reviewer's 0.02142 and 0.03054847 are for the 50-member family); the slopes of V53 differ in the fourth decimal (0.2967 against 0.2966), which we attribute to the month-approximation age of the first implementation (the paper prints 0.30 and −0.70).

*Disclosure decisions in version 2 (after ANS-304).* Removed or coarsened in every published version-2 output: age medians and extremes; means of groups with fewer than five units (the late boundary promotions, 4); the period-by-age and total-by-age cross-tabulations; the retired-only age-band career medians and last ages; the age-band demotion counts, tenure medians and mean wins of new ozeki; three-decimal ages (now one decimal); counts of 0–2 and their complements (shown as "≤ 2" / "≥ n−2"); active-by-group flags and zero/≥ 10 championship counts; the retired-only tenure summaries beside all-member summaries; the final interval cells (pooled from tournament 19); the per-cell high-total ozeki counts (pooled at 34+, and 33+ / ≤ 32 outside the san'yaku ranks) and the period breakdown of the 33+ exceptions; the "of which san'yaku" counts of Table 8.4c; the time-stamp anomaly (now only "affects no candidate record"). Before the mean wins by ozeki age band were removed, the reconstruction check moved none of the 67 ozeki promotion records when the two-decimal band means were included (with one-decimal person means, a smaller search still left 28 of the 67 unmoved), so they were removed rather than coarsened.

## Differences between implementations (summary)

- **Rounding (R):** all means of Tables 5.1, 6.1 and 6.3 and of §8–§9; the first implementation prints 2 decimals, the independent 3.
- **Random draws (MC):** every permutation $p$ (20,000 vs 10,000 or 20,000 permutations, count/B vs (count+1)/(B+1)) and every bootstrap interval (Elo 1,000 vs 2,000 tournament replicates; regressions 600 vs 1,000 wrestler replicates). Largest $p$ difference seen in the quoted comparisons: 0.02.
- **Definition (DEF):** absence days per tournament after the decision (row 55); demotion within 12 tournaments (row 109, same count); regression estimators and penalties (rows 31–40, 96–98); Elo record filter and within-day update order (row 85, identical points).
- **Not independently recomputed:** all `extra2_*` results except where marked "=" against I, and the first-implementation-only rows (F-only).

## Corrections made while writing

- The first implementation's band-1 difference is printed as "+29pt" (early minus late); an early draft of the text had −36 points, corrected to −29.
- The first implementation's after-6 "6 場所内に番付から消えた 1" for the boundary passed-over group explains the absence-day difference in row 55.
- The first implementation's ozeki output also prints "境界: 見送り … 2 年以内に陥落 46/46"; for passed-over candidates (not ozeki), every non-ozeki rank counts as a "fall", so this number is not meaningful and is not used.
