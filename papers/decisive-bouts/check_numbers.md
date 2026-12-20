# Sources of the numbers in paper.md

Paths follow the layout of the public repository (`scripts/analysis/`, `scripts/verify/`, `scripts/paper/`, `outputs/analysis/`, `outputs/verify/`, `outputs/paper/`). "Heading" is the heading or line label in the output file. Where two files give slightly different values, the column "Note" says which one the paper uses.

| # | Paper § | Number in the paper | Source file | Heading / line | Note |
|---|---|---|---|---|---|
| 1 | §2.1 | 189,449 bouts, 400 tournaments (1960/01–) | `outputs/verify/out_real.txt`; `outputs/verify/v3_main_out.txt` | line 1 "1960/01 以降 189449"; "== 第1版 全期間 取組数=189449 場所数=400" | same in `outputs/analysis/result_v5.txt` header |
| 2 | §2.1 | 196,964 bouts, 411 tournaments | `outputs/analysis/result_v1.txt` | line 1 | |
| 3 | §2.1 | 494 wrestler-tournaments, 7,057 wrestler-days, 0 disagreements | `outputs/paper/extra_srccheck.txt` | summary lines | also `outputs/verify/src_check_summary.txt` |
| 4 | §2.1 | 76 day-15 7–7 entries identical | `scripts/verify/src_check/table77.py` | printed totals `'n77': 76` (output not saved to a file; re-run read-only) | |
| 5 | §2.2 | log loss 0.66450 (K=12), 0.66519 (K=8), 0.66514 (K=16) | `outputs/verify/out_real.txt` | line 2 "Elo1 … K 選択" | |
| 6 | §2.2 | 0.66530 / 0.67714 / 0.66415 | `outputs/verify/out_real.txt` | lines 6–9 | |
| 7 | §2.2 | calibration 0.078/0.075, 0.922/0.925 | `outputs/analysis/result_v1.txt` | line 2 "較正" | |
| 8 | §3.1, Abstract | 2,983 bouts, 0.686 vs 0.496, +19.0 [+17.2, +20.8] | `outputs/verify/out_real.txt` | B, "基準 Elo1 全期間・全体" | `outputs/analysis/result_v1.txt` §1 gives +19.0, z=+21.1; `outputs/paper/extra_5yr.txt` gives [+17.2, +20.7] (other seed) |
| 9 | §3.1 | Makuuchi +19.7 (1,712); Juryo +18.1 (1,271) | `outputs/verify/out_real.txt` | B, Elo1 "全期間・幕内/十両" | |
| 10 | §3.1 Table 3.1 | Elo2 +19.1 [17.3, 20.8]; Logit +19.2 [17.4, 21.0]; Logit+Elo2 +19.1 [17.3, 20.9] | `outputs/verify/out_real.txt` | B, "基準 Elo2 / Logit / Logit+Elo2 全期間・全体" | |
| 11 | §3.2 | +0.02, +0.00, −0.12; single runs −1.93 to +1.84; others −0.26 to +0.13 | `outputs/verify/out_sim_0_50_100.txt` | "sigma = 0.0 / 50.0 / 100.0" blocks | |
| 12 | §3.2 | five settings −0.4 to 0.0 | `outputs/verify/v2_A_sim_out.txt` | "7-7 全体(相手≠7-7)" | |
| 13 | §3.3 Table 3.3 | 1,042 / +20.2 [17.4, 23.2]; 958 / +25.7 [22.9, 28.4]; 471 / +12.2 [7.8, 16.6]; 512 / +10.3 [6.3, 14.3] | `outputs/verify/out_real.txt` | B, Elo1 era rows | `outputs/paper/extra_5yr.txt` era intervals differ by ≤0.2 (seed); paper uses verify |
| 14 | §3.3 | division by era 21.5/18.8/26.8/24.1/14.0/8.9/8.4/12.8 | `outputs/verify/out_real.txt`; `outputs/analysis/result_v1.txt` | B; §2 | v1 Juryo 1960–79 = +18.7, verify +18.8; paper uses verify |
| 15 | §3.3 | kk_both 2000/01–11/01 +0.435 (0.111), 2011/05– +0.440 (0.099), diff +0.005 (0.149), z 0.03 | `outputs/verify/v3_test_out.txt` | "第2版 kk_both" | |
| 16 | §3.4 Table 3.4 | all 14 five-year rows (n, observed, expected, diff, interval) | `outputs/paper/extra_5yr.txt` | "Five-year bins" | |
| 17 | §3.4 | two-year bins +6.4 (2017–18), +12.2 (2021–22), +6.4 (2023–24) | `outputs/analysis/result_v1.txt` | §3 | |
| 18 | §3.5 | 8–6: 904, +25.8 [22.8, 28.5]; pre 763 +27.6; post 141 +15.9 [9.5, 22.2] | `outputs/verify/out_real.txt` | B, "相手8-6" | v1 §1 gives +25.7; paper uses verify |
| 19 | §3.5 | 9–5 +19.1; 6–8 +16.9; 5–9 +22.1 (+ pre/post) | `outputs/verify/out_real.txt` | B, "相手9-5/6-8/5-9" | v1: 6–8 +16.8, 5–9 +22.0 |
| 20 | §3.5 | 10–4 +4.4 (212), z +1.3; 4–10 +19.9 (191); ≥8 wins 1,705 +18.7; ≥8 losses 1,258 +19.4 | `outputs/analysis/result_v1.txt` | §1 | |
| 21 | §3.5 | 10–4 raw 0.500 overall, 0.397 post (63) | `outputs/verify/out_real.txt` | A, "相手10-4" | |
| 22 | §3.5 | controls −1.7 (3,993), +0.6 (2,889) | `outputs/analysis/result_v1.txt` | §5 | |
| 23 | §3.6 Table 3.6 | all rank rows | `outputs/analysis/result_v1.txt` | §6 | |
| 24 | §3.7 | 1.87 (18,075; 23.3%, 12.5%); 1.19 (5,459; 18.1%, 15.3%) | `outputs/analysis/result_v1.txt` | §8 | |
| 25 | §4 Table 4 | 954/820 −11.8 [−15.3, −8.6]; 188/157 +0.7 [−7.5, 8.5]; 421/342 +1.8; 142/110 +0.6 | `outputs/verify/out_real.txt` | D, Elo1 rows | same n and values in `outputs/analysis/result_v1.txt` §7 |
| 26 | §4 | other baselines −10.4 to −11.1; +1.0 to +1.9 | `outputs/verify/out_real.txt` | D | |
| 27 | §4 | 668 −14.6; 125 +3.2 | `outputs/verify/out_real.txt` | D, "直後の再戦が懸かっていない場合のみ" | |
| 28 | §4 | meeting after next −1.9 (663) | `outputs/analysis/result_v1.txt` | §7 "勝った後の次々戦" | |
| 29 | §4 | simulation +0.75 to +3.60 | `outputs/verify/out_sim_D.txt` | all lines | |
| 30 | §5 Table 5 | day 14 win +12.2 (2,643) [10.3, 14.1]; post +5.1 (570) [0.9, 9.3] | `outputs/verify/out_real.txt` | C, "14日目 7勝" Elo1 | |
| 31 | §5 Table 5 | day 14 loss +7.9 (2,426); post +1.5 (532) [−3.0, 5.7] | `outputs/verify/out_real.txt` | C, "14日目 7敗" Elo1 | |
| 32 | §5 Table 5 | day 13 win +6.1 (2,745); day 13 loss +1.3 (2,511); era cells | `outputs/verify/out_real.txt` | C, "13日目" Elo1 | |
| 33 | §5 | Logit post +4.3 [+0.1, +8.3] | `outputs/verify/out_real.txt` | C, 14日目 7勝 Logit | |
| 34 | §5 | days 10–12 between −1.7 and +1.2 | `outputs/analysis/result_v1.txt` | §4 | |
| 35 | §5 | kk_win +0.931 (0.090), kk_loss +0.499 (0.088); post +0.433 (0.196), +0.123 (0.186) | `outputs/verify/v3_main_out.txt` | "第2版 全期間", "第2版 2011/05-" | |
| 36 | §6 | 186 kadoban tournaments, 1,135 ozeki-tournaments, 148 full | `outputs/verify/v2_B_out.txt` | lines 1–2 | `outputs/analysis/result_v2.txt` D last line: 185, 149 full, 45 at 8 wins; paper uses verify (186/148/44) |
| 37 | §6 | 1 at 7 wins, 44 at 8 wins, 90.5% ≥ 8 | `outputs/verify/v2_B_out.txt` | line 3–4 | |
| 38 | §6 | non-kadoban 23 at 7 wins, 131 at 8 | `outputs/verify/v2_B_out.txt` | line 5 "参考" | |
| 39 | §6 | comparison-group Elo threshold 1791.2 | `outputs/verify/v2_B_out.txt` | "比較群の Elo 下限" | |
| 40 | §6 Table 6 | kadoban 7 wins +8.4 (216) [4.0, 13.6]; 8+ −8.9 (450) [−14.4, −3.9]; day-15 7–7 +45.2 (14) [30.5, 56.3]; 0.929 | `outputs/verify/v2_B_out.txt` | "-- カド番大関" | identical in `outputs/analysis/result_v2.txt` D |
| 41 | §6 Table 6 | non-kadoban and comparison-group columns | `outputs/verify/v2_B_out.txt` | "-- 非カド番大関", "-- 関脇・小結・前頭4枚目以内" | |
| 42 | §6 | diff-of-diffs −6.7 [−12.1, −1.5]; days 13–15 −11.0 [−16.9, −5.3] | `outputs/verify/v2_B_out.txt` | "差の差" | |
| 43 | §6 | vs opponent at 7 wins −21.9 (69) [−35.0, −9.3], 0.362/0.581; 7 losses −18.9 (20); others −5.9 (361) | `outputs/verify/v2_B_extra_out.txt` | lines 1–3 | |
| 44 | §6 | non-kadoban vs 7 wins −10.2 (305); others −1.6 | `outputs/verify/v2_B_extra_out.txt` | lines 6, 8 | |
| 45 | §6 | by opponent rank −13.5 (240), −3.7 (210) | `outputs/verify/v2_B_out.txt` | "相手の地位で分ける" | |
| 46 | §6 | eras +8.7 (151) / +7.6 (65) [−1.9, 18.2]; −9.8 (334), −6.4 (116) | `outputs/verify/v2_B_out.txt`; `outputs/verify/v2_B_extra_out.txt` | "取組前 7 勝 の時代別"; lines 4–5 | v1 (`outputs/analysis/result_v2.txt` D) gives +8.8 for pre-2011; paper uses verify |
| 47 | §6 | simulation 7 wins −0.2 to +1.7; 8+ −0.8 to +3.7; day 15 −5.8 to −0.6 | `outputs/verify/v2_B_out.txt` | "模擬世界" block | |
| 48 | §7.1 | −15.2 (635) [−18.8, −11.4]; independent −15.3 (634) | `outputs/analysis/result_v4.txt`; `outputs/verify/v2_A_out.txt` | "基準の偏りの点検"; A-6 (i) | |
| 49 | §7.2 Table 7.2 | M2era/M2all/M1 bins, event a | `outputs/verify/v2_A_out.txt` | A-3 (M2era / M2all / M1), "事象 a" 全期間 | |
| 50 | §7.2 Table 7.2 | analyze4 by era: <0.05 +0.5 (4,740); ≥0.4 +18.2 (138) [10.8, 26.1] | `outputs/analysis/result_v4.txt` | "確率表は時代別", 十両→幕下 全期間 | |
| 51 | §7.2 | slopes a +34.8 [23.5, 45.3], pre +41.2, post +17.5 [−7.2, 38.9]; b +18.8, post +7.9; c +16.8, post +6.3 | `outputs/verify/v2_A_out.txt` | A-5 | first implementation +35.5/+41.6/+19.2 in `outputs/analysis/result_v4.txt` |
| 52 | §7.2 | sim a bins −3.9 to +1.6; c σ=75 +3.2 to +4.5; real c +10.2, +9.2 | `outputs/verify/v2_A_sim_out.txt`; `outputs/verify/v2_A_out.txt` | "A3 事象a/c"; A-3 事象 c | |
| 53 | §7.2 | within-wrestler bias +6 to +15 (a, b), −9 to −14 (c) | `outputs/verify/v2_A_sim_out.txt` | "(iii)正味" | |
| 54 | §7.3 | +30.7 (250) [25.3, 35.8]; +18.0 (2,443); gap +12.7 [7.1, 18.5]; pre +11.4 [5.3, 17.3]; post 19 bouts, +13.7 [−10.9, 34.0] | `outputs/verify/v2_A_out.txt` | A-4 "十両+前頭" | |
| 55 | §7.3 | simulated −5.2 to −3.3; −0.2 to +0.2 | `outputs/verify/v2_A_sim_out.txt` | "A4" | |
| 56 | §7.4 | a +1.333 (0.086); first impl. +1.390 (0.084); with position +1.527 (0.098) | `outputs/verify/v3_main_out.txt`; `outputs/analysis/result_v5.txt`; `outputs/verify/v3_def_out.txt` | "第1版 全期間"; "モデル 1 全期間"; "第1版+番付位置" | |
| 57 | §7.4 | post a +0.619 (0.132) z 4.69; first impl. +0.498 (0.154) | `outputs/verify/v3_test_out.txt`; `outputs/analysis/result_v5.txt` | "第1版 a"; "モデル 1, 2011/05〜" | the two implementations differ by 0.12 here |
| 58 | §7.4 | null −0.48 to −0.65; with position +0.06 to +0.23; z 8.3–9.6, 4.0–4.9 | `outputs/verify/v3_sim2_out.txt`; `outputs/verify/v3_test_out.txt` | "第1版 [e3]", "第1版+番付位置 [all]"; "第1版 a", "第1版+番付位置 a" | |
| 59 | §7.4 | diff −0.264 (0.266) z −0.99; −0.169 (0.289) z −0.58 | `outputs/verify/v3_test_out.txt` | "第1版 a", "第1版+番付位置 a" | |
| 60 | §7.5 | c +0.401 (0.068) vs null +0.31 to +0.38; position +0.203 vs −0.28 to −0.05 | `outputs/verify/v3_sim2_out.txt` | "第1版 [all]", "第1版+番付位置 [all]" | |
| 61 | §7.5 | b post with position +0.350 (0.161) vs +0.05 to +0.13 | `outputs/verify/v3_sim2_out.txt` | "第1版+番付位置 [e3]" | |
| 62 | §8 | 248 tournaments; 20.6%, 77.4%, 1.6% | `outputs/verify/v2_C_out.txt` | lines 1–3 | |
| 63 | §8 Table 8 | T=30..34 and all bouts | `outputs/verify/v2_C_out.txt` | "既定定義" | T=32: `outputs/analysis/result_v2.txt` E gives +15.6, verify +15.7; paper uses verify |
| 64 | §8 | day 13+ +22.7 (47) [13.1, 31.5]; before +6.4; vs yokozuna/ozeki +23.7 (29) | `outputs/verify/v2_C_out.txt` | "T=32 の内訳" | |
| 65 | §8 | pre +14.5 (60); post +18.6 (23) [3.4, 33.7] | `outputs/verify/v2_C_out.txt` | "時代別" | |
| 66 | §8 | definitions +11.8 to +17.2 | `outputs/verify/v2_C_out.txt` | "定義の頑健性" | |
| 67 | §8 | T=32 minus other bouts +12.5 [4.7, 20.6] | `outputs/verify/v2_C_extra_out.txt` | line 2 | |
| 68 | §8 | net −1.1; simulated net −10.8 to −12.6; real−sim +9.7 to +11.5 | `outputs/verify/v2_C_out.txt`; `outputs/verify/v2_C_null_out.txt` | "T=32 正味"; all T=32 lines | |
| 69 | §8 | sim raw T=32 −5.0 to −0.1 | `outputs/verify/v2_C_out.txt` | "模擬世界" T=32 | |
| 70 | §9.1 | kk = 1 (n 1,999), 0.5, 0.2095 | `outputs/verify/v3_main_out.txt` | "kk check" | |
| 71 | §9.2 Table 9.2 | all version-1 coefficients by era | `outputs/verify/v3_main_out.txt` | "== 第1版 …" | |
| 72 | §9.2 | kk_both +0.763, +0.815, +1.030, +0.435, +0.440; kk_far +0.431 | `outputs/verify/v3_main_out.txt` | "== 第2版 …" | first impl. kk_both +0.758 (`outputs/analysis/result_v5.txt` モデル 2) |
| 73 | §9.3 | kk null −0.05 to −0.08, z 3.9–4.3; kk_both null −0.04 to 0.00, z 4.4–4.9 | `outputs/verify/v3_test_out.txt` | "第1版 kk", "第2版 kk_both" | |
| 74 | §9.3 | kk_far diff +0.006 (0.153); corrected z −1.1 to +0.5 | `outputs/verify/v3_test_out.txt` | "第2版 kk_far" and all rows | |
| 75 | §9.3 | bin coefficients 0.039 … 0.716; post −0.060 to +0.097, 0.417 (0.104); 2000s 0.044–0.054, 0.196 (0.077), 0.441 (0.111) | `outputs/verify/v3_def_out.txt` | "kk 区分ダミー" | |
| 76 | §9.3 | quadratic post −0.102 (0.170), +0.538 (0.190) | `outputs/verify/v3_def_out.txt` | "kk+kk²" 2011/05- | |
| 77 | §9.3 | residual −1.6 ±1.4 vs +3.9 | `outputs/verify/v3_def_out.txt` | "(f)" 2011/05- | |
| 78 | §9.3 | first impl. +4.4, +10.6, +11.7, +20.6 | `outputs/analysis/result_v5.txt` | "比例" block | |
| 79 | §9.3 | kkdone +0.012 to −0.178; post +0.077 to −0.082 | `outputs/verify/v3_b_out.txt` | "除外なし" (全期間, 2011/05-) | |
| 80 | §9.3 | kk_far +0.431 to +0.831; post +0.160 to +0.681 | `outputs/verify/v3_a_out.txt` | F0–F6 | |
| 81 | §9.3 | a +1.338→+1.559; b +0.904→+1.168; c +0.393→+0.163; null a −0.37 to −0.67, b −0.45 to −0.73 | `outputs/verify/v3_c_diag_out.txt` | "実データ 基本/+番付位置", "N0#7…N2#9 基本" | |
| 82 | §10 | 304,263 bouts | `outputs/analysis/result_v3.txt` | line 1 | verify counts 304,296 (`outputs/verify/v3_main_out.txt` line "全取組(幕下含む)") |
| 83 | §10 | 9,155 rows, +0.6 (z +1.1); 8,592 vs 3–3; 40 rows +18.9; 523 rows +8.5 (z +3.9) | `outputs/analysis/result_v3.txt` | §2 | |
| 84 | §10 | direct bouts 1,559, −5.2 | `outputs/analysis/result_v3.txt` | §3 | |
| 85 | §10 | Juryo 7–7 vs Makushita 91, +5.4; vs sekitori 1,271, +18.0 | `outputs/analysis/result_v3.txt` | §1 | |
| 86 | §10 | upper Makushita +13.0 (335, z 4.8), +11.0 (73), +0.2 (34,375) | `outputs/analysis/result_v3.txt` | §5 | not verified |
| 87 | §11.1 | 65 query strings | search log (not in the repository) | table rows | |
| 88 | §11.3 | Suzuki Table 3: 83 wrestlers, 69 wins; per-tournament values | Suzuki (1979), scanned full text (not in the repository) | p. 26, Table 3 (read from page image) | |
| 89 | §11.3 | our Makuuchi 66/78 (rule i), 14 of 18 coincide | `outputs/paper/extra_suzuki.txt` | "Makuuchi" line and per-basho list | comparison done by hand against Table 3 |
| 90 | §11.3 | Miyake table 211–50 (.808), year rows | NDL full-text search fragments (not in the repository) | p234 fragments | rows 1982/1983 reconstructed from OCR |
| 91 | §11.3 | our 27–7 … 27–6; 18–3; 209–52 (.801); variant C 200–54 | `outputs/paper/extra_miyake.txt` | "#### A", "#### C" | 209–52 = 218–55 minus Sep/Nov 1988 (9–3); computed by hand from the per-basho list |
| 92 | §11.4 | Watanabe 113/156, 51/87, 61/118, 112/155, z 1.39, p 0.164 | Watanabe (2026), full text (not in the repository) | §III, Table 1–2 | |
| 93 | §11.4 Table 11.4 | 113/138, 18; 112/137, 18; 51/74, 13; 61/96, 22 | `outputs/paper/extra_watanabe.txt` | "opponent in Makuuchi or Juryo" | an earlier internal note gave 110/152 and 110/134 for the first period; the recomputation and the reviewer give 113/156 and 113/138 |
| 94 | §11.4 | Makuuchi-only sums 109/146, 108/145, 50/78, 59/116 | `outputs/paper/extra_watanabe.txt` | "opponent in Makuuchi only" | |
| 95 | §11.4 | raw 250/336, 188/295, 170/288 | `outputs/paper/extra_watanabe.txt` | "Raw win rate" | |
| 96 | §11.2 | D&L 1989/01–2000/01, over 32,000 bouts, 25 / 15 / 11 / 5 percent, seven percent, 26.0% vs 12.2% | Duggan & Levitt (2002) full text | §I and §III | not in the repository |
| 97 | §11.2 | Dietl et al. 1995/01–2006/11, 33,734 bouts; 12/24, 14.5/18, 14/20.5% | Dietl, Lang & Werner (2010) full text (working-paper version) | §3.1, Figure 1 text | not in the repository |
| 98 | §11.2 | Hori & Iwamoto 1988/11–2012/07, 390,000 bouts, 8 tournaments from 2011/05 | CIS DP 580 full text | §1, appendix table | not in the repository |
| 99 | §2.6, §12 | empty days 1965/03 d7, 1965/05 d6, 1978/11 d5 (70/73/61 empty entries) | `outputs/paper/extra_missingdays.txt` | first block | |
| 100 | §11.2 | 93 tournaments from 2011/05 | `outputs/verify/v3_main_out.txt` | "第1版 2011/05- … 場所数=93" | |

## Numbers added in the revision after review ANS-302

| # | Paper § | Number in the paper | Source file | Heading / line | Note |
|---|---|---|---|---|---|
| 101 | §2.2 | log loss with 1600/1500: 0.664333 (K=12), 0.664961 (K=8), 0.664994 (K=16); +18.9 / +19.1 at K=8/16 | `outputs/paper/extra_rev_records.txt` | part (3) | reviewer: same values |
| 102 | §2.2, §5 | day-14 win side 2011/05-: clustered p 0.01769, Bonferroni 0.07078 | `outputs/paper/extra_rev_multiplicity.txt` | "day 14, win side" | reviewer: same values |
| 103 | §2.5 | +19.012 (1600/1500) vs +19.019 (1650/1500) | `outputs/paper/extra_rev_records.txt` (main selection); reviewer report | "Main selection (check)" | +19.0186 from the reviewer's rerun with 1650 |
| 104 | §2.6, §12 | 26 recovered bouts, 17 wins (3/7, 9/11, 5/8); 5 bouts 7–7 vs 7–7; 2,063/3,009 = 68.56%, +18.98 | `outputs/paper/extra_rev_records.txt` | part (13) | reviewer: same values |
| 105 | §3.5 | opponent 8–6 +25.747, 6–8 +16.849, 5–9 +22.030, 9–5 +19.097 (first implementation's Elo) | `outputs/paper/extra_rev_records.txt` | "Main selection (check)" | independent implementation: +25.8, +16.9, +22.1, +19.1 |
| 106 | §3.5 | 20 opponents with neither 8 wins nor 8 losses | `outputs/paper/extra_rev_records.txt` | part (16) | 1,705 + 1,258 + 20 = 2,983 |
| 107 | §3.5 | controls: 3,993 rows = 3,355 bouts; 2,889 rows = 2,584 bouts | `outputs/paper/extra_rev_records.txt` | part (16) | reviewer: same values |
| 108 | §3.6 | 3 yokozuna focal rows | `outputs/paper/extra_rev_records.txt` | part (16) | 2,980 + 3 = 2,983 |
| 109 | §4 | links 820/157/342/110; distinct rematch bouts 813/155/340/109; 1,429 links, 1,410 distinct; 3 cross-boundary links | `outputs/paper/extra_rev_records.txt` | part (12) | reviewer: 813, 155, 1,429, 1,410, 3 |
| 110 | §5 | win − loss side +4.344 [+1.78, +7.13]; 2000/01–2011/01 +2.880 [−4.12, +9.80]; 2011/05- +3.631 [−2.10, +9.59] | `outputs/paper/extra_rev_records.txt` | part (8) | reviewer: +4.344 [+1.696, +6.971] and +3.631 [−2.311, +9.552]; random draws |
| 111 | §5 | rows with < 13 outcomes: 33 win side, 46 loss side; 13-outcome +12.418 (2,610) / +8.226 (2,380), difference +4.192 [+1.45, +6.95] | `outputs/paper/extra_rev_records.txt` | part (8) | reviewer: 33, 46, +12.418, +8.226 |
| 112 | §6 | kadoban 186 all entries, 185 with 15-entry record; 149/45, 148/44, 139/43 by attendance rule; 8+ wins 135/134/126 | `outputs/paper/extra_rev_ranks.txt` | part (9) | reviewer: 186, 185, 149/45, 148/44, 139/43 |
| 113 | §6 | kadoban − non-kadoban: +5.2 [−0.0, +11.0] at 7 wins; +2.3 [−0.1, +4.7] at 0–7 wins; kadoban 0–7 wins +2.2 (1,932) | `outputs/verify/v2_B_out.txt` | "差の差", "取組前 0-7 勝" | |
| 114 | §8 | written rule 253 runs / 86 bouts (+15.75); coded rule 248 / 83 (+15.65); 5 added runs with a Juryo tournament; 3,518 other bouts | `outputs/paper/extra_rev_ranks.txt` | part (10) | reviewer: 253/86 and 248/83 |
| 115 | §8 | within-run contrast −1.1 [−8.8, +6.5] | `outputs/verify/v2_C_out.txt` | "T=32 正味" | |
| 116 | §7.1 | reversed adjacent pairs 17.8/17.6/5.4% (weighted 19.2/4.8/2.3%); two-period tables 22.5/18.1/5.6% and 23.5/14.5/19.7% | `outputs/paper/extra_rev_tables.txt` | part (4) | new diagnostic; not computed by the reviewer |
| 117 | §7.3 | 2,693 maegashira/Juryo focal rows | `outputs/paper/extra_rev_records.txt` | part (16) | reviewer: same |
| 118 | §7.4 | leave-tournament-out a +1.329 (0.086), +0.605 (0.133) | `outputs/verify/v3_def_out.txt` | "第1版 表=loo" | reviewer: same |
| 119 | §9.1 | 67 of 4,152 kk=1 rows not at 7–7 | `outputs/paper/extra_rev_records.txt` | part (16): 67 rows | 4,152 = 2,983 + 1,102 (7–7 vs 7–7 rows) + 67 |
| 120 | §9.3 | quadratic kk2 +0.457 (0.242) in 2000/01–2011/01 | `outputs/verify/v3_def_out.txt` | "[2000-2011/01 …] kk2" | |
| 121 | §10 | 19,012 of 24,632 Makushita entries 1960–1989 inconsistent; 0 from 1990 | `outputs/paper/extra_rev_makushita.txt` | both lines | reviewer: 19,012 / 24,632 |
| 122 | §10 | upper Makushita = zero-based position ≤ 30 half-ranks (31 entrants) | `scripts/analysis/analyze3.py` | `pos_top[...] > 15` with `pos_top = k/2` | |
| 123 | §11.3 | Suzuki rules (i) 66/78, 14 of 18; (ii) 66/79, 15 of 18; (iii) 69/85, 16 of 18 | `outputs/paper/extra_rev_records.txt` | part (15) | reviewer: 66/78, 66/79, 69/85, 16 of 18 |
| 124 | §11.3 | Miyake to 1988/07, Makuuchi opponents only: 191–51 | `outputs/paper/extra_miyake.txt` | "#### C": 1979–1987 rows (173–48) + "through the July basho only: 18-3" | reviewer: 191–51 |
| 125 | §11.4 | z 0.9845 p 0.3249 (pooled); z 0.9890 p 0.3227 (unpooled); 181/227 = 79.74% | `outputs/paper/extra_rev_tables.txt` | part (14) | reviewer: same |
| 126 | §11.4 | Makuuchi-only 1989/01–1999/11: 108/145 | `outputs/paper/extra_watanabe.txt` | "opponent in Makuuchi only", "1989/01-1999/11 (Watanabe Table 2 row)" | reviewer: same |

## Differences between implementations, classified

"First" = first implementation (`scripts/analysis/`, `scripts/paper/`), "Independent" = `scripts/verify/`, "Reviewer" = recomputation in review ANS-302. Classes: **rounding** = the same definition and estimator, values differ only around a rounding boundary (mostly because of the Elo initial value 1600 vs 1650 for Makuuchi entrants); **random draws** = bootstrap or simulation with different seeds or replicate counts; **eligibility** = a different selection or counting rule; **model** = a different estimator (probability table, Elo divisions, model specification). Numbers in the paper carry [verified] / † only when no difference of any class remains at the displayed precision.

| Paper § | Quantity | First | Independent | Reviewer | Class | Shown in paper |
|---|---|---|---|---|---|---|
| §2.2 | log loss at K=12 | 0.664333 (1600) | 0.66450 (1650) | 0.664333 (1600) | model (initial value) | both, labelled |
| §3.1 | day-15 7–7 difference | +19.012 | +19.019 | +19.012 | rounding (same at 0.1) | +19.0 [verified] |
| §3.1 | interval | [+17.2, +20.7] (`extra_5yr`), [+17.2, +20.9] (`result_v4`) | [+17.2, +20.8] | [+17.24, +20.77] | random draws | independent |
| §3.3 | era intervals | — | [17.4, 23.2], [22.9, 28.4], [7.8, 16.6], [6.3, 14.3] | [17.06, 23.06], [22.87, 28.62], [7.65, 16.64], [6.27, 14.32] | random draws | independent |
| §3.3 | Juryo 1960–79 | +18.7 | +18.8 | — | rounding | both |
| §3.5 | opponent 8–6 / 6–8 / 5–9 | +25.7 / +16.8 / +22.0 | +25.8 / +16.9 / +22.1 | +25.7 / +16.8 / +22.0 (1600) | rounding (initial value) | both |
| §4 | intervals | — | [−15.3, −8.6], [−7.5, 8.5], [−3.3, 6.8], [−8.4, 9.5] | [−15.16, −8.50], [−7.67, 8.18], [−3.33, 6.84], [−8.16, 9.67] | random draws | independent |
| §5 | day-14 joint contrast interval | [+1.78, +7.13] | — | [+1.70, +6.97] | random draws | first |
| §6 | kadoban tournaments | 185 | 186 | 186 / 185 | eligibility (15-entry record filter) | both explained |
| §6 | fought in full / exactly 8 wins | 149 / 45 | 148 / 44 | 149/45, 148/44, 139/43 | eligibility (attendance rule) | table of three rules |
| §6 | 7 wins to 2011/01 | +8.8 | +8.7 | — | rounding | both |
| §7.1 | bias check near bottom of Juryo | −15.2 (635) | −15.3 (634) | — | eligibility (one bout) and rounding | both |
| §7.2 | slope event (a), all / to 2011/01 / from 2011/05 | +35.5 / +41.6 / +19.2 | +34.8 / +41.2 / +17.5 | — | model (three-division Elo, whole-rank two-period table vs M2era) | independent, first as comparison |
| §7.2 | Table 7.2 columns | two-period table | M2era / M2all / M1 | — | model | all, as different estimators |
| §7.4, §9 | a from 2011/05 | +0.498 (0.154) | +0.619 (0.132) | — | model (two-period table incl. own observation, zero stake for empty cells vs all-years table) | both |
| §9 | c from 2011/05 | +0.058 | +0.235 | — | model | both |
| §9 | other coefficients | within 0.08 | — | — | model | independent |
| §8 | T=32 difference | +15.6 (+15.65) | +15.7 | — | rounding | both |
| §8 | runs / T=32 bouts | 248 / 83 (coded rule) | 248 / 83 | 248/83; 253/86 under the written rule | eligibility (written vs coded rule) | coded rule stated |
| §10 | bouts with Makushita | 304,263 | 304,296 | — | eligibility (15-entry record filter) | both explained |
| §11.4 | 51/87 vs 61/118 | z 0.98, p 0.32 | — | z 0.98, p 0.32 | — (published z 1.39, p 0.164 not reproduced) | both, attributed |
