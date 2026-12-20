# Promotion to yokozuna and ozeki in top-division sumo, 1960–2026: the records that preceded promotion, changes over time, and results after promotion

2026-12-20 (version 1)

> **Status.** Written by an AI system (Anthropic Claude). The computations of §3–§9 were done twice: by a *first implementation* (`scripts/promotion/yokozuna.py`, `yokozuna2.py`, `ozeki.py`; outputs in `outputs/promotion/`) and by a separate Claude instance that was not shown our numbers and wrote an *independent implementation* (`scripts/promotion_verify/`; outputs in `outputs/promotion_verify/`). The independent implementation recomputed the candidate sets and the tables of §3, the era comparison and the regressions of §4, the boundary comparisons of §5, the post-promotion comparisons and career measures of §6, the Elo comparisons of §7 and the ozeki tables, regressions and post-promotion comparisons of §8–§9. The additional computations written for this paper (`scripts/promotion/extra2_*.py`: the re-tabulations of §11, the detectable differences, the multiplicity adjustment, the era-boundary sensitivity and the before/after comparisons; and `extra2_rev_*.py`, added in the revision: the separation check, wrestler-clustered inference, bootstrap accounting, censoring, exclusion counts and the cohort split of §11.2) were written by the author of this draft and were not recomputed by the independent implementation, except where they reproduce a number of it, as stated at each place. The two implementations do not use identical specifications; the differences are listed in §2.6. *Review.* The paper received one review by OpenAI Codex (report `reviews/ANS-303.md`). From the definitions of this paper, and without importing our scripts, the reviewer independently reproduced: the counts of tournaments (411; winners known for 401) and of aggregate/record discrepancies (61 entries in 8 tournaments); the candidate sets (1,235 / 69 / 29 and 1,666 / 236 / 67), the 78 transitions to ozeki with 11 returns, and 67 / 60 for the san'yaku conditions; all 16 cells of Table 3 and the aggregate-field changes; all band counts and Fisher $p$-values at the three period boundaries; the ridge coefficients of Tables 4.2 and 4.4 and the unpenalised estimate; the twelve boundary means and the absence of Holm-surviving comparisons; the six-tournament means and changes of Tables 6.1 and 6.4; the tenure and career summaries of Table 6.3 and the tenure bins; every cell of Table 8.1 and the exception counts of §8.1; the six-tournament means of Table 9, the rank correlation +0.0706 and the later-yokozuna counts 29/67; the counts of the re-tabulation of Brunello and Yamamura in §11.2 and the cohort-split counts; and the Elo point estimates of Table 7 (18,108 bouts; 1,015 run bouts in 72 tournaments; −0.68, −8.42, −0.83 and −10.92 pt) and the normal-approximation detectable differences 2.11, 2.07 and 2.17. The paper was revised in response (`reviews/response_to_ANS-303.md`). **It has not been re-reviewed since the revision.** **No human has checked any computation.** We do not claim novelty for any statement. The literature we searched contains one academic study of these promotions (Brunello and Yamamura 2023/2025) and several analyses by fans that count some of the same quantities; §11 states which quantities overlap, how much of each text we read, and what our data give under our definitions. This paper is a statistical description of published rankings (banzuke) and tournament records. It does not evaluate any particular promotion or non-promotion decision, does not evaluate any body that makes these decisions, and recommends nothing. No wrestler or stable is named; the material is not anonymous, because rare cells of the tables can be matched to public records. Labels: **[known]** stated in a cited source; **[computed]** deterministic computation from the data; **[bootstrap]** 95% percentile interval from resampling among the retained replicates (the unit — tournaments or wrestlers — the number of replicates and any excluded replicates are given at each place; coverage is not established); **[permutation]** two-sided permutation test of a difference in means (the number of permutations is given in §2.6); **[simulated]** simulation with a fixed seed; **[cluster]** inference that keeps each wrestler's complete contribution (§2.7); **[verified]**, or **†** after a table cell, means that this particular number was obtained at the displayed precision by the independent implementation with the same definition, selection and estimator (or, where stated, by a third script with the same definition). Intervals, permutation $p$-values, simulation results and coefficients of different estimators are never labelled [verified]; agreement in sign across estimators is reported as a sensitivity result.

## Abstract

We describe the records that preceded promotion to the two highest ranks of professional sumo, yokozuna and ozeki, using the published rankings and tournament records of 411 tournaments (1958/03–2026/11; tournament winners known from 1959/11). A *yokozuna candidate* is defined analytically as an ozeki in two consecutive tournaments who appears in the next ranking (1,235 candidate-tournaments of 69 wrestlers from 1960, with all 29 promotions of the period). Every candidate with two consecutive championships was promoted (12 of 12); no candidate with a championship in the second tournament after a first tournament in category X (not champion, not tied for the most wins, not runner-up) was promoted (0 of 55). For candidates with a two-tournament total of at least 25 wins who won, tied for the most wins or were runner-up in the second tournament without two consecutive championships, the observed promotion fraction was 10 of 20 candidate-tournaments (16 wrestlers) for decisions up to the ranking of January 1988 and 4 of 27 (15 wrestlers) afterwards; the late-period fraction is lower under each of three examined period boundaries and in every logistic specification we fitted, but the size of the difference and whether a test falls below 0.05 depend on the boundary, the unit of analysis (candidate-tournament or wrestler) and the penalty. In the six tournaments after promotion, yokozuna won 10.5 bouts per tournament on average, 2.8 fewer than in the two tournaments before; candidates with similar records who were not promoted at the next ranking showed a numerically similar decline (2.8). Under an independent-normal simulation using the observed record counts and standard deviations, approximately 2.2–2.3 wins per tournament were needed for 80% power in the yokozuna comparisons. These calculations do not incorporate repeated wrestlers or overlapping follow-up windows. Observed tenure and championships as yokozuna (through November 2026, two careers still in progress) were only weakly related to the two-tournament total (rank correlations −0.03 to +0.22). In the tournament after a championship won as ozeki, no average excess over the Elo specification used here was detected (−0.7 percentage points; 95% tournament-bootstrap interval −4.6 to +2.8). For *ozeki candidates* (sekiwake or komusubi; 1,666 candidate-tournaments, 67 first promotions), 48 of 63 with at least 33 wins over three tournaments were promoted, as were 19 with 32 or fewer, and promotion with 31 or fewer wins occurred in this sample only up to 1985; new ozeki won 1.9 fewer bouts per tournament in the six tournaments after promotion than in the three before, and their three-tournament total had a rank correlation of +0.07 with the six-tournament mean. These are descriptive findings. The data do not establish equivalence of groups, absence of predictive information in promotion records, a causal effect of promotion, the reasons for individual decisions, the irrelevance of the number of incumbents, or a precisely dated institutional change.

## 1 Introduction

The ranking (banzuke) of professional sumo has two ranks above the others. *Yokozuna* is the highest; a yokozuna cannot be demoted **[known]** (Brunello and Yamamura 2023). *Ozeki* is the second; an ozeki with losing records in two consecutive tournaments falls to sekiwake and returns with 10 wins in the next tournament **[known]** (Brunello and Yamamura 2023); a secondary source dates this rule to July 1969 (SPAIA 2023; §11.4). Below them are *sekiwake* and *komusubi* (with ozeki, the *san'yaku* ranks) and *maegashira*; together they form the top division, *Makuuchi*. A tournament (basho) has 15 days, and its winner receives the *yūshō* (championship). Promotion to yokozuna follows a recommendation by the Yokozuna Deliberation Council; the guideline quoted in encyclopaedias and press reports is two consecutive championships as ozeki "in principle", or an equivalent record **[known]** (Nipponica, via Kotobank; §11.4). For promotion to ozeki, the cited reports describe no formally published numerical requirement; they describe a guideline of 33 wins over three consecutive tournaments in the san'yaku ranks, applied case by case **[known]** (Kobe Shimbun 2019; Nagayama 2022; Brunello and Yamamura 2023). Secondary sources describe a stricter application of the yokozuna guideline from about the end of 1987 **[known]** (Nagayama 2022; tachiai.org 2020b; Brunello and Yamamura 2023 give 1988–1989); we found no source stating that the text of the guideline was changed at that time (§11.4).

This paper measures what can be measured from the published rankings and records. It asks eight questions; each answer summarises the section named, under that section's definitions and qualifications.

1. *Which two-tournament records preceded promotion to yokozuna?* (§3) Two consecutive championships: 12 of 12 promoted. A championship in the second tournament after a first tournament in category X: 0 of 55. The other promotions came from combinations of championships, ties for the most wins and runner-up places.
2. *Did the promotion fraction within broad record bands differ between periods?* (§4) Within the boundary set (a broad band of records, not matched records), the observed promotion fraction was lower for decisions after January 1988 (4 of 27) than before (10 of 20). The direction holds at the three examined boundaries and in every fitted regression; the candidate-level Fisher $p$ is 0.012 at the main boundary but crosses 0.05 at the other boundaries and at the wrestler level (one unit per wrestler and period: 10 of 16 against 4 of 15, $p=0.073$). Failure to reject differences in twelve composition measures does not establish that the periods are balanced. This is a descriptive early/late contrast, not the identification of a change date or of a change in institutional practice.
3. *Among records near the boundary, what separated promotion from non-promotion?* (§5) The promoted had higher two-tournament totals (26.4 against 25.5 wins). No comparison remains after a Holm adjustment for the 36 comparisons made, at the candidate level or with wrestler-clustered standard errors.
4. *How did yokozuna do after promotion, and is that related to the record at promotion?* (§6) About 2.8 wins per tournament below the pre-promotion level; candidates with similar records who were not promoted at the next ranking showed a numerically similar decline. That group is not an untreated comparison group (some were promoted within the window). We did not detect a relation with the record at promotion; the detectable differences are large, and non-detection does not establish equivalence.
5. *Did ozeki win more than expected in the tournament after a championship?* (§7) No average excess over this Elo specification was detected in the defined run tournaments.
6. *How closely does the 33-win guideline describe promotion to ozeki, and has this changed?* (§8) Three quarters of the candidates with 33 or more wins were promoted (41 of 43 when all three tournaments were in the san'yaku ranks). Each of the 15 non-promotions at 33 or more had at least one of two recorded features, which also occur among the promoted; the reasons for the decisions are unknown. In this sample, promotions with 31 or fewer wins occurred only up to 1985.
7. *How did ozeki do after promotion?* (§9) About 1.9 wins per tournament below the pre-promotion level. We did not detect a relation with the three-tournament total among the promoted.
8. *How do the two promotions compare?* (§10)

§11 compares these numbers with earlier work. Limitations are collected in §12 and the files in §13.

## 2 Data and definitions

### 2.1 Source

The data are the tournament records published by sumo-api.com: for each tournament, the Makuuchi ranking with each wrestler's day-by-day results (win, loss, walkover win, walkover loss, absence, or an empty entry), and the list of tournament winners. They are rebuilt by `scripts/analysis/fetch.py` (rankings and records, from the earlier paper of this series) and `scripts/promotion/fetch_basho.py` (winners) into `data/` and `data_basho/`, which are not in the repository; `outputs/promotion/extra2_rev_manifest.txt` lists the SHA-256 of every input file we used, so that a rebuilt copy can be compared with ours (§13). The analyses of §3–§6 and §8–§9 read only the Makuuchi files; §7 also reads the second division (Juryo) for the Elo rating.

The Makuuchi rosters are non-empty for 411 tournaments, 1958/03–2026/11 **[computed] [verified]** (`outputs/promotion/result_yokozuna.txt`, line 1; `outputs/promotion_verify/out_fgh_record.txt`, log). The roster of 1958/01 is empty in the source, and the tournaments of 2011/03 and 2020/05 were not held; all three are skipped, so that "the previous tournament" is the previous tournament with a non-empty roster (`outputs/promotion_verify/out.txt`, log). The winner is known for 401 of the 411; it is missing for the ten tournaments 1958/03–1959/09 (same files). In every tournament with a known winner, the winner is on the roster and has the most wins **[computed]** (`result_yokozuna.txt`, line 2).

### 2.2 Wins, the aggregate field, empty records and missing days

*Wins* are counted from the day-by-day record: wins plus walkover wins, as on the official record. *Losses* are losses plus walkover losses. *Absence days* are absences plus walkover losses (a walkover loss is a day on which the wrestler did not appear). The source also gives an aggregate number of wins for each wrestler-tournament. In Makuuchi the two counts differ for 61 entries in eight tournaments (1958/05, 1958/09, 1958/11, 1963/09, 1965/03, 1965/05, 1974/09, 1978/11) (`out.txt`, log); in 1965/03, 1965/05 and 1978/11 one day has no recorded result for any wrestler (the missing days of the earlier paper of this series). Some entries have no day-by-day record at all and count as zero wins, zero losses and zero absence days; some records are shorter than 15 entries; and some entries have a blank result. In the tournaments of the 29 yokozuna as yokozuna there are three empty records, five entries omitted from short records and ten blank result entries (`outputs/promotion/extra2_rev_excl.txt`, part 6), which matter for absence rates (§6.3). Using the aggregate field instead of the day-by-day count moves one yokozuna candidate from type JJ to XX (§3) and two ozeki candidates from below 28 wins to 28 (§8) and changes the slope coefficients of the ozeki regressions by at most 0.002 (intercepts by at most 0.004); no other count of §3–§4 or §8 changes, including the boundary-set counts of §4.1 **[computed]** (`outputs/promotion_verify/out_sens_winsfield.txt`; `out_fgh_field.txt` against `out_fgh_record.txt`; `extra2_rev_excl.txt`, part 7). This shows that the reported counts are insensitive to the choice of field; it does not establish which historical source field is correct.

### 2.3 Categories of a tournament result

For a wrestler in a tournament with a known winner, the category is
- **Y** (yūshō): the wrestler won the tournament;
- **D** (tied): tied for the maximum recorded regular-tournament wins but not listed as champion;
- **J** (runner-up): the wrestler's win total is the highest among all wrestlers other than the winner, and is below the winner's. In a tournament with a tie for the most wins, no wrestler is J;
- **X**: any other result.

The categories use only the recorded win totals and the champion listed by the source; play-off results are not read. In 84 of the 401 tournaments with a known winner, two or more wrestlers share the maximum recorded win total, and the listed winner is always among them; no listed winner lacks the maximum (`extra2_rev_excl.txt`, part 5).

A two-letter *type* gives the categories in the earlier tournament $p$ and the later tournament $q$; YJ means a championship in $p$ and runner-up in $q$.

### 2.4 Candidates and promotion

Candidates are defined analytically from the rankings. They are not documented applications considered by the deciding bodies, and "not promoted" below means only that the wrestler was not ranked higher in the next ranking; it does not imply that a promotion was considered and declined.

*Yokozuna candidate.* A wrestler ranked ozeki in tournament $q$ (from 1960/01) and in the previous tournament $p$, whose winners are known, and who is on the roster of the next tournament $n$. The candidate is *promoted* if ranked yokozuna in $n$. The *two-tournament total* is the sum of wins in $p$ and $q$. There are 1,235 candidate-tournaments and 29 promotions **[computed] [verified]** (`result_yokozuna.txt`, line 4; `out.txt` A); the candidates are 69 wrestlers (`outputs/promotion/extra2_drop.txt`, line 16). Every ozeki-to-yokozuna transition with $n$ from 1960 is a promotion of a candidate (29 of 29) (`out.txt` A). Seventeen otherwise eligible records (17 wrestlers) are excluded because the wrestler is not on the next roster; none of them would be in the boundary set of §4.1 (their two-tournament totals are at most 13), so the exclusion does not change the boundary counts, but the candidate population is conditioned on presence in the next ranking. Three further records with $q$ = 2026/11 have no next ranking yet (`extra2_rev_excl.txt`, part 1).

*Ozeki candidate.* A wrestler ranked sekiwake or komusubi in $q$ (from 1960/01), in Makuuchi in the two previous tournaments $a$ and $p$, on the roster of $n$, and never ranked ozeki or yokozuna before $q$. *Promoted* means ranked ozeki in $n$. The *three-tournament total* is the sum of wins in $a$, $p$ and $q$. There are 1,666 candidate-tournaments and 67 promotions **[computed] [verified]** (`outputs/promotion/result_ozeki.txt`, line 13; `out_fgh_record.txt` H); the candidates are 236 wrestlers (`extra2_drop.txt`, line 16). All 67 were sekiwake in $q$, and 60 of them were in the san'yaku ranks in $a$ and $p$ as well (same files). Of the 78 transitions to ozeki from a lower rank with $n$ from 1960, 11 were returns of former ozeki; these are excluded (same files). No otherwise eligible ozeki record is excluded by the next-roster condition (`extra2_rev_excl.txt`, part 2).

### 2.5 Periods

*Yokozuna.* The *early* period contains decisions for rankings up to and including January 1988 ($n \le$ 1988/01), the *late* period those after. The boundary was taken from the institutional history in secondary sources (§1, §11.4), which place the stricter application from about the end of 1987: the first ranking of 1988 is the last of the early period. It was not chosen by searching the data, but the materials do not document when, relative to the first look at the data, the boundary-set comparison was specified; we call it the analysis designated primary in this paper, not a prospectively specified analysis. §4.4 moves the boundary to 1986/01 and 1990/01. For the Elo analysis of §7, the run tournament itself is assigned by its date (to 1987/11 or from 1988/01).

*Ozeki.* Four periods by $n$: 1960–79, 1980–99, 2000–11 and 2012–26.

### 2.6 Specifications

Table 2.6. Specification by analysis. F = first implementation (`scripts/promotion/`), I = independent implementation (`scripts/promotion_verify/`). Both read the same data and use the definitions of §2.2–§2.5 unless stated. "Shown" is the implementation whose numbers appear in the text when both exist.

| Analysis | Shown | First implementation | Independent implementation |
|---|---|---|---|
| Candidates, types, totals (§3, §8) | F (identical in I) | `yokozuna.py`, `ozeki.py` | `indep.py` A, `indep_fgh.py` H |
| Era comparison in bands (§4) | F counts; I tests | permutation test, 20,000 permutations, $p$ = count/20,000 | Fisher exact test |
| Logistic regression, all candidates with total ≥ 22 (§4.2) | F | ridge penalty 0.5 on the raw scale, intercept unpenalised; 600 bootstrap replicates resampling wrestlers | ridge penalty 0.1, 1 and 10 on the raw scale (1,000 replicates), Firth's bias-reduced fit (500 replicates), resampling wrestlers |
| Boundary items (§5) | F | 12 items; permutation test, 20,000 permutations, $p$ = count/20,000; "yokozuna with full attendance" = at least 10 wins plus losses and no absence day | 11 items (no "yokozuna with full attendance"); 10,000 permutations, $p$ = (count+1)/(10,001) |
| Boundary regression (§4.3) | F | ridge 0.5, raw scale, 600 replicates | Firth and ridge on standardised covariates (penalty 1), 1,000 replicates; covariates added stepwise |
| Six tournaments after the decision (§6.1, §9) | F | absence days per tournament averaged over tournaments on the roster | absence days summed over the six tournaments and divided by 6 |
| Careers (§6.3) | F | absence rate with empty, omitted and blank entries counted as 0 days; full attendance = no absence day and 15 wins plus losses | absence rate with empty, omitted and blank entries counted as 0 days ("ab0"), and with an empty record counted as 15 days and omitted entries as absences, blanks unchanged ("ab15"); full attendance requires 15 entries; also a relaxed version |
| Rank correlations (§6.3, §9) | F | own tie-averaged ranks; 20,000 permutations | `scipy.stats.spearmanr`; 10,000 permutations |
| Elo (§7) | F (points identical in I) | Makuuchi and Juryo bouts; initial ratings 1600 (Makuuchi) and 1500 (Juryo); $K=12$; only wrestler-tournaments with a 15-entry record; updates in sequence within a day; 1,000 tournament-bootstrap replicates | the same ratings without the 15-entry filter; simultaneous updates within a day (sequential updates as a sensitivity run, `sens_elo_sequential.py`); 2,000 replicates |
| Ozeki regression (§8.3) | F | ridge 0.5 on the raw scale; 600 replicates | Firth; ridge on standardised covariates, penalty 0.5, 2 and 8; 1,000 replicates; leave-one-wrestler-out accuracy |
| Demotion from ozeki within 12 tournaments (§9) | — | the first 12 tournaments from $n$ in which the wrestler is on the roster | the 12 tournaments $n, \dots, n+11$ (an index window of observed tournaments, not two calendar years), counting those on the roster |
| Bootstrap exclusions (§4.2, §4.3) | — | none (all replicates fitted) | replicates excluded if one outcome class only, singular, nonfinite, or any coefficient with absolute value ≥ 50; counted by category in `extra2_rev_boot.py` |

The linear-algebra library of the first implementation emits floating-point warnings in the ozeki and era regressions; refitting without that library (matrix products by `einsum`) gives identical coefficients (check run, not part of the outputs). The independent implementation was run with the aggregate win field as a sensitivity (`out_fgh_field.txt`, `out_sens_winsfield.txt`, §2.2).

*Primary and exploratory comparisons.* We designate as primary in this paper the type table (§3), the era comparison in the boundary set (§4.1) and the before/after levels (§6.1, §9). This designation was made by the author of the analysis; it is not documented as a prospective specification (§2.5). The item-by-item comparisons of §5, the career comparisons of §6.3, the Elo subgroups of §7 and the period cells of §8–§9 are exploratory; §5.2 and §6.3 report how many survive a multiplicity adjustment within each family. The adjustment does not cover every analysis in the paper.

### 2.7 Units of analysis and follow-up

*Repeated wrestlers.* A wrestler can be a candidate in several tournaments and can appear in both groups of a comparison (for example, not promoted at one boundary record and promoted at a later one). The permutation tests, Fisher tests and record-level means of this paper treat candidate-tournaments as units; we label them *candidate-level reference calculations*. Where stated, we add inference that keeps each wrestler's complete contribution **[cluster]** (`scripts/promotion/extra2_rev_cluster.py`): (i) the difference in means as an ordinary least-squares slope on a group indicator with a wrestler-clustered (CR1) standard error and a $t$ reference with $G-1$ degrees of freedom ($G$ = number of wrestlers); (ii) a wrestler-cluster bootstrap that resamples wrestlers and keeps all their records in whichever group they belong to (2,000 replicates, percentile interval); and (iii) for the era comparison, a wrestler-level table with one unit per wrestler and period. With 15–54 clusters, these are approximate; CR1 standard errors can be too small when a group has few wrestlers or no within-group variation.

*Six-tournament outcomes.* Six-tournament outcomes are calculated only when all six subsequent tournaments fall within the observation period. Absence from an existing roster is assigned zero wins; tournaments beyond the data endpoint are not assigned zero. The six-tournament mean therefore combines wins, attendance and continued presence on the Makuuchi roster; it is not a pure measure of performance when competing. Among the yokozuna candidates not promoted with totals 22–24 (188 records), one lacks six subsequent tournaments, which is why Table 6.4 has 187; no promoted or boundary-set record, yokozuna or ozeki, has an incomplete window (`extra2_rev_excl.txt`, part 3).

*Censoring.* The data end with 2026/11. Tenure and championship totals of wrestlers still active then, and outcomes such as "later yokozuna", are observed so far, not lifetime values (§6.3, §9).

## 3 Yokozuna: the two tournaments before the decision

Table 3. Promotions by type (category in $p$, then in $q$), all candidates from 1960 **[computed]**; every cell † (`result_yokozuna.txt`, lines 5–21; `out.txt` A).

| Type | Promoted / candidates | Type | Promoted / candidates |
|---|---|---|---|
| YY | 12/12† | JY | 6/15† |
| YD | 1/2† | JD | 2/7† |
| YJ | 2/6† | JJ | 1/25† |
| YX | 1/52† | JX | 0/79† |
| DY | 1/3† | XY | 0/55† |
| DD | 1/2† | XD | 2/16† |
| DJ | 0/4† | XJ | 0/84† |
| DX | 0/14† | XX | 0/859† |

All twelve candidates with two consecutive championships were promoted; their totals ranged from 25 to 30 wins. None of the 55 candidates with a championship in $q$ after an X in $p$ was promoted, including 22 with totals of 24 to 26 (`result_yokozuna.txt`, lines 22–65; `out.txt` A, total-wins table). Of the 29 promotions, 19 followed a championship in $q$ and 16 a championship in $p$; 6 followed no championship in either tournament, all of them in the early period (computed from Table 3 and the list in `out.txt` A).

A model containing a separate YY indicator would exhibit quasi-complete separation: every YY candidate was promoted, while the other types contain both outcomes. The additive specification in §4.2 has a finite unpenalised estimate; penalisation is used as a small-sample regularisation and sensitivity choice (`extra2_rev_sep.txt`).

## 4 Yokozuna: the change around 1988

### 4.1 Promotion fractions within broad record bands

Table 4.1. Yokozuna candidates by period and band **[computed]** (`result_yokozuna.txt`, lines 69–90; `out.txt` B; `outputs/promotion/extra2_era.txt`, lines 10–16).

| | Early ($n \le$ 1988/01) | Late |
|---|---|---|
| Candidates | 517† | 718† |
| Promotions | 16† | 13† |
| Promotions not of type YY | 13† | 4† |
| YY | 3/3 | 9/9 |
| Band 1: championship in $q$, not YY, total ≥ 25 | 4/8† | 3/14† |
| Band 2: D or J in $q$, total ≥ 25 | 6/12† | 1/13† |
| Boundary set (bands 1 and 2) | 10/20† | 4/27† |

The bands are broad: "the same band" means membership in a band defined by the category in $q$ and a total of at least 25, not matching on the same detailed records. The candidate-level differences between the periods are −29 points in band 1 ($p=0.34$, Fisher exact; permutation 0.341), −42 points in band 2 ($p=0.030$; permutation 0.031) and −35 points in the boundary set (10/20 against 4/27; Fisher $p=0.012$ **[verified]**: independent implementation and `extra2_era.py`) (`out.txt` B; `result_yokozuna.txt`, lines 89–90). With the two band Fisher tests counted as a family, the band-2 result has a Holm-adjusted $p$ of 0.060 (full-precision Fisher values; with the printed permutation value 0.031 it is 0.062) (`outputs/promotion/extra2_rev_multi.txt`, part E; `extra2_multi.txt`, line 17).

*Wrestlers.* The 47 boundary records belong to 31 wrestlers: 20 records of 16 wrestlers in the early period and 27 records of 15 wrestlers in the late period; no wrestler has boundary records in both periods, so the period comparison is between disjoint sets of wrestlers (21 wrestlers have one boundary record, the other 10 have two to five) **[computed]** (`extra2_rev_cluster.txt`, part A). With one unit per wrestler and period (promoted at a boundary record of that period or not), the counts are 10/16 against 4/15 (Fisher $p=0.073$). With the record-level difference and a wrestler-clustered standard error, the difference is −0.35 (CR1 $p=0.004$, 30 degrees of freedom), and the wrestler-cluster bootstrap interval is −0.56 to −0.13 (2,000 replicates, none excluded) **[cluster]** (same file). The direction is the same under every unit; whether a test falls below 0.05 depends on the unit and the method.

In the early period, the boundary set had 10 promotions out of 20 at totals of 25 or more. In the late period, all four non-YY promotions had a championship in $q$ or in $p$, and three of them a championship in $q$ (`out.txt` A, list). A lower promotion fraction within the same broad band is the measured quantity; it does not show that the guideline or its text changed.

### 4.2 Regression on all candidates with totals of 22 or more

Covariates: the two-tournament total (minus 26), the number of championships (0–2), an indicator for a championship in $q$, the number of D or J results (0–2), and the late period. 264 candidates, 29 promotions, 69 wrestlers (`result_yokozuna.txt`, line 92). This design has a finite unpenalised maximum-likelihood estimate: the late-period coefficient is −1.95 (Newton–Raphson converged, maximum absolute score below $10^{-14}$; a linear-programming check finds no separating direction) **[computed]** (`extra2_rev_sep.txt`). The penalised and bias-reduced fits are used as small-sample regularisation and as a sensitivity analysis; the coefficients depend on the penalty.

Table 4.2. Coefficients of the late-period indicator and signs of the others **[computed] [bootstrap]** (bootstrap over wrestlers; in every fit of this table all replicates were retained, none excluded by any rule) (`result_yokozuna.txt`, lines 93–98; `out.txt` C; replicate accounting `extra2_rev_boot.txt`).

| Fit | Late period | 95% interval | Total | Championships | Championship in $q$ | D/J count |
|---|---|---|---|---|---|---|
| Unpenalised maximum likelihood | −1.95 | — | + | + | + | + |
| F: ridge 0.5 | −1.50 | −2.36 to −0.70 | + | + | + (interval includes 0) | + |
| I: ridge 0.1 | −1.81 | −3.32 to −1.06 | + | + | + | + |
| I: ridge 1 | −1.28 | −1.90 to −0.64 | + | + | + | + |
| I: ridge 10 | −0.38 | −0.56 to −0.16 | + | + | + | + |
| I: Firth | −1.76 | −3.36 to −0.90 | + | + | + | + |

The late-period coefficient is negative in every fit and its interval excludes zero in every penalised fit; its size ranges from −0.38 to −1.95 with the penalty, and we do not claim a size. The intervals resample wrestlers but are percentile intervals with uncertain coverage. In-sample, the first implementation's fit classifies 254 of 264 candidates correctly at a threshold of 0.5 (`result_yokozuna.txt`, line 99).

### 4.3 Composition of the boundary set and the number of yokozuna

At the candidate level, the early and late boundary candidates did not differ detectably in any of twelve measures: the two-tournament total (25.90 against 25.70†), wins in $q$, $p$ and the tournament before $p$, a championship in $q$, the number of championships, the gap to the winner of $q$, the win rate against yokozuna and ozeki, the number of yokozuna on the ranking (2.25 against 1.96†), the number of those who attended the whole tournament, tenure as ozeki, and earlier championships (`outputs/promotion/result_yokozuna2.txt`, lines 44–56; `out_fgh_record.txt` F, composition) **[computed] [permutation]**. The smallest $p$ is 0.20 (earlier championships); none of the 12 is below 0.05 (`extra2_multi.txt`, line 8). With wrestler-clustered standard errors, the smallest $p$ is 0.31 **[cluster]** (`extra2_rev_cluster.txt`, part C). Failure to reject these differences, with 31 wrestlers, does not establish that the two periods are balanced, and it does not eliminate composition as an explanation.

Table 4.3. Boundary set, promotions by the number of yokozuna on the ranking of $q$ **[computed]**; every cell † (`result_yokozuna2.txt`, lines 41–43; `out_fgh_record.txt` F).

| Yokozuna on the ranking | Early | Late |
|---|---|---|
| 1 | 1/2 | 2/12 |
| 2 | 5/11 | 1/6 |
| 3 or more | 4/7 | 1/9 |

In a logistic regression on the 47 boundary candidates, the late-period coefficient is −1.41 alone, −1.47 with the total and a championship in $q$, −1.40 with the gap to the winner and the win rate against yokozuna and ozeki added, and −1.40 with the number of yokozuna added; the coefficient of the number of yokozuna is +0.01 (first implementation, ridge 0.5; bootstrap intervals over wrestlers, 600 replicates, all retained, exclude zero for the late coefficient in all four models) (`result_yokozuna2.txt`, lines 57–60). In the independent implementation, the late coefficient is −1.50 to −1.73 under Firth's fit and −1.55 to −1.65 under the standardised ridge; with all covariates, the Firth interval is −3.40 to +0.05 and the ridge interval −2.91 to −0.26; the number-of-yokozuna coefficient is −0.04 under both (`out_fgh_record.txt` F, stepwise logistic).

*Excluded replicates.* The independent implementation's bootstrap discarded replicates in which any coefficient had an absolute value of at least 50 (as well as singular or nonfinite fits). Its runs discarded 71, 138 and 164 of 1,000 Firth replicates and 16, 17 and 27 of 1,000 ridge replicates in the models with two, four and five covariates (none in the model with the period alone) (`out_fgh_record.txt` F). A re-run that classifies every replicate (`extra2_rev_boot.txt`; 1,000 new replicates per fit) finds no one-class, singular or nonfinite replicate, at most 2 replicates (Firth, five covariates) stopping at the iteration limit, and all other exclusions due to the magnitude rule, always through the intercept, which is large because the covariates are not centred. Without the magnitude rule, the Firth intervals widen (with all covariates −5.69 to +0.35; with four covariates −4.62 to −0.18), while the standardised-ridge intervals change by less than 0.04. These intervals are percentile intervals among retained fits, with coverage uncertain.

The fitted period coefficient remains negative after inclusion of these covariates; these small-sample models do not establish that composition or incumbent numbers are irrelevant.

### 4.4 Moving the period boundary

The boundary was fixed from the institutional history (§2.5). As a sensitivity analysis we moved it to 1986/01 and to 1990/01.

Table 4.4. Boundary set and regression with three period boundaries **[computed]** (`extra2_era.txt`).

| Boundary (early = $n \le$) | Early | Late | Fisher $p$ | Late coefficient, ridge 0.5 (all candidates, §4.2) |
|---|---|---|---|---|
| 1986/01 | 7/16 | 7/31 | 0.18 | −1.00 |
| 1988/01 (main) | 10/20 | 4/27 | 0.012 | −1.50 |
| 1990/01 | 10/24 | 4/23 | 0.11 | −1.15 |

The observed promotion fraction in the boundary set is lower in the late period under all three boundaries (44% against 23%, 50% against 15%, 42% against 17%), and the regression coefficient is negative. The candidate-level $p$-value is below 0.05 only at the main boundary. Eight boundary candidates have $n$ between 1986/03 and 1990/01; three were promoted and five were not (`extra2_era.txt`, lines 26–28). This supports a descriptive early/late contrast; the data do not locate a change within a few years, and they do not identify a causal change in institutional practice.

## 5 Yokozuna: what separated promotion from non-promotion near the boundary

### 5.1 Comparison of the boundary set

The boundary set of §4.1 has 47 candidate-tournaments of 31 wrestlers, 14 promoted (`out_fgh_record.txt` F, lines 5–7).

Table 5.1. Boundary set: mean of each item for the candidates promoted immediately and those not promoted at the next ranking, with candidate-level permutation $p$ (first implementation, 20,000 permutations; reference calculations, §2.7) **[computed] [permutation]** (`result_yokozuna2.txt`, lines 1–40; `out_fgh_record.txt` F). † = the same means in the independent implementation.

| Item | All years (14 / 33) | $p$ | Early (10 / 10) | $p$ | Late (4 / 23) | $p$ |
|---|---|---|---|---|---|---|
| Two-tournament total | 26.36† / 25.55† | 0.007 | 26.40† / 25.40† | 0.033 | 26.25† / 25.61† | 0.21 |
| Wins in $q$ | 13.64† / 13.21† | 0.13 | 13.70† / 13.00† | 0.067 | 13.50† / 13.30† | 0.78 |
| Wins in $p$ | 12.71† / 12.33† | 0.27 | 12.70† / 12.40† | 0.64 | 12.75† / 12.30† | 0.47 |
| Wins in the tournament before $p$ | 11.07† / 10.58† | 0.52 | 11.60† / 9.80† | 0.024 | 9.75† / 10.91† | 0.45 |
| Championship in $q$ | 0.50† / 0.45† | 1.00 | 0.40† / 0.40† | 1.00 | 0.75† / 0.48† | 0.59 |
| Championships in $p$ and $q$ | 0.71† / 0.61† | 0.53 | 0.60† / 0.60† | 1.00 | 1.00† / 0.61† | 0.28 |
| Gap to the most wins in $q$ | 0.29† / 0.61† | 0.25 | 0.30† / 0.70† | 0.38 | 0.25† / 0.57† | 0.59 |
| Win rate against yokozuna and ozeki | 0.71† / 0.77† | 0.35 | 0.70† / 0.75† | 0.46 | 0.74† / 0.77† | 0.77 |
| Yokozuna on the ranking | 2.14† / 2.06† | 0.85 | 2.30† / 2.20† | 1.00 | 1.75† / 2.00† | 0.80 |
| Yokozuna with full attendance (≥ 10 wins plus losses, no absence) | 1.50 / 1.27 | 0.48 | 1.70 / 1.20 | 0.32 | 1.00 / 1.30 | 0.57 |
| Tournaments as ozeki up to $q$ | 11.07† / 12.67† | 0.57 | 8.70† / 12.10† | 0.29 | 17.00† / 12.91† | 0.45 |
| Earlier championships | 1.00† / 1.24† | 0.59 | 1.00† / 0.80† | 0.73 | 1.00† / 1.43† | 0.72 |

The independent implementation's permutation $p$-values (10,000 permutations) differ from these by at most 0.02 (for example 0.0067 for the total over all years; `out_fgh_record.txt` F). The item "yokozuna with full attendance" counts yokozuna with at least 10 recorded wins plus losses and no absence day; with the career definition of §6.3 (15 wins plus losses) every value is the same in these data (`extra2_rev_cluster.txt`, part B).

### 5.2 Multiplicity

Three of the 36 candidate-level comparisons have a nominal $p$ below 0.05: the total over all years (0.007) and in the early period (0.033), and the wins in the tournament before $p$ in the early period (0.024). With a Bonferroni threshold of 0.0014 or a Holm adjustment, none remains (Holm-adjusted $p$ 0.25 for the total over all years; 0.24 when Holm is applied to full-precision $p$-values from a new set of 20,000 permutations) **[computed]** (`extra2_multi.txt`, lines 2–6; `extra2_rev_multi.txt`, part A). With wrestler-clustered (CR1) standard errors, five of the 36 have a nominal $p$ below 0.05 and none survives Holm (smallest adjusted 0.13); the difference in the two-tournament total over all years is +0.81 (CR1 $p=0.012$; wrestler-cluster bootstrap interval +0.21 to +1.43) **[cluster]** (`extra2_rev_cluster.txt`, part B). One of the five (championships in $p$ and $q$, late period, CR1 $p=0.004$ against a candidate-level permutation $p$ of 0.28) rests on the 4 late promotions, which all have the same value, so its CR1 standard error is not reliable. Among records that all lie near the boundary, the promoted had about 0.8 more wins over two tournaments; no item showed a difference that survives adjustment, and in the late period, with 4 promotions, no comparison has much power.

## 6 Yokozuna: after promotion

### 6.1 The first six tournaments

The window is the six tournaments from $n$. A tournament in which the wrestler is not on the roster counts as zero wins; absences count as zero wins; tournaments beyond the data endpoint are not assigned zero (§2.7). The two boundary groups are called *promoted immediately* and *not promoted at the next ranking*. Promotion was not randomly assigned within the band; the groups can differ in recorded performance and in unrecorded factors (injuries, age, the content of bouts). Treatment also changes during follow-up: 12 of the 33 records not promoted at the next ranking include yokozuna rank within the six-tournament window (`extra2_rev_excl.txt`, part 4). The comparison is therefore not an estimate of the effect of promotion against remaining unpromoted.

Table 6.1. Six tournaments after the decision **[computed]** (`result_yokozuna.txt`, lines 103–113; `out.txt` D).

| Group | n | Mean wins per tournament | Absence days per tournament | Share of tournaments with ≥ 10 wins | Championships per tournament |
|---|---|---|---|---|---|
| Promoted, all | 29 | 10.49 | 1.41 | 0.78 | 0.29 |
| Promoted, YY | 12 | 10.86† | 1.18† | 0.82 | 0.35† |
| Promoted, other | 17 | 10.23† | 1.57† | 0.75 | 0.25† |
| Promoted, early | 16 | 10.98 | 0.85 | 0.82 | 0.29 |
| Promoted, late | 13 | 9.88 | 2.09 | 0.73 | 0.28 |
| Boundary set, promoted immediately | 14 | 10.12† | 1.75† | 0.75 | 0.26† |
| Boundary set, not promoted at the next ranking | 33 | 10.01† | 1.31 (I: 1.21) | 0.68 | 0.19† |

No promoted yokozuna left the roster within six tournaments; one record not promoted at the next ranking did, which is why the two implementations' absence-day definitions (§2.6) differ in the last row. Differences in mean wins: YY minus other +0.64 (candidate-level permutation $p$ 0.43 in both implementations; the 29 promoted are 29 different wrestlers); promoted immediately minus not promoted at the next ranking +0.11 ($p$ 0.90) (`result_yokozuna.txt`, lines 111–112; `out.txt` D). The second group contains repeated tournaments of the same wrestlers: 33 candidate-tournaments of 23 wrestlers, 6 of whom also appear among the promoted. Keeping each wrestler's complete contribution to both groups, the wrestler-cluster bootstrap interval for the difference is −1.46 to +1.68 (2,000 replicates, none excluded) and the CR1 $p$ is 0.89 **[cluster]** (`extra2_rev_cluster.txt`, part D). Averaging within wrestlers separately in each group gives +0.625 (permutation $p$ 0.49, 14 against 23), but this treats the six wrestlers present in both groups as independent observations (`out.txt` D). We do not exclude records according to later promotion, which would select on a future outcome. Of the 23 wrestlers not promoted at a boundary record, 15 were promoted by the end of the data **[verified]** (`out.txt` D; `extra2_drop.txt`, line 7).

### 6.2 Detectable differences

Table 6.2. The difference in means that a two-sided permutation test at the 0.05 level would detect with 80% power, under an independent-normal simulation using the observed record counts and standard deviations (1,000 simulated data sets, 400 permutations each) **[simulated]** (`outputs/promotion/extra2_power.txt`). "Records" are candidate-tournaments; the number of distinct wrestlers is given in brackets where it differs (`extra2_rev_cluster.txt`, part E).

| Comparison | Records | Observed difference | Detectable with 80% power | In pooled SD |
|---|---|---|---|---|
| Six-tournament wins, YY vs other | 12 / 17 | +0.64 | 2.21 | 1.09 |
| Six-tournament wins, boundary promoted immediately vs not promoted at the next ranking | 14 / 33 (14 / 23 wrestlers, 6 in both groups) | +0.11 | 2.28 | 0.90 |
| Six-tournament wins, early vs late | 16 / 13 | +1.09 | 2.19 | 1.11 |
| Tenure (tournaments), YY vs other | 12 / 17 | +6.6 | 22.4 | 1.10 |
| Championships per tournament as yokozuna, YY vs other | 12 / 17 | +0.094 | 0.171 | 1.09 |
| Absence rate, early vs late | 16 / 13 | −0.103 | 0.138 | 1.09 |

The normal approximation $2.80\sqrt{s_A^2/n_A+s_B^2/n_B}$ gives values within 10% of these (same file). These are illustrative detectable-effect calculations, not estimates of the power of this study under its dependence structure: the simulation does not incorporate repeated wrestlers or overlapping follow-up windows. As a dependence-aware benchmark for the boundary comparison, 2.80 times its wrestler-clustered standard error is 2.25 wins per tournament (`extra2_rev_cluster.txt`, part E). The comparisons of §6.1 and §6.3 could detect differences of about one standard deviation, for example about two wins per tournament over six tournaments. A difference of half a win per tournament would usually be missed. "We did not detect a difference" in these sections does not establish equivalence.

### 6.3 Observed tenure and outcomes through November 2026

For the 29 promoted yokozuna, tenure is the number of tournaments ranked yokozuna from $n$. Two were still yokozuna in 2026/11, with 9 and 11 tournaments observed so far; their tenure and championship totals are censored observations, not completed-career totals (`result_yokozuna2.txt`, line 63; `extra2_rev_censor.txt`, part 1). Restricting the analysis to the 27 retired wrestlers conditions on retirement having occurred and changes the population; it does not remove the selection.

Table 6.3. Observed tenure and outcomes through November 2026, all 29 (first implementation; candidate-level permutation, 20,000) **[computed] [permutation]** (`result_yokozuna2.txt`, lines 64–70; `out_fgh_record.txt` G). † = the same value in the independent implementation.

| Measure | Mean (median) | YY / other | $p$ | Early / late | $p$ | Rank correlation with the two-tournament total | $p$ |
|---|---|---|---|---|---|---|---|
| Tenure (tournaments) | 29.79† (27) | 33.67† / 27.06† | 0.40 | 29.31† / 30.38† | 0.89 | +0.18† | 0.36 |
| Championships as yokozuna | 8.34† (4) | 11.75† / 5.94† | 0.16 | 7.88† / 8.92† | 0.80 | +0.22† | 0.26 |
| Championships per tournament | 0.22† (0.17) | 0.27† / 0.18† | 0.12 | 0.21† / 0.22† | 0.89 | +0.15† | 0.44 |
| Win rate (walkover losses excluded) | 0.75† (0.75) | 0.77† / 0.74† | 0.25 | 0.76† / 0.74† | 0.68 | +0.04† | 0.83 |
| Absence rate (empty record = 0 days) | 0.26† (0.22) | 0.23† / 0.27† | 0.40 | 0.21† / 0.31† | 0.035 | −0.03† | 0.89 |
| Share of tournaments with full attendance | 0.65† (0.67) | 0.69† / 0.62† | 0.23 | 0.69† / 0.60† | 0.18 | +0.12† | 0.52 |

*Censoring-aware tenure summary.* Treating the two active wrestlers as right-censored, the Kaplan–Meier median tenure is 27 tournaments (quartiles 15 and 47); the medians are 31 for YY and 23 for the others (log-rank $p=0.35$) and 23 early and 31 late (log-rank $p=0.55$) **[computed]** (`extra2_rev_censor.txt`, part 1). This does not change the conclusions of the table.

*Absence rate, three conventions.* These yokozuna-tournaments contain three empty records, five entries omitted from short records and ten blank result entries (§2.2). Counting all missing entries as zero absence days (first implementation), the early–late difference is 0.210 against 0.313 (permutation $p$ 0.035; independent 0.037); counting an empty record as 15 absence days and the omitted entries as absences, with the ten blanks left unchanged, it is 0.226 against 0.313 ($p$ 0.071) (`out_fgh_record.txt` G, "ab0" and "ab15"); counting the blanks as absences as well gives 0.227 against 0.313 (`extra2_rev_excl.txt`, part 6). The nominal result depends on the convention.

*Multiplicity.* Of the 18 comparisons in Table 6.3 one (the absence rate, early against late) has a nominal $p$ below 0.05; none remains under Holm or Bonferroni (Holm-adjusted 0.63; 0.70 with full-precision $p$-values from a new set of permutations). The same holds for the 27 retired yokozuna (nominal 0.032, adjusted 0.58; 0.55 with full precision) (`extra2_multi.txt`, lines 10–14; retired: `result_yokozuna2.txt`, lines 71–77; `extra2_rev_multi.txt`, parts C–D).

Tenure is widely spread: among the 27 retired, 6 served 1–11 tournaments, 6 served 12–23, 5 served 24–35, 8 served 36–59 and 2 served 60 or more (`result_yokozuna2.txt`, line 78). Among the retired, 3 of 11 promoted after YY and 3 of 16 others served fewer than 12 tournaments (lines 79–80).

### 6.4 The fall from the level before promotion

Table 6.4. Mean wins per tournament before the decision (tournaments $p$ and $q$) and in the six tournaments from $n$ **[computed]** (`extra2_drop.txt`, lines 1–6).

| Group | n | Before | After | Change |
|---|---|---|---|---|
| Promoted, all | 29 | 13.28 | 10.49 | −2.79 |
| Promoted, YY | 12 | 13.67 | 10.86 | −2.81 |
| Boundary set, promoted immediately | 14 | 13.18 | 10.12 | −3.06 |
| Boundary set, not promoted at the next ranking | 33 | 12.77 | 10.01 | −2.76 |
| Other candidates with totals 22–24, not promoted, six complete tournaments | 187 | 11.42 | 9.48 | −1.94 |

The −2.79 of all promoted and the −2.76 of the boundary records not promoted at the next ranking agree with the first implementation's figures (`result_yokozuna.txt`, line 113). Of the 188 records not promoted with totals 22–24, one lacks six subsequent tournaments and is not included (§2.7). A record that defines a candidate is, by selection, near the top of that wrestler's range. The declines are numerically similar: −2.79 for all promoted, −3.06 for the boundary records promoted immediately and −2.76 for those not promoted at the next ranking (12 of which include yokozuna rank within the window, §6.1). Candidates with lower totals declined less. Regression toward the mean, from selection at a high point of a variable record, is a plausible interpretation of this pattern; the data do not identify how much of the decline is due to selection and how much to other changes after the decision, such as the different opponents of a yokozuna, and the comparison groups are not untreated counterfactuals.

## 7 The tournament after a championship as ozeki

We compare actual results with an Elo expectation, as in the earlier paper of this series: each wrestler has a rating updated after every Makuuchi and Juryo bout ($K=12$; initial 1600 in Makuuchi and 1500 in Juryo; §2.6), the expected probability is $1/(1+10^{(E_B-E_A)/400})$, and the *difference* is (actual wins − sum of expected probabilities)/bouts, in percentage points (pt). Bouts from 1960/01. The *run tournament* is a tournament in which an ozeki, also ozeki in the previous tournament, had won the previous tournament.

Table 7. Difference against Elo **[computed] [bootstrap]** (tournament bootstrap; first implementation 1,000 replicates, independent 2,000; rows other than "All ozeki" and "Run tournament" are exploratory subgroups with unadjusted intervals) (`result_yokozuna.txt`, lines 115–129; `out.txt` E). † = the same bout count and point estimate in the independent implementation.

| Bouts of | Bouts | Actual | Difference | 95% interval (F) | 95% interval (I) |
|---|---|---|---|---|---|
| All ozeki | 18,108† | 63.4%† | −0.3† | −1.0 to +0.3 | −1.0 to +0.3 |
| Ozeki, previous tournament X | 13,954 | 61.7% | −0.6 | −1.3 to +0.2 | — |
| Ozeki, previous tournament D or J | 2,095† | 70.5%† | +1.0† | −1.1 to +3.1 | −1.0 to +3.1 |
| Run tournament (previous Y) | 1,015† | 69.7%† | −0.7† | −4.6 to +2.8 | −4.2 to +2.8 |
| Run, days 1–8 | 557 | 76.1% | +0.2 | −3.6 to +4.0 | — |
| Run, days 9–15 | 458 | 61.8% | −1.8 | −6.6 to +3.2 | — |
| Run tournament to 1987/11 | 369 | 68.8% | −0.8 | −5.8 to +4.4 | — |
| Run tournament from 1988/01 | 646 | 70.1% | −0.6 | −5.6 to +3.7 | — |
| Run, day 10 or later with at most 2 losses | 186 | 72.0% | +4.4 | −2.8 to +10.7 | — |
| Run, after the third loss | 249† | 51.0%† | −8.4† | −15.3 to −2.0 | −15.4 to −1.4 |
| Yokozuna, previous Y | 3,444† | 81.9% (I) | −0.8† | −2.2 to +0.7 | −2.3 to +0.5 |
| Yokozuna, previous Y, after the third loss | 287† | 57.5% (I) | −10.9† | −17.2 to −5.5 | −16.8 to −5.5 |
| Ozeki, previous D or J, after the third loss | 576 | — | +0.9 | −3.2 to +5.1 | — |

The calculation uses the reciprocal ordinary win/loss records of both wrestlers and excludes walkovers. The 1,015 run-tournament bouts come from 72 tournaments of 43 wrestlers (`out.txt` E; `extra2_rev_lit.txt`, part 11). No average excess over this Elo specification was detected in the defined run tournaments (−0.7 pt). The tournament bootstrap does not address all dependence across repeated wrestlers, and the intervals are conditional on the rating specification. After a third loss, ozeki in the run tournament won 8.4 pt less than expected; yokozuna who had won the previous tournament also won 10.9 pt less after a third loss. The negative residuals are consistent with persistent within-tournament form or other factors not captured by Elo. The yokozuna comparison is descriptive and does not identify their cause. The pre-bout records differ (median 7–6 in the run tournament, 9–3 for the yokozuna control; `result_yokozuna.txt`, line 129). Updating the ratings in sequence within a day gives the same point estimates in the independent implementation (`out_sens_elo_sequential.txt`); this is expected, because no wrestler has more than one bout on a day in the reconstructed records.

## 8 Ozeki: three tournaments and promotion

### 8.1 The 33-win guideline

Table 8.1. Ozeki candidates: promoted / candidates by three-tournament total and period of $n$ **[computed]**; every cell † (`result_ozeki.txt`, lines 15–26; `out_fgh_record.txt` H).

| Total | All | 1960–79 | 1980–99 | 2000–11 | 2012–26 |
|---|---|---|---|---|---|
| ≤ 27 | 0/1,257 | 0/421 | 0/392 | 0/199 | 0/245 |
| 28 | 2/119 | 2/38 | 0/37 | 0/18 | 0/26 |
| 29 | 0/95 | 0/27 | 0/30 | 0/15 | 0/23 |
| 30 | 4/65 | 4/20 | 0/25 | 0/9 | 0/11 |
| 31 | 4/38 | 1/9 | 3/13 | 0/8 | 0/8 |
| 32 | 9/29 | 4/7 | 1/10 | 0/2 | 4/10 |
| 33 | 17/26 | 5/7 | 5/8 | 2/3 | 5/8 |
| 34 | 14/18 | 3/4 | 3/4 | 3/4 | 5/6 |
| 35 | 10/11 | 0/0 | 5/5 | 5/6 | 0/0 |
| 36 | 3/4 | 1/1 | 1/2 | 1/1 | 0/0 |
| 37 | 4/4 | 1/1 | 2/2 | 0/0 | 1/1 |
| ≥ 33 | 48/63 | 10/13 | 16/21 | 11/14 | 11/15 |
| ≤ 32 | 19/1,603 | 11/522 | 4/507 | 0/251 | 4/323 |

Of the 63 candidates with 33 or more wins, 48 were promoted. Of the 15 who were not, 13 had $a$ or $p$ outside the san'yaku ranks (a maegashira rank), 6 had a tournament with 9 or fewer wins among the three, and 4 had both **[verified]**; every one of the 15 had at least one of these features (independent implementation) (`result_ozeki.txt`, line 27; `out_fgh_record.txt` H, line 230). The same features also occur among the promoted at 33 or more: 7 of the 48 had $a$ or $p$ outside the san'yaku ranks and 15 had a tournament with 9 or fewer wins (`extra2_rev_lit.txt`, part 10). The features are therefore neither demonstrated reasons for the decisions nor automatic disqualifications; the reasons for the decisions are unknown. Among candidates with 33 or more wins and all three tournaments in the san'yaku ranks, 41 of 43 were promoted, against 48 of 63 without that restriction (same file). All 19 promotions with 32 or fewer wins had $a$ and $p$ in the san'yaku ranks (`out_fgh_record.txt` H, list). The mean total of the promoted was 32.1 in 1960–79, 33.9 in 1980–99, 34.5 in 2000–11 and 33.3 in 2012–26; the lowest total was 28, 31, 33 and 32 **[computed] [verified]** (`result_ozeki.txt`, lines 28–31; `out_fgh_record.txt` H). In this sample, totals of 31 or less led to promotion only up to 1985 (`extra2_prior.txt`, line 54).

### 8.2 The number of ozeki

Table 8.2. Candidates with totals of 31–33, promoted / candidates by the number of ozeki on the ranking of $q$ **[computed]** (`result_ozeki.txt`, line 46).

| Ozeki on the ranking | ≤ 1 | 2 | 3 | ≥ 4 |
|---|---|---|---|---|
| Promoted / candidates | 4/9 | 9/25 | 11/36 | 6/23 |

### 8.3 Regression

Covariates: the three-tournament total (minus 33), wins in $q$ (minus 11), an indicator that $a$ and $p$ were also san'yaku ranks, the smallest of the three win counts (minus 8), championships in the three tournaments, the number of ozeki on the ranking of $q$ (minus 3), and indicators for the periods 1980–99, 2000–11 and 2012–26. 409 candidates with totals of 28 or more, 67 promotions, 117 wrestlers (`result_ozeki.txt`, line 33; `out_fgh_record.txt` H).

Signs in all five fits (first implementation's ridge 0.5; independent Firth and standardised ridge 0.5, 2, 8) **[computed] [bootstrap]** (bootstrap over wrestlers; first implementation 600 replicates, all retained; independent implementation 1,000 replicates per fit, of which 1 Firth replicate was excluded by the rules of §2.6 and none of the ridge replicates) (`result_ozeki.txt`, lines 34–43; `out_fgh_record.txt` H, lines 241–280):
- positive in every fit, with intervals excluding zero: the total, wins in $q$, and san'yaku in $a$ and $p$;
- negative in every fit, intervals excluding zero: the number of ozeki, the periods 1980–99 and 2000–11;
- negative in every fit: 2012–26 (interval excluding zero in three of the five fits; first implementation −0.94, −1.89 to +0.15; independent ridge 8, upper end +0.004);
- sign differs between fits: the smallest win count and the number of championships.

In sample, a rule "promoted if the total is 33 or more" classifies 375 of 409 correctly **[verified]**; the first implementation's regression classifies 391, the independent implementation's four fits 390–392, and 385–389 when each wrestler's candidates are predicted from a fit without that wrestler **[computed]** (`result_ozeki.txt`, lines 44–45; `out_fgh_record.txt` H). Given the total and the other covariates, candidates in the later periods were less likely to be promoted than in 1960–79; this matches the disappearance of promotions at 28–31 wins in Table 8.1.

## 9 Ozeki: after promotion

The window is the six tournaments from $n$; tournaments off the Makuuchi roster count zero wins (§2.7). "Later yokozuna" means promotion to yokozuna observed by the end of the data (2026/11), not a lifetime probability; 3 of the 38 new ozeki not (yet) promoted to yokozuna were still ozeki in 2026/11 (`extra2_rev_censor.txt`, part 3). In the boundary, 31 of the 46 records not promoted at the next ranking include ozeki or yokozuna rank within the six-tournament window (`extra2_rev_excl.txt`, part 4), so that group is not an unpromoted comparison group.

Table 9. First promotions to ozeki: six tournaments after promotion **[computed] [permutation]** (`result_ozeki.txt`, lines 48–61; `out_fgh_record.txt` H; `extra2_drop.txt`, lines 9–15). † = the same value in the independent implementation.

| Group | n | Mean wins per tournament | Tournaments with < 8 wins (of 6) | Change from the three tournaments before | Later yokozuna |
|---|---|---|---|---|---|
| All promoted | 67 | 9.24 | 1.03 | −1.86 | 29/67† |
| Total ≥ 34 | 31 | 9.19† | 1.19 | −2.45 | 11/31 |
| Total 33 | 17 | 9.61† | 0.71 | — | 8/17 |
| Total ≤ 32 | 19 | 8.98† | 1.05 | −1.33 | 10/19 |
| Promoted, $n$ in 1960–79 | 21 | 9.37† | 0.86 | — | 11/21 |
| 1980–99 | 20 | 9.97† | 0.70 | — | 10/20 |
| 2000–11 | 11 | 9.05† | 0.91 | — | 3/11 |
| 2012–26 | 15 | 8.22† | 1.80 | — | 5/15 |
| Boundary (totals 31–33, ≥ 10 wins in $q$), promoted immediately | 30 | 9.27† | 0.83 | −1.54 | 14/30 |
| Boundary, not promoted at the next ranking | 46 | 8.94† | 1.46 | −1.61 | — |

Differences: total ≥ 34 minus ≤ 32, +0.21 (permutation $p$ 0.67; independent 0.66); ≥ 33 minus ≤ 32, +0.35 ($p$ 0.45); boundary promoted immediately minus not promoted at the next ranking, +0.32 (candidate-level $p$ 0.45; independent 0.45) (`result_ozeki.txt`, lines 53, 60; `out_fgh_record.txt` H). The boundary groups contain 30 and 36 wrestlers, 12 of whom are in both; keeping each wrestler's complete contribution, the wrestler-cluster bootstrap interval is −0.48 to +1.12 and the CR1 $p$ is 0.44 **[cluster]** (`extra2_rev_cluster.txt`, part D). The rank correlation between the three-tournament total and the six-tournament mean among the 67 promoted is +0.07 **[verified]** ($p$ 0.57) (line 61); it concerns selected promotees, whose promotion totals cover a restricted range, and a composite outcome. Twelve of the 67 were demoted from ozeki within 12 observed tournaments in both implementations, with slightly different windows (§2.6); one of them has fewer than 12 tournaments of follow-up, but the demotion was already observed (`result_ozeki.txt`, line 49; `out_fgh_record.txt` H; `extra2_rev_censor.txt`, part 2). Of the 46 boundary records not promoted at the next ranking (36 wrestlers), 40 belong to wrestlers who were ranked ozeki or yokozuna later; 32 of the 36 wrestlers became ozeki after their first such record, by the end of the data (`extra2_drop.txt`, line 15; `result_ozeki.txt`, line 60).

The detectable differences for these comparisons are 1.2–1.4 wins per tournament (0.7–0.8 pooled standard deviations) under the independent-normal simulation, which does not incorporate repeated wrestlers (`extra2_power.txt`, lines 12–14); 2.80 times the wrestler-clustered standard error of the boundary comparison is 1.17 (`extra2_rev_cluster.txt`, part E). None of the six post-promotion comparisons of §6.1 and §9 has a nominal $p$ below 0.05 (`extra2_multi.txt`, line 19). As for yokozuna, the two boundary groups showed numerically similar declines from their pre-decision level (−1.54 and −1.61).

## 10 Yokozuna and ozeki compared

Table 10. Summary of the two promotions **[computed]** (sections as listed).

| | Yokozuna | Ozeki |
|---|---|---|
| Candidate-tournaments, wrestlers, promotions | 1,235; 69; 29 (§2.4) | 1,666; 236; 67 (§2.4) |
| Record with a high observed promotion fraction | two championships: 12/12 (§3) | total ≥ 35: 17/19 (Table 8.1) |
| Near the boundary | boundary set 14/47 (§4.1) | totals 31–33 with ≥ 10 wins in $q$: 30/76 (§9) |
| Lower observed promotion fraction within a broad band later | after January 1988: 4/27 against 10/20 candidate-tournaments; 4/15 against 10/16 wrestlers (§4.1) | period coefficients negative after 1979 (§8.3) |
| Number of incumbents in the regression | yokozuna: coefficient near zero; relevance not excluded (§4.3) | ozeki: negative in every fit (§8.3) |
| Change from the pre-decision level, six tournaments | −2.79 wins per tournament (§6.4) | −1.86 (§9) |
| Boundary, not promoted at the next ranking, same change | −2.76 (§6.4) | −1.61 (§9) |
| Relation between promotion record and later results | not detected (rank correlations −0.03 to +0.22, §6.3) | not detected (+0.07, §9) |
| Boundary wrestlers not promoted at the next ranking, promoted by 2026/11 | 15 of 23 (§6.1) | 32 of 36 (§9) |

The yokozuna and ozeki changes are measured over different windows before the decision (two and three tournaments), so their sizes are not directly comparable. In both promotions, the boundary records not promoted at the next ranking were followed by close observed mean results, with substantial uncertainty, and most of those wrestlers were promoted by the end of the data; part of that group was promoted within the six-tournament window itself (§6.1, §9).

## 11 Earlier work and what is reproduced

### 11.1 Search and reading

We searched J-STAGE and CiNii Research through their APIs and the web with Japanese and English query strings (for example 横綱 昇進, 大関 昇進, 番付 編成, 相撲 平均への回帰, sumo promotion, yokozuna, ozeki, sumo regression to the mean). For each work we state what we read: *full text*; *body text* (web articles); *abstract*; or *title only*. Bibliographic data of journal articles were checked against Crossref.

### 11.2 Academic work

- **Brunello and Yamamura (2023)**, IZA Discussion Paper 16536; journal version *Asian Economic Journal* 39(4):446–468 (2025) (*full text of the working paper read*; the journal version not read). Data from Sumo Reference. Promotion to ozeki: sekiwake records 1972–2023 after excluding records after the first promotion (626 records, 118 wrestlers); promotion to yokozuna: ozeki records 1990–2023 (671 records, 30 wrestlers) **[known]**. Linear probability models with an indicator that the wins over the past three tournaments reach 33 (ozeki) or 36 (yokozuna), the number of championships in those tournaments, interactions with foreign birth, year, month and individual fixed effects **[known]**. In the full-sample interaction model of their Table 3, the coefficient of reaching 33 wins on promotion to ozeki is 0.769 for the domestic reference group and 0.815 for foreign-born wrestlers (the sum with the interaction); it is not a single marginal effect for every wrestler. Both 36 wins and championships raise the probability of promotion to yokozuna **[known]**. The paper dates the change in the yokozuna standard to 1988–1989; other secondary sources give the end of 1987 (§11.4). Its yokozuna sample starts in 1990, so it does not compare the periods before and after, and it does not analyse results after promotion.

  *Re-tabulation in our data* **[computed]** (`extra2_prior.txt`, lines 39–47). Our definitions: a record is a tournament $q$ in which the wrestler is ranked sekiwake (respectively ozeki), from 1972/01 (1990/01) to 2023/05, the last tournament before their data were retrieved; the three-tournament total sums the Makuuchi wins in $q$ and the two previous tournaments (a tournament outside Makuuchi counts zero; 2 sekiwake records); sekiwake records of wrestlers who were ozeki or yokozuna before are excluded; promotion means the next ranking. We obtain 633 sekiwake records of 118 wrestlers (theirs: 626 and 118); 7.7% reach 33 wins (theirs 7.5%); 7.9% are promoted (theirs 7.8%). Promotion rates: 39/49 (0.796) with 33 or more wins against 11/584 (0.019) below, a difference of +0.777; 1972–2009 +0.795, 2010–2023 +0.721. For ozeki: 675 records of 32 wrestlers (theirs 671 and 30); 6.5% reach 36 wins (theirs 6.4%); 11 promotions (1.6%; theirs 1.6%); 10/44 (0.227) promoted with 36 or more wins against 1/631 below. Their sub-periods (before 2010 and from 2010) assign each wrestler, not each record, to one sub-period by the latest year for which they have data on the wrestler (their footnote 15, printed page 16). Splitting our records by tournament date instead gives 415/260 ozeki records and 481/152 sekiwake records, a different partition from theirs. Applying their rule (each wrestler's records go to the sub-period of the year of the wrestler's latest record in the sample) gives 315/360 ozeki records of 16/16 wrestlers (theirs 313/358 of 15/15) and 460/173 sekiwake records (theirs 454/172) **[computed]** (`extra2_rev_lit.txt`, part 12). Under this cohort split, the raw sekiwake differences are +0.794 (before 2010) and +0.725 (from 2010). The remaining differences from the published samples cannot be resolved without their estimation data set. Among ozeki records with 36 or more wins, promotion was 0/9 with no championship in the three tournaments, 2/24 with one and 8/11 with two. These raw differences are not estimates of their regression coefficients, which include fixed effects and other controls.

- **Honda and Oshima (2008)**, *Transactions of the Japan Society for Industrial and Applied Mathematics* 18(2):243–256 (*full text read*; tables not legible in our copy). Estimates the rules of rank changes from past rankings and builds a rating from bout results. It states that yokozuna and ozeki are excluded because their promotion involves deliberation **[known]**; it does not overlap with this paper.

- **Lazear (2004)**, *Journal of Political Economy* 112(S1):S141–S163, and **Benson, Li and Shue (2019)**, *Quarterly Journal of Economics* 134(4):2085–2134 (*abstracts only*). Lazear derives a decline in performance after promotion as a statistical consequence of promoting on the basis of past performance (regression toward the mean); Benson, Li and Shue find in sales-worker data that pre-promotion sales predict promotion but are negatively related to performance as a manager **[known]**. Neither concerns sumo; §6.4 and §9 describe the corresponding fall in sumo descriptively.

We found no other academic study of these promotions in the searches listed in §11.1; the search did not include Google Scholar.

### 11.3 Analyses by fans and journalists

These are not peer-reviewed; their counts refer to the dates of the articles and to their own definitions, which are not always stated in full. We give our counts under the definitions stated here; where they differ, we do not know which definition the article used unless stated.

- **tachiai.org, "A Brief History of Yokozuna Runs"** (2020-11-28; *body text*). Reports 66 runs that began with a championship as ozeki in 1958–2020, of which 14 ended in promotion; 17 promotions in 1958–1988, of which 3 followed two consecutive championships and 7 had no championship immediately before; after 1988, 38 runs and 8 promotions, all with a second championship **[known]**. *Ours* (`extra2_prior.txt`, lines 3–15), with a run starting in a tournament $q$ in which an ozeki won and was still ozeki in the next tournament, and succeeding if yokozuna in the tournament after that: 63 runs starting 1960/01–2020/09, 14 promotions; starting 1989/01–2020/09, 38 runs and 8 promotions, all 8 with a championship in the second tournament. Promotions with $n$ to 1988/11: 16 from 1960, of which 3 of type YY and 9 without a championship in $q$ (6 D, 2 J, 1 X); the article's count starts in 1958, ours in 1960. Promotions to 2020/11: 26 from 1960, of which 12 not preceded by a run in this sense (the article: 13 of 27).
- **tachiai.org, "What does it take to become Ozeki?"** (2020-02-28) and **"A Brief History of Ozeki Runs: Updated"** (2022-05-29) (*body text*). For about 30 years from 1990: 35 or more wins 10/10, 33–34 wins 12/17, 32 wins 3/8, 31 wins 0/9; 65 promotions in 1958–2022, 20 below 33 wins, 15 at 33 and 30 above, with all but five of those below 33 in 1959–1985 **[known]**. *Ours* (`extra2_prior.txt`, lines 49–58), candidates of §2.4 with $n$ from 1990/01 to 2020/01: 10/11, 13/19, 3/12 and 0/16; 67 first promotions from 1960: 19 below 33, 17 at 33 and 31 above, 5 of the 19 after 1985. Our candidate definition includes candidates whom the article's run definition may exclude.
- **tachiai.org, "Evaluating Ozeki Careers"** (2019-02-18; *body text*). Correlations between the three-tournament total at promotion to ozeki and later outcomes (later promotion to yokozuna: slightly negative; tenure among those who did not become yokozuna: 0.18) **[known]**. *Ours*: later yokozuna 11 of 31 (≥ 34 wins), 8 of 17 (33) and 10 of 19 (≤ 32); rank correlation with the six-tournament mean +0.07 (§9).
- **Ozeki Analytics** (Substack), "What Makes An Ozeki" (2024-01-10), "What Makes a Yokozuna" (2024-01-18) and "NOkozuna – Exploring Near Miss Yokozuna Runs" (2024-02-14) (*body text*; result tables that are images were not legible). Reported: 67 ozeki runs since 1958 with a mean of 33.10 and a median of 33 wins, no promotion at 31 or fewer after 1985; in yokozuna runs, the first tournament was a championship in 50%, runner-up in 41% and neither in 9%, the second 66%, 31% and 3%; since 1987 every promotion had at least 26 wins over two tournaments; among 135 ozeki two-tournament records with at least 23 wins, promotion rates of about 85% for two championships, 53% for "YJ" (15 records) and 30% for "JY" (10 records), from a logistic model **[known]**. *Ours*: 67 first promotions from 1960 with a mean of 33.30 and a median of 33; last promotion at 31 or fewer in 1985 (`extra2_prior.txt`, lines 51–54). Among the 29 yokozuna promotions, $p$ was a championship in 16 (55%), D or J in 11 (38%) and X in 2 (7%); $q$ was a championship in 19 (66%), D or J in 9 (31%) and X in 1 (3%) (Table 3). The promotions with $n$ from 1988/03 to 2024/01 all had totals of 26 or more; the article's statement holds in our data for these decisions, but not if decisions made during 1987 are included (`out.txt` A, list). With "runner-up" = our D or J and totals of at least 23 (183 candidates with $q$ to 2024/01; the article: 135 records): two championships 11/11; championship then runner-up 3/8 (38%); runner-up then championship 6/16 (38%) (`extra2_prior.txt`, lines 17–25). The order used by the article for "YJ" and "JY" is not stated in the part we could read; in our data both orders give 38%.
- **Sumomasen, "A Brief(ish) History of Yokozuna"** (2025-06-12; *body text*). For 25 yokozuna who entered sumo in the era of six tournaments a year: 35.8 wins in the last three tournaments as ozeki, 25.8 in the last two and 14 in the last one; 32.2, 21.6 and 10 in the first three, two and one tournaments as yokozuna **[known]**. The article does not call this regression toward the mean. *Ours* (`extra2_prior.txt`, lines 34–37), for the 25 promotions with $n$ from 1965/03 to 2025/03 (the 25 most recent before the article; the article's 25 wrestlers may differ): 37.3, 26.8 and 13.68 before; 33.5, 22.5 and 10.32 after; the change over three tournaments is −3.8 (the article's figures give −3.6).
- **Nagayama (2022)**, nippon.com (*body text*, Japanese version). States that in the 1980s a total of 30 wins over three tournaments as sekiwake or komusubi was a working guideline, and 33 from the 1990s; 14 of 44 ozeki promoted in the Shōwa era (to January 1989) had 31 or fewer wins, none of the 29 since **[known]**. *Ours*: 33 first promotions with $n$ to 1989/01, of which 10 with 31 or fewer; 34 from 1989/03, the lowest total 32 (`extra2_prior.txt`, lines 52–53). The article's counts include promotions before 1960 and returns of former ozeki.

### 11.4 Sources for institutional facts

The working paper of Brunello and Yamamura (2023), the academic source among these and read in full, supports the broad rank structure, the non-demotion of yokozuna, the flexible, case-by-case use of the 33-win benchmark, and the description of demotion after two losing records with restoration by 10 wins; it does not establish the adoption dates below. The other statements are attributed to the sources named, which are secondary.

- The Yokozuna Deliberation Council was set up in 1950; its guideline recommends, in principle, an ozeki with two consecutive championships, and requires a two-thirds majority of the members present for a recommendation on an equivalent record **[known]** (Nihon Daihyakka Zensho (Nipponica) and other dictionaries, via Kotobank, *body text*). The following are stated only by Japanese Wikipedia ("Yokozuna Shingi Iinkai"), which we used as a secondary aid and do not state as fact: that the guideline dates from 6 January 1958, and that its original wording required unanimity for a recommendation on an equivalent record, changed later (at a time not stated) to the two-thirds majority quoted above.
- A stricter application of the yokozuna guideline from about the end of 1987 is described by Nagayama (2022) and by tachiai.org (2020b); Brunello and Yamamura (2023) date it to 1988–1989 **[known]**. Japanese Wikipedia ("Yokozuna"; secondary aid only) states that, after this change, no promotion without two consecutive championships occurred for about 26 years, until a promotion in 2014; that statement concerns the period before the 2014 promotion, not the year 2014 as a whole. A reader comment on tachiai.org and Wikipedia describe the change as one of practice, not of the text. We found no source stating that the text of the guideline was changed in 1987–1990.
- For promotion to ozeki, the cited reports describe no formally published numerical requirement; the 33-win figure is described as a guideline (Kobe Shimbun NEXT, 2019-03-09, *body text*; Nagayama 2022; Brunello and Yamamura 2023). We found no source giving when the 33-win figure came into use.
- The current demotion rule for ozeki (two consecutive losing records; return to ozeki with 10 wins in the next tournament as sekiwake) is dated to July 1969 by SPAIA (2023, *body text*), which states that from 1958, when six tournaments a year became established, until July 1969, three consecutive losing records led to demotion without a provision for return **[known]**. We do not describe the rule before 1958. We did not find the rule text of the Japan Sumo Association. These are reported changes in practice and rules; no inference about the merits of either practice follows from our data.

## 12 Limitations

- *Description, not evaluation.* The data contain the outcomes of decisions, not their reasons. Promotion decisions can take into account information that is not in the records (for example the content of bouts, injuries or other considerations). A lower promotion fraction within a broad band of records (§4) describes the outcomes; it does not identify why they differ, and it does not show that the guideline changed. The candidates are defined analytically, not from documented considerations of the deciding bodies (§2.4).
- *Small numbers.* There are 29 yokozuna promotions and 47 boundary candidate-tournaments of 31 wrestlers. The era comparison has a candidate-level $p$-value below 0.05 only at the main boundary (§4.4), and not at the wrestler level (§4.1); the comparisons after promotion could detect differences of about one standard deviation only (§6.2, §9). We did not detect differences in later results; this does not establish equivalence.
- *Repeated candidates.* The same wrestler can be a candidate in several tournaments and can appear in both groups of a comparison. The permutation and Fisher tests and the record-level means treat candidate-tournaments as units and are reference calculations; wrestler-clustered results are given beside the main comparisons (§2.7, §4.1, §5.2, §6.1, §9). With 15–54 clusters, these are approximate. The regression intervals resample wrestlers.
- *Comparison groups.* Candidates not promoted at the next ranking are not an untreated counterfactual: promotion was not randomly assigned, and part of that group was promoted within the follow-up window (§6.1, §9). Regression toward the mean is a plausible interpretation of the declines, not an identified decomposition (§6.4).
- *Multiplicity.* §5 and §6.3 report 36 and 18 comparisons each (and 18 for the retired); none survives a Holm adjustment within its family (§5.2, §6.3). The adjustment does not cover all analyses in the paper; the Elo subgroups of §7 were not adjusted.
- *Model dependence.* A model with a separate YY indicator would show quasi-complete separation (§3); the additive design of §4.2 has a finite unpenalised estimate, and the penalised coefficients depend on the penalty, so we report signs and ranges only (§4.2, §4.3, §8.3). With all covariates in the boundary regression, the Firth interval for the period coefficient includes zero (§4.3). The bootstrap intervals are percentile intervals among retained fits; the independent implementation's exclusion of replicates with a coefficient of absolute value 50 or more is scale-dependent (§4.3).
- *Censoring.* Two yokozuna and three ozeki were still active at the end of the data; tenure, championships and "later yokozuna" are observed through November 2026, not lifetime values (§6.3, §9). Retired-only summaries condition on retirement.
- *Period boundary.* The boundary of §2.5 comes from secondary sources on the institutional history, and the size of the difference depends on where it is placed (§4.4). The boundary-set comparison is designated primary in this paper; its timing relative to the first analysis of the data is not documented.
- *Definitions.* The categories D and J depend on the winner lists of the source and the recorded win totals; play-off results are not read (§2.3); "runner-up" in other sources may include our D. Candidates must be on the next roster, which excludes 17 yokozuna records, none in the boundary set (§2.4). The ozeki definition requires three tournaments in Makuuchi and excludes returns of former ozeki. Six-tournament outcomes combine wins, attendance and roster presence (§2.7).
- *Data.* Wins come from day-by-day records; three tournaments have a missing day and some entries are empty, omitted or blank (§2.2). The aggregate win field changes a few counts (§2.2). The absence rate of yokozuna depends on how missing entries are counted (§6.3). The records were not compared with a second source in this paper; the earlier paper of this series compared 12 Makuuchi tournaments with Sumo Reference and found no disagreement.
- *Elo.* The rating adjusts slowly; it can underrate an improving wrestler and overrate a wrestler in a bad run (§7). The intervals of §7 resample tournaments, are conditional on the rating specification and do not address all dependence across repeated wrestlers.
- *Literature and institutional facts.* We read the working-paper version of Brunello and Yamamura and only the abstracts of Lazear (2004) and Benson, Li and Shue (2019). Fan analyses were read as web pages; some of their tables were images we could not read, and their definitions are not fully stated, so the re-tabulations of §11.3 compare counts under our definitions only. Institutional dates come from secondary sources, some only from Wikipedia (§11.4); we did not obtain official rule texts.
- *Independent recomputation.* The independent implementation was written by another instance of the same AI system. Agreement reduces implementation errors; it does not protect against errors shared by both, such as a misreading of the data source. The additional computations of `extra2_*.py` and `extra2_rev_*.py` were not recomputed by the independent implementation; the reviewer's independent recomputation covered the quantities listed in the Status note.

## 13 Reproducibility

The repository contains the scripts and their outputs; the data are not included and are rebuilt with the fetch scripts. Paths below are relative to the repository root.

| Folder | Contents |
|---|---|
| `data/`, `data_basho/` (built, not in the repository) | Makuuchi and Juryo records 1958/01–2026/11, built by `scripts/analysis/fetch.py` (from the earlier paper of this series); winner lists, built by `scripts/promotion/fetch_basho.py` |
| `scripts/analysis/` | `fetch.py`; `analyze4.py` (the data loader and Elo functions of the earlier paper, executed by `yokozuna.py` for §7) |
| `scripts/promotion/` | first implementation: `fetch_basho.py`, `yokozuna.py`, `yokozuna2.py`, `ozeki.py`; additional computations: `extra2_common.py` (shared loader and wrestler-clustered helpers), `extra2_prior.py`, `extra2_power.py`, `extra2_multi.py`, `extra2_era.py`, `extra2_drop.py`; added in the revision: `extra2_rev_sep.py`, `extra2_rev_cluster.py`, `extra2_rev_boot.py`, `extra2_rev_censor.py`, `extra2_rev_excl.py`, `extra2_rev_lit.py`, `extra2_rev_multi.py`, `extra2_rev_manifest.py` |
| `outputs/promotion/` | `result_yokozuna.txt`, `result_yokozuna2.txt`, `result_ozeki.txt`; `extra2_*.txt`, including `extra2_rev_*.txt` and the input manifest `extra2_rev_manifest.txt` |
| `scripts/promotion_verify/` | independent implementation: `indep.py`, `indep_fgh.py` (run with `record` and `field`), `sens_elo_sequential.py`, `sens_winsfield.py` |
| `outputs/promotion_verify/` | `out.txt`, `out_fgh_record.txt`, `out_fgh_field.txt`, `out_sens_elo_sequential.txt`, `out_sens_winsfield.txt` |
| `reviews/` | `REQ-303.md` (review request), `ANS-303.md` (review report), `response_to_ANS-303.md` (response) |

| Section | First implementation / additional computations | Independent implementation |
|---|---|---|
| §2 | `result_yokozuna.txt` lines 1–4; `result_ozeki.txt` lines 13–14; `extra2_rev_excl.txt`; `extra2_rev_manifest.txt` | `out.txt` A and log; `out_fgh_record.txt` H and log; `out_sens_winsfield.txt`; `out_fgh_field.txt` |
| §3 | `result_yokozuna.txt` lines 5–67; `extra2_rev_sep.txt` | `out.txt` A |
| §4 | `result_yokozuna.txt` lines 69–101; `result_yokozuna2.txt` lines 41–60; `extra2_era.txt`; `extra2_multi.txt`; `extra2_rev_sep.txt`; `extra2_rev_cluster.txt`; `extra2_rev_boot.txt`; `extra2_rev_multi.txt` | `out.txt` B–C; `out_fgh_record.txt` F |
| §5 | `result_yokozuna2.txt` lines 1–40; `extra2_multi.txt`; `extra2_rev_cluster.txt`; `extra2_rev_multi.txt` | `out_fgh_record.txt` F |
| §6 | `result_yokozuna.txt` lines 103–113; `result_yokozuna2.txt` lines 62–80; `extra2_power.txt`; `extra2_drop.txt`; `extra2_multi.txt`; `extra2_rev_cluster.txt`; `extra2_rev_censor.txt`; `extra2_rev_excl.txt`; `extra2_rev_multi.txt` | `out.txt` D; `out_fgh_record.txt` G |
| §7 | `result_yokozuna.txt` lines 115–129; `extra2_rev_lit.txt` part 11 | `out.txt` E; `out_sens_elo_sequential.txt` |
| §8–§9 | `result_ozeki.txt`; `extra2_drop.txt`; `extra2_power.txt`; `extra2_rev_lit.txt` part 10; `extra2_rev_cluster.txt`; `extra2_rev_censor.txt`; `extra2_rev_excl.txt` | `out_fgh_record.txt` H |
| §11 | `extra2_prior.txt`; `extra2_rev_lit.txt` part 12 | — |

*Locating the data.* The `extra2_*.py` scripts find the project root from the environment variable `SUMO_ROOT` if it is set, and otherwise as the first folder above the script that contains both `data/` and `data_basho/`; `extra2_multi.py` reads the first implementation's outputs from `outputs/promotion/`. The commands, the order in which the scripts are run, and the path settings of the other scripts are given in the repository README.

*Software.* Python 3.9.6, NumPy 2.0.2 and SciPy 1.13.1 (`extra2_rev_manifest.txt`, line 1). `extra2_power.py`, `extra2_rev_cluster.py`, `extra2_rev_boot.py` and `extra2_rev_multi.py` use fixed seeds; the other `extra2_*.py` scripts are deterministic. The multiplicity adjustments of `extra2_rev_multi.py` use full-precision $p$-values; `extra2_multi.py` applies them to the printed values of the first implementation and is kept for comparison.

*Input snapshot.* `extra2_rev_manifest.txt` lists the SHA-256 and size of each of the 1,242 input files (414 Makuuchi, 414 Juryo and 414 winner files, including empty ones) and a combined digest. The source may change after our retrieval in 2026; a rebuilt data set can be compared file by file.

A table linking each number in this paper to a line of these files, with the independent implementation's value and the reason for any difference (rounding, random draws, definition), is in `check_numbers.md` next to this paper.

## References

- Benson, A., Li, D. and Shue, K. (2019). Promotions and the Peter Principle. *Quarterly Journal of Economics* 134(4):2085–2134. doi:10.1093/qje/qjz022.
- Brunello, G. and Yamamura, E. (2023). Desperately Seeking a Japanese Yokozuna. IZA Discussion Paper No. 16536. Journal version: *Asian Economic Journal* 39(4):446–468 (2025), doi:10.1111/asej.70001.
- Honda, M. and Oshima, K. (2008). Ōzumō banzuke no sūriteki kaiseki [Mathematical analysis of the sumo banzuke]. *Transactions of the Japan Society for Industrial and Applied Mathematics* 18(2):243–256 (in Japanese). doi:10.11540/jsiamt.18.2_243.
- Kobe Shimbun NEXT (2019). Ōzeki shōshin no kijun tte? [What is the standard for promotion to ozeki?]. 2019-03-09 (in Japanese).
- Kotobank. Yokozuna Shingi Iinkai [Yokozuna Deliberation Council], entries of Nihon Daihyakka Zensho (Nipponica) and other dictionaries (in Japanese).
- Lazear, E. P. (2004). The Peter Principle: A Theory of Decline. *Journal of Political Economy* 112(S1):S141–S163. doi:10.1086/379943.
- Nagayama, S. (2022). Aratana shōshin kijun ga hitsuyō na ōzumō no jōi banzuke [New promotion criteria needed for the top sumo ranks]. nippon.com, 2022-12-28 (in Japanese; English version 2023-01-10).
- Ozeki Analytics (2024). What Makes An Ozeki (2024-01-10); What Makes a Yokozuna (2024-01-18); NOkozuna – Exploring Near Miss Yokozuna Runs (2024-02-14). ozekianalytics.substack.com.
- SPAIA (2023). Ōzumō kadoban-ritsu rankingu [Kadoban rates of ozeki]. spaia.jp, 2023-09-10 (in Japanese).
- Sumomasen (2025). A Brief(ish) History of Yokozuna. sumomasen.substack.com, 2025-06-12.
- tachiai.org (2019). Evaluating Ozeki Careers. 2019-02-18.
- tachiai.org (2020a). What does it take to become Ozeki? 2020-02-28.
- tachiai.org (2020b). A Brief History of Yokozuna Runs. 2020-11-28.
- tachiai.org (2022). A Brief History of Ozeki Runs: Updated. 2022-05-29.
- Wikipedia (Japanese). Yokozuna Shingi Iinkai; Yokozuna. Used as a secondary aid for the date of the guideline and for the period without promotions other than after two consecutive championships.

Data source: sumo-api.com (rankings, tournament records and winner lists, retrieved 2026).
