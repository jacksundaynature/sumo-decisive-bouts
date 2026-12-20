# Response to the review ANS-304 (AMR-2026-016, version 2)

This document answers the review of the version-2 draft. Section numbers and line references are those of the revised `paper_v2.md` (published as `paper.md`). Output paths follow the public layout: `outputs/promotion/…` and `outputs/promotion_verify/out_ijk.txt`. Every version-2 output was regenerated in that layout, and the published files match the rerun byte for byte (item 9). Computations added for this response are in `scripts/promotion/extra3_rev_field.py` and `extra3_rev_disclosure.py`, with outputs `extra3_rev_field.txt` and `extra3_rev_disclosure.txt`. Neither prints a per-case row.

**Order.** Two items are only partly addressed, and they come first: item 9 (disclosure) and item 11 (repository). Items 1–8 and 10, all addressed in full, follow in numerical order. At the end come the optional suggestions and a table comparing our values with the reviewer's.

---

## Item 9. Disclosure controls in the paper and every published output — partly addressed

**What was changed.** Every version-2 script that produces a published output now follows one set of rules: `yokozuna3.py`, `yokozuna4.py`, `ozeki2.py`, `age.py`, `extra3_*.py` and `indep_ijk.py` (the former `indep_ijk_public.py`). The rules are stated in the paper (§13, "Version 2 outputs and disclosure", rules (a)–(f)):

- (a) No individual age, age rank, tenure or total is printed. Ages appear only as means of groups of five or more, to one decimal. No age medians or extremes are printed, and a comparison with a group of fewer than five units prints no means.
- (b) A count of 0–2 is printed as "≤ 2/n". A count within 2 of n is printed as "≥ n−2/n".
- (c) Interval tables pool tournament 19 and later, so every cell has at least three wrestlers.
- (d) Ongoing tenures are printed only in total. No retired-only summary is printed beside an all-member summary of the same group.
- (e) The outputs contain no cross-tabulation of age by period or of age by total. Careers, demotions, tenure and mean wins are not broken down by age band, and small event counts are not printed by age band.
- (f) The high-total cells of the ozeki tables are pooled: 34 or more for san'yaku candidates; 33 or more and 32 or less for the others. The period breakdown of the two exceptions is not printed.

Inventory rows of the review, with the treatment of each:

| Review inventory row | Treatment |
|---|---|
| `result_age.txt:2,21`: extremes | Removed from `age.py`, and also from `indep_ijk.py`. |
| Age-band career medians (draft l.578, V52) | The career medians and last ages of retired yokozuna by age band are removed from all three outputs that printed them. The paper keeps only the overall standard deviations and slopes (§10.2, "Age–tenure arithmetic"). |
| All-member against retired-only age-band counts | The retired-only age-band counts are removed. Only the 29-member counts 11/9/9 remain (`result_age.txt` l.16). |
| Late-period means of four promotions; period × age cross-tabulations | The late boundary means are suppressed, so Table 10.2a reads "not shown". The age-band-by-period tables are removed. Wrestler-level means are printed only when both groups have 5 or more. |
| Ozeki total × age tables | Removed from both implementations. |
| Age-band outcome tables | Later-yokozuna counts are kept: 11/19, 11/14, 4/14, 3/20. Demotions, tenure and mean wins by age band are removed. The review would have allowed the mean wins to stay; we removed them after our reconstruction check (below). |
| Three-decimal ages and medians | Ages are printed to one decimal and age medians are removed. The paper gives means (26.1 and 25.2) instead of medians and no longer says "anonymous". |
| Singleton tail of the interval tables | Bins are now 1–6, 7–12, 13–18 and 19+, with every cell ≥ 3 wrestlers. The `all` rows of `out_ijk.txt` no longer allow a suppressed cell to be reconstructed, because no cell is suppressed. |
| All against retired summaries with one active member | Active-by-group flags are removed. Retired-only means and medians are removed where an all-member summary is printed. "Retired with tenure < 12" is kept in Table 6.5a, under rule (b), but not printed for the `all` row. |
| Small total × san'yaku cells; period exceptions | Pooled at 34+ (25/25). Outside the san'yaku ranks the cells are 33+: 7/20 and ≤ 32: 0/180. Table 8.4c loses the "of which san'yaku" counts and the exceptions column. §8.4 gives the two exceptions over all periods only. |
| Ongoing first tenure linked to total and period; singleton demotion counts | The ongoing tenure is printed in total only (1). Demotion counts are printed under rule (b), for example ≤ 2/11. Universal outcomes are coarsened: "later ozeki 13/13" becomes "≥ 11/13", and "8 of 10" becomes "≥ 8/10". |
| Mixed outcomes, extremes, the no-championship group | Count-only summaries are kept. The individual totals of the six no-championship promotions are replaced by the range 23–27 (already in version 2). No new keys were added. |
| Time-stamp anomaly | `extra3_age.txt` now says only "candidate records whose birth-date time stamp could shift the date by one day: 0". The paper says the issue affects no candidate record (§2.8). |
| Evaluative comments in scripts | `yokozuna3.py`, `ozeki2.py` and `age.py` now carry neutral descriptions of totals, thresholds and observed tenure. A grep of all public scripts for the evaluative terms returns nothing. |

**Reconstruction check.** We did not repeat the reviewer's enumeration of 37,700 partitions. The quantities it used, the age-band career medians and the retired-only band counts, are no longer printed. Instead we checked the revised outputs, using a stronger attacker model than the reviewer's (`extra3_rev_disclosure.py`):

- *Attacker model.* Everything except the ages of the 67 promoted wrestlers is known. That includes dates, totals, tenures, championships, first-tenure mean wins, later promotions, and the exact ages of every candidate never promoted.
- *Formulation.* Each printed age mean, age-band count and age-band outcome summary (35 summaries) is a linear condition on the unknown ages once each record's band is fixed. We wrote the compatible set as a mixed-integer linear system with 67 ages, 908 band indicators and 1,657 constraints, and checked that the true ages satisfy it.
- *Search.* HiGHS searched for compatible age vectors that move records out of their true bands. All but two wrestlers (every pair), or all but a random set of 24, were held at their true values.
- *Result.* Every record has another compatible band:

| Records | Count | Moved to another compatible band |
|---|---|---|
| Yokozuna promotion records | 29 | 29 |
| Ozeki promotion records | 67 | 67 |
| Yokozuna boundary records of promoted wrestlers | 47 | 47 |
| Ozeki boundary records of promoted wrestlers | 73 | 73 |

- *Ozeki band mean wins.* The draft printed mean wins as ozeki by age band, to two decimals, as person means and as pooled means. With those summaries added as conditions, the same kind of search moved none of the 67 ozeki promotion records. With one-decimal person means only, a smaller search still left 28 of the 67 unmoved. So these summaries were removed rather than coarsened. (These runs used environment options of the same script and are not part of the published output.)

**What remains, and why the item is only partly addressed.**

1. The check is a witness search. A record that is moved is proven not to be forced. The search did leave no record unmoved, but that does not prove that no combination of outputs pins a band. The check also leaves out rank correlations, regression coefficients, standard deviations and slopes. It does not bound what can be learnt by combining the outputs with other public information, such as published birth dates. The paper says this in §13 and §12.
2. Version 1 already published dated promotion records with individual career summaries (`out_fgh_record.txt`). Tenures and some group outcomes, for example later-yokozuna counts by group, can be derived from version 1. We did not re-suppress information that version 1 already published, and the rules concern what version 2 adds, mainly ages. That follows the review's instruction to distinguish the version-1 baseline.
3. Rank correlations stay at three decimals in `extra3_age.txt` and `out_ijk.txt`, and coefficients at four. The paper shows two decimals. We judged that these whole-sample continuous summaries do not by themselves locate a record. The reconstruction check does not cover them.

**Rerun.** All final scripts were copied into a scratch copy of the public layout and run twice:

- once with `SUMO_ROOT` set to the copy, which links to the repository's data;
- once with `SUMO_ROOT` set to the repository folder itself. In this run, `extra3_multi.py` read its inputs from the first run, which are byte-identical to those of the second.

All ten version-2 outputs agreed byte for byte between the two runs. The published files are those outputs, and `cmp` confirms they are identical. The ten outputs are: `result_yokozuna3.txt`, `result_yokozuna4.txt`, `result_ozeki2.txt`, `result_age.txt`, `extra3_mixed.txt`, `extra3_groups.txt`, `extra3_age.txt`, `extra3_multi.txt`, `extra3_rev_field.txt` and `extra3_rev_disclosure.txt`. The verification output `out_ijk.txt` matched in the same way. The paper cites only values that these outputs print, or values already published in version 1.

## Item 11. Repository instructions, citations and inherited claims — partly addressed

- **Location of `rikishi_info.json`.** It now sits at the repository root:
  - `fetch_rikishi.py` writes it there;
  - `age.py`, `extra3_common.py` and `indep_ijk.py` read it from there;
  - the file is listed in `.gitignore` and is not published.

  §2.8 and §13 say so.
- **Publication mapping.** The independent script and its output are now published under their final names, `scripts/promotion_verify/indep_ijk.py` and `outputs/promotion_verify/out_ijk.txt`. The paper therefore no longer mentions working-copy names. §13 states that `check_numbers_v2.md` is published as `check_numbers.md`.
- **§13 layout.** §13 now lists `scripts/promotion/`, `outputs/promotion/`, `scripts/promotion_verify/indep_ijk.py`, `outputs/promotion_verify/out_ijk.txt` and the two `extra3_rev_*` files. It also states that `extra3_multi.py` must run after its three inputs, and it refers to the README for the commands.
- **Citations to `result_ozeki.txt`.** Every citation in the paper and in `check_numbers.md` was shifted by −12 lines to the public file. For example, §2.4 now cites line 1. All other version-2 line citations were re-checked against the final outputs.
- **Aggregate field (§2.2).** The old sentence is narrowed, and the new sensitivity is reported from `extra3_rev_field.txt` part a: 264→265, 191→190, 423→422, 409→411 and 1,135→1,132. The mixed-group outcome counts and the boundary set (47/14) are unchanged. All values match the reviewer's table.
- **57 wrestlers.** The 264-record regression has 57 wrestlers (§4.2 and §10.2; `out_ijk.txt` K line 116; `extra3_rev_field.txt`).
- **Version history.** The history lists the corrections to inherited claims instead of saying "no number or conclusion of version 1 was changed".
- **Prior work.** Tables 2 and 5 are cited for the sample mean ages. The age estimates are described as second-stage regressions of estimated fixed effects (§10.2 and §11.2).

**Not done here.**

- *Repository README.* The public README is outside our write scope in this revision. A replacement section with the complete version-2 workflow (commands, order, `SUMO_ROOT`, location of `rikishi_info.json`) is supplied as `README_promotion_v2_section.md` for insertion when the repository is updated.
- *Birth-date input in the manifest.* The birth-date file is not added to `extra2_rev_manifest.txt`, because that manifest and its script belong to version 1. Instead, `extra3_age.txt` part 1 prints the number of entries (9,136) and the SHA-256 of the `rikishi_info.json` used, and §2.8 cites it.

---

## Item 1. Monotonicity of mixed groups — addressed

- The reviewer's sentence is adopted verbatim in §4.5, with Table 8.4a (8 → 11) as the example. Equivalent wording is used in the Abstract, question 9 and §12.
- The ozeki sentence is replaced by the reviewer's text (§8.4).
- §4.5, §8.4 and §12 state that the shuffle treats records as exchangeable, ignores repeated wrestlers and the order of eligibility, and gives one-sided summaries outside the family of §10.3.
- "Has little power" is replaced by a statement that the distributions have small, discrete support.
- Following the optional suggestion, the reference distributions are now computed exactly: multivariate hypergeometric within each coarse group, convolved across groups (`extra3_mixed.py`). The simulated values are kept beside them. All eight exact means and tails match the reviewer's to six decimals (table at the end).

## Item 2. Power statements — addressed

- "Detectable with 80% power" and "would usually be missed" are deleted from §6.5, §9.2, §10.2 and the Abstract.
- The reviewer's replacement sentence is used in §6.5 and §9.2, and in the same sense in §10.2 and the Abstract.
- §6.5 now reports the no-championship case: the observed difference of about 7.6 exceeds its benchmark of 6.9, while the omnibus $p$ is 0.20.
- The ozeki later-yokozuna range is now "approximately 0.35–0.52".
- In `check_numbers.md`, rows V15, V31 and V40 are relabelled as benchmarks.

## Item 3. Age-regression specifications — addressed

- Table 2.6 and §10.2 now list the covariates of the reduced ozeki model explicitly. They name the model as reduced and give the full-specification result: +0.016 against +0.014 (`extra3_rev_field.txt` part c, +0.015635 / +0.014419, both equal to the reviewer's).
- The claimed difference in the earlier-candidacy definitions is removed. §10.2 and V49 say that both implementations use min(earlier candidacies, 5).

## Item 4. Interaction description and selection qualification — addressed

- The reviewer's sentence on the 264 records and 13 late promotions is used in §10.2 and §12.
- The exact boundary tests are described as "complementary descriptions of the late boundary records, not tests of the interaction".
- The Abstract restricts "negative in every logistic specification" to §4.
- §10.2 explains that, with the interaction, the late coefficient is the contrast at the centred age.
- The 61 maximum-likelihood replicates are described as excluded by the coefficient-magnitude rule of §2.6.
- The interaction is reported as an exploratory pattern, with no institutional interpretation.
- The reviewer's sentence on conditional associations is used in §10.2. It is accompanied by the three qualifications: the cap stops the count increasing, san'yaku tenure grows outside candidacies, and both counts are left-truncated.
- The joint Firth intervals of the earlier-candidacy count and of san'yaku tenure both include zero. This is disclosed with a citation to `out_ijk.txt` K, lines 224–228.

## Item 5. A selected family — addressed

- §10.3, §1 and §12 use the reviewer's wording, with 51 tests.
- The interaction's sign proportion (0.052, Monte Carlo SE ≈ 0.01) is removed from the family and kept as a descriptive bootstrap summary.
- The two exact wrestler-level tests (0.2256, 0.4894) are added to the family.
- `extra3_multi.txt` now prints a test ledger with, for each test: part, $p$, Holm value, resolution ($b$ and $B$, "exact" or "asymptotic"), statistic and sidedness, unit, sample size and source.
- It also prints a "not in the family" list: the four first-record-age tests, the interaction, the early-boundary Mann–Whitney test, the later-yokozuna age comparison and the shuffle benchmarks. The ledger marks the log-rank $p$-values as "asymptotic".
- §10.3 states the inclusion rule and lists what is outside the family:
  - the conditional reference distributions;
  - the regressions;
  - the first-record-age sensitivity tests;
  - the early-boundary Mann–Whitney test;
  - the later-yokozuna age comparison, which repeats the rank test;
  - the benchmarks;
  - the families of version 1.
- Result: 7 nominal and 4 Holm-surviving results, the same four associations as the reviewer's. The draft's 50-test family is also recomputed for comparison and likewise gives 7 nominal and 4 surviving.
- The ledger's "statistic" column covers the reviewer's "estimator". The inclusion rationale is given once, in §10.3, rather than per row.

## Item 6. Permutation resolution — addressed

- `extra3_groups.py` and `extra3_age.py` print the exceedance count $b$ and $B$ for every permutation $p$-value, and the ledger carries them.
- Table 10.2b shows $b$ = 1, 1 and 12 for the surviving simulated correlations. A sentence below the table says that $b$ = 1 gives the smallest $p$ the resolution allows.
- For age against later yokozuna, `extra3_age.py` computes the exact two-sided rank-permutation $p$ with the tie retained: 0.000446318, or 3,519,932,562,816,653 of 7,886,597,962,249,166,160, equal to the reviewer's value. The family uses this exact $p$ instead of the simulated value.
- The paper describes the four survivors as associations and does not treat the adjusted decimals as precise constants.

## Item 7. Tenure-bin estimand and career comparisons — addressed

- The reviewer's sentence on the estimand is added below Tables 6.5b and 9.2b.
- The equal-wrestler-weight value is given for the YY second interval: 9.04 against 9.76. `extra3_groups.txt` prints equal-weight means for cells of eight or more wrestlers.
- The text now covers:
  - partial-interval contributions and censoring;
  - exits by promotion, demotion or retirement;
  - the absence of a common cohort;
  - labels that are tournament-index intervals, not years.
- §9.2 uses "to display their joint cross-classification".
- Table 9.2a uses "championships in the first tenure as ozeki", in both the table and `extra3_groups.txt`.
- "One first tenure remained ongoing" is used, noting that the other two of the three ozeki in 2026/11 had returned.
- The log-rank caveat on competing exits and cohort differences is added (§9.2 and §12).

## Item 8. Age–tenure arithmetic — addressed

- §10.2 now states the covariance inequality with A, E and L defined. It uses the reviewer's sentence, and states that the standard deviations say nothing about the championship rate, since C = T·(C/T).
- `extra3_age.txt` part 5 prints SD(A) 3.29, SD(E) 2.69, the slope of E on A (0.2967), the slope of L on A (−0.7033) and Cov(A,L) = −7.612 ≤ −1.961.
- The reviewer obtained 0.2966 / −0.7034 with elapsed-day ages. Ours use the first implementation's age formula. The paper prints 0.30 / −0.70.
- The Abstract uses the reviewer's sentence: "several age correlations survived the selected adjustment; the corresponding promotion-total correlations did not".

## Item 10. Abstract, Status box and labels — addressed

**Abstract.** The Abstract is rewritten:

- the membership statement;
- the exact reference distributions, with the statement that they do not identify an explanatory contribution;
- the selected post hoc family of 51;
- the benchmarks described as not estimating power;
- mean ages 26.1 and 25.2 (the medians are no longer printed);
- the reviewer's sentence on the surviving age correlations;
- the covariance sentence;
- the statement that none of the results shows whether age was taken into account in any decision.

**Introduction.** §1 says "eleven questions".

**Status box.** The version-1 review statements are kept and scoped: "Version 1 has not been re-reviewed since that revision". The placeholder is replaced by:

- a paragraph on the review of version 2, which lists the items the reviewer recomputed and matched;
- the response file;
- the statement that the version-2 additions have not been re-reviewed since the revision.

The paragraph adds that some matched values of the draft are no longer printed under the disclosure rules.

**Labels.**

- [permutation] now defines the two-group, omnibus (right-tailed) and absolute-correlation forms.
- [verified] notes that, for ages, agreement holds at the displayed precision under different age formulas.
- Table 2.6 no longer uses the undefined "X" in its "Shown" column. The version-2 check scripts are now listed as "F only", that is, scripts on the side of the first implementation that the independent implementation did not recompute.
- §2.7 and §12 note that several version-2 tests use one wrestler per unit.

---

## Optional suggestions

- **Exact reference distributions.** Adopted (item 1).
- **One ledger and one disclosure-safe format for both implementations.** The ledger is adopted (item 5), and both implementations follow the same rules (item 9). Their layouts still differ.
- **Separating observed first-tenure outcomes, observed career totals and fixed-horizon outcomes.** Partly adopted. Table 10.2b labels its rows "observed so far", "first tenure as ozeki" and "within $n, \dots, n+11$". Tables 9.2a and 6.5a name first-tenure and observed quantities in their column headings. We did not rename every heading.
- **Rounding from full precision.** −0.524836 is now shown as −0.52 and +0.074660 as +0.07 (Table 10.2b).

## Comparison with the reviewer's recomputation

| Quantity | Reviewer | Ours | Agreement |
|---|---|---|---|
| Exact shuffle means / tails, yokozuna | 5.511905/0.150794; 9.976190/0.103175; 3.035714/0.068783; 1.5/0.5 | same | equal (6 decimals) |
| Exact shuffle means / tails, ozeki | 14.359580/0.027919; 65.612122/0.000555; 26.045595/0.307732; 4.533333/0.484698 | same | equal |
| Aggregate-field sensitivity | 264→265, 191→190, 423→422, 409→411, 1,135→1,132 | same | equal |
| Ozeki age coefficient, reduced / full | +0.014419 / +0.015635 | same | equal |
| Earlier-candidacy model | +0.461291 / −0.051707 | +0.461 / −0.052 (printed) | equal at printed precision |
| Exact $p$, age vs later yokozuna | 0.000446318245 | 0.000446318 | equal |
| Exceedances of the four survivors | b = 1, 1, 2, 12 | b = 1, 1, 2, 12 | equal |
| Holm, later yokozuna with exact $p$ | ≈ 0.02142 (50-test family) | 0.02187 (51-test family) | differs by family size |
| Holm, all-29 tenure | 0.03054847 (50) | 0.0312 (51) | differs by family size |
| Holm, retired tenure and ozeki mean wins | 0.00499975 (50) | 0.0051 (51) | differs by family size |
| Nominal / surviving in the 51 family | 7 / 4 (same four) | 7 / 4 | equal |
| SDs of A and E | 3.29 / 2.69 | 3.29 / 2.69 | equal |
| Slopes of E and L on A | ≈ 0.2966 / −0.7034 | 0.2967 / −0.7033 | 4th decimal (age formula) |
| YY second interval, pooled / equal weight | 9.7581 / 9.0389 | 9.76 / 9.04 | equal |
| No-championship championships: difference / benchmark | 7.58 / 6.93 | 7.58 / 6.93 | equal |
| Ozeki later-yokozuna benchmark range | 0.3477–0.5247 | 0.35–0.52 | equal |
| Wrestlers in the 264-record regression | 57 | 57 | equal |
| Double-rounded correlations | −0.524836, +0.074660 | −0.52, +0.07 | equal |
| Reconstruction (draft outputs) | 37,700 partitions; 8 forced rows | not repeated (inputs no longer printed) | — |

The simulated permutation $p$-values agree within Monte Carlo error, and the log-rank $p$-values agree exactly. Those rows of `check_numbers.md` (V13, V30, V39, V40) carry the reviewer's values.
