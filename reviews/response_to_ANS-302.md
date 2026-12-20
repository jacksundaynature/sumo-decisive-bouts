# Response to review ANS-302 (verdict: major revision)

We thank the reviewer for the independent recomputation and the detailed report. Each of the 17 required changes is answered below: what was changed, where, and how. Section numbers refer to the revised paper (`papers/decisive-bouts/paper.md`); line numbers in the report refer to the draft. New computations are in `scripts/paper/extra_rev_*.py`, with outputs in `outputs/paper/extra_rev_*.txt`. Each new number was compared with the value given in the report. All agree at the precision the report gives, except for bootstrap interval endpoints, which come from separate random draws (item 8). Items that are only partly addressed are listed first.

## Items addressed only in part

- **Item 2 (reproduction path).** Fixed in the repository, with one limit. `analyze.py`, `analyze2.py` and the loader of the independent implementation (`scripts/verify/common.py`) now read only the Makuuchi and Juryo files; the scripts that need the third division (`analyze3.py`–`analyze5.py`, `v3_lib.py`, `extra_rev_makushita.py`) request it explicitly. With that filter the roster used by `analyze2.py` for "left Juryo" is again the two-division roster, as in the saved output. After the change, `analyze.py`, `analyze2.py` and `run_real.py` were run again and their outputs are identical, line for line, to the saved `result_v1.txt`, `result_v2.txt` and `out_real.txt`; four of the `scripts/paper/` programs were re-run with the same result. No machine-specific path remains. The limit: the other entry points were not re-run after the change (their loaders were not modified, or are modified only through the shared loader), and the simulation outputs were not regenerated. The README gives the commands.
- **Item 4 (principal holdout sensitivity).** For the combined model, the leave-tournament-out table removes each tournament from the local counts and from the prior; it is now reported in §7.4 (+1.329 over all years, +0.605 from 2011/05). For the binned analysis of §7.2, M1 holds out whole tournaments from every fitted quantity. We did not re-run M2era with the tournament removed from its prior. Instead, §7.1 now states that M2era keeps the own observation in the prior.
- **Item 5 (calibrated simulation test).** We did not construct a calibrated simulation test. The quantities are now labelled standardized distances, and §7.4 and §9.3 explain what they omit.
- **Item 6 (dependence sensitivity).** We did not run time-block or wrestler/pair resampling. §2.2 and §12 now state that the intervals are pointwise and conditional, and the text makes no stronger inferential claim than before.
- **Item 11 (harmonizing the 15-entry filter).** The rule is stated in §10, and the 304,263 vs 304,296 difference is attributed to it. The two implementations' outputs were not regenerated with a common rule.

## Required changes

**1. Abstract and Introduction.** Both were rewritten to follow the claim-level table.
- The 189,449 bouts are described as "matched, recorded bouts", with the missing tournament-days noted.
- Agreement among the four baselines is described as not establishing calibration within the subgroup and as not identifying an incentive effect.
- The simulations are described with the reviewer's sentence: the specified generators did not reproduce the pattern on average, and they do not rule out artefacts outside the generators.
- "The large change is around 2000, not at 2011" was removed.
- The 2011 comparison now reports the kk_both difference (+0.005, SE 0.149) with the reviewer's non-equivalence wording.
- The rematch result is described as an association that does not identify returned wins.
- The day-14 asymmetry now has its joint contrast, and the post-2011 contrast is called inconclusive.
- The kadoban figure reads "+8.4 points in bouts entered with exactly seven wins", with the +5.2 kadoban-minus-non-kadoban contrast.
- The Juryo-status coefficient is called a conditional association whose size depends on tables and controls.
- The promotion-run count is tied to the eligibility rule of §8, and the "net about +10" figure was removed.
- The Watanabe sentence is replaced by the reviewer's concrete sentence.
- "Since at least the 1950s" is replaced by "Suzuki (1979) explicitly analysed the dependence of the final-day outcome on the seven-win state".
- Item 8 of the Introduction is narrowed to "a model of record and division-transition stakes", which contains no kadoban or promotion-run variable.
- Item 9 states that the symmetric 3–3 residual cannot test a relative advantage.

**2. Reproduction path.** See "Items addressed only in part". §13 now gives the repository layout:
- scripts in `scripts/analysis/`, `scripts/verify/` and `scripts/paper/`;
- outputs in `outputs/analysis/`, `outputs/verify/` and `outputs/paper/`;
- `data/` is built by the fetch scripts and is not in the repository.

Every file reference in the text uses this layout. §13 points to the README for the exact commands and the division filters of each entry point.

**3. Elo and alternative-baseline specifications.**
- §2.2 now states the initial values of both implementations: 1650/1500 in the independent implementation of §3–§8, 1600/1500 in the first. It states which divisions update the ratings in each analysis; three divisions are used in §7 (first implementation), §9 and §10.
- The log losses with 1600/1500 (0.664333, 0.664961, 0.664994) are reported next to the 1650/1500 values (`extra_rev_records.txt`, part 3; identical to the report). They are described as retrospective in-sample evaluations, not predictive validation.
- The Logit baselines are defined fully: fitted only on bouts with no 7-win or 7-loss participant; smoothed rates $(w+1)/(w+l+2)$; information through the earlier of the current day and day 12; previous *appearance* rather than previous tournament; fitted separately by era.
- A specification table by analysis was added (§2.5, Table 2.5; also the optional suggestion). It gives divisions, initial ratings, K, probability tables, bootstrap replicates and which implementation is shown.
- Where the initial value moves the last digit, both values are given: the overall +19.012 vs +19.019 (§2.5); opponent 8–6, 6–8 and 5–9 (+25.7/+25.8, +16.8/+16.9, +22.0/+22.1; Table 3.5); Juryo 1960–79 (Table 3.3).
- "1958–59 … only to start the ratings" now reads "warm-up for the ratings", and §2.1 notes that 1959 records enter the eligibility of three promotion runs in 1960.

**4. Probability-table estimators.** §7.1 now lists six estimators, each with its period boundaries, smoothing, exclusions and treatment of sparse cells:
- M2era: two periods; the own observation is removed locally but kept in the prior;
- M2all;
- M1: ten tournament folds;
- the first implementation's §7 table (`analyze4.py`): whole-rank positions, two periods, the bout dropped if a cell is empty;
- the independent §9 table: all years for the main fit, with four-era and leave-tournament-out tables as sensitivity analyses;
- the first implementation's §9 table (`analyze5.py`): two periods, the own observation included, the stake set to 0 for empty cells.

§7.1 also states that the last tournament enters no table, and that these are retrospective transition frequencies, not observed beliefs.

A monotonicity diagnostic was added (`extra_rev_tables.txt`, part 4). In the all-years table, 17.8%, 17.6% and 5.4% of adjacent cell pairs move against the expected direction for events a, b and c; weighted by observations, 19.2%, 4.8% and 2.3%. The two-period tables are also reported. §7.1 states that taking an absolute difference can turn reversed gradients into positive stakes, and §12 repeats this. The leave-tournament-out result for a (+1.329, +0.605) is reported in §7.4 from `outputs/verify/v3_def_out.txt` and agrees with the report. §7.4 now says this supports the sign within these models, not a uniquely estimated size.

**5. Null simulations.**
- §2.4 now states that real schedules, participation and ranks are kept, together with the real-outcome transition tables in §7 and §9, so simulated records do not generate later pairings or rank transitions.
- §2.4 describes how the generators differ: a moving real rating with K re-selected (§3.2, §4); a moving rating with K=12 (§6–§8); a rating frozen at the first bout of the tournament, with three divisions (§9).
- The selection sizes the reviewer cites are reported in §2.4, §4 and §8: 96–142 runs and 16–35 bouts at T=32 against 248 and 83; about 345–492 links against 820.
- The reviewer's two concrete sentences replace the categorical claims, in §2.4, §3.2 and §6.
- The "simulation-adjusted z" values in §7.4 and §9.3 are now called standardized distances. The text explains that they divide by the real-data SE and omit the uncertainty of the simulated mean and of the tables.

**6. Intervals and multiplicity.**
- §2.2 states that the intervals are pointwise percentile intervals conditional on the fitted baseline and tables. It also states that they do not cover dependence through the same wrestler or pair.
- The actual replicate counts (400, 1,000, 2,000, 4,000) are given in §2.2 and per analysis in Table 2.5. The 400-replicate interval in Table 7.2 and the 4,000-replicate contrast in §8 are marked where they appear.
- Primary and exploratory comparisons are now distinguished in §2.2.
- The reviewer's multiplicity example was recomputed (`extra_rev_multiplicity.txt`): post-2011 day-14 win side, clustered $p=0.01769$, Bonferroni over four cells $p=0.07078$. Both are identical to the report and are given in §2.2 and §5.
- $T=31$, the post-2011 opponent and rank cells and the narrower kadoban cells are labelled exploratory.
- Joint contrasts are given where the prose compares effects: day 14 in §5, kadoban vs non-kadoban in §6.
- Dependence sensitivity was not run; see "Items addressed only in part".

**7. Equivalence and change-point language.**
- In the Abstract, §3.3 and §9.3, "do not differ" and "we find no change at 2011" were replaced by the reviewer's sentence. The sentence gives the kk_both difference (+0.005, SE 0.149) and the approximate interval −0.287 to +0.297 (§3.3).
- In the Abstract, the continuous-kk z (−0.04) is no longer used for the 7–7 comparison.
- §3.4 and the Introduction describe the five-year series as a descriptive decline that does not locate a break.
- In §9.3, the non-proportionality paragraph now separates the three diagnostics and says they are not replications of the same residual: the all-years model without kk evaluated after 2011 (−1.6 vs +3.9); the first implementation's raw-Elo, opponent-stake-restricted bins (+4.4); and the quadratic terms. The quadratic is reported for both periods (+0.457, SE 0.242; +0.538, SE 0.190).
- The categorical post-2000 claim is replaced by "the fitted profiles suggest concentration at the last-day threshold, most clearly after 2011".
- §9.1 states that kk = 1 differs from exact 7–7: 67 of 4,152 focal rows (`extra_rev_records.txt`, part 16).

**8. Day-14 comparison.**
- §5 now states the literal selection (exactly 7 recorded wins and fewer than 7 recorded losses, and the converse). It distinguishes avoiding an eighth recorded loss from keeping the chance of eight wins.
- It reports that 33 win-side and 46 loss-side rows have fewer than 13 recorded outcomes.
- The joint tournament-bootstrap contrast (`extra_rev_records.txt`, part 8; 2,000 replicates) is reported:

  | Selection | Our estimate | Reviewer |
  |---|---|---|
  | All years | +4.344 [+1.78, +7.13] | +4.344 [+1.696, +6.971] |
  | 2000/01–2011/01 | +2.880 [−4.12, +9.80] | — |
  | From 2011/05 | +3.631 [−2.10, +9.59] | +3.631 [−2.311, +9.552] |

  The point estimates are identical; the interval endpoints differ by random draws.
- The complete-pre-record sensitivity gives +12.418 and +8.226, identical to the report. Their difference is +4.192 [+1.45, +6.95].
- The text states that the pooled asymmetry is supported and the post-2011 asymmetry is not established.

**9. Kadoban.**
- The summary now reads "+8.4 points in bouts entered with exactly seven wins". The 0–7-win value (+2.2, 1,932 bouts) was added to Table 6, together with its kadoban-minus-non-kadoban contrast (+2.3, −0.1 to +4.7).
- The 186/185 discrepancy is explained by the 15-entry record filter (`extra_rev_ranks.txt`, part 9).
- A table in §6 gives the three attendance rules with their counts: 149/45, 148/44 and 139/43, identical to the report, plus 135/134/126 with 8 or more wins. It says which rule each implementation uses.
- The text states that +8.4 is a residual and that the kadoban-associated contrast at seven wins is +5.2 (−0.0 to +11.0).
- The −21.9 cell is described as a descriptive subgroup, not a tested interaction. The opponent classification order (7 wins first, then 7 losses) is stated.
- Kadoban is defined as an operational proxy, and official status and exceptions are noted as unchecked (§6, §12).

**10. Promotion runs.**
- §8 now states the coded rule in full: both previous tournaments in Makuuchi, previous rank not ozeki, previous ≥ 10 wins, two-tournament total ≥ 20, walkover wins included.
- Applying the written rule reproduces 253 runs and 86 bouts at T=32; the coded rule gives 248 and 83 (`extra_rev_ranks.txt`, part 10). Both are identical to the report. The five added runs each have a previous tournament in Juryo.
- The +12.5 comparison is described as pooling the 83 bouts against the 3,518 other bouts of all qualifying runs, not as a matched contrast.
- The matched within-run contrast (−1.1, −8.8 to +6.5) is reported with its caveat.
- The reviewer's sentence replaces "about +10 pt net".
- T=32 is shown as +15.7 (independent) with the first implementation's +15.6 (unrounded +15.65), so no [verified] label is attached.

**11. Makushita.**
- §10 now gives the algebraic cancellation. The 8,592 same-state rows cancel identically and only 563 contribute.
- The reviewer's replacement sentence on symmetric pooled residuals is used, and the Introduction and §11.2 no longer read the +0.6 as a null finding.
- The coverage problem was confirmed: in 1960–1989, 19,012 of 24,632 Makushita entries have daily totals inconsistent with the aggregate totals, and from 1990 none do (`extra_rev_makushita.txt`). §10 and §12 state that this affects the records and the three-division Elo.
- The 304,263 vs 304,296 difference is attributed to the 15-entry record filter.
- The upper-Makushita selection is stated as in the code: the 31 highest-ranked entrants (zero-based position up to 30 half-ranks), Makushita opponents not at 3–3, stake below 0.2.

**12. Rematch links.**
- §4 now uses "trigger–rematch links". It defines the qualifying rule literally: the first later meeting with none of the four pre-bout counts equal to 7, with intervening meetings skipped.
- It states that a qualifying rematch can carry other stakes.
- It reports distinct-outcome counts (`extra_rev_records.txt`, part 12), all identical to the report: 813, 155, 340 and 109 distinct rematch bouts for the 820, 157, 342 and 110 links; 1,429 links but 1,410 distinct outcomes; three pre-2011 links with a post-2011 rematch.
- It states that eras follow the trigger and that the bootstrap clusters on the rematch's tournament.
- It mentions censoring and repeated pairs.
- The negative pre-2011 association and the inconclusive post-2011 estimate are kept, and no mechanism is identified.

**13. Missing days.**
- A new §2.6 gives the entry composition of the three days (blank or absent, plus one roster entry without a daily record).
- Restoring the pre-day-15 records from the aggregate totals recovers 26 qualifying bouts with 17 wins (3/7, 9/11, 5/8). Five further bouts are 7–7 against 7–7 (`extra_rev_records.txt`, part 13).
- Adding the 26 bouts gives 2,063/3,009 = 68.561% and +18.978 pt with the Elo predictions held fixed. All values are identical to the report.
- §2.6 distinguishes restored records from unrecovered pairings and Elo updates. The sentence on misclassification now reads "may be misclassified for wrestlers whose missing-day result is absent". §12 is updated accordingly.

**14. Watanabe (2026).**
- §11.4 and the Abstract now use the reviewer's concrete sentences: selecting by the unordered final pair reproduces the fractions; (7–8, 9–6) also arises from 6–8 beating 9–5; we cannot determine which bouts were included. The text says which aspects the published text does not specify, and that the counts concern descriptive fractions, not the regression.
- "Gives z = 1.39, p = 0.164" now reads "Watanabe reports z = 1.39, p = 0.164". We give our own two-sample test of 51/87 vs 61/118: pooled z = 0.9845, p = 0.3249; unpooled z = 0.9890, p = 0.3227 (`extra_rev_tables.txt`, part 14). These are identical to the report.
- The calendar-year periods, with January 2011 in Watanabe's later period, are stated in §2.3, §11.4 and the closing comparison. §2.3 no longer attributes our 2011/05 boundary to that study.
- The printed 79.6% for 181/227 is attributed to the source and given as 79.7% (§11.2).
- The Makuuchi-only sum for 1989/01–1999/11 (108/145) was added, as in the report.

**15. Other literature comparisons.**
- **Suzuki.** §11.3 now states three eligibility rules (`extra_rev_records.txt`, part 15), all identical to the report, and the remaining differences under rule (iii):
  - (i) a day-15 result required: 66/78, 14 of 18;
  - (ii) everyone at 7–7: 66/79, 15 of 18;
  - (iii) with the 1978/11 records restored: 69/85, 16 of 18.
- **Miyake.** The comparison now uses the same window, 1979/01–1988/07: 209–52 with opponents in either division and 191–51 with Makuuchi opponents only. This agrees with the report. The all-1988 totals (218–55, 200–54) are given separately. The 1980 row is described as a one-win/one-loss shift at the same total.
- **Historical claim.** "Since at least the 1950s" is replaced (see item 1). The "we did not find" statement in §11.6 is explicitly limited to the inspected corpus and is not a novelty claim.

**16. Terminology, omitted categories and units.**
- "Lost the tournament for rank purposes" and "rank outcome is already decided" were replaced by winning-/losing-record wording. §3.5 notes that a winning or losing record does not remove the rank-boundary stakes.
- The controls are reported as focal rows and distinct bouts: 3,993 rows = 3,355 bouts; 2,889 rows = 2,584 bouts.
- Table 3.5: 1,705 + 1,258 = 2,963, leaving 20 opponents with neither 8 wins nor 8 losses (with examples of their records).
- Table 3.6: 2,980 rows plus 3 yokozuna rows.
- §7.3: restricted to 2,693 maegashira/Juryo rows.
- All values come from `extra_rev_records.txt`, part 16, and are identical to the report.
- Definitions were made consistent:
  - "full attendance" (§6 table of rules);
  - "unconnected", replaced by the literal rematch rule (§4);
  - table periods (§2.3, §2.5, §7.1);
  - position units (§7.1, §10).
- Introduction item 8 is narrowed as requested.

**17. Use of [verified].**
- The Status block now defines [verified] (and † in tables) as agreement at the displayed precision between two implementations using the same definition, selection and estimator. The second implementation is the independent one or the reviewer's recomputation, as stated at each place.
- The label is never applied to intervals, simulations, alternative baselines or different probability tables.
- Section-level and caption-level [verified] labels were removed.
- The explicit discrepancies are shown with both values and carry no label:
  - 634 vs 635 (§7.1);
  - slope +34.8 vs +35.5 (§7.2);
  - a +0.619 vs +0.498 and c +0.235 vs +0.058 (§7.4, §9.2);
  - T=32 +15.7 vs +15.6 (§8);
  - the opponent cells and the Juryo 1960–79 cell (§3.3, §3.5).
- Sign agreement across specifications is described as a sensitivity result (§3.1, §7.4).
- The Status block lists the items the reviewer reproduced, states that the paper was revised after the report, and states that it has not been reviewed since.
- `check_numbers.md` now has a section that classifies every difference between implementations as rounding, random draws, eligibility or model, and rows 101–126 for the numbers added in this revision.

## Optional suggestions

1. **Specification table near §2:** added (Table 2.5).
2. **Regression fixtures:** not added in this revision. They concern the scripts, which are being fixed separately (item 2).
3. **Raw rates beside residuals in rare-event tables:** §3.1, §6 (−21.9 cell) and §3.5 (10–4 cell) give raw rates in the text. The tables were not extended.

## Wording

No wrestler or stable is named, no individual case is identified, and nothing is recommended. The conditional mechanism discussions (§4, §12) remain next to their evidential limits.
