# When a bout decides something: excess win rates at the 7–7 mark, at rank boundaries and under demotion threat in top-division sumo, 1960–2026

2026-12-20 (version 1)

> **Status.** Written by an AI system (Anthropic Claude). The computations were done twice: by a *first implementation* (`scripts/analysis/`, outputs in `outputs/analysis/`; additional checks in `scripts/paper/`, outputs in `outputs/paper/`) and by a separate Claude instance that was not shown our numbers and wrote an *independent implementation* (`scripts/verify/`, outputs in `outputs/verify/`). The two implementations do not use identical specifications; the differences are listed in §2.5. The draft of this paper received one round of review by a different AI system (OpenAI Codex; report `reviews/ANS-302`). The reviewer wrote a third implementation from the stated definitions and reproduced, at the displayed precision: the bout counts (189,449 bouts in 400 tournaments; 196,964 in 411 with the warm-up years); the day-15 7–7 result over all years and in the four eras (bouts, win rate, expected rate, difference); the day-14 win-side and loss-side differences over all years and by era; the four next-meeting rows and the immediate-next-meeting variant; the four kadoban cells "entered with seven wins", "entered with at least eight wins", "day 15 at 7–7" and "at least eight wins, opponent at seven wins"; the four Watanabe (2026) re-tabulations and the Makuuchi-only sums; and the three tournament-days with no results, with zero rows selected from them. The reviewer's bootstrap intervals for these quantities differ from ours in some endpoints by up to 0.3 points (separate random draws). This version was revised in response to that report (the responses are in `reviews/response_to_ANS-302.md`); **it has not been reviewed again since the revision.** **No human has checked any computation.** We do not claim novelty for any statement: where we say that we found no earlier treatment, this refers only to the literature we searched and read, as listed in §11. This paper is a statistical description of published bout results. It does not claim that any particular wrestler, bout or organisation was involved in any irregularity, and the data used here cannot distinguish between the possible sources of an excess win rate (arranged exchanges of wins, extra effort by the wrestler with something at stake, reduced effort by the opponent, or the way bouts are scheduled). No wrestler is named, and nothing is recommended. Labels: **[known]** stated in a cited source; **[computed]** deterministic computation from the data; **[bootstrap]** 95% percentile interval from resampling whole tournaments (pointwise, conditional on the fitted baseline and tables; replicate counts in §2.5); **[simulated]** simulation with fixed random seeds; **[verified]**, or **†** after a table cell, means that this particular number was obtained at the displayed precision by a second implementation with the same definition, selection and estimator — either the independent implementation or the reviewer's recomputation, as stated at each place. Intervals, simulation results, alternative baselines and results from different probability tables are never labelled [verified]. Agreement in sign or direction across different specifications is reported as a sensitivity result, not as verification.

## Abstract

We compare actual win rates in bouts with something at stake with the win rates expected from an Elo rating, for the 189,449 matched, recorded bouts between Makuuchi and Juryo wrestlers in the 400 tournaments from January 1960 to November 2026 (the source lacks the results of three tournament-days). On the final day, a wrestler with 7 wins and 7 losses facing an opponent not at 7–7 won 68.6% of 2,983 bouts against 49.6% expected, an excess of +19.0 points (95% tournament-bootstrap interval +17.2 to +20.8); three other baselines give +19.1 to +19.2. In specified simulations that keep the real pairings and contain no incentive effect, the average of the same statistic is within 0.4 points of zero; these generators do not cover adaptive pairing, participation or rank transitions. The excess was largest in 1975–79 and 1985–89 (about +30 points in five-year bins), fell to +8.7 in 2000–04, and has been between +9 and +16 in each five-year bin from 2005–09 to 2020–24. A combined model did not detect a difference between 2000/01–2011/01 and 2011/05–2026/11 for the 7–7 component (coefficient difference +0.005, SE 0.149); this does not establish equality or locate a change point. Before 2011, a wrestler who won such a bout against an opponent who already had 8 wins did worse than expected at the first later meeting of the pair that decided neither wrestler's winning or losing record (−11.8 points, 820 trigger–rematch links); from 2011/05 the estimate is +0.7 (157 links, interval −7.5 to +8.5). One day earlier, the excess is larger for the wrestler who can secure a winning record (+12.2) than for the one at 7 losses (+7.9); the pooled difference is +4.3 points (+1.8 to +7.1), while from 2011/05 it is +3.6 (−2.1 to +9.6). An ozeki facing demotion (kadoban, defined operationally) shows +8.4 points in bouts entered with exactly 7 wins (+5.2 relative to other ozeki, interval −0.0 to +11.0) and −8.9 points once 8 wins are secured; the latter is −21.9 in the subgroup where the opponent needs the win for a winning record of their own. In a logistic model of record and division-transition stakes, the stake of losing Juryo status (the drop to the unsalaried third division) has a positive coefficient in every specification and period we fitted, including from 2011/05 (+0.62, SE 0.13); this is a conditional association whose size depends on estimated tables and controls. A bout that would bring a promotion candidate to 33 wins over three tournaments shows +15.7 points (83 bouts, under the eligibility rule stated in §8). We list results that did not survive our checks. In our data, selecting day-15 bouts by the unordered pair of final records alone, with at least one Makuuchi entrant, reproduces the fractions published by a 2026 study for 7–7 against 8–6; that pair of final records also arises when a 6–8 wrestler beats a 9–5 wrestler. We cannot determine which bouts were included in the published analysis.

## 1 Introduction

A sumo tournament (basho) has 15 days. A wrestler in the top two divisions, Makuuchi and Juryo, fights once a day; a record of 8 or more wins (kachi-koshi) usually means a promotion or at least no demotion, and 7 or fewer wins (make-koshi) usually means a demotion. Wrestlers in these two divisions are salaried (sekitori); a Juryo wrestler who falls to the third division, Makushita, loses that status. Suzuki (1979) explicitly analysed the dependence of the final-day outcome on the seven-win state, and later studies in economics measured an excess win rate in bouts that decide a winning record (§11). This paper adds a long, uniform series and several situations that we did not find treated in the literature we read. It asks nine questions; each answer is a summary of the section named, under that section's definitions and qualifications.

1. *How large is the excess for a 7–7 wrestler on the last day, and does it depend on the baseline?* (§3) +19.0 points over 2,983 bouts. Four baselines give values within 0.2 points of each other. This agreement does not establish that the baselines are calibrated within the selected subgroup, and it does not identify an incentive effect. In specified simulations without incentives the averages are within 0.4 points of zero.
2. *How has it changed?* (§3.3–3.4) It peaked at about +30 points in 1975–79 and 1985–89, fell to +8.7 in 2000–04, and has stayed between +9 and +16 in the five-year bins 2005–09 to 2020–24. The two most recent years (2025–26, 43 bouts) give +2.4 with an interval from −10.5 to +19.0. The series shows a pronounced descriptive decline between the earlier decades and the 2000s; it does not establish where a break occurred.
3. *Does the wrestler who won such a bout do worse at the next meeting with the same opponent?* (§4) Before 2011, the residual at the next qualifying meeting is negative (−11.8 points, 820 trigger–rematch links). From 2011/05 the estimate is +0.7 points (157 links) with a wide interval (−7.5 to +8.5). This design does not identify the mechanism.
4. *Is the excess one day earlier the same for both sides of the threshold?* (§5) Pooled over all years, the wrestler at 7 wins on day 14 has +12.2, the wrestler at 7 losses +7.9; the difference, +4.3 points, has a joint interval from +1.8 to +7.1. From 2011/05 the two values are +5.1 and +1.5, and their difference (+3.6) has an interval from −2.1 to +9.6.
5. *What happens to an ozeki under demotion threat?* (§6) +8.4 points in bouts entered with exactly seven wins (all bouts entered with zero to seven wins: +2.2), −8.9 after the eighth win, and +45.2 points on the last day at 7–7 (13 wins in 14 bouts). Relative to other ozeki, the difference at seven wins is +5.2 points (−0.0 to +11.0).
6. *Is there an excess when a change of division is at stake?* (§7) For the loss of Juryo status, the association is positive in every probability table and model specification we fitted, including from 2011/05 in the combined model. For promotion from Juryo to Makuuchi, and for demotion from Makuuchi after 2011, the estimates do not separate from the biases of the method found in simulation; we do not claim them.
7. *Is there an excess when a promotion to ozeki is in reach?* (§8) The bout that would bring the three-tournament total to 33 wins shows +15.7 points (83 bouts) under the eligibility rule of §8; seven alternative definitions give +11.8 to +17.2. A within-run contrast exceeds the means of three specified simulations by 9.7 to 11.5 points; this is a model-dependent sensitivity calculation, not an estimate of a corrected effect.
8. *Does one model of record and division-transition stakes describe these results?* (§9) A logistic model with Elo and stake variables gives positive coefficients for the 7–7 stake and for the stake of losing Juryo status in every period. The model contains no kadoban or promotion-run variable. Its fitted profiles suggest that the excess is concentrated at the last-day threshold, most clearly after 2011.
9. *What about the third division?* (§10) Most Makushita wrestlers at 3–3 before their seventh and last bout meet another 3–3 wrestler; the symmetric pooled residual over such bouts is zero by construction and therefore cannot test a relative advantage.

§11 compares these numbers with earlier work and states how much of each earlier text we could read. Limitations are collected in §12 and the files in §13.

## 2 Data and definitions

### 2.1 Bouts

The bout records are the tournament records (banzuke with day-by-day results) published by sumo-api.com for Makuuchi, Juryo and Makushita, 1958/01 to 2026/11. Each record gives, for each wrestler and day, the result (win, loss, walkover win, walkover loss, absence, or an empty entry), the opponent and the winning technique, and for each wrestler-tournament the aggregate numbers of wins, losses and absences. A bout is counted once if both wrestlers' records name each other on that day with opposite results (win/loss); walkovers (fusen) are not bouts, but they count toward the pre-bout record (they count on the official record). Absences do not count. The main sample is every such matched, recorded bout between two Makuuchi or Juryo wrestlers from 1960/01 on: 189,449 bouts in 400 tournaments **[computed] [verified]** (first and independent implementations, and the reviewer's recomputation; `outputs/analysis/result_v5.txt`, header; `outputs/verify/out_real.txt`, line 1; `outputs/verify/v3_main_out.txt`, "場所数=400"). The source does not contain every scheduled result: in three tournaments one day has no recorded result for any Makuuchi or Juryo wrestler (§2.6). The years 1958/03–1959/11 serve as a warm-up for the ratings (196,964 bouts in 411 tournaments including them **[verified]**, `outputs/analysis/result_v1.txt`, header); the 1959 records also enter the eligibility of three promotion runs in 1960 (§8). The March 2011 and May 2020 tournaments were not held.

*Cross-check with a second source.* For 12 Makuuchi tournaments spread over 1990–2025, the day-by-day records were compared with the banzuke pages of the Sumo Reference database (SumoDB): 494 wrestler-tournaments matched by rank, 7,057 wrestler-days with a bout result, and no disagreement; the 76 entries "7–7 before day 15, result on day 15" were identical in both sources **[computed]** (`outputs/paper/extra_srccheck.txt`; `outputs/verify/src_check/result.json`; `scripts/verify/src_check/table77.py`).

### 2.2 Pre-bout record, Elo rating and the "difference"

The *pre-bout record* $(w,l)$ of a wrestler on day $d$ counts wins and losses (walkovers included) recorded on days $1,\dots,d-1$. Because of absences and missing days, a wrestler with 7 wins before day 14 need not be at 7–6 (§5).

*Elo.* Each wrestler has a rating that starts at a fixed value at the first appearance in the data, depending on the division of that appearance. Before each bout, the probability that wrestler $A$ beats $B$ is $p=1/(1+10^{(E_B-E_A)/400})$; after the bout both ratings move by $K(\text{result}-p)$ with $K=12$. The ratings are updated in day order and are never reset. The initial values and the divisions whose bouts update the ratings differ between analyses and implementations (§2.5): in the first implementation Makuuchi entrants start at 1600 and Juryo entrants at 1500; in the independent implementation of §3–§8 Makuuchi entrants start at 1650. Both update with Makuuchi and Juryo bouts only, except in §7 (first implementation), §9 and §10, where Makushita bouts (initial value 1400) also update the ratings. In the independent implementation, $K=12$ minimises the log loss over 1960–2026 among the values 8, 12, 16, 20, 24, 28, 32, 40 and 48 (0.66450 at $K=12$, 0.66519 at $K=8$, 0.66514 at $K=16$) **[computed]** (`outputs/verify/out_real.txt`, "Elo1 … K 選択"); with the 1600/1500 initial values the corresponding losses are 0.664333, 0.664961 and 0.664994 (`outputs/paper/extra_rev_records.txt`, part (3)). These are retrospective in-sample evaluations used to choose $K$, not independent predictive validation. With $K=8$ and $K=16$ the main statistic of §3.1 is +18.9 and +19.1 pt (same file). For predictions in [0.0, 0.1) the observed win rate is 0.078 against 0.075 predicted, and in [0.9, 1.0) 0.922 against 0.925 (`outputs/analysis/result_v1.txt`, line 2); this average calibration does not imply calibration within the selected subgroups.

*Difference.* For a set of bouts seen from a focal wrestler, the *difference* is (actual wins − sum of expected probabilities)/number of bouts, in percentage points (pt). An excess of +19 pt means, for example, 69% won when 50% was expected.

*Other baselines* (independent implementation only, `outputs/verify/out_real.txt`; `scripts/verify/core.py`). Elo2: the same Elo but not updated on days 13–15, so that late-tournament results cannot feed the expectation. Logit: a logistic regression on three differences between the two wrestlers — the rank position, the smoothed win rate $(w+1)/(w+l+2)$ in the current tournament using results up to the earlier of the current day and day 12, and the smoothed win rate in the wrestler's previous appearance in the data (which need not be the immediately preceding tournament). It is fitted separately in each of the four eras of §2.3, only on bouts in which neither wrestler has 7 wins or 7 losses before the bout, and then applied to all bouts. Logit+Elo2: the same regression with the Elo2 difference added. Their in-sample log losses over 1960–2026 are 0.66450 (Elo), 0.66530 (Elo2), 0.67714 (Logit) and 0.66415 (Logit+Elo2).

*Intervals.* Intervals marked **[bootstrap]** resample whole tournaments with replacement; the number of replicates varies by analysis (400, 1,000, 2,000 or 4,000; §2.5). This keeps the dependence between bouts of the same tournament. It does not account for dependence across tournaments involving the same wrestler or the same pair, nor for the uncertainty of the fitted baseline, of the estimated probability tables or of model selection; the intervals are pointwise and conditional on these fitted quantities. Where the text compares two estimates, we give a joint interval for their difference from the same resamples.

*Primary and exploratory comparisons.* We regard as primary the day-15 7–7 statistic (§3.1), its era values (§3.3), the next-meeting rows (§4) and the pooled day-14 contrast (§5). All other cells — in particular the cells from 2011/05 by opponent or rank, the narrower kadoban cells, $T=31$ in §8 and the single stake classes of §7 — are exploratory; we did not adjust them for multiplicity, and an interval that excludes zero before adjustment is not familywise evidence. As an example of the size of the adjustment, the day-14 win-side residual from 2011/05 (+5.1 pt) has a tournament-clustered normal-approximation $p=0.0177$; a Bonferroni adjustment over the four day-13/day-14 × win/loss-side cells from 2011/05 gives $p=0.0708$ **[computed]** (`outputs/paper/extra_rev_multiplicity.txt`; the reviewer reports the same values).

### 2.3 Eras

We use four eras: 1960–79, 1980–99, 2000/01–2011/01 and 2011/05–2026/11. The boundary at 2011 is the cancellation of the March 2011 tournament; we use it as a calendar boundary only. Watanabe (2026) divides the data by calendar year, so that the January 2011 tournament falls in its later period; in our eras it falls in 2000/01–2011/01. The probability tables of §7 and §9 use their own period divisions, listed in §2.5.

### 2.4 Simulated worlds without incentives

To check whether conditioning on records, the selection of opponents and the errors of the rating produce an excess by themselves, the independent implementation built simulated worlds **[simulated]**. The pairings, days, walkovers, participation and ranks are those of the real data. The "true" strength of a wrestler in a tournament is a real Elo rating multiplied around 1500 by a scale factor $s$, plus a tournament-level form term drawn from $N(0,\sigma^2)$ rating points; some variants add a slow drift between tournaments ($\tau$) or a day-to-day term ($\omega$). The generators differ: in §3.2 and §4 the real pre-bout rating is the moving rating of each bout and $K$ is re-selected by log loss in each simulated world (`scripts/verify/run_sim.py`, `run_sim_D.py`); in §6–§8 the moving rating is used with $K=12$ fixed (`scripts/verify/v2_sim.py`); in §9 each wrestler's rating is frozen at its value at the first bout of the tournament, with three-division ratings (`scripts/verify/v3_sim.py`). Every bout is decided at random with the probability implied by the true strengths. The analyst's expectation is then recomputed from the simulated results with the same Elo rules, and the same selections are applied. The Monte Carlo mean estimates the expected residual under that generator; individual runs also contain sampling variation. Because the real schedules, participation and ranks are kept — and, in §7 and §9, the transition tables estimated from real outcomes — simulated records do not generate the later pairings or rank transitions that those records would ordinarily influence. The selections are therefore of different sizes in the simulated worlds: for example 96–142 qualifying promotion-run tournaments and 16–35 bouts at $T=32$ against 248 and 83 observed (§8), and about 345–492 pre-2011 winner-side links against 820 observed (§4). The simulations test only the specified generators; they do not rule out artefacts involving adaptive pairing, participation, rank transitions or forms of strength change outside the generators.

### 2.5 Specifications by analysis

Table 2.5. Specification of each analysis. F = first implementation, I = independent implementation, M/J/Ms = Makuuchi/Juryo/Makushita. "Shown" is the implementation whose numbers appear in the text when both exist.

| Analysis | Shown | Divisions updating Elo | Initial ratings | $K$ | Probability tables | Bootstrap replicates |
|---|---|---|---|---|---|---|
| Day 15 at 7–7, eras, opponent record (§3.1–3.3, §3.5); next meeting (§4); days 13–14 (§5) | I (F for comparison) | M+J | I: 1650/1500; F: 1600/1500 | I: 12, chosen by log loss; F: 12 | — | I: 2,000 |
| Five-year series (§3.4); day-14 contrast and complete-record check (§5); missing-day check (§2.6); rematch units (§4); kadoban and promotion-run definitions (§6, §8) | F (`scripts/paper/`) | M+J | 1600/1500 | 12 | — | 2,000 |
| By rank, final records, controls (§3.5–3.7) | F (`analyze.py`) | M+J | 1600/1500 | 12 | — | none |
| Kadoban (§6) | I (`v2_B.py`) | M+J | 1650/1500 | 12 | — | 2,000 |
| Rank boundaries, bins and slopes (§7.1–7.3) | I (`v2_A.py`); F (`analyze4.py`) for comparison | I: M+J; F: M+J+Ms | I: 1650/1500; F: 1600/1500/1400 | 12 | I: M2era, M2all, M1; F: two-period table (§7.1) | I: 2,000 (bins), 1,000 (slopes); F: 1,000 (slopes), 400 (bins) |
| Promotion runs (§8) | I (`v2_C.py`) | M+J | 1650/1500 | 12 | — | 2,000; 4,000 for the within-tournament contrast (`v2_C_extra.py`) |
| Combined model (§7.4, §9) | I (`v3_*.py`); F (`analyze5.py`) for comparison | M+J+Ms | 1600/1500/1400 | 12 | I: all-years table (four-era and leave-tournament-out tables as sensitivity); F: two-period table (§7.1) | none (SE clustered by tournament) |
| Third division (§10) | F (`analyze3.py`) | M+J+Ms | 1600/1500/1400 | 12 | F (`analyze3.py`) | none |

The differences in initial values change the overall statistic of §3.1 only in the third decimal (+19.012 pt with 1600/1500, +19.019 pt with 1650/1500), but some cells cross a displayed rounding boundary; where this happens the text gives both values or says which is shown.

### 2.6 Missing tournament-days

In three tournaments one day has no recorded bout result for any Makuuchi or Juryo wrestler (1965/03 day 7: 70 empty entries and 6 absences; 1965/05 day 6: 73 empty and 2 absences, and one roster entry without a daily record; 1978/11 day 5: 61 empty and 1 absence) **[computed] [verified]** (reviewer) (`outputs/paper/extra_missingdays.txt`). In these tournaments the pre-bout records after the missing day are short by one bout for wrestlers whose result on that day is missing, and no day-15 bout from them enters the main selection of §3. Using the aggregate wins and losses of each wrestler-tournament minus the day-15 result, the pre-day-15 records can be restored: 26 further day-15 bouts of a 7–7 wrestler against an opponent not at 7–7 qualify, of which the 7–7 side won 17 (3/7, 9/11 and 5/8 in the three tournaments); five further bouts are between two 7–7 wrestlers **[computed] [verified]** (reviewer) (`outputs/paper/extra_rev_records.txt`, part (13)). Adding the 26 bouts to the main selection gives 2,063/3,009 = 68.56% won and a difference of +18.98 pt, holding the Elo predictions of the incomplete history fixed. The restored records do not recover the missing pairings themselves, and the Elo ratings are not repaired. Other record-based selections in these three tournaments may be misclassified for wrestlers whose missing-day result is absent from the source.

## 3 The last day at seven wins and seven losses

### 3.1 All bouts

On day 15, a Makuuchi or Juryo wrestler with a 7–7 record who meets an opponent not at 7–7 wins at a rate of 0.686 [verified] in 2,983 [verified] bouts against 0.496 [verified] expected, a difference of **+19.0 pt [verified]** (95% interval +17.2 to +20.8 **[bootstrap]**, independent implementation) (first and independent implementations and reviewer; `outputs/analysis/result_v1.txt` §1, "7-7 対 7-7以外 全体"; `outputs/verify/out_real.txt` B, "全期間・全体"). In Makuuchi the difference is +19.7 pt (1,712 bouts), in Juryo +18.1 pt (1,271 bouts) (`outputs/verify/out_real.txt` B).

Table 3.1. Day 15, 7–7 against an opponent not at 7–7, all years: the difference under four baselines (independent implementation; the alternative baselines exist only there) **[computed] [bootstrap]** (`outputs/verify/out_real.txt` B).

| Baseline | Expected | Difference | 95% interval |
|---|---|---|---|
| Elo | 0.496† | +19.0 pt† | +17.2 to +20.8 |
| Elo2 (not updated on days 13–15) | 0.495 | +19.1 pt | +17.3 to +20.8 |
| Logit (rank, form, previous appearance) | 0.494 | +19.2 pt | +17.4 to +21.0 |
| Logit + Elo2 | 0.495 | +19.1 pt | +17.3 to +20.9 |

That the four baselines give similar values is a sensitivity result. They share the information used and are fitted retrospectively; their agreement does not establish calibration within the selected subgroup.

### 3.2 Simulated worlds

In the simulated worlds of §2.4 with $s=1$ and $\sigma=0$, 50 and 100 rating points, 20 runs each, the average difference for the same selection is +0.02, +0.00 and −0.12 pt under the Elo baseline (single runs between −1.93 and +1.84 pt) and between −0.26 and +0.13 pt under the other three baselines **[simulated]** (`outputs/verify/out_sim_0_50_100.txt`). In five further settings ($s=1$ with $\sigma=0$, 40, 75; $s=1.3$ with $\sigma=0$, 40; 20 runs each) the averages are between −0.4 and 0.0 pt (`outputs/verify/v2_A_sim_out.txt`, "7-7 全体"). These specified generators did not reproduce the observed pattern on average. They do not rule out artefacts involving adaptive pairing, participation, rank transitions or forms of strength change outside the generators.

### 3.3 Eras

Table 3.3. Day 15, 7–7 against an opponent not at 7–7, by era (Elo baseline; independent implementation shown) **[computed] [bootstrap]** (`outputs/verify/out_real.txt` A and B; `outputs/analysis/result_v1.txt` §2). † = the same value in the reviewer's recomputation (bouts, won, expected, difference) or in the first implementation (Makuuchi and Juryo columns).

| Era | Bouts | Won | Expected | Difference | 95% interval | Makuuchi | Juryo |
|---|---|---|---|---|---|---|---|
| 1960–79 | 1,042† | 0.701† | 0.499† | +20.2 pt† | +17.4 to +23.2 | +21.5 (550)† | +18.8 (492); first impl. +18.7 |
| 1980–99 | 958† | 0.755† | 0.497† | +25.7 pt† | +22.9 to +28.4 | +26.8 (569)† | +24.1 (389)† |
| 2000/01–2011/01 | 471† | 0.620† | 0.498† | +12.2 pt† | +7.8 to +16.6 | +14.0 (301)† | +8.9 (170)† |
| 2011/05–2026/11 | 512† | 0.588† | 0.485† | +10.3 pt† | +6.3 to +14.3 | +8.4 (292)† | +12.8 (220)† |

The other three baselines give, era by era, +20.2 to +20.5, +25.7 to +25.9, +12.2 to +12.5 and +10.2 to +10.4 pt (`outputs/verify/out_real.txt` B). In the combined model of §9 (second version), the coefficient of the 7–7 component (*kk_both*) is +0.435 (SE 0.111) in 2000/01–2011/01 and +0.440 (SE 0.099) from 2011/05 **[computed]** (`outputs/verify/v3_test_out.txt`, "第2版 kk_both"). The model did not detect a difference between 2000/01–2011/01 and 2011/05–2026/11 for the 7–7 component; the estimated coefficient difference was +0.005 (SE 0.149; approximate 95% interval −0.287 to +0.297). This does not establish equality or locate a change point.

### 3.4 Five-year series

Table 3.4. Day 15, 7–7 against an opponent not at 7–7, five-year bins by calendar year of the tournament (first implementation, Elo with 1600/1500; 2,000 tournament-bootstrap replicates, fixed seed) **[computed] [bootstrap]**, not recomputed by the independent implementation (`outputs/paper/extra_5yr.txt`). The all-years line of that file gives 2,983 bouts and +19.0 pt (interval +17.2 to +20.7 in this run). The reviewer reports that all fourteen point estimates reproduce.

| Years | Tournaments | Bouts | Won | Expected | Difference | 95% interval |
|---|---|---|---|---|---|---|
| 1960–64 | 30 | 313 | 0.623 | 0.500 | +12.3 pt† | +7.3 to +17.4 |
| 1965–69 | 28 | 247 | 0.656 | 0.496 | +16.0 pt† | +11.0 to +21.0 |
| 1970–74 | 30 | 232 | 0.746 | 0.500 | +24.6 pt† | +18.9 to +29.4 |
| 1975–79 | 29 | 250 | 0.800 | 0.499 | +30.1 pt† | +24.6 to +35.3 |
| 1980–84 | 30 | 226 | 0.721 | 0.492 | +22.9 pt† | +16.6 to +29.2 |
| 1985–89 | 30 | 255 | 0.800 | 0.500 | +30.0 pt† | +25.0 to +35.4 |
| 1990–94 | 30 | 234 | 0.765 | 0.498 | +26.7 pt† | +22.3 to +31.3 |
| 1995–99 | 30 | 243 | 0.728 | 0.499 | +22.9 pt† | +17.2 to +28.9 |
| 2000–04 | 30 | 214 | 0.589 | 0.501 | +8.7 pt† | +3.7 to +13.8 |
| 2005–09 | 30 | 219 | 0.653 | 0.494 | +15.9 pt† | +8.5 to +23.1 |
| 2010–14 | 29 | 205 | 0.615 | 0.495 | +12.0 pt† | +6.4 to +18.2 |
| 2015–19 | 30 | 186 | 0.602 | 0.493 | +10.9 pt† | +4.4 to +18.2 |
| 2020–24 | 28 | 116 | 0.560 | 0.467 | +9.4 pt† | +1.7 to +16.3 |
| 2025–26 | 12 | 43 | 0.488 | 0.465 | +2.4 pt† | −10.5 to +19.0 |

† = point estimate reproduced by the reviewer. "Tournaments" counts tournaments with at least one such bout. The bin 2010–14 contains the January 2011 tournament. The two-year bins of `outputs/analysis/result_v1.txt` §3 tell the same story at a finer scale (for example +6.4 pt in 2017–18, +12.2 pt in 2021–22, +6.4 pt in 2023–24), each with fewer than 100 bouts. The last bin has 43 bouts and an interval that includes both 0 and the level of the preceding bins; it does not show whether the excess has ended. The series describes a pronounced decline between the earlier decades and the 2000s; it is not a change-point analysis and does not establish that a break occurred around 2000 rather than around 2011.

### 3.5 By the opponent's record

Table 3.5. Day 15, 7–7 by the opponent's pre-bout record (Elo baseline) **[computed] [bootstrap]**. The rows with intervals are from the independent implementation (`outputs/verify/out_real.txt` B); the first implementation's values (`outputs/analysis/result_v1.txt` §1, initial rating 1600) are given where they differ in the last digit. The other rows are from the first implementation only (not bootstrapped). † = same value in both implementations.

| Opponent | Bouts | Difference (independent) | First implementation | 95% interval | to 2011/01 | from 2011/05 |
|---|---|---|---|---|---|---|
| 8–6 | 904† | +25.8 pt | +25.7 pt | +22.8 to +28.5 | +27.6 (763) | +15.9 (141), +9.5 to +22.2 |
| 9–5 | 426† | +19.1 pt† | +19.1 pt | +14.6 to +23.3 | +19.9 (347) | +15.2 (79) |
| 10–4 | 212 | — | +4.4 pt | — | — | — |
| 6–8 | 550† | +16.9 pt | +16.8 pt | +13.1 to +20.5 | +17.9 (471) | +10.9 (79) |
| 5–9 | 367† | +22.1 pt | +22.0 pt | +17.3 to +26.7 | +23.2 (318) | +14.4 (49) |
| 4–10 | 191 | — | +19.9 pt | — | — | — |
| any with ≥ 8 wins | 1,705 | — | +18.7 pt | — | — | — |
| any with ≥ 8 losses | 1,258 | — | +19.4 pt | — | — | — |

The two broad groups total 2,963; the remaining 20 opponents have neither 8 wins nor 8 recorded losses (for example 7–5 or 6–6 before day 15, because of absences or missing days) (`outputs/paper/extra_rev_records.txt`, part (16)). The excess is as large against opponents who already have a losing record (≥ 8 losses) as against those who already have a winning record (≥ 8 wins). A winning or losing record does not remove the rank-boundary stakes of §7. Against a 10–4 opponent the excess is small (+4.4 pt, z = +1.3); the raw win rate of the 7–7 side in that cell is 0.500 overall and 0.397 from 2011/05 (63 bouts) (`outputs/verify/out_real.txt` A). The cells from 2011/05 are exploratory (§2.2).

*Controls.* On the same day, wrestlers at 8–6 (winning record already secured) or 6–8 (losing record already fixed) facing an opponent who also has 8 wins or 8 losses show no comparable excess: 8–6 −1.7 pt (3,993 focal rows, which are 3,355 distinct bouts), 6–8 +0.6 pt (2,889 focal rows, 2,584 distinct bouts) **[computed]** (`outputs/analysis/result_v1.txt` §5; counts of distinct bouts in `outputs/paper/extra_rev_records.txt`, part (16)). A bout between two wrestlers who both meet the condition appears twice, once from each side.

### 3.6 By rank

Table 3.6. Day 15, 7–7 against an opponent not at 7–7, by the rank of the 7–7 wrestler (Elo baseline; difference in pt, bouts in parentheses) **[computed]**, first implementation only (`outputs/analysis/result_v1.txt` §6).

| Rank | All years | to 2011/01 | from 2011/05 |
|---|---|---|---|
| Ozeki | +26.3 (91) | +28.7 (72) | +17.1 (19) |
| Sekiwake, komusubi | +14.2 (196) | +14.3 (161) | +14.1 (35) |
| Maegashira 1–5 | +14.6 (396) | +17.5 (330) | +0.2 (66) |
| Maegashira 6–11 | +22.6 (668) | +24.7 (588) | +7.3 (80) |
| Maegashira 12 and below | +21.5 (358) | +25.1 (266) | +11.2 (92) |
| Juryo 1–4 | +15.6 (335) | +16.1 (271) | +13.8 (64) |
| Juryo 5–9 | +18.3 (513) | +19.0 (438) | +14.2 (75) |
| Juryo 10 and below | +19.7 (423) | +21.8 (342) | +10.8 (81) |

The rows total 2,980; the remaining three focal rows are yokozuna at 7–7 (`outputs/paper/extra_rev_records.txt`, part (16)). From 2011/05, the cell "maegashira 1–5" shows no excess (+0.2 pt, 66 bouts) while the other cells are between +7 and +17 pt; with 19 to 92 bouts per cell, these differences between cells are exploratory and not tested here.

### 3.7 Final records

Among wrestlers who fought all 15 days in Makuuchi or Juryo, the ratio of final records 8–7 to 7–8 was 1.87 in 1960/01–2011/01 (18,075 wrestler-tournaments; 23.3% at 8 wins, 12.5% at 7 wins) and 1.19 from 2011/05 (5,459; 18.1% and 15.3%) **[computed]** (`outputs/analysis/result_v1.txt` §8). The final-day excess alone would raise the ratio above 1; the ratio is not a separate test.

## 4 The next meeting

*Definition.* A *trigger* is a day-15 bout in which a 7–7 wrestler met an opponent with at least 8 wins before the bout. The *rematch* is the first later bout between the same two wrestlers in which none of the four pre-bout counts equals 7 (neither wrestler has exactly 7 wins or exactly 7 losses); earlier meetings that do not satisfy this rule are skipped. Such a rematch decides neither wrestler's winning or losing record; it can still carry other stakes, such as promotion or demotion. Each trigger with a rematch is a *trigger–rematch link*; triggers without a later qualifying meeting (censored at the end of the data or by retirement) give no link. The difference is computed for the former 7–7 wrestler. Era assignment uses the trigger; the bootstrap resamples the tournaments of the rematches.

Table 4. Rematch after a day-15 bout of 7–7 against an opponent with ≥ 8 wins (difference for the former 7–7 wrestler; independent implementation) **[computed] [bootstrap]** (`outputs/verify/out_real.txt` D; `outputs/analysis/result_v1.txt` §7; units in `outputs/paper/extra_rev_records.txt`, part (12)). † = the same value in the first implementation and in the reviewer's recomputation.

| Trigger bout | Era of the trigger | Triggers | Links | Distinct rematch bouts | Difference | 95% interval |
|---|---|---|---|---|---|---|
| 7–7 side won | to 2011/01 | 954 | 820† | 813 | −11.8 pt† | −15.3 to −8.6 |
| 7–7 side won | from 2011/05 | 188 | 157† | 155 | +0.7 pt† | −7.5 to +8.5 |
| 7–7 side lost | to 2011/01 | 421 | 342† | 340 | +1.8 pt† | −3.3 to +6.8 |
| 7–7 side lost | from 2011/05 | 142 | 110† | 109 | +0.6 pt† | −8.4 to +9.5 |

Across the four cohorts there are 1,429 links but 1,410 distinct rematch bouts, because the same pair can produce several triggers whose first qualifying rematch is the same bout. Three pre-2011 winner-side links have their rematch after 2011/05. With the other three baselines the first row is −10.4 to −11.1 pt and the second +1.0 to +1.9 pt. Restricting to cases where the very next meeting of the pair qualifies gives −14.6 pt (668 links) before 2011 and +3.2 pt (125 links) after **[verified]** (reviewer) (`outputs/verify/out_real.txt` D). The meeting after the next shows −1.9 pt before 2011 (663 links) (`outputs/analysis/result_v1.txt` §7).

In the simulated worlds of §2.4 ($\sigma=0$ and 100, 20 runs each), the same quantity averages between +0.75 and +3.60 pt in the eight cells (winner or loser side, before or after 2011) **[simulated]** (`outputs/verify/out_sim_D.txt`); the simulated selections contain fewer links than the data (about 345–492 for the pre-2011 winner side against 820).

The negative association before 2011 does not identify returned wins: it is also compatible with other mechanisms that leave a wrestler weaker against the same opponent later, which this design does not rule out. The estimate from 2011/05 is inconclusive; 157 links can miss an effect of a few points, and the estimate does not establish that a mechanism disappeared.

## 5 Days 13 and 14: the win side and the loss side

*Selection.* On day 14, the *win side* is a wrestler with exactly 7 recorded wins and fewer than 7 recorded losses before the bout, and the *loss side* is a wrestler with exactly 7 recorded losses and fewer than 7 recorded wins. Day 13 is defined in the same way. The opponent must have neither 7 wins nor 7 losses. Most of these wrestlers are at 7–6 or 6–7. A win-side wrestler secures a winning record by winning. A loss-side wrestler avoids an eighth recorded loss by winning; this keeps the chance of eight wins only if the wrestler has 13 recorded outcomes. On day 14, 33 win-side rows and 46 loss-side rows have fewer than 13 recorded pre-bout outcomes (absences or a missing day); for some loss-side wrestlers among them a winning record is already unattainable (`outputs/paper/extra_rev_records.txt`, part (8)).

Table 5. Days 13 and 14, difference against the Elo baseline (bouts in parentheses; independent implementation) **[computed] [bootstrap]** (`outputs/verify/out_real.txt` C; `outputs/analysis/result_v1.txt` §4). † = the same value in the first implementation or the reviewer's recomputation.

| Situation | All years | 1960–79 | 1980–99 | 2000/01–2011/01 | 2011/05– |
|---|---|---|---|---|---|
| Day 14, win side | +12.2† (2,643), +10.3 to +14.1 | +13.6† | +17.7† | +8.8†, +4.0 to +13.0 | +5.1† (570), +0.9 to +9.3 |
| Day 14, loss side | +7.9† (2,426), +5.8 to +10.0 | +8.8† | +12.9† | +5.9†, +1.1 to +10.7 | +1.5† (532), −3.0 to +5.7 |
| Day 13, win side | +6.1† (2,745), +4.3 to +8.0 | +6.7 | +9.3 | +3.4, −1.1 to +8.3 | +2.9 (623), −0.7 to +6.5 |
| Day 13, loss side | +1.3† (2,511), −0.6 to +3.1 | +3.1 | +0.6 | +1.0, −3.5 to +5.2 | −0.0 (609), −4.2 to +4.1 |

*Joint contrast.* The day-14 win side minus loss side is +4.3 pt over all years, with a joint tournament-bootstrap interval from +1.8 to +7.1; +2.9 pt (−4.1 to +9.8) in 2000/01–2011/01; and +3.6 pt (−2.1 to +9.6) from 2011/05 **[computed] [bootstrap]** (first implementation, 2,000 replicates; `outputs/paper/extra_rev_records.txt`, part (8); the reviewer reports +4.34 (+1.70 to +6.97) and +3.63 (−2.31 to +9.55)). The pooled asymmetry is supported; an asymmetry from 2011/05 is not established. Restricting both sides to 13 recorded outcomes (7–6 and 6–7 exactly) gives +12.4 pt (2,610 rows) and +8.2 pt (2,380 rows) [verified] (reviewer: +12.418 and +8.226), a difference of +4.2 pt (+1.5 to +6.9).

From 2011/05 the day-14 win side is +5.1 pt (+4.3 to +5.1 under the other baselines); its clustered $p$ is 0.018 before and 0.071 after a Bonferroni adjustment over the four cells from 2011/05 (§2.2). On days 10–12 neither side shows an excess (between −1.7 and +1.2 pt, `outputs/analysis/result_v1.txt` §4). In the combined model (§9, second version), the coefficient for the win side is +0.931 (SE 0.090) and for the loss side +0.499 (SE 0.088) over all years, and +0.433 (0.196) and +0.123 (0.186) from 2011/05 (`outputs/verify/v3_main_out.txt`, "第2版").

Earlier work pools the two sides (§11). We found no earlier separation of the two sides in the literature we read.

## 6 Ozeki under demotion threat (kadoban)

*Definition.* We use an operational proxy for kadoban status: an ozeki is *kadoban* in a tournament if the wrestler was also an ozeki in the previous tournament in the data (the empty files of 2011/03 and 2020/05 are skipped) and had fewer than 8 wins there, walkover wins included. Under the rules in force since July 1969, a second losing record in a row means demotion. We use tournaments from 1969/07 on. Official historical status and exceptions (for example, rulings on absences) were not checked separately. There are 186 kadoban wrestler-tournaments among 1,135 ozeki-tournaments; requiring a daily record with 15 entries removes one and leaves 185 [verified] (independent implementation, first implementation and reviewer; `outputs/verify/v2_B_out.txt`, first lines; `outputs/analysis/result_v2.txt` D, last line; `outputs/paper/extra_rev_ranks.txt`, part (9)).

*Final records.* The number of kadoban tournaments "fought in full" depends on the attendance rule (`outputs/paper/extra_rev_ranks.txt`, part (9)):

| Attendance rule (among the 185 with a 15-entry record) | Tournaments | Exactly 8 wins | 8 or more wins |
|---|---|---|---|
| 15 recorded outcomes: win, loss, walkover win or walkover loss (first implementation) | 149 | 45 | 135 |
| 15 entries that are win, loss or walkover win (independent implementation) | 148 | 44 | 134 |
| 15 actual bouts (win or loss) | 139 | 43 | 126 |

Under each rule one tournament ended with 7 wins. Under the independent implementation's rule, 90.5% ended with 8 or more wins **[computed]**; for non-kadoban ozeki under the same rule the counts are 23 with 7 wins and 131 with 8 wins (`outputs/verify/v2_B_out.txt`).

*Comparison groups.* Non-kadoban ozeki; and sekiwake, komusubi and maegashira 1–4 whose pre-bout Elo is at least the 25th percentile of kadoban ozeki (1791.2).

Table 6. Ozeki from 1969/07, difference against Elo by pre-bout wins (bouts in parentheses; independent implementation) **[computed] [bootstrap]** (`outputs/verify/v2_B_out.txt`; `outputs/analysis/result_v2.txt` D). † = the same value in the reviewer's recomputation.

| Pre-bout situation | Kadoban | Non-kadoban ozeki | Comparison group |
|---|---|---|---|
| 0–4 wins | +0.1 (1,242) | −1.9 (6,335) | +1.9 (3,163) |
| 5–6 wins | +4.9 (474) | +3.0 (2,323) | +0.1 (1,336) |
| exactly 7 wins | **+8.4† (216†)**, +4.0 to +13.6 | +3.2 (1,194), +1.0 to +5.7 | +3.4 (589), −0.3 to +7.1 |
| 0–7 wins (all bouts before the eighth win) | +2.2 (1,932), +0.1 to +4.4 | −0.1 (9,852) | +1.6 (5,088) |
| 7 wins, day 13 or later | +15.9 (72), +7.2 to +25.4 | +12.4 (281) | +4.7 (209) |
| Day 15 at 7–7 | **+45.2† (14†)**, +30.5 to +56.3 | +24.5 (65), +15.0 to +33.8 | +11.3 (48), −1.5 to +23.2 |
| 8 or more wins | **−8.9† (450†)**, −14.4 to −3.9 | −2.2 (3,085), −3.9 to −0.6 | +2.3 (1,377), −0.0 to +4.8 |
| 8 or more wins, days 13–15 | −13.2 (307), −18.7 to −7.8 | −2.2 (1,938) | +1.4 (947) |

The +8.4 pt at seven wins is a residual against Elo, not the association attributable to kadoban status. The kadoban-minus-non-kadoban difference is +5.2 pt (−0.0 to +11.0) at exactly seven wins and +2.3 pt (−0.1 to +4.7) over all bouts entered with zero to seven wins; after 8 wins it is −6.7 pt (−12.1 to −1.5), and −11.0 pt (−16.9 to −5.3) on days 13–15 (`outputs/verify/v2_B_out.txt`, "差の差"). The kadoban ozeki at 7–7 on day 15 won 13 of 14 bouts.

*After the eighth win, by the opponent's situation* **[computed] [bootstrap]** (`outputs/verify/v2_B_extra_out.txt`). The opponents are classified first by whether they have 7 wins, then, among the rest, by whether they have 7 losses. Against an opponent at 7 wins, who needs the bout for a winning record, the kadoban ozeki with 8 or more wins shows −21.9 pt [verified] (reviewer) (69 bouts, −35.0 to −9.3; win rate 0.362 against 0.581 expected). Against an opponent at 7 losses and not 7 wins −18.9 pt (20 bouts, −40.4 to +1.2); against other opponents −5.9 pt (361 bouts, −11.3 to −0.5). Non-kadoban ozeki show −10.2 pt against opponents at 7 wins (305 bouts) and −1.6 pt against others. By opponent rank, the kadoban drop is −13.5 pt against opponents below ozeki (240 bouts) and −3.7 pt against yokozuna and ozeki (210 bouts) (`outputs/verify/v2_B_out.txt`). These are descriptive subgroups: the difference between opponent categories is not a tested interaction, and it is not an estimate of an effect of the eighth win.

*Eras.* At 7 wins: +8.7 pt (151 bouts) to 2011/01 in the independent implementation (+8.8 in the first) and +7.6 pt (65 bouts, −1.9 to +18.2) from 2011/05; after 8 wins: −9.8 pt (334, −15.6 to −3.9) and −6.4 pt (116, −18.3 to +3.9) (`outputs/verify/v2_B_out.txt`; `outputs/verify/v2_B_extra_out.txt`).

*Simulated worlds* (kadoban status also determined from the simulated wins; five settings of $s$ and $\sigma$, 20 runs each) **[simulated]** (`outputs/verify/v2_B_out.txt`, last block). At 7 wins the averages are −0.2 to +1.7 pt, after 8 wins −0.8 to +3.7 pt, and on day 15 at 7–7 −5.8 to −0.6 pt. These specified generators did not reproduce the observed pattern on average; they do not rule out artefacts outside the generators (§2.4).

## 7 Rank boundaries

### 7.1 Stakes and probability tables

We consider three events at the end of a tournament: (a) a Juryo wrestler is in neither Makuuchi nor Juryo in the next tournament (loss of sekitori status, or retirement); (b) a maegashira is not in Makuuchi in the next tournament; (c) a Juryo wrestler is in Makuuchi in the next tournament. Positions are counted in half-rank steps (east and west) from the relevant edge of the division: from the bottom of Juryo for (a), from the bottom of the maegashira for (b), from the top of Juryo for (c). The probability of each event given the position and the final number of wins is estimated from past and future tournaments alike (these are retrospective transition frequencies, not observed beliefs). The *stake* of a bout for event $e$ is
$$\text{stake}_e=\big|\,\mathrm{P}(e\mid \text{win this bout})-\mathrm{P}(e\mid \text{lose this bout})\,\big|,$$
where the remaining bouts are assumed to be won with probability 1/2 each. A stake of 0.6 means that the bout moves the probability of the event by 60 points. The tables are not constrained to be monotone in final wins, so an absolute difference can turn a sampling fluctuation, or a locally reversed probability gradient, into a positive stake. The last tournament (2026/11) has no next tournament and does not enter any table. The estimators are:

- *M2era* (independent implementation, §7.2–7.3; `scripts/verify/v2_A_models.py`): frequency table over (position, capped at 40, × final wins); counts smoothed over positions with weights 1, 0.5 and 0.25 for offsets 0, ±1 and ±2; shrunk toward a prior by final wins, (events + 0.5)/(count + 1) over all positions, with pseudo-count 1; separately for **two periods** (to 2011/01 and from 2011/05). The focal wrestler-tournament's own observation is removed from the local counts but kept in the prior.
- *M2all*: the same in one table for all years.
- *M1*: penalised logistic regression in final wins and position (up to cubic terms), for the two periods separately, with ten folds formed by tournament; each tournament's probabilities come from the fit that excludes its fold, so that the whole tournament is held out of every fitted quantity.
- *First implementation, §7* (`scripts/analysis/analyze4.py`): whole-rank positions, neighbours weighted 0.5, two periods, own observation removed, (events + 0.5)/(count + 1); the stake is undefined, and the bout dropped, if a needed cell has no observation.
- *Independent implementation, §9* (`scripts/verify/v3_lib.py`): the M2 kernel on all years in one table without removal of the own observation (main fit); four-era tables and leave-tournament-out tables (the tournament removed from local counts and from the prior) as sensitivity analyses.
- *First implementation, §9* (`scripts/analysis/analyze5.py`): whole-rank positions, two periods, own observation included; the stake is set to 0 when a needed cell has less than one weighted observation.

*Monotonicity diagnostic.* In the all-years table of the main §9 fit, the smoothed probability moves against the expected direction (decreasing in wins for (a) and (b), increasing for (c)) by more than 0.001 in 17.8%, 17.6% and 5.4% of adjacent cell pairs with data for events (a), (b) and (c); weighted by the number of wrestler-tournaments in the two cells, 19.2%, 4.8% and 2.3%. In the two-period tables (as in M2era, without the removal step) the shares are 22.5%, 18.1% and 5.6% to 2011/01 and 23.5%, 14.5% and 19.7% from 2011/05 **[computed]** (`outputs/paper/extra_rev_tables.txt`, part (4)). Stakes computed from these tables therefore contain some contribution from reversed gradients.

*A bias of the baseline near the bottom of Juryo.* In bouts on days 1–14 in which neither wrestler is at 7 wins or 7 losses, Juryo wrestlers in the lowest four half-rank positions with 8 or more losses win 15.2 pt less than Elo expects in the first implementation (635 bouts, −18.8 to −11.4) and 15.3 pt less in the independent implementation (634 bouts) **[computed] [bootstrap]** (`outputs/analysis/result_v4.txt`, first block; `outputs/verify/v2_A_out.txt` A-6 (i)). Elo, which adjusts slowly, overrates wrestlers in a run of losses. For bouts in which a wrestler can still avoid demotion, this bias works against finding an excess.

### 7.2 Day 15, wrestlers not at 7–7

*Selection.* Day 15; the focal wrestler is not at 7–7; the opponent is not at 7–7 and has a stake below 0.2 in all three events.

Table 7.2. Event (a), loss of Juryo status: difference by the focal wrestler's stake, under different probability tables, all years (bouts in parentheses) **[computed] [bootstrap]**; M2era, M2all and M1 from the independent implementation (`outputs/verify/v2_A_out.txt` A-3), the last column from the first implementation (`outputs/analysis/result_v4.txt`; three-division Elo; 400 replicates for the interval). The columns are different estimators.

| Stake | M2era | M2all | M1 | First implementation, two-period table |
|---|---|---|---|---|
| < 0.05 | +1.1 (4,949) | +1.1 (4,910) | +0.8 (4,877) | +0.5 (4,740) |
| 0.05–0.20 | +5.0 (273) | +1.4 (363) | +9.4 (411) | — |
| 0.20–0.40 | +6.6 (164) | +2.0 (140) | +12.6 (167) | — |
| 0.40–0.60 | +25.7 (103) | +11.5 (102) | +21.1 (109) | ≥ 0.4: +18.2 (138), +10.8 to +26.1 |
| ≥ 0.60 | +19.5 (58) | +20.6 (68) | +20.0 (48) | |

The excess at stakes of 0.4 or more is positive under every table, but the value for a single class moves with the table (for 0.40–0.60, from +11.5 to +25.7 pt). We therefore state only that the excess rises with the stake, not the size for any class.

*Slopes.* Regressing the residual (win − expected) on the stake gives, for event (a), +34.8 pt per unit of stake over all years (+23.5 to +45.3), +41.2 to 2011/01 and +17.5 from 2011/05 (−7.2 to +38.9) **[computed] [bootstrap]** (independent implementation, M2era, 1,000 replicates; `outputs/verify/v2_A_out.txt` A-5); the first implementation, with a different Elo and table, gives +35.5, +41.6 and +19.2 pt (`outputs/analysis/result_v4.txt`). For event (b) the slopes are +18.8 (+8.8 to +28.3) over all years and +7.9 (−9.7 to +23.6) from 2011/05; for event (c) +16.8 (+6.4 to +27.2) and +6.3 (−13.9 to +28.5).

*Simulated worlds* **[simulated]** (`outputs/verify/v2_A_sim_out.txt`). For event (a) at stakes 0.40–0.60 and ≥ 0.60 the simulated averages are between −3.9 and +1.6 pt, against +25.7 and +19.5 pt in the data. For event (c), however, the simulated averages at stakes 0.05–0.60 reach +3.2 to +4.5 pt in some settings ($\sigma=75$), and the real values (+10.2 and +9.2 pt at 0.20–0.40 and 0.40–0.60) are only a few points above them. The simulations keep the tables estimated from real outcomes (§2.4).

A within-wrestler comparison (day-15 residual minus the same wrestler's mean residual on days 1–14) is biased in the simulated worlds themselves, by about +6 to +15 pt for events (a) and (b) at positive stakes and −9 to −14 pt for event (c) (`outputs/verify/v2_A_sim_out.txt`, "(iii)正味"). We do not use it for conclusions.

### 7.3 Day 15 at 7–7, with and without a demotion stake

This analysis is restricted to focal wrestlers ranked maegashira or Juryo, who can have a demotion stake: 2,693 of the 2,983 day-15 7–7 rows of §3.1 (`outputs/paper/extra_rev_records.txt`, part (16)). Splitting them by the focal wrestler's demotion stake (event (a) for Juryo, (b) for maegashira; M2era): with a stake of 0.2 or more the difference is +30.7 pt (250 bouts, +25.3 to +35.8), with a smaller stake +18.0 pt (2,443 bouts, +15.9 to +19.9); the gap is +12.7 pt (+7.1 to +18.5) **[computed] [bootstrap]** (independent implementation; `outputs/verify/v2_A_out.txt` A-4). To 2011/01 the gap is +11.4 pt (+5.3 to +17.3); from 2011/05 only 19 such bouts have a stake of 0.2 or more and the gap (+13.7 pt) has an interval from −10.9 to +34.0. In the simulated worlds the same two cells average −5.2 to −3.3 pt and −0.2 to +0.2 pt (`outputs/verify/v2_A_sim_out.txt`, "A4").

### 7.4 The combined model

In the model of §9, the coefficient of the stake of event (a) is positive in every period and specification we fitted **[computed]**: +1.333 (SE 0.086) over all years in the independent implementation (all-years table) and +1.390 (0.084) in the first (two-period table); with a control for banzuke position +1.527 (0.098) (`outputs/verify/v3_main_out.txt`; `outputs/analysis/result_v5.txt`; `outputs/verify/v3_def_out.txt`, "第1版+番付位置"). From 2011/05 it is +0.619 (0.132) in the independent implementation and +0.498 (0.154) in the first (`outputs/verify/v3_test_out.txt`; `outputs/analysis/result_v5.txt`); the two implementations use different probability tables and do not agree at the displayed precision. With the leave-tournament-out table, which removes each tournament from the local counts and from the prior, the coefficient is +1.329 (0.086) over all years and +0.605 (0.133) from 2011/05 (`outputs/verify/v3_def_out.txt`, "第1版 表=loo"; the reviewer reports the same values). The agreement in sign across these specifications supports the sign of the association within these models, not a uniquely estimated size. The simulated worlds give this coefficient a *negative* mean in the base model (−0.48 to −0.65) and a small positive mean with the position control (+0.06 to +0.23, all years) **[simulated]** (`outputs/verify/v3_sim2_out.txt`). From 2011/05, the real coefficient minus the simulated mean, divided by the real-data SE, is 8.3 to 9.6 (base) and 4.0 to 4.9 (with position control) (`outputs/verify/v3_test_out.txt`); these are standardized distances, not calibrated test statistics, since they omit the uncertainty of the simulated mean and of the estimated tables. The difference between 2000/01–2011/01 and 2011/05– is −0.264 (SE 0.266), and −0.169 (0.289) with the position control; the model did not detect a difference, which does not establish equality.

### 7.5 Results we do not claim

- *Promotion from Juryo to Makuuchi (event c).* In the base model the coefficient (+0.401, SE 0.068) is matched by the simulated means (+0.31 to +0.38); with the position control the real value (+0.203) exceeds the simulated ones (−0.28 to −0.05), so the sign of the method's bias depends on the specification (`outputs/verify/v3_sim2_out.txt`, "第1版 [all]" and "第1版+番付位置 [all]"). In the binned analysis the excess is within a few points of the simulated bias (§7.2).
- *Demotion from Makuuchi (event b) from 2011/05.* Positive over all years (slope +18.8 pt, coefficient +0.885), but from 2011/05 the slope (+7.9, −9.7 to +23.6) and, with the position control, the coefficient (+0.350, SE 0.161, against simulated +0.05 to +0.13) do not separate from the method's bias (`outputs/verify/v2_A_out.txt` A-5; `outputs/verify/v3_sim2_out.txt`, "第1版+番付位置 [e3]").
- *Values for single stake classes* (Table 7.2): they move with the probability table by up to 14 pt.

## 8 A promotion run to ozeki

*Definition.* A *promotion run* is a tournament from 1960/01 on of a wrestler ranked sekiwake or komusubi who, in the two previous tournaments in the data, was ranked in Makuuchi both times, was not an ozeki in the immediately preceding one, had at least 10 wins in the immediately preceding one and at least 20 wins in the two together (walkover wins included; 1959 records are used for runs in early 1960). For each bout, $T$ is the number of wins in the two previous tournaments plus the wins so far in the current one; a bout at $T=32$ is one that would bring the three-tournament total to 33. Under this rule there are 248 qualifying wrestler-tournaments and 83 bouts at $T=32$ [verified] (independent implementation and reviewer; `outputs/verify/v2_C_out.txt`; `outputs/paper/extra_rev_ranks.txt`, part (10)). Without the two conditions on the previous ranks there are 253 tournaments and 86 bouts at $T=32$ (+15.8 pt); the five added runs each have a previous tournament in Juryo. Wrestlers on a promotion run were ozeki in the next tournament in 20.6% of cases overall, 77.4% when the three-tournament total reached 33 or more, and 1.6% otherwise **[computed]** (`outputs/verify/v2_C_out.txt`, first lines).

Table 8. Promotion runs, difference against Elo by $T$ (independent implementation; bouts in parentheses) **[computed] [bootstrap]** (`outputs/verify/v2_C_out.txt`; `outputs/analysis/result_v2.txt` E).

| $T$ before the bout | Bouts | Difference | 95% interval |
|---|---|---|---|
| 30 | 156 | +4.0 pt | −3.1 to +12.2 |
| 31 | 120 | +9.9 pt | +0.8 to +19.2 |
| 32 | 83† | **+15.7 pt** (first implementation +15.6) | +7.6 to +23.4 |
| 33 | 59 | +5.9 pt | −4.0 to +17.5 |
| 34 | 36 | +1.6 pt | −14.6 to +20.7 |
| all bouts of promotion runs | 3,601 | +3.4 pt | +1.7 to +5.1 |

At $T=32$ the unrounded value is +15.65 pt in the first implementation's Elo (`outputs/paper/extra_rev_ranks.txt`), so the two implementations round to different last digits. The excess at $T=32$ is concentrated late in the tournament (+22.7 pt on day 13 or later, 47 bouts, +13.1 to +31.5; +6.4 pt before) and is +23.7 pt against yokozuna and ozeki (29 bouts). It is +14.5 pt to 2011/01 (60 bouts) and +18.6 pt from 2011/05 (23 bouts, +3.4 to +33.7). Seven alternative definitions (previous tournament ≥ 8, 9 or 11 wins; two-tournament total ≥ 18 to 22; sekiwake only) give +11.8 to +17.2 pt at $T=32$ (`outputs/verify/v2_C_out.txt`, "定義の頑健性"). The value at $T=31$ (+9.9 pt) is exploratory.

*Comparisons within promotion runs.* The 83 bouts at $T=32$ are +12.5 pt (+4.7 to +20.6; 4,000 replicates) above the 3,518 other bouts of all qualifying runs, including runs that never reach $T=32$ (`outputs/verify/v2_C_extra_out.txt`); this is not a matched comparison. The matched within-run contrast — the $T=32$ residual minus the mean residual of the same wrestler's other bouts in the same tournament — is −1.1 pt (−8.8 to +6.5) (`outputs/verify/v2_C_out.txt`, "T=32 正味"); it uses later outcomes of the same tournament and other attempts at the threshold.

*The rating lags rising wrestlers.* A wrestler on a promotion run is usually improving, and Elo catches up slowly. In simulated worlds with the same selection, the within-run contrast at $T=32$ has means of −10.8 to −12.6 pt. The within-run contrast exceeded the means from three specified simulations by 9.7–11.5 points **[simulated]** (`outputs/verify/v2_C_null_out.txt`). This is a model-dependent sensitivity calculation, not an identified corrected incentive effect; the simulated selections are also smaller than the observed one (§2.4). In the simulated worlds the raw difference at $T=32$ averages −5.0 to −0.1 pt (`outputs/verify/v2_C_out.txt`, last block).

## 9 A model of record and division-transition stakes

### 9.1 Specification

For each bout between wrestlers $A$ and $B$ (one row per bout, all 189,449 bouts),
$$\operatorname{logit}\mathrm P(A\text{ wins})=\theta\,\operatorname{logit}p^{\rm Elo}_{AB}+\sum_k\beta_k\,(x_{k,A}-x_{k,B}),$$
where $p^{\rm Elo}$ comes from the three-division Elo of §2.5 (1600/1500/1400, $K=12$). The stake variables $x_k$ for each wrestler are (remaining bouts at probability 1/2): *kk*, the change in the probability of a winning record caused by this bout (1 at 7 wins on day 15, 0.5 at 7–6 on day 14 or at 6–6 on day 13, 0.21 on day 1); *a*, *b*, *c*, the stakes of §7.1 (main fit: all-years table); *kkdone* and *mkdone*, indicators that the winning or losing record is already decided; *form*, $(w-l)/(w+l+4)$. The value *kk* = 1 is not the same as exact 7–7: on day 15, 67 of the 4,152 focal rows with *kk* = 1 have 7 wins but not 7 losses (`outputs/paper/extra_rev_records.txt`, part (16)). The second version splits *kk* into four parts: 7–7 (*kk_both*), 7 wins with fewer than 7 losses (*kk_win*), 7 losses with fewer than 7 wins (*kk_loss*), and neither (*kk_far*). Standard errors are clustered by tournament. A coefficient of 0.44 corresponds to about +11 pt in an otherwise even bout. The model contains no kadoban or promotion-run variable.

### 9.2 Coefficients

Table 9.2. First version, coefficients (SE), independent implementation **[computed]** (`outputs/verify/v3_main_out.txt`, "第1版"). The first implementation (`outputs/analysis/result_v5.txt`, "モデル 1"), which uses two-period tables (§7.1), agrees within 0.08 for every stake and control coefficient except *a* and *c* from 2011/05 (+0.498 and +0.058 there); these are different estimators and the coefficients are not labelled verified.

| Variable | All years | 1960–79 | 1980–99 | 2000/01–2011/01 | 2011/05– |
|---|---|---|---|---|---|
| Elo ($\theta$) | 0.906 (0.013) | 0.874 (0.021) | 0.970 (0.025) | 1.012 (0.032) | 0.818 (0.030) |
| kk | +0.589 (0.039) | +0.688 (0.067) | +0.823 (0.070) | +0.284 (0.084) | +0.280 (0.084) |
| a (lose Juryo status) | +1.333 (0.086) | +2.059 (0.167) | +1.407 (0.152) | +0.883 (0.231) | +0.619 (0.132) |
| b (leave Makuuchi) | +0.885 (0.076) | +0.983 (0.117) | +1.649 (0.152) | +0.211 (0.152) | +0.257 (0.153) |
| c (enter Makuuchi) | +0.401 (0.068) | +0.609 (0.127) | +0.429 (0.123) | +0.303 (0.166) | +0.235 (0.140) |
| kkdone | −0.106 (0.023) | −0.074 (0.046) | −0.210 (0.040) | −0.152 (0.061) | −0.023 (0.043) |
| mkdone | −0.062 (0.022) | −0.070 (0.040) | −0.103 (0.044) | −0.063 (0.045) | −0.024 (0.049) |
| form | +0.368 (0.021) | +0.548 (0.036) | +0.171 (0.043) | +0.266 (0.046) | +0.380 (0.038) |

In the second version (`outputs/verify/v3_main_out.txt`, "第2版"), *kk_both* is +0.763 (0.047) over all years, +0.815, +1.030, +0.435 and +0.440 by era; *kk_win* +0.931 (0.090), *kk_loss* +0.499 (0.088) and *kk_far* +0.431 (0.047) over all years.

### 9.3 Checks

*Simulated worlds.* With no incentive in the simulation, the *kk* coefficient has means of −0.05 to −0.08 from 2011/05 (three settings, 30 runs each); the real value (+0.280) minus the simulated mean, divided by the real-data SE, is 3.9 to 4.3 **[simulated]** (`outputs/verify/v3_test_out.txt`, "第1版 kk"). For *kk_both* from 2011/05: real +0.440, simulated means −0.04 to +0.00, standardized distance 4.4 to 4.9. These standardized distances are not calibrated simulation tests (§7.4).

*2000/01–2011/01 against 2011/05–.* The coefficient differences are −0.004 (SE 0.119) for *kk*, +0.005 (0.149) for *kk_both*, +0.006 (0.153) for *kk_far* and −0.264 (0.266) for *a* (`outputs/verify/v3_test_out.txt`). After subtracting the difference of the simulated means, the standardized distances are between −1.1 and +0.5. The model did not detect a difference between the two periods for any of these components; this does not establish equality or locate a change point.

*Shape of the stake profile.* With *kk* entered as class indicators, the coefficients over all years rise with the stake (0.039, 0.050, 0.098, 0.146 and 0.289 for classes 0.05–0.15 up to 0.45–0.55, and 0.716 at *kk* = 1). From 2011/05 the classes below 0.55 are between −0.060 and +0.097 (SE 0.050 to 0.070), while *kk* = 1 is +0.417 (0.104); for 2000/01–2011/01 the classes up to 0.45 are between +0.044 and +0.054, 0.45–0.55 is +0.196 (0.077), and *kk* = 1 is +0.441 (0.111) **[computed]** (`outputs/verify/v3_def_out.txt`, "kk 区分ダミー"). A quadratic in *kk* gives a squared term of +0.457 (0.242) in 2000/01–2011/01 and +0.538 (0.190) from 2011/05, with a linear term of −0.102 (0.170) from 2011/05. Two further diagnostics are not replications of the same quantity: in a model without *kk* fitted to all years, the bouts from 2011/05 with *kk* in 0.45–0.55 show −1.6 pt (±1.4) where a linear *kk* term would predict +3.9 pt (`outputs/verify/v3_def_out.txt`, part (f)); the first implementation's binned raw-Elo residuals, restricted by the opponent's stake, are +4.4 pt at 0.45–0.55 and +10.6 pt above 0.55 from 2011/05, and +11.7 and +20.6 pt to 2011/01 (`outputs/analysis/result_v5.txt`, last block). Over all years the fitted excess grows with the stake. The fitted profiles suggest concentration at the last-day threshold, most clearly after 2011; the quadratic terms have wide intervals.

*Already decided.* The *kkdone* coefficient (a winning record already secured; second version of the model) depends on how *form* enters the model: over all years it ranges from +0.012 (no form term) to −0.178 (form as dummies of $w-l$), and from 2011/05 from +0.077 to −0.082 (`outputs/verify/v3_b_out.txt`, "除外なし"). Excluding wrestlers with absences changes it little. We do not claim a general drop in results after a winning record is secured; the kadoban subgroup of §6 is a separate, narrower description.

*kk_far* (stake in early days, neither 7 wins nor 7 losses) ranges from +0.431 to +0.831 over all years and from +0.160 to +0.681 from 2011/05 across seven forms of the *form* term (`outputs/verify/v3_a_out.txt`). Its size is not identified separately from in-tournament form.

*Banzuke position.* Adding position controls changes *a* from +1.338 to +1.559 and *b* from +0.904 to +1.168, and *c* from +0.393 to +0.163 (second version; `outputs/verify/v3_c_diag_out.txt`). In the simulated worlds without position controls, *a* and *b* have negative means (−0.37 to −0.67 and −0.45 to −0.73 in six runs shown), which the position control largely removes (§7.4).

## 10 The third division

Makushita wrestlers fight 7 bouts in 15 days; 4 or more wins is a winning record. For this section the Elo ratings are updated with Makushita bouts as well (initial rating 1400 for a first appearance in Makushita) **[computed]**, first implementation only (`outputs/analysis/result_v3.txt`). The first implementation keeps wrestler-tournaments with a 15-entry daily record and counts 304,263 bouts with Makushita included; the independent implementation, which has no such filter, counts 304,296 (`outputs/verify/v3_main_out.txt`), but did not recompute this section.

*Coverage.* In 1960–1989, 19,012 of 24,632 Makushita entries (77.2%) have daily wins plus losses that differ from the aggregate wins plus losses of the same record; from 1990 there are none **[computed] [verified]** (reviewer) (`outputs/paper/extra_rev_makushita.txt`). Historical Makushita records in the source are thus largely incomplete, which affects the records of this section and the three-division Elo of §7 (first implementation), §9 and §10.

*3–3 before the seventh bout.* Of 9,155 focal rows of a Makushita wrestler at 3–3 before the seventh bout, the opponent was also 3–3 in 8,592 (`outputs/analysis/result_v3.txt` §2). When both wrestlers at 3–3 are included, their residuals sum to $(Y-p)+((1-Y)-(1-p))=0$, so these 8,592 rows cancel identically and only the remaining 563 rows contribute to the pooled residual of +0.6 pt over all 9,155 rows. Most observed 3–3 encounters pair two wrestlers in that state, so the symmetric pooled residual cannot test a relative advantage. The informative asymmetric subsets are small or involve cross-division calibration differences: against a Makushita opponent not at 3–3 (40 rows) the difference is +18.9 pt, and against a Juryo opponent (523 rows) +8.5 pt (z = +3.9, independent rows). In direct Juryo–Makushita bouts on days 13–15, the Juryo side is 5.2 pt below expectation overall (1,559 bouts), so the +8.5 pt includes a general cross-division offset of the rating (`outputs/analysis/result_v3.txt` §3).

*7–7 in Juryo against a Makushita opponent* (91 bouts): +5.4 pt (z = +1.0), against +18.0 pt for the same wrestlers against sekitori opponents (1,271 bouts) (`outputs/analysis/result_v3.txt` §1).

*Upper Makushita with a promotion stake.* For the 31 highest-ranked Makushita entrants of each tournament (zero-based position up to 30 half-ranks, about the top 15.5 ranks), not at 3–3, against a Makushita opponent not at 3–3 whose stake is below 0.2, the difference is +13.0 pt at a promotion stake of 0.40–0.60 (335 rows, z = +4.8) and +11.0 pt at 0.60 or more (73 rows), against +0.2 pt at stakes below 0.05 (34,375 rows) (`outputs/analysis/result_v3.txt` §5). These figures are not bootstrapped and were not recomputed; we report them as computed, without a claim.

## 11 Earlier work and what is reproduced

### 11.1 Search and reading

We searched J-STAGE and CiNii Research through their APIs with 65 query strings in Japanese and English, and the web. Many items were judged from the title. For each work below we state what we read: *full text*; *abstract*; *OCR fragments* (the passages returned by the full-text search of the National Diet Library Digital Collections, which show short snippets of digitised pages); or *not read*.

### 11.2 Studies in economics

For the three studies below we obtained the full texts (for Hori and Iwamoto, the English discussion-paper version) and read the description of the data, the definitions of the variables and the main results; we did not re-read every table.

- **Duggan and Levitt (2002)**, *American Economic Review* 92(5):1594–1605. Data: "almost every official sumo match" in the top two divisions (Makuuchi and Juryo) from January 1989 to January 2000, "over 32,000 total bouts" **[known]**. A wrestler is "on the margin" on day 15 with seven wins, on day 14 with six or seven wins, on day 13 with five, six or seven wins **[known]**. They report that wrestlers on the margin on day 15 win "roughly 25 percent more often than would be expected", that win rates are elevated by about 15, 11 and 5 percent on days 14, 13 and 12, and that at the first later meeting of the same two wrestlers the former marginal wrestler is "approximately seven percent less likely to win", with no effect at the second and third meetings **[known]**. They also report 26.0% of final records at exactly 8 wins against 12.2% at 7 wins. Our day-15 result (§3), the larger excess on day 14 than on day 13 (§5), the rematch result before 2011 (§4) and the absence of an effect at the meeting after the next (§4) point in the same directions; our definitions and baselines differ, so the sizes are not directly comparable. As quoted by Watanabe (2026, Table 1), their win rate for 7–7 against 8–6 is printed as 79.6% (181/227); 181/227 is 79.7%.
- **Dietl, Lang and Werner (2010)**, *Journal of Sports Economics* 11(4):383–396. Data: all tournaments from January 1995 to November 2006, 33,734 bouts, split into January 1995–January 2000, March 2000–May 2003 and the rest **[known]**. They report that the pattern weakens in the second period and reappears in 2003–2006, and give final-record shares of 12% at 7 wins against 24% at 8 wins in the first period, 14.5% against 18% in the second and 14% against 20.5% in the third **[known]**. Our five-year bins show +8.7 pt in 2000–04 and +15.9 pt in 2005–09 (§3.4); we did not reproduce their design.
- **Hori and Iwamoto (2013)**, *Keizai Kenkyu* 64(2):132–146 (in Japanese; English version: CIS Discussion Paper No. 580, Hitotsubashi University). Data: all divisions, November 1988 to July 2012, about 390,000 bouts **[known]**; the period from May 2011 covers 8 tournaments. Their conclusions include that the pattern in the top two divisions was reduced after 2000 but present up to the beginning of 2011, that none is detected at the Makushita level and below, and that after the 2011 scandal none is statistically detectable in the top two divisions **[known]**. Our Makushita statistic (§10) cannot test this question, because the pooled residual at 3–3 cancels by construction. For the period from 2011/05, our data cover 93 tournaments and show +10.3 pt on day 15 (§3.3); with 8 tournaments the earlier study had far fewer bouts in that period. A further English paper by the same authors ("Are yokozuna sacred? Further evidence on match-rigging in sumo wrestling") was located but not used here.

Duggan and Levitt (2002) and Hori and Iwamoto pool, on day 14, the wrestlers with six and with seven wins (that is, at 6–7 and at 7–6), and on day 13 those with five to seven wins; §5 separates the wrestler at 7 wins from the wrestler at 7 losses.

### 11.3 Japanese work before 2000

- **Sugihara (1958)**, *Seibutsu Tokeigaku Zasshi* 5:67–74 (OCR fragments). The fragments show a comparison of the distribution of final win counts of sumo wrestlers with the binomial distribution. We found no treatment of the last day or of the winning record in the fragments.
- **Kawakami (1959)**, *Seibutsu Tokeigaku Zasshi* 6:137–141, "Sumo hoshitorihyō no bunseki" (OCR fragments). The fragments show an analysis of win rates by rank difference from newspaper records from 1953 on; we found no treatment of the last day or of the winning record in the fragments.
- **Suzuki (1979)**, *Tokei Suri Kenkyujo Iho* 26(1):23–32 (*full text read*). Table 3 lists, for the 18 tournaments 1976/01–1978/11, the number of wrestlers with 7 wins after day 14 and the number who won on day 15 **[known]**; summed by us, 69 of 83. Suzuki models the final win count as a beta-binomial with an extra dependence of the last bout on the 7-win state (a parameter $\varepsilon$) and estimates $\varepsilon$ year by year from 1960 for Makuuchi and Juryo; Fig. 5 of that paper shows $\varepsilon$ rising over 1960–78. The table does not state the division; the per-tournament counts match Makuuchi. Our Makuuchi counts depend on the eligibility rule **[computed]** (`outputs/paper/extra_rev_records.txt`, part (15); `outputs/paper/extra_suzuki.txt`): (i) wrestlers at 7–7 before day 15 with a day-15 result (a bout or a walkover): 66 wins among 78, agreeing with Table 3 in 14 of the 18 tournaments; (ii) every wrestler at 7–7 before day 15: 66 among 79, agreeing in 15; (iii) as (ii), with the 1978/11 pre-day-15 records restored from the aggregate totals (§2.6): 69 among 85, agreeing in 16 of the 18 tournaments. Under (iii) the remaining differences are 1976/09 (4 wrestlers and 2 wins in our data against 3 and 2) and 1977/09 (7 and 4 against 6 and 4).
- **Miyake (1988)**, "Sūji ga abaku ōzumō senshūraku", *Bungei Shunju*, 1988, pp. 230–235 of the digitised issue (OCR fragments only; volume and issue number not confirmed). The fragments contain a year-by-year table for 1979–1988: Makuuchi wrestlers at 7–7 on day 15, bouts between two 7–7 wrestlers excluded, total 211 wins and 50 losses (.808) **[known]**. The fragments also show that the author refers to earlier counts by Mitani in the magazine *Sumō Shumi* that go further back; we have not obtained these. Reading the year rows from the fragments, the table is 27–7, 24–8, 18–5, 15–5, 15–5, 21–4, 26–2, 23–6, 24–5 and 18–3 for 1979 to 1988; these rows add up to the printed total. Our counts (Makuuchi wrestler at 7–7, opponent not at 7–7 in either division, walkovers excluded) are 27–7, 23–9, 18–5, 15–6, 16–5, 21–4, 26–2, 22–6, 23–5, and for 1988 27–6, of which 18–3 in the tournaments January to July **[computed]** (`outputs/paper/extra_miyake.txt`, variant A). The years 1979, 1981, 1984 and 1985 coincide exactly; in 1980 one win of the article's row is a loss in ours, with the same total; 1982, 1983, 1986 and 1987 differ by one bout; 1988 coincides with our January–July count, which suggests that the article's 1988 row ends with the July tournament. On that basis (1979/01–1988/07) our total is 209–52 (.801) with opponents in either division, and 191–51 with opponents in Makuuchi only (`outputs/paper/extra_miyake.txt`, variant C: 1979–1987 rows plus 18–3 for 1988 to July); over all of 1988 the two variants give 218–55 and 200–54.

### 11.4 Watanabe (2026)

**Watanabe (2026)**, "Revisiting incentives for match-fixing in sumo: how did the anomalous win rate for 7–7 vs 8–6 on day 15 change after 2011?", *Tokyo International University Ronso, Keizaigaku Kenkyu* 10:29–37 (*full text read*, pp. 31–34 for the points below). The data are SumoDB records of Makuuchi, 1989/01 to 2025/07. The stated extraction rule (§II-2) is: day 15; pre-bout records 7–7 against 8–6; walkovers excluded; the bouts are identified from the pair of *final* records, (8–7, 8–7) if the 7–7 side won and (7–8, 9–6) if it lost **[known]**. The periods are calendar years; the period 2011–2025 includes the January 2011 tournament. Reported win rates of the 7–7 side: 72.4% (113/156) for 1989/01–2000/01, 58.6% (51/87) for 2000–2010 and 51.7% (61/118) for 2011–2025; Watanabe reports z = 1.39, p = 0.164 for the difference between the last two periods; Table 2 lists 112/155 for 1989–1999 **[known]**. For 51/87 against 61/118, a conventional two-sided two-sample test of proportions gives z = 0.98, p = 0.32 with the pooled variance and z = 0.99, p = 0.32 with the unpooled variance **[computed]** (`outputs/paper/extra_rev_tables.txt`, part (14); the reviewer reports the same values). We do not know how the published figure was obtained; it may come from a different test or specification.

The pair of final records (7–8, 9–6) is also produced by a bout in which a 6–8 wrestler beat a 9–5 wrestler. We counted both kinds of bout, taking as "Makuuchi bouts" all day-15 bouts in which at least one wrestler is ranked in Makuuchi (a Juryo wrestler may fight in the top division) **[computed]** (`outputs/paper/extra_watanabe.txt`, "opponent in Makuuchi or Juryo").

Table 11.4. Day 15, bouts with at least one Makuuchi entrant, walkovers excluded **[computed]**; † = the same counts in the reviewer's recomputation.

| Period | 7–7 vs 8–6: won by 7–7 side | 6–8 beat 9–5 | Sum, counting the 6–8 wins as 7–7 losses | Watanabe (2026) |
|---|---|---|---|---|
| 1989/01–2000/01 | 113/138† (81.9%) | 18† | 113/156† (72.4%) | 113/156 (72.4%) |
| 1989/01–1999/11 | 112/137† (81.8%) | 18† | 112/155† (72.3%) | 112/155 (72.3%), Table 2 |
| 2000/01–2010/11 | 51/74† (68.9%) | 13† | 51/87† (58.6%) | 51/87 (58.6%) |
| 2011/01–2025/07 | 61/96† (63.5%) | 22† | 61/118† (51.7%) | 61/118 (51.7%) |

In our data, selecting by the unordered pair of final records alone, with at least one Makuuchi entrant, reproduces the published fractions. The final pair (7–8, 9–6) also occurs when a 6–8 wrestler beats a 9–5 wrestler. We cannot determine which individual bouts were included in the published analysis: the published text specifies the final-record pairs but not whether the pairs are matched without regard to order, nor how bouts involving a Juryo wrestler are treated, and we have not seen its code. If both wrestlers are required to be ranked in Makuuchi, the sums are 109/146, 108/145, 50/78 and 59/116 and do not coincide (`outputs/paper/extra_watanabe.txt`, "opponent in Makuuchi only"). These counts concern the descriptive fractions only, not the regression analysis of that paper.

For comparison, the raw win rate of a Makuuchi wrestler at 7–7 on day 15 against any opponent not at 7–7 is 74.4% (250/336), 63.7% (188/295) and 59.0% (170/288) in the three periods **[computed]** (`outputs/paper/extra_watanabe.txt`). The Elo-based series of §3.3–3.4 for Makuuchi and Juryo together gives +12.2 pt in 2000/01–2011/01 and +10.3 pt from 2011/05 (our eras place January 2011 in the earlier period).

### 11.5 Other work located

- **Hirano and Nomura (1997)**, *Fukui Kogyo Daigaku Kenkyu Kiyo, part 2* (first page read): a Bradley–Terry model applied to noise ratings and to sumo bout records (estimating strength); no incentive analysis on the page read.
- **Sasahara and Yahagi (1971)**, *Taiikugaku Kenkyu* 15(5) (one-page conference abstract read): body size and outcomes of bouts among upper-rank wrestlers, 1965–69.
- **Yamada, Yoshinaga and Nagamine (2023)**, Annual Meeting of the Physical Society of Japan (one-page abstract read): a power law in win counts of Makuuchi wrestlers, 2013–2022.
- **Gushiken and Miyata (2015)**, IEICE Technical Report, and **Kudo (2025)**, IEEJ technical meeting papers (abstracts only): an information-theoretic description of tournament results (Kullback–Leibler divergence) and a method for choosing opponents and schedules with fairness constraints. Periods and numbers are not available to us.

### 11.6 What we did not find

In the literature we read or whose abstracts we read, we did not find: a treatment of kadoban ozeki (§6); an analysis of the stake of losing Juryo status (§7); an analysis of promotion runs to ozeki (§8); a separation of the win side and the loss side on days 13 and 14 (§5); or a single series from 1960 to 2026 with one method (§3.4). This statement is limited to the inspected corpus and is not a claim of novelty. Because we did not re-read every table of the economic studies of §11.2, and the 1958, 1959 and 1988 Japanese works only through fragments, it is weakest for them.

## 12 Limitations

- *Causes.* An excess win rate in a bout with something at stake can come from arranged exchanges of wins, from extra effort by the wrestler with the stake, from reduced effort by an opponent with nothing at stake, or from the way bouts are scheduled on the last days. These data cannot separate these. The rematch result (§4) is compatible with exchanges before 2011, but it does not identify them: a wrestler who made a special effort could also be weaker in a later meeting for other reasons, and 157 links from 2011/05 can miss a moderate pattern.
- *Baseline.* All differences are relative to a rating. Elo with $K=12$ reacts slowly; it overrates wrestlers in a losing run near the bottom of Juryo (§7.1) and underrates improving wrestlers (§8). Four baselines give similar values for the 7–7 bout (§3.1), but only Elo was used for most other sections, and the implementations differ in initial values and divisions (§2.5). The simulated worlds assume Elo-type strengths with tournament-level form and keep the real schedules, participation and ranks (§2.4).
- *Inference.* The bootstrap intervals are pointwise and conditional on the fitted baseline and tables; they do not account for dependence across tournaments through the same wrestler or pair (§2.2). We did not run time-block or wrestler/pair resampling. Apart from the example in §2.2, we did not correct for multiplicity; single exploratory results with $|z|$ around 2 are within the range of chance.
- *Probability tables.* The stakes of §7 and §9 depend on retrospectively estimated transition probabilities that are not monotone in wins in a noticeable share of cells (§7.1); values for single stake classes move with the table (§7.2). Our statements are about the sign of an association and the existence of a slope, not about the size in a class.
- *Rank and form controls.* Several coefficients of §9 depend on how form and banzuke position are entered (§9.3); we report the ranges.
- *Eras.* The boundary at 2011 is a calendar boundary. The 2025–26 bin has 43 bouts.
- *Data.* The cross-check with SumoDB covers 12 Makuuchi tournaments. Juryo and Makushita records were not cross-checked against a second source; Makushita records before 1990 are largely incomplete (§10). Three tournament-days lack all Makuuchi and Juryo results; restoring the pre-day-15 records from aggregate totals adds 26 bouts to the main selection and changes its difference from +19.01 to +18.98 pt, but the missing pairings and the Elo updates are not recovered (§2.6). Kadoban status is an operational proxy (§6).
- *Literature.* For the three economic studies we read the data descriptions, definitions and main results, not every table (§11.2); the 1958, 1959 and 1988 Japanese works were read only through OCR fragments, and the reconstruction of the 1988 year table from fragments could contain reading errors.
- *Independent recomputation.* The independent implementation was written by another instance of the same AI system, and the review recomputation by a different AI system. Their agreement reduces implementation errors; it does not protect against errors shared by all, such as a misreading of the data source.

## 13 Reproducibility

The repository contains the scripts and their outputs; the data are not included and are rebuilt with the fetch scripts. The exact commands to rebuild the data and regenerate every output, and the division filters applied by each entry point, are given in the repository's README.

| Folder | Contents |
|---|---|
| `data/` (built, not in the repository) | Makuuchi, Juryo and Makushita records, 1958/01–2026/11, built by `scripts/analysis/fetch.py` and `scripts/analysis/fetch_ms.py` |
| `scripts/analysis/` | first implementation: `analyze.py` – `analyze5.py` |
| `outputs/analysis/` | `result_v1.txt` – `result_v5.txt` |
| `scripts/verify/` | independent implementation (`core.py`, `run_real.py`, `run_sim*.py`, `v2_*.py`, `v3_*.py`, `src_check/`) |
| `outputs/verify/` | its outputs (`out_real.txt`, `out_sim_*.txt`, `v2_*_out.txt`, `v3_*_out.txt`, `src_check_summary.txt`; the per-wrestler listing of the cross-check is not published because it contains names) |
| `scripts/paper/` | additional checks for this paper (`extra_*.py`; `extra_common.py` contains a copy of the loader and Elo routine of `analyze4.py`) |
| `outputs/paper/` | their outputs (`extra_*.txt`) |

| Section | Numbers | First implementation | Independent implementation / additional checks |
|---|---|---|---|
| §2.1 | bout counts | `result_v1.txt`, `result_v5.txt` (headers) | `out_real.txt` (line 1), `v3_main_out.txt` |
| §2.1 | SumoDB cross-check | `extra_srccheck.py` → `extra_srccheck.txt` | `src_check/compare.py`, `src_check/table77.py` → `src_check_summary.txt` |
| §2.2 | Elo, $K$, calibration, multiplicity example | `analyze.py` → `result_v1.txt`; `extra_rev_records.txt` (3); `extra_rev_multiplicity.txt` | `run_real.py` → `out_real.txt` |
| §2.6 | missing tournament-days | `extra_missingdays.txt`; `extra_rev_records.txt` (13) | — |
| §3.1–3.3, 3.5 | 7–7 on day 15 | `result_v1.txt` §1–2; `extra_rev_records.txt` (16) | `out_real.txt` A–B; `out_sim_0_50_100.txt` |
| §3.4 | five-year series | `extra_5yr.py` → `extra_5yr.txt` | — |
| §3.6–3.7 | by rank; final records; controls | `result_v1.txt` §5, §6, §8 | — |
| §4 | rematches | `result_v1.txt` §7; `extra_rev_records.txt` (12) | `out_real.txt` D; `out_sim_D.txt` |
| §5 | days 13–14 | `result_v1.txt` §4; `extra_rev_records.txt` (8) | `out_real.txt` C |
| §6 | kadoban | `analyze2.py` → `result_v2.txt` D; `extra_rev_ranks.txt` (9) | `v2_B.py` → `v2_B_out.txt`; `v2_B_extra_out.txt` |
| §7 | rank boundaries | `analyze4.py` → `result_v4.txt`; `extra_rev_tables.txt` (4) | `v2_A.py` → `v2_A_out.txt`; `v2_A_sim_out.txt`; `v3_*` |
| §8 | promotion runs | `result_v2.txt` E; `extra_rev_ranks.txt` (10) | `v2_C.py` → `v2_C_out.txt`; `v2_C_extra_out.txt`; `v2_C_null_out.txt` |
| §9 | combined model | `analyze5.py` → `result_v5.txt` | `v3_main_out.txt`, `v3_a_out.txt`, `v3_b_out.txt`, `v3_c_diag_out.txt`, `v3_def_out.txt`, `v3_sim_out.txt`, `v3_sim2_out.txt`, `v3_test_out.txt` |
| §10 | Makushita | `analyze3.py` → `result_v3.txt`; `extra_rev_makushita.txt` | — |
| §11 | Suzuki, Miyake, Watanabe | `extra_suzuki.txt`, `extra_rev_records.txt` (15), `extra_miyake.txt`, `extra_watanabe.txt`, `extra_rev_tables.txt` (14) | — |

The scripts in `scripts/paper/` read `data/` and use fixed seeds; they read only the Makuuchi and Juryo files except `extra_rev_makushita.py`. A table linking each number in this paper to a line or heading of these files is in `check_numbers.md` (next to this paper), which also records, for every number that differs between implementations, whether the difference is due to rounding, to random draws, to eligibility rules or to a different model.

## References

- Dietl, H. M., Lang, M. and Werner, S. (2010). Corruption in professional sumo: an update on the study of Duggan and Levitt. *Journal of Sports Economics* 11(4):383–396.
- Duggan, M. and Levitt, S. D. (2002). Winning isn't everything: corruption in sumo wrestling. *American Economic Review* 92(5):1594–1605.
- Gushiken and Miyata (2015). Ōzumō torikumi no tōkei・jōhō rironteki bunseki [A statistical and information-theoretic analysis of sumo bouts]. *IEICE Technical Report* (in Japanese).
- Hirano and Nomura (1997). BT moderu no sōon hakei ni yoru "urusasa" oyobi ōzumō taisen seiseki e no tekiyō [Research related with noisiness of some pattern noise and strength of sumo wrestlers by BT model]. *Fukui Kogyo Daigaku Kenkyu Kiyo, part 2*, 63ff. (in Japanese).
- Hori, M. and Iwamoto, K. Match-rigging in professional sumo: elucidation of incentive structures and empirical analysis. CIS Discussion Paper No. 580, Hitotsubashi University (English version of Hori and Iwamoto 2013).
- Hori, M. and Iwamoto, K. (2013). Ōzumō "yaochō" no yūin kōzō to jisshō bunseki [Incentive structure of match-rigging in sumo and an empirical analysis]. *Keizai Kenkyu* 64(2):132–146 (in Japanese).
- Kawakami (1959). Sumō hoshitorihyō no bunseki [Analysis of sumo records]. *Seibutsu Tokeigaku Zasshi* 6:137–141 (in Japanese).
- Kudo, T. (2025). Ōzumō ni okeru kōheisei o kōryo shita torikumi aite oyobi nittei no kettei hōhō ni kansuru kenkyū [Determining opponents and schedules in sumo with fairness]. Papers of the Technical Meeting on Communications, IEE Japan (in Japanese).
- Miyake, M. (1988). Sūji ga abaku ōzumō senshūraku [Numbers expose the last day of sumo]. *Bungei Shunju*, 1988, pp. 230–235 of the digitised issue in the National Diet Library Digital Collections (in Japanese).
- Sasahara, R. and Yahagi, S. (1971). Sumō ni okeru shōhai no bunsekiteki kenkyū: saikin 5 kanen no kaku basho ni okeru baai [An analytical study of outcomes in sumo]. *Taiikugaku Kenkyu* 15(5) (conference abstract, in Japanese).
- Sugihara (1958). Seibutsu tōkeigakujō ni okeru nikō bunpu hōsoku no tekiyō ni tsuite [On the application of the binomial law in biostatistics]. *Seibutsu Tokeigaku Zasshi* 5:67–74 (in Japanese).
- Suzuki, G. (1979). Aru shu no dependent outlier o fukumu kakuritsu mokei: ōzumō ni okeru hoshitorihyō bunpu no tōkei kaiseki [Note on some stochastic model with dependent outlier — data analysis of Ōzumō tournament]. *Tokei Suri Kenkyujo Iho* 26(1):23–32 (in Japanese).
- Watanabe, M. (2026). Sumō yaochō no insentibu saikenshō [Revisiting incentives for match-fixing in sumo: how did the anomalous win rate for 7–7 vs 8–6 on day 15 change after 2011?]. *Tokyo Kokusai Daigaku Ronso, Keizaigaku Kenkyu* 10:29–37 (in Japanese).
- Yamada, Yoshinaga and Nagamine (2023). Ōzumō no kachiboshi-sū ni okeru bekijōsoku [A power law in the win counts of grand sumo]. Abstracts of the 78th Annual Meeting of the Physical Society of Japan, 2023 (in Japanese).

Data sources: sumo-api.com (tournament records, retrieved 2026); Sumo Reference (SumoDB), banzuke pages of 12 tournaments used for the cross-check.
