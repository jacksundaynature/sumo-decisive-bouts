# Response to review ANS-303 (AMR-2026-016)

Manuscript: `papers/promotion-criteria/paper.md` (version 1, revised 2026-12-20). Review: `reviews/ANS-303.md` (verdict: major revision). Section and table numbers below refer to the revised paper; "draft" refers to the reviewed `paper_draft.md`. New computations are in `scripts/promotion/extra2_rev_*.py`, with outputs in `outputs/promotion/extra2_rev_*.txt`; `check_numbers.md` rows R1–R45 list each new number with the reviewer's value where one exists. The revised paper has not been re-reviewed.

## Summary

All 15 required items were addressed in the text. Four were addressed only in part:

- **Item 2 (repeated wrestlers).** Wrestler-clustered inference was added for the main comparisons: the era comparison of the boundary set, the 36 boundary items, the 12 composition items, and the two post-decision boundary comparisons. It was not added for the exploratory Elo subgroups, the ozeki period cells or the ozeki regression, which keep their candidate-level or tournament-level methods and are labelled accordingly. With 15–54 clusters, the CR1 results are approximate; we say so in §2.7.
- **Item 6 (bootstrap accounting).** Exclusions are now reported by category, and intervals without the magnitude rule are given. The classification comes from a re-implementation that uses the same settings with new random draws (`extra2_rev_boot.py`). The original runs of the independent implementation were not re-executed, and its code still applies the |coefficient| ≥ 50 rule. The paper reports both intervals and calls them percentile intervals among retained fits, with coverage uncertain.
- **Item 14 (reproducibility).** Addressed in the repository, with one limit. The paper uses the final layout. All scripts now locate the data relative to their own position (the `extra2_*` scripts through `SUMO_ROOT` or an upward search; the first implementation and the verification scripts through relative paths), and no machine-specific path remains. After these changes, `yokozuna.py`, `yokozuna2.py`, `ozeki.py`, `indep.py`, `indep_fgh.py record` and ten of the `extra2_*` programs (`prior`, `era`, `multi`, `drop`, `rev_sep`, `rev_cluster`, `rev_censor`, `rev_excl`, `rev_lit`, `rev_multi`) were run again in the repository layout; every output was identical, line for line, to the saved file. The README lists the commands. `extra2_rev_multi.py` computes Holm values at full precision, and `extra2_rev_manifest.py` records software versions and SHA-256 values of the 1,242 input files. The limit: `extra2_power.py`, `extra2_rev_boot.py`, `extra2_rev_manifest.py`, `indep_fgh.py field` and the `sens_*` scripts were not re-run after the path changes.
- **Item 15 (identifying content).** All listed prose details were removed or coarsened. The rare cells of Tables 3 and 8.1 remain, as the reviewer anticipated; the paper now states that the material is not anonymous.

**Conclusions that changed:**

1. The era comparison of the boundary set is no longer presented as a significant difference. The candidate-level Fisher $p=0.012$ is kept as a reference value. With one unit per wrestler and period, the counts are 10/16 against 4/15 (Fisher $p=0.073$); the clustered record-level analyses (CR1 $p=0.004$; bootstrap interval −0.56 to −0.13) and all regressions keep the negative direction. The Abstract now states only the observed fractions and that significance depends on the boundary, the unit and the penalty.
2. The separation argument was wrong for the fitted design. The §4.2 design has a finite unpenalised estimate (late coefficient −1.947084), which is now reported.
3. The comparison with Brunello and Yamamura's sub-periods was between different partitions. Under their cohort rule, our counts are 315/360 ozeki records (theirs 313/358) and 460/173 sekiwake records (theirs 454/172).
4. The post-decision comparison groups are not untreated counterfactuals: 12 of 33 (yokozuna) and 31 of 46 (ozeki) records not promoted at the next ranking reach the higher rank within the six-tournament window. "The same fall" is now "numerically similar declines", and regression toward the mean is a plausible interpretation, not an identified one.
5. "All 15 explained" was withdrawn. The two features also occur among the promoted at 33+ (7 and 15 of 48).
6. Without the magnitude rule, the Firth intervals of the boundary regressions widen. With all covariates the interval is −5.69 to +0.35, which already included zero; with four covariates it is −4.62 to −0.18.
7. The explanation of the post-third-loss Elo residuals by slow rating adjustment was replaced by the reviewer's neutral wording.

**Values that differ from the reviewer's:** none in any deterministic quantity. Monte Carlo differences only:

- Wrestler-cluster bootstrap intervals: ours −1.46 to +1.68 (yokozuna) and −0.48 to +1.12 (ozeki); reviewer −1.40 to +1.72 and −0.48 to +1.19 (2,000 replicates each, different seeds).
- Holm minimum for the career family: ours 0.696 (all 29) and 0.547 (retired 27), from full-precision $p$-values of a new set of 20,000 permutations; reviewer 0.630 and 0.576, applying Holm to the printed values. The conclusion is the same: none survives.

## Item-by-item

### 1. Separation argument (WRONG)

*Changed.* §3, last paragraph: the draft's "complete separation" paragraph was replaced by the reviewer's sentence verbatim, with one added clause explaining why: "A model containing a separate YY indicator would exhibit quasi-complete separation: every YY candidate was promoted, while the other types contain both outcomes. The additive specification in §4.2 has a finite unpenalised estimate; penalisation is used as a small-sample regularisation and sensitivity choice."

- §4.2 now reports the unpenalised estimate: late coefficient −1.95, Newton–Raphson converged, maximum absolute score 3.3×10⁻¹⁵. Table 4.2 has a new first row with this estimate.
- The sentence "Because of the separation of §3, the coefficients depend on the penalty" was removed.
- §12 *Model dependence* was rewritten in the same terms.

*Computation.* `extra2_rev_sep.py` → `extra2_rev_sep.txt`:

- Unpenalised MLE on the 264 × 6 design: late coefficient −1.947084, identical to the reviewer's.
- Linear-programming check for a separating direction: maximal slack 0, so no separating direction exists.
- With a YY indicator added, a separating direction exists that strictly separates the 12 YY records (quasi-complete separation), and Newton–Raphson diverges.

### 2. Repeated wrestlers (GAP)

*Changed.*

- New §2.7 *Units of analysis and follow-up*. It labels the existing permutation and Fisher tests "candidate-level reference calculations" and defines three wrestler-level methods, with the label [cluster]:
  - (i) CR1 wrestler-clustered standard errors with a $t_{G-1}$ reference;
  - (ii) a wrestler-cluster bootstrap that keeps all of each wrestler's records in whichever group they belong to, so that membership in both groups is preserved;
  - (iii) for the era comparison, a wrestler-level table.
- §4.1 adds a paragraph *Wrestlers*:
  - the boundary set has 47 records of 31 wrestlers (20/16 early, 27/15 late);
  - no wrestler has boundary records in both periods, so spanning wrestlers need no special handling. The script also reports the two alternatives, which coincide here: excluding such wrestlers, or assigning each to the period of the first boundary record;
  - wrestler-level 10/16 against 4/15 (Fisher $p=0.073$); CR1 $p=0.004$; bootstrap interval −0.56 to −0.13.
- §4.3: composition items with CR1 (smallest $p$ 0.31), plus the statement that non-rejection does not establish balance.
- §5.2: CR1 for all 36 items gives 5 nominal results and none surviving Holm (smallest adjusted 0.13). The CR1 result that rests on four late promotions with no variation is flagged as unreliable.
- §6.1 and §9: the overlap-preserving bootstrap and CR1 are given for both post-decision boundary comparisons. The text says that separately averaging within wrestlers treats the 6 (yokozuna) and 12 (ozeki) overlapping wrestlers as independent.
- §12 *Repeated candidates* was rewritten.

*Computation.* `extra2_rev_cluster.py` → `extra2_rev_cluster.txt`, parts A–E. The counts match the reviewer's: 47/31, 20/16, 27/15, 6 and 12 in both groups.

### 3. Power: units and scope (WRONG/GAP)

*Changed.*

- The Abstract now contains the reviewer's sentences verbatim: "Under an independent-normal simulation using the observed record counts and standard deviations, approximately 2.2–2.3 wins per tournament were needed for 80% power in the yokozuna comparisons. These calculations do not incorporate repeated wrestlers or overlapping follow-up windows."
- Table 6.2 now says "records" and gives the boundary comparison as 14 / 33 records = 14 / 23 wrestlers, 6 in both groups. The text after the table says that these are illustrative detectable-effect calculations, not estimates of this study's power under its dependence structure, and that non-detection does not establish equivalence.
- As a dependence-aware benchmark, 2.80 × the CR1 standard error is added: 2.25 (yokozuna) and 1.17 (ozeki) wins per tournament (`extra2_rev_cluster.txt`, part E).
- §9 and §12 were reworded to match. The simulation itself was not rerun, because its inputs are unchanged.

### 4. Not-promoted candidates are not a counterfactual (GAP)

*Changed.*

- The groups are renamed "promoted immediately" and "not promoted at the next ranking" in Tables 5.1, 6.1, 6.2, 6.4, 9 and 10 and in the text.
- §6.1 opens with a paragraph stating:
  - promotion was not randomly assigned;
  - the groups may differ in unrecorded factors;
  - treatment changes during follow-up: 12 of 33 records reach yokozuna rank within the window;
  - the comparison is not an estimate of the effect of promotion.
- §9 states 31 of 46 for ozeki.
- §6.4 gives the three declines separately (−2.79, −3.06, −2.76), calls them "numerically similar", and describes regression toward the mean as "a plausible interpretation … the data do not identify how much of the decline is due to selection".
- §6.1 adds: "We do not exclude records according to later promotion, which would select on a future outcome." The draft's sensitivity that excluded later-promoted wrestlers is no longer quoted.
- *Computation.* `extra2_rev_excl.txt`, part 4: 12/33 and 31/46, identical to the reviewer's.

### 5. Era and composition language (GAP)

*Changed.*

- §4.3: the reviewer's replacement sentence is used verbatim: "The fitted period coefficient remains negative after inclusion of these covariates; these small-sample models do not establish that composition or incumbent numbers are irrelevant."
- §4.1 states that "the same band" means membership in a broad band, not matching on detailed records; the section title is now "Promotion fractions within broad record bands".
- §4.4 ends: "This supports a descriptive early/late contrast; the data do not locate a change within a few years, and they do not identify a causal change in institutional practice."
- §2.5 and §2.6 distinguish "designated primary in this paper" from "prospectively specified", and state that the timing of the specification is not documented. The draft's "single pre-specified comparison" was removed.
- Introduction question 2, Table 10 and §12 were reworded to match.

### 6. Bootstrap exclusions and convergence (GAP)

*Changed.*

- §4.3, new paragraph *Excluded replicates*:
  - the independent implementation's runs excluded 71/138/164 Firth and 16/17/27 ridge replicates (models with 2, 4 and 5 covariates);
  - the exclusions were by the magnitude rule, not fitting failures; the draft's "164 … failed to fit" was removed;
  - the re-run found no one-class, singular or nonfinite replicate and at most 2 replicates at the iteration limit; every other exclusion came from the |coefficient| ≥ 50 rule, always through the uncentred intercept;
  - intervals without the magnitude rule are given.
- Table 4.2 (all candidates): all replicates retained in every fit. §8.3: exclusion counts added (1 Firth replicate; none for ridge).
- The [bootstrap] label and §12 now say "percentile intervals among retained fits, with coverage uncertain". Table 2.6 has a new row describing the exclusion rules.

*Computation.* `extra2_rev_boot.py` → `extra2_rev_boot.txt`. Every replicate is classified as one-class, singular, nonfinite, nonconverged, large or retained, and two intervals are computed: under the original rule and without the magnitude rule. The 27 ridge exclusions of the full boundary model, noted by the reviewer, are reported (the re-run gives 24, a Monte Carlo difference).

*Not done.* The scale-dependent rule was not removed from the independent implementation's code; the paper reports the alternative interval instead.

### 7. Censoring (GAP)

*Changed.*

- §6.3 is retitled "Observed tenure and outcomes through November 2026", and Table 6.3 is titled the same way. The text states:
  - two wrestlers are still active, with 9 and 11 tournaments observed so far, and their totals are censored;
  - the retired-only analysis conditions on retirement and does not remove the selection.
- New paragraph *Censoring-aware tenure summary*: Kaplan–Meier median 27 tournaments (quartiles 15 and 47); YY 31 against other 23, log-rank $p=0.35$; early 23 against late 31, $p=0.55$.
- The all-29 counts of tenures below 12 tournaments, which mixed in censored careers, were removed.
- §9:
  - "later yokozuna" is defined as promotion observed by 2026/11; 3 of the 38 new ozeki not promoted are still ozeki;
  - "within two years" is replaced by "within 12 observed tournaments" (Table 2.6 says this is an index window, not two calendar years);
  - one new ozeki has 6 tournaments of follow-up, and the demotion was already observed; the count of 12 is unchanged.
- New §2.7 *Censoring*, and §12 *Censoring*.

*Computation.* `extra2_rev_censor.py` → `extra2_rev_censor.txt`.

### 8. Eligibility and follow-up exclusions (GAP)

*Changed.*

- §2.4 states that candidates are defined analytically, are not documented applications, and that "not promoted" does not imply that a promotion was considered.
- It reports 17 yokozuna records excluded by next-roster absence. None is in the boundary set (totals at most 13), and the exclusion conditions the population on presence in the next ranking. Three further records have $q$ = 2026/11 and no next ranking yet. For ozeki, no record is excluded by this condition.
- §2.7 contains the reviewer's sentence verbatim: "Six-tournament outcomes are calculated only when all six subsequent tournaments fall within the observation period. Absence from an existing roster is assigned zero wins; tournaments beyond the data endpoint are not assigned zero." It also explains 188 against 187.
- Table 6.4 and §6.4 name the complete-follow-up condition. §2.7 adds the reviewer's optional point that the six-tournament mean combines wins, attendance and roster presence.

*Computation.* `extra2_rev_excl.txt`, parts 1–3: 17, 0 in the boundary set, 188/187, no incomplete windows among promoted or boundary records. All match the reviewer's.

### 9. Classification and missing-data conventions (GAP)

*Changed.*

- §2.3: D is now "tied for the maximum recorded regular-tournament wins but not listed as champion" (reviewer's wording). Play-off results are not read. 84 of the 401 tournaments have a tie on the maximum, and the listed winner is always among the tied.
- §2.2:
  - counts of 3 empty records, 5 omitted entries and 10 blank entries in the yokozuna careers;
  - the boundary counts are unchanged under the aggregate field;
  - "this … does not establish which historical source field is correct".
- §6.3 *Absence rate, three conventions*: it states that ab15 leaves the ten blanks unchanged, and adds the third convention, 0.227 against 0.313.
- Table 2.6 (careers row) was updated.
- The "full attendance" item of §5 is now defined in Table 5.1 and Table 2.6 (at least 10 wins plus losses, no absence). §5.1 states that the career definition (15) gives identical values in these data. Both definitions are reported rather than changing the first implementation's definition.

*Computation.* `extra2_rev_excl.txt`, parts 5–7: 0.227128 / 0.313375, identical to the reviewer's. `extra2_rev_cluster.txt`, part B: no record differs between the two full-attendance definitions.

### 10. Features do not explain non-promotions (GAP)

*Changed.*

- §8.1 adds that 4 non-promotions have both features, and that the same features occur among the promoted at 33+: 7 lacked three san'yaku tournaments and 15 had a tournament below 10 wins. "The features are therefore neither demonstrated reasons for the decisions nor automatic disqualifications; the reasons for the decisions are unknown."
- It distinguishes 41/43 (all three tournaments san'yaku) from 48/63.
- Row 90 of `check_numbers.md` uses the reviewer's sentence verbatim: "All 15 had at least one of the two recorded features; the reasons for the decisions are unknown."
- Introduction question 6 was reworded.

*Computation.* `extra2_rev_lit.txt`, part 10: 7, 15, 4, 41/43, identical to the reviewer's.

### 11. Elo interpretation (GAP)

*Changed.* §7:

- The principal result now reads, as the reviewer proposed: "No average excess over this Elo specification was detected in the defined run tournaments."
- It states that the calculation uses reciprocal ordinary win/loss records and excludes walkovers, and that the 1,015 bouts come from 72 tournaments of 43 wrestlers.
- It states that the tournament bootstrap does not address all dependence across repeated wrestlers or the rating specification.
- The draft's third-loss explanation was replaced verbatim: "The negative residuals are consistent with persistent within-tournament form or other factors not captured by Elo. The yokozuna comparison is descriptive and does not identify their cause."
- The title of Table 7 marks the subgroup rows as exploratory with unadjusted intervals.
- The agreement of sequential and simultaneous updates is explained: no wrestler has more than one bout on a day.
- The Abstract, the Introduction and §12 *Elo* were reworded to match.

*Computation.* `extra2_rev_lit.txt`, part 11: 72 run tournaments, 43 wrestlers, and no Makuuchi entry with more than 15 day results.

### 12. Brunello and Yamamura sub-periods (WRONG/GAP)

*Changed.* §11.2:

- It now describes their footnote 15 (printed page 16): wrestlers are assigned by the latest year of data.
- It states that our split by tournament date (415/260 ozeki; 481/152 sekiwake) is a different partition.
- It reports the cohort split: ozeki 315/360 records of 16/16 wrestlers (theirs 313/358 of 15/15); sekiwake 460/173 (theirs 454/172). The cohort-split raw sekiwake differences are +0.794 and +0.725.
- The remaining differences "cannot be resolved without their estimation data set".
- 0.769 is now described as the coefficient for the domestic reference group in the full-sample interaction model of Table 3, with 0.815 for foreign-born wrestlers, and not as a single marginal effect.
- The warning that raw differences are not regression replications is kept.

*Computation.* `extra2_rev_lit.py` → `extra2_rev_lit.txt`, part 12. 315/360 and 460/173 are identical to the reviewer's. The footnote text was checked in the PDF.

### 13. Institutional facts (GAP)

*Changed.*

- §1 paragraph 1:
  - the demotion and 10-win return are attributed to Brunello and Yamamura, and the July 1969 date to SPAIA;
  - "no published numerical rule" is replaced by "the cited reports describe no formally published numerical requirement";
  - the late-1980s change is attributed to the sources, with B&Y's divergent dating.
- §11.4 was rewritten. A new opening paragraph lists what B&Y support (rank structure, yokozuna non-demotion, flexible use of the 33-win benchmark, demotion/restoration) and states that the adoption dates rest on secondary sources. The bullets now say:
  - The 1958 date of the guideline, and the original unanimity wording later changed to two-thirds, are stated only by Japanese Wikipedia. They are marked as such and not stated as fact.
  - The Wikipedia statement on the period without non-YY promotions is restricted to the period before the 2014 promotion. The draft's "from 1988 to 2014" was removed.
  - The three-loss demotion regime is limited to 1958 – July 1969, as described by SPAIA; the rule before 1958 is not described.
  - Reported changes of practice are distinguished from rule amendments, and no inference about the merits of either practice is drawn.
- §12 *Literature and institutional facts* was extended.

*Not done.* No official rule texts or original sources beyond those already read were obtained.

### 14. Reproducibility (GAP)

*Changed.*

- §2.1: `scripts/analysis/fetch.py` is named consistently.
- §13 was rewritten for the final layout:
  - `scripts/analysis/` with `fetch.py` and `analyze4.py`, executed by `yokozuna.py` for the loader and the Elo functions;
  - `scripts/promotion/` with `fetch_basho.py`, the first implementation, `extra2_*` and `extra2_rev_*`;
  - `outputs/promotion/`, `scripts/promotion_verify/`, `outputs/promotion_verify/`, and `reviews/`.
- Root discovery is described. Software versions are given: Python 3.9.6, NumPy 2.0.2, SciPy 1.13.1.
- The input snapshot manifest is described: 1,242 files, SHA-256 per file and a combined digest.
- Full-precision Holm values from `extra2_rev_multi.py` are reported beside the earlier values in §4.1, §5.2 and §6.3. Band 2 is now 0.060 on the Fisher tests (reviewer: 0.060412), with the test source labelled.
- No machine-specific path appears in the paper.

*Code.*

- `extra2_common.py` now finds the project root (`SUMO_ROOT` or the first ancestor containing `data/` and `data_basho/`) and provides `find_output()`. `extra2_multi.py` uses it.
- The existing `extra2_*` outputs were regenerated and are unchanged, except the deliberate coarsening in `extra2_era.txt` and `extra2_prior.txt` (item 15).

*Not done here.* The path changes of the first implementation and the verification scripts, and the README with exact commands, are made in the publication step (see Summary).

### 15. Wording and identifying content

*Changed*, by location in the draft:

| Draft location | Change |
|---|---|
| Lines 13, 58, 383, 407: late-1980s incident | The incident is no longer recounted. §1, §2.5, §11.2 and §11.4 refer only to a stricter application "from about the end of 1987" according to the sources. |
| Line 99: YX singleton and its total | Sentence removed; the XD sentence was removed as well. |
| Line 165: exact ranking dates | Dates removed; only "three were promoted and five were not" is kept. `extra2_era.py` now prints counts only. |
| Line 250: zero-championship singletons | Removed, together with the all-29 counts, which mixed in censored careers. |
| Lines 312, 400: month of the last low-total ozeki promotion | Year only (1985), also in `extra2_prior.txt`. |
| Lines 52, 397: pre-1960 transition | Removed from prose; §11.3 now says only that the article's count starts in 1958 and ours in 1960. |
| §11.3: "the two in 1987 had 25 each" (not listed by the reviewer; same kind of detail) | Coarsened to "not if decisions made during 1987 are included". |
| Line 9: "two consecutive wins" | "two consecutive championships". |
| Line 364: "near-certain" | "Record with a high observed promotion fraction". |
| Line 373: "results similar to those of the promoted" | "close observed mean results, with substantial uncertainty". |
| Line 9: "four fan analyses" | The Abstract no longer mentions the re-tabulation, since it was not among the claims that survive the review. §11.3 keeps the phrase "analyses by fans and journalists". |
| Line 5: review-status placeholder | Replaced by a review statement that lists what the reviewer reproduced, refers to this response, and states that the revision has not been re-reviewed. |
| Status: "anonymous" | The paper says that no wrestler or stable is named and that the material is not anonymous, because rare cells can be matched to public records. |
| Tables 3 and 8.1 | Kept in full, as requested in the original specification. The reviewer noted that suppressing cells would conflict with it. |

### Abstract and Introduction (claim-by-claim table)

The Abstract was rewritten to contain only claims in the reviewer's "What survives the review":

- the candidate counts and the two extreme patterns;
- the observed lower late-period boundary fraction, with the dependence of significance on boundary, unit and penalty;
- the post-decision mean declines, called numerically similar;
- the power sentences required by item 3;
- the observed career summaries and small correlations, with censoring noted;
- the principal Elo residual in the reviewer's wording;
- the ozeki total-by-era counts and the 1985 statement;
- the ozeki decline and correlation;
- a closing sentence with the reviewer's list of what the data do not establish.

"Ordinary" now refers explicitly to category X. The re-tabulation of earlier work and the Holm statement are no longer in the Abstract.

The Introduction's eight answers were rewritten in line with the table:

- question 2 gives the wrestler-level result and the non-balance caveat;
- question 4 states that the comparison group is not untreated and that non-detection does not establish equivalence;
- questions 5 and 6 use the reviewer's wording.

### Optional suggestions

- **Intervals beside principal differences.** Added for the boundary differences (§4.1, §5.2, §6.1, §9), using the overlap-preserving wrestler bootstrap.
- **Six-tournament wins as a composite outcome.** Stated in §2.7 and §12.
- **Association among promotees versus prediction among all candidates.** §9 says that the rank correlation concerns selected promotees with a restricted range of totals and a composite outcome.
