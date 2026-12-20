# Response to ANS-305 (review of AMR-2026-017, hometown tournaments)

2026-12-20

> Published copy, amended after the second review (ANS-306): the calendar attribution (item 1), the reading of the simulation ratios and the interval conversion (item 2), and counts of suppressed groups (item 9) were corrected as ANS-306 requires. The amended passages are marked "[amended after ANS-306]". Nothing else was changed.

We thank the reviewer. The revised paper is `paper.md` (version 1). New computations are in `scripts/hometown/extra_home_rev_*.py`, with outputs in `outputs/hometown/extra_home_rev_*.txt`. These print aggregates only.

All 13 required items were addressed. Items 1 and 2 are addressed only partly, as explained first below. Where the reviewer supplied replacement text, we used it verbatim or nearly so.

## Items addressed only partly

**Item 1 (residual contrast and causal effect): text adopted; calendar quantified; no calendar adjustment adopted as primary.**

*Text.*

- The reviewer's sentence for the region estimate is used in §3, with the prefecture analogue in the Abstract.
- "Likely to be small" was removed.
- The time-trend identity is stated in §5.2.

*Calendar imbalance.* `extra_home_rev_calendar.txt` part (a) reproduces the reviewer's values exactly:

- absolute months: −2.559, −2.239, −0.878, −0.770;
- month of year: −0.223, +1.824, +1.287, +2.804.

*Calendar-matched contrast.* We added a calendar-matched sensitivity contrast (part b). It compares each home regional tournament with the mean of the wrestler's nearest earlier and later other regional tournaments (full specification in the paper, §5.2). It gives:

- region: +0.96 pp (163 wrestlers, SE 0.57, sign-flip p 0.094);
- prefecture: +1.50 pp (52 wrestlers, SE 1.11, p 0.19).

*Control for weighting.* [amended after ANS-306] Equal tournament weighting without temporal matching gives +0.40 pp for prefecture and +0.19 pp for region in the primary cohorts. The matched analysis also changes the retained observations and cohort, so this comparison does not isolate calendar balancing alone. Home tournaments lacking either eligible neighbour are excluded; first and last home tournaments are not automatically excluded.

*What we did not do.* We did not adopt a calendar-adjusted estimate as primary, because no specification was fixed in advance. The paper therefore reports the primary contrast, together with the statement that the result depends on how the comparison is balanced in time.

*Season.* Month of year cannot be balanced by any contrast with a fixed home month. A season adjustment would need a model for seasonal residual patterns that are not related to home status. We did not attempt one.

**Item 2 (carry-over and the frozen-rating check): text adopted; two computations added; no causal calibration claimed.**

*Text.* The reviewer's replacement sentence is used verbatim in §5.1.

*(a) Ratings that ignore home bouts* (`extra_home_rev_carry.txt`). Bouts at a regional tournament in which either wrestler is at home do not update any rating; their expectations are still computed. This removes the carry-over of home results into later expectations, which is the channel the frozen-rating check retains. The contrasts become:

- prefecture: +0.40 (SE 1.07) against the other regional tournaments and +0.31 (0.85) against Tokyo;
- region: −0.04 (0.55) and +0.14 (0.52).

*(b) Simulation on the actual schedule* (`extra_home_rev_sim.txt`; paper §5.3, Table 5.3).

- *Model.* Outcomes are drawn with probability equal to the real Elo expectation, plus a direct effect δ = 0, +1 or +2 pp for a wrestler at home against a non-home opponent. Ratings are recomputed from the simulated outcomes. The primary estimator is applied.
- *Recovery.* Recovery (mean estimate / δ) is 0.80–0.97: at δ = +1, 0.81 / 0.80 (prefecture) and 0.91 / 0.88 (region); at δ = +2, 0.94 / 0.97 and 0.93 / 0.93.
- *Offset at δ = 0.* There is a small negative offset (−0.13, −0.16, −0.01, −0.15 pp).

*Comparison with the reviewer's multipliers.* [amended after ANS-306] The reported recovery ratios include the estimator's nonzero mean at δ=0 and Monte Carlo error. They are ratios of mean estimates to injected effects, not estimates of a common attenuation slope. The offset-corrected responses, (m(2)−m(0))/2, are 1.00, 1.05, 0.93 and 1.01 from our replications (0.976, 1.000, 0.978 and 1.051 in the second reviewer's paired simulations), close to the reviewer's linearised multipliers of 0.98–1.05.

*How the paper uses the simulation.*

- Intervals are still not stated as bounds on a causal effect.
- [amended after ANS-306] This simulation describes the estimator under one data-generating model. We do not convert the observed residual-contrast interval into a confidence bound on a direct home effect.
- The model's omissions are listed: rating lags beyond those of the model, heterogeneous effects, and dependence beyond the schedule.

**What we could not do (items 1–2).** Neither design-based nor model-based inference identifies a causal home effect from these data. We therefore changed the wording of the conclusions, not only the numbers:

- "within-wrestler Elo-residual contrast" throughout;
- "does not establish a corresponding bound on a causal home advantage".

## Items addressed in full

**Item 3 (SEs and sign-flip tests).**

- The reviewer's sentence is added (§3).
- Home–home bouts are discussed in §2.4 (393 and 4,712 bouts; their residuals cancel).
- The simulation adds one model-based check. Under the model, the SD of the estimate over replications was close to the mean reported SE (prefecture 0.93 vs 0.90 and 0.85 vs 0.85; region 0.50 vs 0.53 and 0.45 vs 0.50 at δ = 0), and coverage was 91–98.5%.
- The reviewer's working-model SEs (0.906 / 0.852 / 0.525 / 0.497) are of the same order. We did not reproduce them.

**Item 4 (heterogeneity).**

- §6 "Interpretation" now uses the reviewer's text.
- The placebo is described as containing "no direct home observations" that "may contain carry-over" from a different cohort (53/171 wrestlers). The same wording is in the `extra_home_hetero.py` docstring.
- The omission of serial and home–comparison covariance from v_i is stated.

**Item 5 (threshold).** The reviewer's sentence is used in §5.1. `extra_home_rev_threshold.txt` gives the group decomposition and reproduces the reviewer's values:

- prefecture: 8 wrestlers added at +10.37, 6 removed at +1.32;
- region: 27 added at +1.36, 29 removed at +0.56.

Groups of fewer than three wrestlers would be suppressed; none occurs. The raw-win and Makushita checks are now in §5.4, "supporting descriptions, not replications".

**Item 6 (margins and detectable differences).**

- The reviewer's margin sentence is used.
- `extra_home_mde.txt` now prints "symmetric margin containing the 90% interval" (0.9687, 2.2917) and the approximate power for 1 pp. Pref/other is 15.5%, equal to the reviewer's.
- The Bernoulli wording is corrected in the script and the paper.
- The paper states that these are not power calculations for the sign-flip procedure or a causal effect.

**Item 7 (composition).**

- The sentence is replaced with the reviewer's.
- The Abstract no longer says "therefore negative".
- The non-home venue means are described as mechanically constrained and not a calibration check.
- The prefecture/region distinction is stated (region Tokyo +0.115, Fukuoka +0.119, now printed by `extra_home_comp.py`).

**Item 8 (multiplicity).** The family is now called "a selected family of 41 comparisons", in the paper and in the script output. The exclusions are listed in §8 and at the end of `extra_home_multi.txt`. The reviewer's sentence about Holm's arithmetic is added.

**Item 9 (disclosure).** Done.

- The "regular regional tournaments" reference lines were removed from `extra_home_exc.py`. The prefecture line is the one that, together with the regional total, gave the suppressed 2020/03 cell. The region line (18,049; no leak, since its complement has 6 wrestlers) was removed too, because the two are printed by the same code.
- All published outputs and the paper were then checked jointly (`check_numbers.md`, "Disclosure check"):
  - nested within-wrestler sets at different minimums differ by at least 6 wrestlers;
  - every complement of a pooled cell has at least 3 wrestlers;
  - [amended after ANS-306] under the prefecture definition no unusual-tournament cell is shown, including the combined cell;
  - the smallest career-stage bin has 15 wrestlers.
- The person-specific evaluation of the column was removed; the reviewer's sentence is used in §9.

**Item 10 (filter).**

- The reviewer's sentence is added to §2.1.
- `extra_home_makushita.py` now prints the rows kept and discarded per division: Makuuchi 20, Juryo 64 and Makushita 20,996 of 52,952 discarded, equal to the reviewer's.
- §5.4 states that the Makushita results describe the retained records.

**Item 11 (layout).**

- `hometown.py` now sets the data folder explicitly after executing the loader's definitions, so it no longer depends on where `analyze4.py` computes its own path.
- `extra_home_common.py` does the same.
- §11 and the README section list the paths, the build commands for `data/` and `rikishi_info.json`, and the exact run commands.
- *Test.* All 14 outputs were regenerated twice by those commands in a copy of the repository layout (public `scripts/analysis/analyze4.py`, root `data/` and `rikishi_info.json`). Both runs were byte-identical to each other and to the published outputs.

**Item 12 (corrections).**

- Expected probabilities: now 49.86 vs 49.69 (prefecture) and 49.17 vs 49.78 (region).
- `[verified]` is placed next to counts, means and SEs only, and the Status says intervals, p-values and simulations are never labelled.
- `out_home.txt` lines 6 and 7 are now cited correctly.
- `check_numbers.md`:
  - rows 4a/4b/4c split the 862/780 counts, the missing-birthplace count and the filter count;
  - the line ranges are corrected (24–28 and 47–51 for division and days; 20–23 and 43–46 for all-venue periods).
- `indep_home.py` now labels the count columns "sides", `s_home` and `s_comp`, with a note that they count selected bout-sides. Only header lines of `out_home.txt` changed; all values are unchanged.

**Item 13 (novelty).**

- The reviewer's sentence is used in the Abstract and §9.
- ABEMA TIMES (2019) is marked "read".

**Note on the review report.** [amended after ANS-306] The small-group inventory under item 9 of ANS-305 gives the wrestler counts of the suppressed cells; each has fewer than three wrestlers. In the published copy of ANS-305 these counts are replaced by "<3".

## Values that differ from the reviewer's

None of the reviewer's recomputed values was contradicted. [amended after ANS-306] The apparent difference between our recovery ratios and the reviewer's linearised multipliers is explained by the estimator's nonzero mean at δ=0 (item 2).

## Optional suggestions

- **Schedule-preserving simulation:** done (item 2b).
- **Joint disclosure check:** done (item 9).
- **Descriptive framing:** done throughout. The title is unchanged because it describes the data rather than an effect.

The paper has not been re-reviewed since this revision.
